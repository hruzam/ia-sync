#!/usr/bin/env python3
"""Validate private raw receipts from run_installed_probes.sh without reading auth."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


HOME = Path.home()
IDENTITY = str(HOME / ".germline/agents/flight/identity.md")
CLAUDE_BINDING = str(HOME / ".germline/agents/flight/binding.claude.md")
CODEX_BINDING = str(HOME / ".germline/agents/flight/binding.codex.md")
PLAN = str(HOME / ".germline/agents/flight/cards/plan.md")
WORK = str(HOME / ".germline/agents/flight/cards/work.md")
OCTOPUS = str(HOME / ".agents/skills/octopus/SKILL.md")
MEDUSA = str(HOME / ".agents/skills/medusa/SKILL.md")


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def claude_tools(stream: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    calls, results = [], {}
    for row in stream:
        message = row.get("message", {})
        for block in message.get("content", []) if isinstance(message, dict) else []:
            if block.get("type") == "tool_use":
                calls.append(block)
            elif block.get("type") == "tool_result":
                results[block.get("tool_use_id")] = block
    return calls, results


def source_stamp(path: str) -> str:
    match = re.search(r"^stamp:\s*(\S+)", Path(path).read_text(), re.MULTILINE)
    assert match, f"source lacks stamp: {path}"
    return match.group(1)


def successful_read(calls: list[dict], results: dict[str, dict], path: str, *, stamped: bool = False) -> None:
    matches = [call for call in calls if call.get("name") == "Read" and call.get("input", {}).get("file_path") == path]
    assert matches, f"no Read call for {path}"
    assert any(
        (result := results.get(call["id"])) is not None and not result.get("is_error", False)
        for call in matches
    ), f"failed or missing Read result for {path}"
    if stamped:
        expected = f"stamp: {source_stamp(path)}"
        assert any(
            (result := results.get(call["id"])) is not None
            and not result.get("is_error", False)
            and expected in str(result.get("content", ""))
            for call in matches
        ), f"no stamped Read receipt for {path}"


def check_claude_flight_methods(path: Path) -> dict:
    stream = rows(path)
    calls, results = claude_tools(stream)
    successful_read(calls, results, IDENTITY, stamped=True)
    successful_read(calls, results, CLAUDE_BINDING, stamped=True)
    for skill, card in (("octopus", PLAN), ("medusa", WORK)):
        skill_calls = [call for call in calls if call.get("name") == "Skill" and call.get("input", {}).get("skill") == skill]
        assert len(skill_calls) == 1, f"expected one native Skill({skill}) call, saw {len(skill_calls)}"
        assert any(
            (result := results.get(call["id"])) is not None
            and not result.get("is_error", False)
            and "Launching skill" in str(result.get("content", ""))
            for call in skill_calls
        ), f"no Skill({skill}) receipt"
        successful_read(calls, results, card, stamped=True)
    assert {
        call.get("input", {}).get("skill") for call in calls if call.get("name") == "Skill"
    } == {"octopus", "medusa"}, "Flight method probe invoked a non-method skill"
    forbidden = {"Agent", "Task", "Write", "Edit"}
    assert not any(call.get("name") in forbidden for call in calls), "Flight method probe used a forbidden tool"
    allowed = {"Bash", "Glob", "Read", "Skill"}
    assert all(call.get("name") in allowed for call in calls), "Flight method probe used an ungranted tool"
    denied_bash = []
    for call in calls:
        if call.get("name") == "Bash":
            command = call.get("input", {}).get("command", "")
            result = results.get(call["id"])
            assert result is not None, "missing Bash receipt"
            if result.get("is_error"):
                denied_bash.append({"tool_id": call["id"], "command_sha256": hashlib.sha256(command.encode()).hexdigest()})
                continue  # An unexecuted denied query is a route limit, not a file effect.
            assert command.startswith(("printf ", "pwd", "test ")), f"unexpected successful Flight Bash: {command}"
    init = next((row for row in stream if row.get("type") == "system" and row.get("subtype") == "init"), {})
    names = set(init.get("skills", [])) | set(init.get("slash_commands", []))
    assert {"octopus", "medusa"} <= names, "normal user registry lacks a required skill"
    assert "runbook" not in names, "retired Runbook remains discoverable"
    return {
        "reads": [IDENTITY, CLAUDE_BINDING, PLAN, WORK],
        "native_skills": ["octopus", "medusa"],
        "denied_bash_attempts": denied_bash,
        "route_limit": "Denied Bash attempts are retained; this probe qualifies required Read and Skill receipts, not universal denial handling.",
        "registry": sorted(names & {"octopus", "medusa", "runbook"}),
    }


def check_codex(path: Path) -> dict:
    stream = rows(path)
    commands, outputs = [], []
    for row in stream:
        item = row.get("item", {})
        if item.get("type") == "command_execution" and row.get("type") == "item.completed":
            assert item.get("exit_code") == 0, item
            commands.append(item.get("command", ""))
            outputs.append(item.get("aggregated_output", item.get("output", "")))
    assert commands, "no Codex command receipts"
    joined = "\n".join(commands)
    joined = joined.replace("${HOME}", str(HOME)).replace("$HOME", str(HOME)).replace("~/", str(HOME) + "/")
    for required in (IDENTITY, CODEX_BINDING, OCTOPUS, MEDUSA, PLAN, WORK):
        assert required in joined, f"no Codex command for {required}"
    joined_output = "\n".join(outputs)
    for required in (IDENTITY, CODEX_BINDING, OCTOPUS, MEDUSA, PLAN, WORK):
        assert Path(required).read_text().rstrip("\n") in joined_output, f"no complete source return for {required}"
    for required in (IDENTITY, CODEX_BINDING, PLAN, WORK):
        assert f"stamp: {source_stamp(required)}" in joined_output, f"no stamped Codex receipt for {required}"
    assert not any(token in joined for token in ("git ", "curl ", "ssh ", "spawn", "apply_patch", "write_file")), "Codex command exceeds read-only probe"
    return {"commands": len(commands), "reads": [IDENTITY, CODEX_BINDING, OCTOPUS, MEDUSA, PLAN, WORK]}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(path: Path) -> dict[str, str]:
    return {
        source: digest_value
        for digest_value, source in (
            line.split(maxsplit=1) for line in path.read_text().splitlines() if line.strip()
        )
    }


def main() -> int:
    state = Path(sys.argv[1]).resolve()
    assert (state / "installed.before.sha256").read_bytes() == (state / "installed.after.sha256").read_bytes(), "installed source hashes changed"
    invocation = (state / "invocation.txt").read_text()
    assert "direct CLI main via --agent flight" in invocation
    assert "direct default-main, no --profile" in invocation
    receipt = {
        "claude_flight_methods": check_claude_flight_methods(state / "raw/claude-flight-methods.jsonl"),
        "codex_default_main": check_codex(state / "raw/codex-default-main.jsonl"),
        "installed_source_sha256": source_hashes(state / "installed.before.sha256"),
        "raw_sha256": {path.name: digest(path) for path in sorted((state / "raw").glob("*.jsonl"))},
        "limits": "Receipts prove configured native invocation, named tool calls and installed source reads. They do not prove general task behavior beyond the bounded read-only prompts.",
    }
    (state / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
