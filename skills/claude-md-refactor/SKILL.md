---
name: claude-md-refactor
description: Refactors a project's CLAUDE.md for progressive disclosure by resolving instruction conflicts, keeping only universal essentials at the root, moving topic-specific guidance into docs/claude/, and flagging instructions to remove.
argument-hint: "[path to CLAUDE.md]"
disable-model-invocation: true
---

# CLAUDE.md Refactor

Refactor one project `CLAUDE.md` so agents can load general guidance first and consult detailed
instructions only when relevant.

## Input

```text
$ARGUMENTS
```

- A supplied path selects the `CLAUDE.md` to refactor.
- With no path, use `CLAUDE.md` at the current project root.
- If the target is missing or the input identifies multiple plausible files, report what is missing
  or ask which file to use. Do not select a nested `CLAUDE.md` in place of the root file.
- Read the whole target before proposing or editing. Do not change nested `CLAUDE.md` files.

## Workflow

1. **Find contradictions.** Identify instruction pairs that cannot both be followed in the same
   situation. Quote each pair and describe the conflicting case. Ask the user which version to
   keep, and wait for their choices before editing. Do not treat different rules for different
   contexts as contradictions.
2. **Classify the instructions.** Once conflicts are resolved, sort the remaining guidance into:
   - **Root essentials:** a one-sentence project description; package manager only when it is not
     npm; non-standard build or typecheck commands; and instructions that genuinely apply to every
     task.
   - **Topic guidance:** actionable instructions that apply to a particular language, workflow, or
     kind of task, such as testing, API design, or Git workflow.
   - **Deletion candidates:** redundant guidance already provided by the agent or elsewhere,
     guidance too vague to act on consistently, and guidance so obvious it adds no useful constraint.
3. **Plan the files.** Group topic guidance by coherent topic. Use concise, descriptive kebab-case
   names under `docs/claude/`, for example:

   ```text
   CLAUDE.md
   docs/claude/
   ├── typescript.md
   ├── testing.md
   └── git-workflow.md
   ```

   Create only files needed for this project's actual instructions. If a target file already
   exists, read and preserve its useful content; do not silently overwrite unrelated guidance.
4. **Refactor.** Keep the root file short: the essentials, plus a brief note explaining that
   topic-specific guidance is linked below, followed by relative Markdown links to the created or
   updated files. Put each topic's relevant instructions in its corresponding file. Preserve
   important conditions, exceptions, commands, and examples while removing duplication.
5. **Check the result.** Confirm every retained source instruction is either in the root file or a
   linked topic file; every deletion candidate is reported with its category and reason; all links
   resolve; the root contains only essentials; and no unresolved contradictions remain. Do not
   claim a validation that was not performed.
6. **Report.** Summarize the resulting file structure and the instructions flagged for deletion,
   grouped as redundant, too vague, or overly obvious. Mention any resolved contradiction and the
   chosen version. If no candidates or contradictions were found, say so.

## Boundaries

- Work only on the selected `CLAUDE.md` and the `docs/claude/` files needed for its refactor.
- Do not delete the source file or unrelated project documentation.
- Do not move an instruction to a topic file if it is required for every task.
- Do not invent project conventions or commands; use only the source and files needed to understand
  its references.
- If the source relies on an instruction whose meaning is unclear, preserve it and call out the
  ambiguity rather than guessing.
