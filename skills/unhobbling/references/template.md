---
name: [skill name]
date: [YYYY-MM-DD]
source: [audited path]
model: [model running the audit]
findings:
  remove: [count]
  rewrite: [count]
  test_first: [count]
---

# Unhobbling Report: [skill name]

**Path:** `[audited path]` · **Date:** [YYYY-MM-DD] · **Model:** [model running the audit]

## Summary

[Verdict in 1-3 lines, with the count of remove / rewrite / test first findings.]

## Findings

[One `###` per finding, most costly first, numbered from 1. "None found" when there are none.]

### 1. [Short title] ([remove | rewrite | test first])

- **Where:** `[file:line]`
- **Pattern:** [from the patterns table, or stale fact / contradiction / repeats default behavior / no error reporting]
- **Why it no longer helps:** [specific to this skill]
- **Risk and how to test:** [one line]

Current:

```markdown
[the exact text, unique in its file]
```

Proposed:

```markdown
[the replacement; empty to delete]
```

## Kept on Purpose

[Structure that looks removable but should stay, and why: approvals, safety boundaries, order the
task depends on, domain knowledge. "Nothing" when there is none.]

| Instruction | Where | Why it stays |
| --- | --- | --- |
| [short quote] | [file:line] | [reason] |

## Validation

[2-3 realistic prompts to run before and after the changes, comparing quality, tokens and time.]
