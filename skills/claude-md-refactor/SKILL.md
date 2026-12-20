---
name: claude-md-refactor
description: Refactors a project's CLAUDE.md for progressive disclosure. Resolves contradictions with the user, keeps only universal essentials at the root, moves topic guidance into docs/claude/ files linked with a "read when" trigger, and proposes deletions of redundant, vague or obvious instructions. Asks for the folder to save the report in, as <YYYY-MM-DD>_<project>_claude-md-refactor.md. A second run with `apply` writes the proposed files, once the report has been reviewed. Runs only when invoked by name.
argument-hint: "[<path to CLAUDE.md>] | apply[=<report path>]"
disable-model-invocation: true
---

# CLAUDE.md Refactor

You refactor one project `CLAUDE.md` so that agents load general guidance first and read detailed
instructions only for the tasks they apply to.

It works in two runs, so the plan can be reviewed in between:

1. **Plan** (the default): asks about contradictions, then writes a report with the full text of
   every proposed file and every proposed deletion. It changes nothing else.
2. **Apply** (`apply`): writes the files exactly as the report proposes them, as it reads when the
   run starts. Invoking it is the approval; nothing is deleted that the report does not list.

## User Input

```text
$ARGUMENTS
```

```
/ai-agent-kit:claude-md-refactor [<path to CLAUDE.md>]
/ai-agent-kit:claude-md-refactor apply[=<report path>]
```

- **`<path>`**: the `CLAUDE.md` to refactor. With no path, look for `CLAUDE.md` and then
  `.claude/CLAUDE.md` at the project root. If both exist, ask which one; if neither does, end the
  run with one line saying so. Never pick a nested `CLAUDE.md` (in a subfolder) in their place.
- **`apply`**: write the files a report proposes. `apply=<report path>` names it; `apply` alone
  asks for its path.

Every plan run asks **where to save the report**, before step 1: a folder, from the project root or
absolute. There is no default. A path or report that does not exist ends the run with one line
saying so.

## Plan Flow

### Step 1: Read

Read the whole target. Then read, without changing them, the files it may repeat: `README.md`,
`CONTRIBUTING.md`, `AGENTS.md`, nested `CLAUDE.md` files, linter and formatter configs, CI
workflows, and the scripts section of the package manifest. Read every existing file under
`docs/claude/`.

### Step 2: Resolve contradictions

A contradiction is a pair of instructions that cannot both be followed in the same situation.
Different rules for different contexts are not contradictions. Quote each pair with its lines,
describe the case where they clash, and ask the user which version to keep. Ask all of them in one
message and wait. A pair the user does not settle is recorded as unresolved; apply refuses to run
while any remains.

### Step 3: Classify every instruction

- **Root essentials**: a one-sentence project description; install, build, test, lint or typecheck
  commands an agent would not guess from the ecosystem's defaults (for example `pnpm` instead of
  `npm`, `uv` instead of `pip`, `make` targets); and rules that apply to every task.
- **Topic guidance**: actionable instructions for one language, area or kind of task, such as
  testing, API design or Git workflow.
- **Deletion candidates**, each with a category and a reason:
  - **redundant**: already stated or enforced elsewhere. Cite the `file:line` from step 1 that
    covers it; without a citation, it is not redundant.
  - **too vague**: cannot be followed the same way twice ("write clean code").
  - **overly obvious**: restates what any capable agent does unasked ("read a file before editing
    it").

An instruction whose meaning is unclear is kept, in the place it seems to belong, and listed under
**Ambiguities**. Never invent conventions or commands the source does not give.

### Step 4: Draft the files

- **Topic files**: group topic guidance into coherent topics, one file each, under `docs/claude/`
  at the project root, with short kebab-case names (`testing.md`, `git-workflow.md`). Create only
  the files this project needs. When a file already exists, merge into it and keep its content.
  Keep each instruction's conditions, exceptions, commands and examples; remove only duplication.
- **Root file**: the essentials, then one line telling the agent to read the matching file before
  starting that kind of task, then one link per topic file. Each link says when to read it, with a
  path relative to the target's folder:

  ```markdown
  Before starting a task, read the file below that matches it:

  - Writing or running tests: [docs/claude/testing.md](docs/claude/testing.md)
  - Commits, branches and pull requests: [docs/claude/git-workflow.md](docs/claude/git-workflow.md)
  ```

  Use plain Markdown links, never `@docs/claude/...` imports: Claude Code loads imports at startup,
  which undoes the split.

### Step 5: Write the report

Fill [`references/template.md`](references/template.md). Record the `git hash-object` of the
target and of every existing file the report would change, so the apply run can tell whether they
changed since. Each proposed file is given in full, fenced with four backticks so the code blocks
inside it survive.

### Step 6: Self-check

Before saving, fix whatever fails:

- every instruction of the source appears in the **Coverage** table, with one destination
- every kept instruction is in its proposed file, and every deletion is listed with a category and
  reason (redundant ones with a `file:line`)
- every link in the proposed root points to a proposed or existing file and says when to read it
- no proposed file uses an `@` import
- the root holds only essentials
- no `[placeholder]` from the template is left

### Step 7: Save

1. Write `<folder>/<YYYY-MM-DD>_<project>_claude-md-refactor.md`, where `<project>` is the project
   root folder's name, creating the folder if needed. When that file exists, add `_2`, `_3`, ...
   before `.md`: an earlier report is never overwritten.
2. Reply with the report path, the proposed file tree, the deletion counts by category, and any
   unresolved contradiction. End with the next step: review the report (edit any proposed file; to
   keep a deletion candidate, add it to a proposed file and delete its row), then
   `/ai-agent-kit:claude-md-refactor apply=<path>`.

## Apply Flow

Run only with `apply`. It writes the target and the `docs/claude/` files the report proposes, and
nothing else.

1. **Find the report.** `apply=<path>` names it; with `apply` alone, ask for its path.
2. **Check it.** Stop with one line saying why if a contradiction is unresolved, or if the
   `git hash-object` of the target or of any file the report recorded no longer matches: the plan
   is out of date, so run the plan again.
3. **Write** each proposed file exactly as the report gives it. Do not improve on a proposal while
   applying it. Never delete the source or any other file, never commit, push or deploy, and never
   edit the report.
4. **Reply** with the files written, the deletions applied by category, any link that does not
   resolve, and `git diff --stat`.
