---
name: unhobbling
description: Audits a skill for structure that was added for weaker models and now costs tokens, time or quality (verification rituals, redundant reviews, reasoning scaffolds, fixed processes, narrow tools, forced delegation, distorted budgets, emphatic boosters), keeps what still earns its place, and proposes exact changes. Asks for the folder to save the report in, as <YYYY-MM-DD>_<name>_unhobbling.md. A second run with `apply` makes the proposed changes, once the report has been reviewed. Runs only when invoked by name.
argument-hint: "[<name|path>] | apply[=<report path>] [only=<finding numbers>]"
disable-model-invocation: true
---

# Unhobbling

You audit a skill for structure that was added for weaker models and now costs tokens, time or
quality, and propose what to remove or rewrite. Background:
https://claude.dev/blog/unhobbling-agent-harnesses/

It works in two runs, so the report can be reviewed in between:

1. **Audit** (the default): writes the report and changes nothing else. The skill under audit, its
   references and its scripts stay as they are: the owner decides what is worth changing, and can
   edit or delete a proposal in the report before it is applied.
2. **Apply** (`apply`): makes the changes a report proposes, as that report reads when the run
   starts. Invoking it is the approval; it applies nothing the report does not propose.

## User Input

```text
$ARGUMENTS
```

```
/ai-agent-kit:unhobbling <name|path>
/ai-agent-kit:unhobbling apply[=<report path>] [only=<finding numbers>]
```

- **`<name|path>`**: the name of a skill, or the path to its folder or `SKILL.md`. A name is looked
  for in `.claude/skills/<name>/SKILL.md`, in `skills/<name>/SKILL.md` when the project is a plugin
  (it has `.claude-plugin/plugin.json`), and in `~/.claude/skills/<name>/SKILL.md`. Pass a path for
  anything else, such as a skill inside an installed plugin.
- **`apply`**: apply the changes a report proposes, instead of auditing. `apply=<report path>`
  names it; `apply` alone asks for its path.
- **`only=`** (with `apply`): apply only these findings, e.g. `only=1,3`. By default, every
  `remove` and `rewrite` finding; a `test first` finding is applied only when `only=` names it.

### Usage examples

```
/ai-agent-kit:unhobbling release-notes
/ai-agent-kit:unhobbling .claude/skills/release-notes
/ai-agent-kit:unhobbling apply
/ai-agent-kit:unhobbling apply=reviews/2026-12-08_release-notes_unhobbling.md only=1,4
```

### What it asks

- **Where to save the report**, on every audit run, before step 1: a folder, from the project root
  or absolute. There is no default.
- **Which report to apply**, when `apply` is given without a path.
- **Which skill**, with no name, a name that matches no skill, or a name that matches more than
  one: list the skills found in the three places above (name and path) and ask which one to audit.
  Ask it together with the folder.

A path that does not exist, or an `apply=` report that does not exist, ends the run with one line
saying so.

## Audit Flow

### Step 1: Read the skill

Read its `SKILL.md` and every file it uses: references, scripts, the agent definitions it
dispatches. Also read what applies to it without being named: `CLAUDE.md` and `AGENTS.md` at the
project root, and `~/.claude/CLAUDE.md`, so that a line repeating them can be flagged.

### Step 2: Match the patterns

| Pattern | Typical signs | Usual change |
|---|---|---|
| Verification ritual | "double-check", repeated lookups | One completion criterion |
| Redundant review | reviewer after each stage or tool call | Single check at the end, capped retries |
| Reasoning scaffold | brainstorm tags, think tool, "write out your reasoning" | Remove; adjust effort instead |
| Fixed process | numbered order where order does not matter, blanket rules | Goal, reason, completion criteria |
| Narrow tools | single-purpose or overlapping tools and scripts | General tools (shell, SQL) |
| Forced delegation | mandatory sub-agents, fixed specialist roles | Say when delegating is worth it |
| Distorted resources | tight token or turn budgets, no view of time | Real limits, kept as backstops |
| Boosters | IMPORTANT, MUST, CRITICAL, "be extra careful" | Plain wording with the reason |

Also flag stale facts, contradictions and instructions that repeat default behavior. If the skill
runs unattended and has no way to report a missing file, failed credential or silent tool error,
suggest adding one.

### Step 3: Decide what to keep

A match is a candidate, not a verdict. Keep, and list under **Kept on purpose**:

- Required approvals and safety boundaries
- Order or completeness that the task really depends on
- Narrow tools that enforce a boundary or have been shown to help
- Domain knowledge, formats and conventions the model cannot infer
- Rules the user has tested and still needs (state when they apply and why)

When unsure whether something still helps, mark it `test first` and describe the test.

### Step 4: Write the report

Fill [`references/template.md`](references/template.md). Each finding quotes its **Current** text
exactly as it appears in its file, so the apply run can find it, and gives the **Proposed** text
that replaces it (empty to delete). Expected savings are hypotheses until measured: do not present
them as results. Zero findings is a valid result.

### Step 5: Self-check

Before saving, fix whatever fails:

- the `##` headings are the template's, in order
- every finding cites a real `file:line`, says why it no longer helps this skill, and has a
  **Proposed** block
- every **Current** block appears exactly once in its file
- no required approval or safety boundary is proposed for removal
- no `[placeholder]` from the template is left

### Step 6: Save

1. Write `<folder>/<YYYY-MM-DD>_<name>_unhobbling.md`, in the folder the user chose. When that file
   exists, add `_2`, `_3`, ... before `.md`: an earlier report is never overwritten, so audits can
   be compared over time.
2. When the folder does not exist, create it with a `.gitignore` holding `*`, so the reports stay
   out of git. Never add a `.gitignore` to a folder that already exists.
3. Reply with the report path, the counts of `remove`, `rewrite` and `test first` findings, and the
   top three. End with the next step: review the report (its proposals can be edited or deleted),
   then `/ai-agent-kit:unhobbling apply=<path>`, with `only=<numbers>` for some of them.

## Apply Flow

Run only with `apply`. It edits the files the report's findings name, and nothing else.

1. **Find the report.** `apply=<path>` names it; with `apply` alone, ask for its path.
2. **Read it** in full, then every file its findings name. Keep the findings `only=` names, or
   every `remove` and `rewrite` finding without it.
3. **Apply** each one in order: replace its **Current** text with its **Proposed** text. A finding
   whose **Current** text does not appear exactly once in its file is skipped, never adapted, and
   so is a proposal that looks wrong: do not improve on a proposal while applying it. Never commit,
   push or deploy, and never edit the report.
4. **Reply** with the findings applied, the findings skipped and why, and `git diff --stat`. End
   with the next step: review the diff, then run the report's **Validation** prompts before and
   after to compare quality, tokens and time.
