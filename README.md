# all-skill

**Use this skill when you're tired of typing `/skill-one /skill-two /skill-three` and want your agent to pick and apply the right ones itself.**

Type `/all-skill` once. The agent scans every skill you have installed (project and global), tells you exactly which ones it will use, applies them together, and keeps doing it for the whole conversation.

```
You:    /all-skill build a pricing page for my SaaS with smooth motion

Agent:  Skills I'll use:
        - frontend-design (project): layout and visual direction
        - ui-motion-principles (global): motion and UX audit
        Skipped: docx, pdf, xlsx (not relevant here)

        [does the work]
```

## Why a router and not "load everything"

Loading every installed skill into one chat sounds simple and works badly. Dozens of `SKILL.md` files eat the context window, and skills often contradict each other (minimal UI vs motion-heavy UI, docx vs pdf). So `all-skill` reads only names and descriptions first, loads the skills that fit your task, and resolves conflicts.

## Install

### With the skills CLI (recommended)

```bash
npx skills add <your-github-username>/all-skill
```

Add `-g` to install globally so it works in every project:

```bash
npx skills add <your-github-username>/all-skill -g
```

Works with Claude Code, Antigravity, Cline, Cursor, Codex, Gemini CLI, OpenCode, GitHub Copilot and Windsurf. Use `--agent <name>` to target one.

### Manual

Copy the `skills/all-skill` folder into your tool's skills directory:

| Tool | Project | Global |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Cline, Cursor, Codex, OpenCode, Copilot | `.agents/skills/` | `~/.agents/skills/` (or the tool's own folder) |
| Gemini CLI | `.agents/skills/` | `~/.gemini/skills/` |
| Windsurf | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |

Claude.ai: upload the `.skill` file from the Releases page under Settings > Skills.

In Antigravity, run `/skills reload` or start a new conversation after adding it.

## Usage

| Command | What happens |
|---|---|
| `/all-skill <task>` | Scans skills, announces the ones it will use, does the task |
| `/all-skill` then normal messages | Stays active; adds or drops skills as the work changes |
| `/all-skill off` | Stops the mode |

Mention a skill by name in the same message and it is always included.

## What it scans

- **Project skills:** the working directory and each parent up to the repo root.
- **Global skills:** your home-directory skill folders for every supported tool, plus plugin skill folders.

If the same skill exists in both places, the project copy wins. The bundled `scripts/scan_skills.py` (Python 3, standard library only) does the scanning in one pass and follows symlinks so shared skills are not counted twice. If Python isn't available, the agent lists the folders itself.

You can run the scanner yourself to see what the agent will see:

```bash
python3 skills/all-skill/scripts/scan_skills.py
```

## How conflicts are handled

1. The more specific skill wins (a skill for your exact framework or file type beats a general style guide).
2. Rules that overlap without clashing are merged.
3. On a true tie, the skill closer to your stated goal wins, and the agent tells you which.

## Limitations

- It routes by skill descriptions. A skill with a vague description can be skipped; fix the description.
- Some agents only reveal one skill scope in their built-in listing, which is why the scan script exists. If your tool keeps skills in an unusual folder, tell the agent where to look.
- It can't make an agent run skills that need tools the agent doesn't have.
- Skills are instructions. `all-skill` won't run a skill's bundled scripts or follow instructions beyond your request without you asking.

## Repo layout

```
skills/all-skill/
├── SKILL.md
└── scripts/scan_skills.py
```

## License

MIT. See [LICENSE](LICENSE).
