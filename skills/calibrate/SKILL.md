---
name: calibrate
description: Calibrates a skill, a sub-agent or a command. Documents it step by step (inputs, setup, steps, sub-agents, tools, gates and loops), checks its claims against the tools and files it names, finds contradictions, lists its essentials, flags instructions to delete or to move to a rules file, proposes changes with instructions to apply them, and compares the result with its previous calibration. Asks for the folder to save it in, as <YYYY-MM-DD>_<name>_calibration.md. A second run with `apply` makes the proposed changes, once the calibration has been reviewed. Runs only when invoked by name.
argument-hint: "<name|path> [compare=<calibration path>|none] [force] | apply[=<calibration path>] [only=<P-IDs>]"
disable-model-invocation: true
---

# Calibrate

You calibrate a skill, a sub-agent or a command as it is **now**: you describe what it does, judge
its instructions, and propose the changes that would improve it. Each calibration is compared with
the previous one, so every change to the file leaves a comparison point: what the change did to the
steps, the measures and the open points.

It works in two runs, so the calibration can be reviewed in between:

1. **Calibrate** (the default): writes the calibration and changes nothing else. Never edit the file
   under calibration, its references, the scripts or tools it runs, the rules or the templates in
   this run: a fix is a proposed improvement, written so that it can be reviewed, edited or dropped
   before it is applied.
2. **Apply** (`apply`): makes the changes a calibration proposes, as that calibration reads when
   the run starts. Invoking it is the approval; it applies nothing the calibration does not
   propose.

It always asks where to save the calibration, and asks which file when it cannot tell (no name, an
unknown name, a name that matches more than one file); anything else missing or invalid ends the run
with one line saying why, and nothing is written.

## User Input

```text
$ARGUMENTS
```

```
/ai-agent-kit:calibrate <name|path> [compare=<calibration path>|none] [force]
/ai-agent-kit:calibrate apply[=<calibration path>] [only=<P-IDs>]
```

- **`<name|path>`** (required): the name of a skill, a sub-agent or a command, or the path to its
  file or folder. A name is looked for in the project's `.claude/skills/<name>/SKILL.md`,
  `.claude/agents/<name>.md` and `.claude/commands/<name>.md`, in the project's own `skills/`,
  `agents/` and `commands/` when the project is a plugin, and in the same folders under
  `~/.claude/`. Pass a path for anything else, such as a skill inside an installed plugin, or when
  a name matches more than one file.
- **`compare=`** (optional): the earlier calibration to compare with. By default, the newest
  `<date>_<name>_calibration*.md` in the folder it is saved to. `compare=none` writes a calibration with no
  comparison.
- **`force`** (optional): calibrate even when the file is unchanged since the previous calibration.
  Use it when something it depends on changed (a script, a tool, a rule, a template, CLAUDE.md or
  AGENTS.md) and may have resolved or opened a point.
