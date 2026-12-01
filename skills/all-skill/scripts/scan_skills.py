#!/usr/bin/env python3
"""List every installed agent skill, project-level and global.

Prints one line per skill:  scope | name | path | description
Standard library only. Reads frontmatter, never the skill body.
"""
import glob
import os
import sys

HOME = os.path.expanduser("~")

# Project folders, relative to the working directory and each parent up to the repo root.
PROJECT_DIRS = [
    ".claude/skills",
    ".agents/skills",
    ".agent/skills",
    ".windsurf/skills",
]

# Global folders (and glob patterns) under the home directory.
GLOBAL_PATTERNS = [
    "~/.claude/skills",
    "~/.agents/skills",
    "~/.gemini/config/skills",
    "~/.gemini/antigravity/skills",
    "~/.gemini/antigravity-cli/skills",
    "~/.gemini/skills",
    "~/.cursor/skills",
    "~/.codex/skills",
    "~/.config/opencode/skills",
    "~/.copilot/skills",
    "~/.codeium/windsurf/skills",
    "~/.config/agents/skills",
    "~/.gemini/config/plugins/*/skills",
    "~/.claude/plugins/*/skills",
    "~/.claude/plugins/*/*/skills",
    "~/.claude/plugins/*/*/*/skills",
    "~/.claude/plugins/*/*/*/*/skills",
    "/mnt/skills/public",
    "/mnt/skills/user",
    "/mnt/skills/examples",
]

SELF = "all-skill"


def parse_frontmatter(path):
    """Return (name, description) from a SKILL.md frontmatter block."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return None, None
    if not lines or lines[0].strip() != "---":
        return None, None
    data, key, block = {}, None, None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if key and block is not None and (line.startswith(" ") or not line.strip()):
            block.append(line.strip())
            data[key] = " ".join(x for x in block if x)
            continue
        if ":" in line and not line.startswith(" "):
            k, _, v = line.partition(":")
            key, v = k.strip(), v.strip()
            if v in (">", "|", ">-", "|-", ">+", "|+"):
                block = []
                data[key] = ""
            else:
                block = None
                data[key] = v.strip("\"'")
    return data.get("name"), data.get("description")


def project_roots():
    """Working directory and its parents, stopping after the repo root (or home)."""
    roots, cur = [], os.getcwd()
    while True:
        roots.append(cur)
        if os.path.isdir(os.path.join(cur, ".git")) or cur == HOME:
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return roots


def skill_dirs(skills_root):
    if not os.path.isdir(skills_root):
        return
    for entry in sorted(os.listdir(skills_root)):
        d = os.path.join(skills_root, entry)
        if os.path.isfile(os.path.join(d, "SKILL.md")):
            yield d


def collect():
    found, seen_real = [], set()

    def add(scope, d):
        real = os.path.realpath(d)
        if real in seen_real:
            return
        seen_real.add(real)
        name, desc = parse_frontmatter(os.path.join(d, "SKILL.md"))
        name = name or os.path.basename(d)
        if name == SELF:
            return
        found.append((scope, name, d, desc or ""))

    for root in project_roots():
        for rel in PROJECT_DIRS:
            for d in skill_dirs(os.path.join(root, rel)):
                add("project", d)
    for pattern in GLOBAL_PATTERNS:
        for base in sorted(glob.glob(os.path.expanduser(pattern))):
            for d in skill_dirs(base):
                add("global", d)
    return found


def main():
    skills = collect()
    # Project copy wins over a global copy with the same name.
    by_name = {}
    for scope, name, path, desc in skills:
        if name not in by_name or (scope == "project" and by_name[name][0] == "global"):
            by_name[name] = (scope, name, path, desc)
    rows = sorted(by_name.values(), key=lambda r: (r[0], r[1]))
    if not rows:
        print("No skills found.")
        return 0
    for scope, name, path, desc in rows:
        short = desc if len(desc) <= 220 else desc[:217] + "..."
        print(f"{scope} | {name} | {path} | {short}")
    print(f"\n{len(rows)} skills ({sum(r[0]=='project' for r in rows)} project, "
          f"{sum(r[0]=='global' for r in rows)} global)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
