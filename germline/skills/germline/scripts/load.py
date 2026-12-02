#!/usr/bin/env python3
"""Read installed program metadata or one controller; never execute its contents."""
import json
import os
import re
import sys
from pathlib import Path

NOT_DEPLOYED = "not deployed on this host; run `deploy.sh --germline-only`"
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
FIELDS = {"name", "description", "stamp"}


def header(path):
    """Only consume the leading header, including its closing delimiter, never the body."""
    values = {}
    with path.open("rb", buffering=0) as stream:
        if stream.readline(8193).strip() != b"---":
            raise ValueError(f"{path}: missing frontmatter")
        for _ in range(64):
            raw = stream.readline(8193)
            if not raw or len(raw) > 8192:
                raise ValueError(f"{path}: incomplete or oversized frontmatter")
            if raw.strip() == b"---":
                break
            line = raw.decode("utf-8").rstrip("\r\n")
            key, sep, value = line.partition(":")
            if not sep or key not in FIELDS:
                continue  # optional metadata is not interpreted by discovery
            if key in values:
                raise ValueError(f"{path}: duplicate {key}")
            value = value.strip()
            if value.startswith('"'):
                value = json.loads(value)
            elif value.startswith("'"):
                if not value.endswith("'") or len(value) < 2:
                    raise ValueError(f"{path}: invalid quoted {key}")
                value = value[1:-1].replace("''", "'")
            if (not isinstance(value, str) or not value.strip()
                    or any(ord(c) < 32 or ord(c) == 127 for c in value)
                    or value in {"|", ">"} or " #" in value):
                raise ValueError(f"{path}: {key} must be a nonempty single-line scalar")
            values[key] = value
        else:
            raise ValueError(f"{path}: frontmatter exceeds 64 lines")
    if FIELDS - values.keys():
        raise ValueError(f"{path}: missing {', '.join(sorted(FIELDS - values.keys()))}")
    if not SLUG.fullmatch(values['name']) or values['name'] != path.parent.name:
        raise ValueError(f"{path}: name must match the directory slug")
    if not re.fullmatch(r"[0-9a-f]{8}", values['stamp']):
        raise ValueError(f"{path}: stamp must be eight lowercase hex characters")
    return values


def contained(path, root):
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        raise ValueError(f"{path}: controller escapes the programs directory") from None


def main(args):
    if len(args) > 1 or (args and not SLUG.fullmatch(args[0])):
        print("usage: load.py [program-slug]", file=sys.stderr)
        return 2
    home = Path(os.environ["HOME"])
    root = home / ".germline/programs"
    try:
        if not args:
            catalog = []
            for path in sorted(root.glob("*/controller.md")):
                contained(path, root)
                meta = header(path)
                catalog.append(f"{meta['name']} — {meta['description']}")
            print("\n".join(catalog) if catalog else "No germline programs found.")
            return 0
        path = root / args[0] / "controller.md"
        marker = home / ".local/state/ia-sync/germline.deployed"
        if not path.is_file() or not marker.is_file():
            print(NOT_DEPLOYED, file=sys.stderr)
            return 3
        contained(path, root)
        receipt = marker.read_text(encoding="utf-8").strip()
        if not receipt or len(receipt.splitlines()) != 1:
            raise ValueError(f"{marker}: expected one deployment-receipt line")
        meta = header(path)
        body = path.read_text(encoding="utf-8")
        print(f"deploy marker: {receipt}")
        print(f"controller: {path}\nstamp: {meta['stamp']}\n")
        print(body, end="" if body.endswith("\n") else "\n")
        return 0
    except (OSError, ValueError) as error:
        print(f"germline: {error}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
