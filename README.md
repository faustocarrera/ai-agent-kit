# ai-agent-kit

A Claude Code plugin with general-purpose skills: tools that are useful across projects and do not
belong to any one of them. Every skill is invoked as `/ai-agent-kit:<skill>`.

## Skills

| Skill | What it does |
| --- | --- |
| [`calibrate`](#calibrate) | Documents a skill, sub-agent or command, checks its claims, proposes exact changes, and compares it with its previous calibration |

## Install

```
/plugin marketplace add faustocarrera/ai-agent-kit
/plugin install ai-agent-kit@ai-agent-kit
```

Or from a shell: `claude plugin marketplace add faustocarrera/ai-agent-kit` and
`claude plugin install ai-agent-kit@ai-agent-kit`.

## calibrate

**Calibrates** a skill, a sub-agent or a command: it documents what the file does step by step,
checks its claims against the tools and files it names, judges every instruction, proposes exact
changes, and compares the result with the previous calibration. Every calibration is saved, so each
change to the file leaves a comparison point.

```
/ai-agent-kit:calibrate release-notes
```

It writes the calibration and replies with a short report (illustrative):

```
docs/calibrations/2026-12-07_release-notes_calibration.md

Measures: 212 → 198 lines, 9 → 8 steps, 3 → 2 sub-agents
Points: 2 contradictions · 4 flagged for deletion · 1 should be a rule · 5 other (9 new, 3 resolved)
Top changes: 1. Remove the second output path (P1) · 2. ...
```

Requirements: Python 3.8+ and git on `PATH`. The measuring script uses only the standard library.

### Usage

```
/ai-agent-kit:calibrate <name|path> [compare=<calibration path>|none] [force]
```

| Argument | Meaning |
| --- | --- |
| `<name>` | A skill, sub-agent or command name (see where it looks, below) |
| `<path>` | A skill folder, a `SKILL.md`, or an agent's or command's `.md`: for anything else, such as a skill inside an installed plugin, or a name that matches more than one file |
| `compare=<path>` | Compare with that calibration instead of the newest one |
| `compare=none` | Write a calibration with no comparison |
| `force` | Calibrate even when the file is unchanged since the last calibration (something it depends on changed) |

The skill only runs when you invoke it (`disable-model-invocation: true`). It is read-only except
for the calibration it writes: it never edits the file it calibrates, and it only runs commands that
just read.

#### Where a name is looked for

| Scope | Skill | Sub-agent | Command |
| --- | --- | --- | --- |
| Project | `.claude/skills/<name>/SKILL.md` | `.claude/agents/<name>.md` | `.claude/commands/<name>.md` |
| Plugin (the project has `.claude-plugin/plugin.json`) | `skills/<name>/SKILL.md` | `agents/<name>.md` | `commands/<name>.md` |
| User | `~/.claude/skills/<name>/SKILL.md` | `~/.claude/agents/<name>.md` | `~/.claude/commands/<name>.md` |

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:calibrate name"] --> B["scripts/metrics.py: find, measure, hash"]
    B --> C{"Unchanged since the<br/>last calibration?"}
    C -- "yes, no force" --> X["Stop with one line"]
    C -- "no, or force" --> D["Read the file, its references, what it names,<br/>CLAUDE.md, AGENTS.md, .claude/rules"]
    D --> E["Check its claims (read-only commands)"]
    E --> F["Describe: sections 1-7"]
    F --> G["Judge: sections 8-12, points P1, P2, ..."]
    G --> H["Propose exact changes: section 15"]
    H --> I["Compare with the previous calibration: section 13"]
    I --> J["Self-check, then save docs/calibrations/DATE_name_calibration.md"]
```

#### What a calibration holds

Every calibration follows [`skills/calibrate/references/template.md`](skills/calibrate/references/template.md),
so two calibrations compare section by section:

| # | Section | Holds |
| --- | --- | --- |
| 1-6 | At a Glance, Context, Setup, Steps, After, Stops and Loops | What it does today, with Mermaid flowcharts |
| 7 | Measures | The `metrics.py` table |
| 8 | Contradictions | Instruction pairs that cannot both be followed for one input |
| 9 | Essentials | What every run needs (no IDs, never flagged) |
| 10 | Flagged for Deletion | Redundant, too vague, or obvious instructions |
| 11 | Should Be Rules | Instructions to move to a `.claude/rules/` file |
| 12 | Other Points | Claims that do not hold, implicit steps, order, maintenance |
| 13 | Changes Since the Last Calibration | Measures, diff by step, points new, open, changed, resolved |
| 14 | Summary | 3-5 bullets |
| 15 | Proposed Improvements | Current text → proposed text, and how to apply them |

Points keep their ID (`P1`, `P2`, ...) across calibrations, with a status: `New`, `Open`,
`Changed` or `Resolved`.

### The measuring script

`skills/calibrate/scripts/metrics.py` can be run on its own, from a project root:

```bash
metrics.py release-notes                 # markdown table
metrics.py release-notes --json          # plus frontmatter, previous calibration, output path
metrics.py .claude/agents/pr-reader.md   # by path
metrics.py release-notes --at f9b6f19    # at a git revision
metrics.py release-notes --compare f9b6f19
```

| Measure | Counts |
| --- | --- |
| Lines, Words, Description words | Size of the file and of its frontmatter `description` |
| `##` sections, Numbered steps | `## ` headings; `## Step N` to `#### Step N` headings and `N. **Title**` items |
| Emphatic words | `MUST`, `NEVER`, `ALWAYS`, `MANDATORY`, `IMPORTANT`, `CRITICAL`, `REQUIRED` |
| Exit-code branches | "exit 1", "exits 2", "exit code 0" |
| Allowed tools | `tools:` or `allowed-tools:` from the frontmatter |
| Sub-agents, Other skills and commands | Names found in the scopes above, as whole names |
| Files it names | Paths in the text that exist, from the project root or the skill's folder |
| Paths it names that do not exist | Path-looking text with no file behind it (placeholders such as `<name>` are ignored) |

Exit codes: `0` ok, `1` the file does not exist at that revision, `2` usage error.

## Development

```bash
claude plugin validate .                  # manifests
python3 -m unittest discover tests        # metrics.py
claude --plugin-dir .                     # try the plugin without installing it
```

## License

[MIT](LICENSE)
