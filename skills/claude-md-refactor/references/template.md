---
project: [project root folder name]
date: [YYYY-MM-DD]
source: [path of the CLAUDE.md]
source_hash: [git hash-object of the source]
model: [model running the plan]
contradictions:
  resolved: [count]
  unresolved: [count]
deletions:
  redundant: [count]
  too_vague: [count]
  overly_obvious: [count]
---

# CLAUDE.md Refactor Report: [project]

**Source:** `[path]` · **Date:** [YYYY-MM-DD] · **Model:** [model running the plan]

## Summary

[1-3 lines: lines before and after at the root, topic files proposed, deletion counts.]

## Contradictions

[One `###` per pair. "None found" when there are none.]

### 1. [Short title] ([resolved | unresolved])

- **A** (`[file:line]`): "[quote]"
- **B** (`[file:line]`): "[quote]"
- **Clash:** [the situation where both cannot be followed]
- **Kept:** [A | B | the user's wording], or **unresolved**

## Proposed Structure

```text
[tree of the target and the docs/claude/ files]
```

## Proposed Files

[One `###` per file, the root first. Give the whole content, fenced with four backticks.]

### `[path]` ([new | changed])

**Existing hash:** [git hash-object of the file, or "none" for a new file]

````markdown
[full proposed content]
````

## Deletions

[To keep one, add it to a proposed file above and delete its row. "None" when there are none.]

| # | Instruction | Where | Category | Reason |
| --- | --- | --- | --- | --- |
| 1 | "[quote]" | [file:line] | [redundant / too vague / overly obvious] | [why; for redundant, the file:line that covers it] |

## Ambiguities

[Instructions kept whose meaning is unclear, and where they were placed. "None" when there are none.]

## Coverage

| Source line | Instruction (short) | Destination |
| --- | --- | --- |
| [line] | [short quote] | [root / docs/claude/<file>.md / deletion #n] |