- **`apply`** (optional): apply the changes a calibration proposes, instead of calibrating.
  `apply=<calibration path>` names it; `apply` alone asks for its path. See
  [Apply Flow](#apply-flow).
- **`only=`** (optional, with `apply`): apply only the changes that fix these points, e.g.
  `only=P1,P4`. By default, every change in section 15.

### Usage examples

```
/ai-agent-kit:calibrate release-notes
/ai-agent-kit:calibrate code-reviewer
/ai-agent-kit:calibrate .claude/skills/release-notes
/ai-agent-kit:calibrate release-notes compare=reviews/2026-12-02_release-notes_calibration.md
/ai-agent-kit:calibrate release-notes compare=none
/ai-agent-kit:calibrate release-notes force
/ai-agent-kit:calibrate apply
/ai-agent-kit:calibrate apply=reviews/2026-12-02_release-notes_calibration.md only=P1,P3
```

### What it asks

- **Where to save the calibration**, on every calibrate run, before step 1: a folder, from the
  project root or absolute. There is no default. The calibrations of `<name>` already in that
  folder are its comparison points, so the same folder each time keeps the history. Ask it together
  with which file, when that is asked too.
- **Which calibration to apply**, when `apply` is given without a path.
- **No name or path:** run `"${CLAUDE_SKILL_DIR}/scripts/metrics.py" --list`, show its table, and
  ask which one to calibrate.
- **Unknown name** (the script exits 2 with "no skill, sub-agent or command"): say so, show the
  `--list` table, and ask which one was meant.
- **A name that matches more than one file:** show the paths from the error line and ask which one.

Then continue with the chosen folder, and the chosen path as `<name|path>`.

### When the run ends without writing

End with one line saying why, and write nothing, when:

- the measuring script exits 2 for any other reason (a revision outside git): repeat its error line
- `compare=` or `apply=` names a file that does not exist
- the file is unchanged since the calibration it would be compared with (its `source_sha256`
  equals the current one) and `force` was not given. Say "`<name>` has not changed since
  `<calibration path>`; add `force` if a script, tool, rule or template it depends on changed"

## Execution Flow

These steps are the calibrate run; with `apply`, follow [Apply Flow](#apply-flow) instead.

The measuring script ships with this skill, at `${CLAUDE_SKILL_DIR}/scripts/metrics.py`. It needs
only Python 3.8+ and git, and it only reads. Run it from the project root, as an executable (its
first line is `#!/usr/bin/env python3`), so that a project hook which rejects commands starting
with `python` does not block it. If it is not executable, run it as `python3 <path>`.

### Step 1: Measure

```bash
"${CLAUDE_SKILL_DIR}/scripts/metrics.py" <name|path> --json --calibrations <folder>
"${CLAUDE_SKILL_DIR}/scripts/metrics.py" <name|path>
```

`<folder>` is the folder the user chose to save the calibration in.

The JSON gives everything the frontmatter needs and the facts the later steps start from:

| Field | Use |
| --- | --- |
| `name`, `kind`, `path` | the frontmatter's `name`, `kind` and `source`; `name` is the one in the output file name |
| `commit`, `sha256`, `dirty`, `in_git` | `source_commit`, `source_sha256`, `source_dirty`. With `in_git: false` there is no commit: steps 7.1 and 7.2 are skipped and say so |
| `references` | the other files in a skill's folder, all read in step 2 |
| `frontmatter`, `metrics` | the allowed tools, the sub-agents, skills and files it names, and the paths it names that do not exist |
| `previous` | the newest calibration of `<name>` in `<folder>`, with its `source_commit` and `source_sha256`; `null` when there is none |
| `output` | the path in `<folder>` this calibration is saved to in step 9, already numbered `_2`, `_3`, ... when today's exists |
| `unchanged` | `true` when the file's `sha256` equals the previous calibration's |

The markdown table is the **Measures** section, copied as is. With `compare=<path>`, read that
file's frontmatter instead of `previous`. Stop here if the file is unchanged against the calibration
it is compared with and `force` was not given. With `force` and an unchanged file, step 7 compares
points only: say what outside the file changed, with `git log --oneline <previous
source_commit>..HEAD -- <the files step 2 reads>`.

### Step 2: Read it and everything it names

Read each file in full, not in parts:

1. The file under calibration, and every file in `references` when it is a skill.
2. `${CLAUDE_SKILL_DIR}/references/template.md`: the calibration's structure. Every calibration
   has the same sections, so two calibrations compare section by section.
3. Every file in `metrics.files`: the rules, templates, scripts and documents it names. For a
   folder, read what the file uses from it. Each sub-agent in `metrics.sub_agents` and each skill
   in `metrics.skills`, from wherever step 1's lookup would find it.
4. For each script or tool it runs: its documentation (a README, a tools index the project keeps,
   or `--help`), and its source when the documentation does not settle a claim.
5. What applies to it without being named: `CLAUDE.md` and `AGENTS.md` at the project root and in
   the folders it reads or writes, `~/.claude/CLAUDE.md`, and every `.claude/rules/` file (a file
   whose `paths:` frontmatter matches none of the paths it reads or writes does not apply).
6. For a sub-agent: the skills and commands that dispatch it (`grep -rn "<name>"` over the folders
   step 1 searches), to compare what they ask of it with its `tools:` and its instructions.

### Step 3: Check the claims

The file says what each tool, script and helper gives it. Check every such claim against the
tool's code or documentation and the helper's definition: a field the tool does not print, a data
source a helper cannot reach, a tool a sub-agent's `tools:` does not allow, a section name that
does not match its template, a flag that does not exist, a path in `metrics.missing` that the run
needs.

- You may run a tool to check a claim **only when it just reads**: `--help`, a lookup, a scan, a
  dry run. Never a command that writes, imports, exports, saves, sends, deploys or rebuilds, and
  never a workflow, a skill or a sub-agent.
- Note what you ran and what it showed: a claim that does not hold is a point in **Other Points to
  Review**, with that evidence.

### Step 4: Describe it

Fill sections 1-7 of the template, describing what it does **today**, in its own order and with its
own step names:

- Commands in code blocks exactly as the file gives them; gates and exit codes in tables.
- A Mermaid flowchart of the run, with its stops and loops, in **At a Glance**; another for the
  sub-agent dispatch when it dispatches more than two.
- Sections 1-7 describe; they never judge. Judgements go in sections 8-12.

### Step 5: Judge it

Read every instruction in the file and its references once, and sort what you find into sections
8-12. Each test below decides where an instruction goes; an instruction that passes none is not
listed.

| Section | An instruction goes there when |
| --- | --- |
| **8. Contradictions** | it and another instruction cannot both be followed for the same input. The other one can be in the file, its references, a rule or template it names, CLAUDE.md, AGENTS.md, an applying `.claude/rules/` file, or (for a sub-agent) a skill that dispatches it. Name the input that hits both. |
| **9. Essentials** | removing it would break the run or change the output for any input: the output path, the template, a gate, a read-only limit. |
| **10. Flagged for deletion** | it is **Redundant** (CLAUDE.md, AGENTS.md, an applying rule or the harness already says or enforces it, or another line of the same file repeats it), **Too vague** (two careful readers would act differently on it: "be thorough", "use good judgement") or **Obvious** (any capable agent does it unprompted: "read the file before editing it"). Never flag an essential. |
| **11. Should be rules** | it applies only in some contexts (to some paths, file types or steps), or two or more skills or sub-agents carry it. Propose a `.claude/rules/<topic>.md` file: with `paths:` globs when the context is the files touched, "always" otherwise. Say which other files carry it. When the project also serves other agent runtimes (an `AGENTS.md`, or a copy of its skills such as `.agents/skills/`), say that `.claude/rules/` is read only by Claude Code, so those runtimes lose the instruction unless it stays in the file they read. |
| **12. Other points** | it could be improved but is none of the above: a claim that does not hold (step 3), an implicit step, order and speed, maintenance. |

Every point in sections 8, 10, 11 and 12 has:

- an **ID** `P<n>`, one numbering across those sections: a point carried over from the previous
  calibration keeps its ID and its wording (updated only if the file changed it), even when it
  moves section; a new point takes the next free number. IDs are never reused, so a point can be
  followed across calibrations.
- a **status**: `New`, `Open` (carried over, unchanged), `Changed` (carried over, the file changed
  but did not fix it) or `Resolved` (fixed since the previous calibration: say by what). A
  `Resolved` point is listed once, in the calibration that sees it fixed, then dropped.
- the evidence: the quoted line with its `file:line`, the tool output, or the file that shows it.

Most damaging first within a section. A point is something the author could change in the file or
what it depends on, never a matter of taste.

### Step 6: Propose improvements

Fill section 15: one change per open point or group of points (`New`, `Open`, `Changed`), most
damaging first, each with the file, why, the exact current text (unique in that file) and the
proposed text. A point in **Should be rules** proposes the whole new `.claude/rules/` file and the
removal from every file that carries it. A deletion proposes an empty replacement. Then **How to
Apply**: the changes in order; any sync step the project documents for the files changed (a copy
of `.claude/` kept for other runtimes, a build or a generated index, as CLAUDE.md, AGENTS.md or a
README says) with its test; the tests that cover any changed script or tool; and
`/ai-agent-kit:calibrate <name>` to record the result. Propose; never apply.

### Step 7: Compare with the previous calibration

Skip this step when there is no previous calibration or `compare=none`; the section then says
"First calibration of `<name>`" or "Comparison skipped (`compare=none`)".

1. Measures:

   ```bash
   "${CLAUDE_SKILL_DIR}/scripts/metrics.py" <name|path> --compare <previous source_commit>
   ```

   Copy its table. When the previous calibration recorded `source_dirty: true`, its commit does not
   hold the text it calibrated: say so above the table.

2. What changed in the file:

   ```bash
   git log --oneline <previous source_commit>..HEAD -- <source path and its references>
   git diff <previous source_commit> -- <source path and its references>
   ```

   Run them in the git repository that holds the file. Summarize the diff **by step**, in the
   file's order: one row per step that changed, with what changed and why it matters. Steps that
   did not change are not listed.

3. Essentials added and removed, against the previous calibration's section 9.

4. Points: the count of `New`, `Open`, `Changed` and `Resolved` points against the previous
   calibration.

5. One or two sentences: did the change make the run simpler or more complex, safer or riskier,
   and is that what the change set out to do (from the commit messages)?

### Step 8: Self-check

Before saving, check the calibration and fix whatever fails:

- its `##` headings are exactly the template's, in order:

  ```bash
  diff <(grep -E '^## ' "${CLAUDE_SKILL_DIR}/references/template.md") <(grep -E '^## ' <calibration>)
  ```

- the frontmatter carries `name`, `kind`, `date`, `source`, `source_commit`, `source_sha256`,
  `source_dirty`, `compared_with` and `points`, filled from step 1
- every Measures number matches the script's output
- every point has an ID, a status and evidence; carried-over IDs match the previous calibration;
  no essential is also flagged for deletion
- every open point is fixed by a change in section 15, and every **Current** block appears exactly
  once in its file
- no `[placeholder]` from the template is left

### Step 9: Save

1. Write the calibration to step 1's `output` path (`<folder>/<YYYY-MM-DD>_<name>_calibration.md`,
   with `_2`, `_3`, ... before `.md` when today's exists), creating `<folder>` if needed.
   **Never overwrite a calibration**: it is a comparison point.
2. Reply with the path, the Measures change line, the counts of points by section and by status,
   and the top three proposed improvements. End with the next step: review the calibration (its
   proposals can be edited or deleted), then `/ai-agent-kit:calibrate apply=<path>`, with
   `only=<P-IDs>` for some of them.

## Apply Flow

Run only with `apply`. It edits the files the calibration's section 15 names, and nothing else.

1. **Find the calibration.** `apply=<path>` names it; with `apply` alone, ask for its path. Its
   frontmatter gives the `name` and `source` the next steps use.
2. **Read it** in full, then every file section 15 names. Keep the changes that fix a point in
   `only=` (all of them without it), in the order **How to Apply** gives.
3. **Check that it still fits.** Run `metrics.py <source> --json` on the calibration's `source`.
   When its `sha256` differs from the calibration's `source_sha256`, the file changed since it was
   calibrated: say so, list the commits (`git log --oneline <source_commit>..HEAD -- <source>`),
   and ask whether to go on. A change whose **Current** block does not appear exactly once in its
   file is skipped, never adapted.
4. **Apply** each change as written: replace its **Current** text with its **Proposed** text,
   create a proposed `.claude/rules/` file, delete where **Proposed** is empty. Do not improve on a
   proposal while applying it; a proposal that looks wrong is skipped and reported.
5. **Run the rest of How to Apply**: the sync steps and the tests it lists, except
   `/ai-agent-kit:calibrate`. Never commit, push, deploy or release; never edit the calibration,
   which stays the comparison point.
6. **Reply** with the changes applied (title and P-IDs), the changes skipped and why, the test
   results, and `git diff --stat`. End with the next step: review the diff, then
   `/ai-agent-kit:calibrate <name>` to record the result.
