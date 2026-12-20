# ai-agent-kit

A Claude Code plugin with general-purpose skills: tools that are useful across projects and do not
belong to any one of them. Every skill is invoked as `/ai-agent-kit:<skill>`.

## Skills

| Skill | What it does |
| --- | --- |
| [`calibrate`](#calibrate) | Documents a skill, sub-agent or command, checks its claims, proposes exact changes, and compares it with its previous calibration |
| [`claude-md-refactor`](#claude-md-refactor) | Refactors a project `CLAUDE.md` for progressive disclosure |
| [`discovery`](#discovery) | Writes an onboarding report for a repo, with every claim tagged by how it was verified |
| [`text-for-humans`](#text-for-humans) | Writes or rewrites text in plain English that does not read as AI output, without inventing facts |
| [`unhobbling`](#unhobbling) | Audits a skill for structure that no longer helps current models, keeps what still earns its place, and proposes exact changes |

`calibrate`, `claude-md-refactor` and `unhobbling` work in two runs: the first writes a report and
changes nothing else; after you review it (and edit or delete any proposal), a second run with
`apply` makes the changes. `discovery` is read-only and has no `apply` run: it confirms its scope
with you before writing. None has a default output folder: every report run asks where to save the
report. `text-for-humans` writes no report: it rewrites text, and it is the only skill Claude may
also use on its own, when you ask for plain English or less AI-sounding text.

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

It asks which folder to save the calibration in, writes it, and replies with a short report
(illustrative):

```
reviews/2026-12-07_release-notes_calibration.md

Measures: 212 → 198 lines, 9 → 8 steps, 3 → 2 sub-agents
Points: 2 contradictions · 4 flagged for deletion · 1 should be a rule · 5 other (9 new, 3 resolved)
Top changes: 1. Remove the second output path (P1) · 2. ...
```

Requirements: Python 3.8+ and git on `PATH`. The measuring script uses only the standard library.

### Usage

```
/ai-agent-kit:calibrate <name|path> [compare=<calibration path>|none] [force]
/ai-agent-kit:calibrate apply[=<calibration path>] [only=<P-IDs>]
```

| Argument | Meaning |
| --- | --- |
| `<name>` | A skill, sub-agent or command name (see where it looks, below) |
| `<path>` | A skill folder, a `SKILL.md`, or an agent's or command's `.md`: for anything else, such as a skill inside an installed plugin, or a name that matches more than one file |
| `compare=<path>` | Compare with that calibration instead of the newest one in the chosen folder |
| `compare=none` | Write a calibration with no comparison |
| `force` | Calibrate even when the file is unchanged since the last calibration (something it depends on changed) |
| `apply=<path>` | Apply the changes that calibration proposes (section 15), instead of calibrating |
| `apply` | The same, asking for the calibration's path |
| `only=P1,P4` | With `apply`: only the changes that fix these points |

Every calibrate run asks for the folder to save the calibration in. The calibrations of the same
name already in that folder are its comparison points, so use the same folder each time to keep the
history. With no name, an unknown name, or a name that matches more than one file, it also lists
what it can find and asks which one.

The skill only runs when you invoke it (`disable-model-invocation: true`). The calibrate run is
read-only except for the calibration it writes: it never edits the file it calibrates, and it only
runs commands that just read. The apply run edits only what the calibration's section 15 proposes,
skips a change whose current text is no longer in its file, runs the tests **How to Apply** lists,
and never commits or edits the calibration. Run `/ai-agent-kit:calibrate <name>` afterwards to
record the result: the fixed points show as `Resolved`.

#### Where a name is looked for

| Scope | Skill | Sub-agent | Command |
| --- | --- | --- | --- |
| Project | `.claude/skills/<name>/SKILL.md` | `.claude/agents/<name>.md` | `.claude/commands/<name>.md` |
| Plugin (the project has `.claude-plugin/plugin.json`) | `skills/<name>/SKILL.md` | `agents/<name>.md` | `commands/<name>.md` |
| User | `~/.claude/skills/<name>/SKILL.md` | `~/.claude/agents/<name>.md` | `~/.claude/commands/<name>.md` |

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:calibrate name"] --> A2["Ask: which folder to save in"]
    A2 --> B["scripts/metrics.py: find, measure, hash"]
    B --> C{"Unchanged since the<br/>last calibration?"}
    C -- "yes, no force" --> X["Stop with one line"]
    C -- "no, or force" --> D["Read the file, its references, what it names,<br/>CLAUDE.md, AGENTS.md, .claude/rules"]
    D --> E["Check its claims (read-only commands)"]
    E --> F["Describe: sections 1-7"]
    F --> G["Judge: sections 8-12, points P1, P2, ..."]
    G --> H["Propose exact changes: section 15"]
    H --> I["Compare with the previous calibration: section 13"]
    I --> J["Self-check, then save FOLDER/DATE_name_calibration.md"]
    J --> K["You review the calibration"]
    K --> L["/ai-agent-kit:calibrate apply=path"]
    L --> M["Apply section 15, run its tests"]
    M --> A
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
metrics.py release-notes --json          # plus frontmatter
metrics.py release-notes --json --calibrations reviews   # plus previous calibration, output path
metrics.py .claude/agents/pr-reader.md   # by path
metrics.py release-notes --at f9b6f19    # at a git revision
metrics.py release-notes --compare f9b6f19
metrics.py --list                        # every skill, sub-agent and command it can find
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

## claude-md-refactor

**Refactors** a project's `CLAUDE.md` for progressive disclosure: universal essentials stay at the
root, topic guidance moves into `docs/claude/` files that the root links with a "read when" line,
and redundant, vague or obvious instructions are proposed for deletion. Contradictions are settled
with you before anything is planned, and nothing is deleted that the reviewed report does not list.

```
/ai-agent-kit:claude-md-refactor
```

It asks which folder to save the report in and which version of each contradiction to keep, writes
the report, and replies (illustrative):

```
reviews/2026-12-20_my-app_claude-md-refactor.md

CLAUDE.md (84 → 18 lines) · docs/claude/testing.md · docs/claude/git-workflow.md
Deletions: 3 redundant · 2 too vague · 1 overly obvious · Contradictions: 1 resolved
Next: review the report, then /ai-agent-kit:claude-md-refactor apply=reviews/2026-12-20_my-app_claude-md-refactor.md
```

No script, no requirements: it is a prompt-only skill.

### Usage

```
/ai-agent-kit:claude-md-refactor [<path to CLAUDE.md>]
/ai-agent-kit:claude-md-refactor apply[=<report path>]
```

| Argument | Meaning |
| --- | --- |
| none | `CLAUDE.md` at the project root, or `.claude/CLAUDE.md` (asks if both exist) |
| `<path>` | That `CLAUDE.md` |
| `apply=<path>` | Write the files that report proposes |
| `apply` | The same, asking for the report's path |

The report holds the full text of every proposed file, so you can edit them before applying. To keep
a deletion candidate, add it to a proposed file and delete its row. `apply` stops if a contradiction
is unresolved or if a file changed since the report was written. It edits only the target and its
`docs/claude/` files, and never commits.

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:claude-md-refactor"] --> A2["Ask: which folder to save in"]
    A2 --> B["Read CLAUDE.md, README, configs, CI, docs/claude/"]
    B --> C{"Contradictions?"}
    C -- "yes" --> Q["Ask which version to keep"] --> D
    C -- "no" --> D["Classify: root / topic / deletion candidate"]
    D --> E["Draft root + docs/claude/ files, with 'read when' links"]
    E --> F["Self-check, then save FOLDER/DATE_project_claude-md-refactor.md"]
    F --> G["You review and edit the report"]
    G --> H["/ai-agent-kit:claude-md-refactor apply=path"]
    H --> I["Write the files, report deletions and git diff --stat"]
```

Reports follow
[`skills/claude-md-refactor/references/template.md`](skills/claude-md-refactor/references/template.md),
and are never overwritten (`_2`, `_3`, ... on the same day).

## discovery

**Onboards** you to a repo with one discovery report: architecture, directory map, runtime
boundaries, a dependency diagram, the testing strategy, a local setup checklist, and how the
codebase maps to a stack you already know. Every claim is tagged with how it was verified
(`[file:line]`, `[command output]` or `[bullshit]`), following
[`skills/discovery/references/no-bullshit.md`](skills/discovery/references/no-bullshit.md).

```
/ai-agent-kit:discovery ../payments-api
```

It asks for the project folder, the languages you know and a framework to compare against (or
`none`), and the folder to save the report in. It shows the scope it found and waits for your OK,
then writes the report and replies (illustrative):

```
reviews/2026-12-20_payments-api_discovery.md

Shape: monorepo, 4 packages via pnpm · Boundaries: API, domain, persistence (no async jobs found)
Docs vs code: 2 disagreements · Open questions: 3
```

No script, no requirements: it is a prompt-only skill.

### Usage

```
/ai-agent-kit:discovery [<project folder>]
```

| Argument | Meaning |
| --- | --- |
| none | Asks for the project folder |
| `<project folder>` | The repo to document, offered as the answer to confirm |

Every run asks for the project folder, your stack and framework, and the save folder. The project
folder can be a single repo, a monorepo, or a folder of repos (it asks which ones to cover; one
report either way). The run is read-only on the project: it runs no setup, install, migration or
test command, and the local setup checklist is sourced from files, never executed. No database is
queried: the data model comes from committed schema, migration or model files.

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:discovery"] --> A2["Ask: project folder, your stack and framework, save folder"]
    A2 --> B{"Shape?"}
    B -- "folder of repos" --> Q["Ask which repos to cover"] --> C
    B -- "single repo or monorepo" --> C["Read README, CLAUDE.md, AGENTS.md, docs, ADRs"]
    C --> D["Research: structure, architecture, data model,<br/>testing, setup, one request end to end"]
    D --> E["Show the scope, docs-vs-code disagreements, gaps"]
    E --> F{"Scope OK?"}
    F -- "change" --> E
    F -- "yes" --> G["Self-check, then save FOLDER/DATE_repo_discovery.md"]
    G --> H["You review: architecture, confidence loop, translation"]
```

Reports follow [`skills/discovery/references/template.md`](skills/discovery/references/template.md),
and are never overwritten (`_2`, `_3`, ... on the same day).

## text-for-humans

**Rewrites** text so a person understands it on one read and does not take it for AI output. It
combines the plain-English rules of [ASD-STE100](https://www.asd-ste100.org/) Simplified Technical
English (short sentences, active voice, condition before command, one word one meaning, terms
defined at first use) with the 33
[signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) that Wikipedia
catalogs, a voice match from a writing sample, and an audit that no fact was invented.

```
/ai-agent-kit:text-for-humans docs/runbook.md
```

Input (illustrative):

> It's worth noting that our new caching layer seamlessly integrates with existing services,
> dramatically improving performance and paving the way for future scalability.

Output:

> The new cache works with the services you already run. Responses are faster.

The source does not say how much faster, so the rewrite does not either.

No script, no requirements: it is a prompt-only skill.

### Usage

```
/ai-agent-kit:text-for-humans [<file path> | <text>] [register=<procedural|descriptive|personal>] [strict] [check]
```

| Argument | Meaning |
| --- | --- |
| none | Asks for the text or a file, the register, and an optional sample of your writing |
| `<text>` | Rewrites the pasted text and replies with what it found, the final text and the audit |
| `<file path>` | Lists the changes it proposes, then rewrites the file in place once you confirm |
| `register=<name>` | Forces one register for the whole text, e.g. `register=personal` for a persuasive business case |
| `strict` | Strict mode: the STE dictionary discipline on procedural and descriptive text |
| `check` | Reports each violation (STE rule or AI pattern, the text, a rewrite) instead of rewriting |

Another skill can call it as a step of its own draft (a PR description, a commit message): it then
returns the final text only. It never touches code, commands, paths, frontmatter, data tables, URLs
or Gherkin steps.

### Registers

Each passage is classified first, and the register decides which rules apply:

| Register | Text | Rules |
| --- | --- | --- |
| Procedural | Steps, runbooks, error messages, UI copy, agent prompts | 20 words per sentence at most, imperative, condition first, no contractions, can/will/must only |
| Descriptive | Docs, reference, reports, release notes | 25 words per sentence at most, one topic per paragraph, no contractions, "may" only where the source is uncertain |
| Personal | Blog posts, essays, emails, chat, marketing copy | No caps, contractions allowed, the author's voice and opinions (never new facts) |

Every register removes the AI patterns (puffery, AI vocabulary, em dashes, rule of three, filler,
sycophancy) and keeps every claim of the source. A writing sample outranks the style rules, except
the em-dash ban.

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:text-for-humans file or text"] --> B["Read in full, classify registers, calibrate voice"]
    B --> C["Detect: AI patterns §1-33 and plain-English rule breaks"]
    C --> D["False-positive check: drop isolated, defensible hits"]
    D --> E["Draft: fix each named hit, keep every claim"]
    E --> F["Audit: still reads as AI? any invented fact? self-check scan"]
    F --> G{"Input"}
    G -- "pasted text" --> H["Reply: findings, final text, audit"]
    G -- "file" --> I["List changes, confirm, edit in place"]
    G -- "another skill" --> J["Final text only"]
```

References: [`ai-patterns.md`](skills/text-for-humans/references/ai-patterns.md),
[`word-swaps.md`](skills/text-for-humans/references/word-swaps.md),
[`use-cases.md`](skills/text-for-humans/references/use-cases.md),
[`rule-catalog.md`](skills/text-for-humans/references/rule-catalog.md) (Check mode) and
[`strict-vocabulary.md`](skills/text-for-humans/references/strict-vocabulary.md) (Strict mode).

## unhobbling

**Audits** a skill for structure that was added for weaker models and now costs tokens, time or
quality, following [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/).
A pattern match is a candidate, not a verdict: approvals, safety boundaries, order the task depends
on and domain knowledge are kept and listed as such, and anything uncertain is marked `test first`.

```
/ai-agent-kit:unhobbling release-notes
```

It asks which folder to save the report in, writes it, and replies (illustrative):

```
reviews/2026-12-08_release-notes_unhobbling.md

Findings: 2 remove · 3 rewrite · 1 test first
Top: 1. "CRITICAL: double-check the output" (SKILL.md:42, Boosters) · 2. ...
Next: review the report, then /ai-agent-kit:unhobbling apply=reviews/2026-12-08_release-notes_unhobbling.md
```

No script, no requirements: it is a prompt-only skill.

### Usage

```
/ai-agent-kit:unhobbling <name|path>
/ai-agent-kit:unhobbling apply[=<report path>] [only=<finding numbers>]
```

| Argument | Meaning |
| --- | --- |
| `<name>` | A skill in `.claude/skills/`, in `skills/` when the project is a plugin, or in `~/.claude/skills/` |
| `<path>` | A skill folder or `SKILL.md`, for anything else (a skill inside an installed plugin) |
| `apply=<path>` | Apply that report's `remove` and `rewrite` findings |
| `apply` | The same, asking for the report's path |
| `only=1,3` | With `apply`: only these findings (the way to apply a `test first` one) |

Every audit run asks for the folder to save the report in. With no name, an unknown name, or a name
that matches more than one skill, it also lists the skills and asks which one.

### How a run works

```mermaid
flowchart TD
    A["/ai-agent-kit:unhobbling name"] --> A2["Ask: which folder to save in"]
    A2 --> B{"Found exactly one skill?"}
    B -- "no" --> Q["List the skills and ask"] --> B
    B -- "yes" --> C["Read SKILL.md, references, scripts, agents,<br/>CLAUDE.md, AGENTS.md"]
    C --> D["Match the patterns"]
    D --> E["Findings: remove / rewrite / test first<br/>and Kept on purpose"]
    E --> F["Self-check, then save FOLDER/DATE_name_unhobbling.md"]
    F --> G["You review the report"]
    G --> H["/ai-agent-kit:unhobbling apply=path"]
    H --> I["Apply the findings, report applied and skipped"]
    I --> J["Run the report's validation prompts before and after"]
```

| Pattern | Typical signs |
| --- | --- |
| Verification ritual | "double-check", repeated lookups |
| Redundant review | a reviewer after each stage or tool call |
| Reasoning scaffold | brainstorm tags, think tool, "write out your reasoning" |
| Fixed process | a numbered order where order does not matter |
| Narrow tools | single-purpose or overlapping tools and scripts |
| Forced delegation | mandatory sub-agents, fixed specialist roles |
| Distorted resources | tight token or turn budgets, no view of time |
| Boosters | IMPORTANT, MUST, CRITICAL, "be extra careful" |

Reports follow [`skills/unhobbling/references/template.md`](skills/unhobbling/references/template.md),
and are never overwritten (`_2`, `_3`, ... on the same day).

## Development

```bash
claude plugin validate .                  # manifests
python3 -m unittest discover tests        # metrics.py
claude --plugin-dir .                     # try the plugin without installing it
```

## License

[MIT](LICENSE)
