#!/usr/bin/env python3
"""geo_label.py FILE — print the file's own one-line GEO label, or nothing. Read only; first 40 lines / 64 KB.

md:   frontmatter `description:`, else the first `# ` H1 outside ``` / ~~~ fences, else an import line (`@AGENTS.md`).
json: `description`, else `_meta.description`, `_meta.role`, else the first `_readme` string.
yaml: top-level `description:`, else the first `# ` comment line.
"""
import json, re, sys
from pathlib import Path

def first_sentence(s, limit=140):
    s = " ".join(str(s).split())
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"

def md(text):
    lines = text.splitlines()[:40]
    if lines and lines[0].strip() == "---":
        for l in lines[1:]:
            if l.strip() == "---":
                break
            if l.startswith("description:"):
                return l.split(":", 1)[1].strip().strip('"')
    fence = None
    for l in lines:
        m = re.match(r"^(```|~~~)", l)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            continue
        if fence is None and l.startswith("# "):
            return l[2:].strip()
    body = [l.strip() for l in lines if l.strip()]
    if body and all(l.startswith("@") for l in body):
        return "import: " + " ".join(body)
    return ""

def js(text):
    try:
        d = json.loads(text)
    except ValueError:
        return ""
    if not isinstance(d, dict):
        return ""
    meta = d.get("_meta") if isinstance(d.get("_meta"), dict) else {}
    for v in (d.get("description"), meta.get("description"), meta.get("role")):
        if isinstance(v, str) and v.strip():
            return first_sentence(v)
    r = d.get("_readme")
    if isinstance(r, list) and r and isinstance(r[0], str):
        return first_sentence(r[0])
    return ""

def yml(text):
    lines = text.splitlines()[:40]
    for l in lines:
        if l.startswith("description:"):
            return first_sentence(l.split(":", 1)[1].strip().strip('"'))
    for l in lines:
        if l.startswith("# "):
            return first_sentence(l[2:])
    return ""

def main():
    p = Path(sys.argv[1])
    text = p.open("rb").read(65536).decode("utf-8", "replace")
    kind = p.suffix.lower()
    label = md(text) if kind == ".md" else js(text) if kind == ".json" else yml(text) if kind in (".yaml", ".yml") else ""
    print(label)

if __name__ == "__main__":
    main()
