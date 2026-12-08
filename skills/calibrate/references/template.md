---
name: [skill or sub-agent name]
kind: [workflow skill | inline skill | sub-agent | command]
date: [YYYY-MM-DD]
source: [path from the measuring script: .claude/skills/<name>/SKILL.md, .claude/agents/<name>.md, ...]
source_commit: [commit from the measuring script, or none outside git]
source_sha256: [sha256 from the measuring script]
source_dirty: [true|false]
compared_with: [path of the previous calibration, or none]
points:
  open: [count of New + Open + Changed]
  resolved: [count of Resolved]
---

# [Name]: Calibration

**Source:** [`[source path]`]([the source path relative to this calibration's folder], or the plain path when it is outside the project) · **Calibrated:** [YYYY-MM-DD] at commit
`[commit]` · **Invoked as:** `[its own usage example, or the sub-agent name and who dispatches it]`

[One sentence: what it is for.] This calibration describes the file as it is at that commit; the
file stays the source of truth.

## 1. At a Glance

| | |
| --- | --- |
| **Kind** | [workflow skill / inline skill / sub-agent / command] |
| **Loaded by** | [slash command, Skill tool, or the workflows that dispatch it] |
| **Input** | [arguments, or the prompt its dispatcher sends] |
| **Output** | [files written or updated, or what it returns] |
| **Tools allowed** | [`tools:` or `allowed-tools:` from the frontmatter, or "not restricted"] |
| **Runs unattended** | [yes/no: does it ever stop to ask?] |

```mermaid
flowchart TD
    [the run, from invocation to output, with its stops and loops]
```

## 2. Context It Loads

[What it reads before its steps: role, profile or inputs, rules (a table with MANDATORY or not),
context documents, with the commands it gives. Name the always-loaded instructions that also apply
to it: CLAUDE.md, AGENTS.md, `.claude/rules/` files whose `paths:` match what it touches.]

## 3. Setup

[The checks before the steps, one `###` per check, with a table of results and actions. "None"
when it has no setup.]

## 4. The Steps

[One `### Step N: <its own step name>` per step, in order: what it does, its commands in code
blocks, the sub-agents it dispatches (a Mermaid diagram and a table when more than two), and its
gates and exit codes in a table.]

## 5. After the Steps

[What happens after the last step: memory, output path, cleanup, what it returns.]

## 6. Where It Can Stop or Loop

| Point | Condition | Effect |
| --- | --- | --- |
| [step] | [condition] | [stops / continues with a flag / loops back to step N] |

## 7. Measures

[The table printed by `scripts/metrics.py [name]`, copied as is.]

## 8. Contradictions

[Pairs of instructions that cannot both be followed for the same input. "None found" when there
are none.]

| ID | Status | Instruction A | Instruction B | Conflict |
| --- | --- | --- | --- | --- |
| P1 | [New/Open/Changed/Resolved] | [quote, with file:line] | [quote, with file:line] | [the input that hits both, and what each makes the agent do] |

## 9. Essentials

[The instructions every run needs: removing one would break the run or change the output for any
input. Description, not judgement: no IDs.]

| Instruction | Where | Why every run needs it |
| --- | --- | --- |
| [short quote or paraphrase] | [file:line] | [what breaks without it] |

## 10. Flagged for Deletion

| ID | Status | Instruction | Reason | Evidence |
| --- | --- | --- | --- | --- |
| P2 | [New/Open/Changed/Resolved] | [quote, with file:line] | [Redundant / Too vague / Obvious] | [what already says it, or why it cannot be acted on] |

## 11. Should Be Rules

[Instructions that apply only in some contexts, or that two or more skills or sub-agents share, and
would move to a `.claude/rules/` file.]

| ID | Status | Instruction | Proposed rule file | `paths:` | Shared with |
| --- | --- | --- | --- | --- | --- |
| P3 | [New/Open/Changed/Resolved] | [quote, with file:line] | `.claude/rules/[topic].md` | [globs, or "always"] | [other skills or sub-agents, or —] |

## 12. Other Points to Review

[One `###` per category that has points: Things That Do Not Work as Written · Steps That Are
Implicit · Order and Speed · Maintenance · Other. "None" when there are none. Under each, a
table:]

| ID | Status | Point | Evidence |
| --- | --- | --- | --- |
| P4 | [New/Open/Changed/Resolved] | **[Short label].** [What is wrong and what it costs, 1-2 sentences.] | [line, tool output or file] |

## 13. Changes Since the Last Calibration

[First calibration of `[name]` — or "Comparison skipped (`compare=none`)" — or:]

Compared with [`<previous calibration>`](<previous calibration file name>) (commit `[previous]` →
`[current]`).

**Commits:** [the `git log --oneline` lines for the file]

**Measures:** [the table printed by `scripts/metrics.py [name] --compare [previous commit]`]

**What changed, by step:**

| Step | Change | Why it matters |
| --- | --- | --- |
| [step name] | [what the diff did] | [effect on the run or the output] |

**Essentials:** [added and removed since the previous calibration, or "unchanged"]

**Points:** [n] new · [n] open · [n] changed · [n] resolved.

**Verdict:** [1-2 sentences: simpler or more complex, safer or riskier, and whether that is what the
change set out to do.]

## 14. Summary

- [3-5 bullets: the shape of the run, what enforces its rules, and the points to fix first]

## 15. Proposed Improvements

[One `###` per change, most damaging point first. Each is precise enough to apply as written.]

### [N]. [Short title] (fixes [P-IDs])

**File:** `[path]` · **Why:** [one sentence]

Current:

```markdown
[the exact text to replace, unique in the file]
```

Proposed:

```markdown
[the replacement; empty to delete; the full file for a new `.claude/rules/` file]
```

### How to Apply

[Numbered instructions an agent can follow to make every change above: the files in order, then
any sync step the project documents for those files and its test, then the tests that cover the
changed scripts or tools, then `/ai-agent-kit:calibrate [name]` to record the result.
`/ai-agent-kit:calibrate apply=[this calibration's path]` follows these instructions.]
