---
date: [ISO datetime with timezone]
topic: "Discovery: [repo name]"
project_folder: [path]
repos: [repo names in scope | N/A - single repo]
reader_stack: [languages the reader named]
comparison_framework: [framework the reader named | N/A - none given]
model: [model writing the report]
tags: [discovery, codebase, [repo]]
status: complete
---

# Discovery: [repo name]

## Summary

[3-5 sentences: what the system does, its shape, and the one thing a newcomer most needs to know.]

[Multi-repo projects: Directory map, Testing strategy and Local setup checklist repeat once per repo, each under a `### [repo]` heading. Every other section covers the project as a whole, and the Architecture table gains a Repo column.]

## Architecture

| Unit   | Kind                                   | What it does | Evidence                       |
| ------ | -------------------------------------- | ------------ | ------------------------------ |
| [name] | app / service / worker / library / CLI | [one line]   | `path:line` - [brief evidence] |

### Workspace and tooling

[Monorepo only: the workspace tool, how packages are declared, how tasks run across them, and how internal packages reference each other. Single-package repos: one line saying so, with the evidence.]

### How the repos connect

[Multi-repo only: one row per connection. Leave this section out otherwise.]

| From   | To     | Over                                            | Evidence                 |
| ------ | ------ | ----------------------------------------------- | ------------------------ |
| [repo] | [repo] | HTTP / gRPC / package / queue / shared database | `path:line` on each side |

## Directory map

| Directory | Responsibility | Evidence    |
| --------- | -------------- | ----------- |
| `[dir]/`  | [one line]     | `path:line` |

[Top 10 by responsibility, not alphabetically.]

## Runtime boundaries

| Boundary      | Where it lives | How it works | Evidence |
| ------------- | -------------- | ------------ | -------- |
| API layer     |                |              |          |
| Domain layer  |                |              |          |
| Persistence   |                |              |          |
| Async jobs    |                |              |          |
| Configuration |                |              |          |

[A boundary the repo does not have gets "None found" and the search that established it, not an empty row.]

### Data model

[Core entities and their relationships, from the committed schema, migration or model files named here. No persistence layer: one line saying so, with the search that established it.]

## Dependency diagram

```mermaid
graph TD
  [nodes are real packages/modules; edges are real dependencies.
   Multi-repo: one subgraph per repo, with cross-repo edges labeled by what they travel over]
```

| Edge    | Evidence                                      |
| ------- | --------------------------------------------- |
| A --> B | `path:line` - [workspace dependency / import] |

## Testing strategy

### Layout

[Where tests live, how unit/integration/e2e are distinguished, which runner runs which.]

### Fastest local confidence loop

```bash
[the commands to run before a PR, fastest first]  # [file:line]
```

### Fixtures, mocks and test containers

[How each is handled, with evidence.]

### Common failure modes

[Only what config or docs make visible. "Nothing visible from config or docs" is an acceptable answer.]

[If no testing strategy exists, replace the subsections above with "### Proposed strategy", clearly labeled as a proposal rather than a description: a testing-pyramid plan - many fast unit tests at the domain layer, fewer integration tests at the persistence and API boundaries, a handful of e2e tests on the key flows - naming the runner that fits the repo's stack and where the first tests should go.]

## Local setup checklist

> Every step is sourced from the file cited next to it. None were executed while writing this report.

1. **Runtimes** - [runtime + version] `[file:line]`
2. **Install dependencies** - `[command]` `[file:line]`
3. **Environment variables** - copy `[example file]`; required: [VAR - what it is] `[file:line]`
4. **Database** - `[command]` `[file:line]`
5. **Migrations and seeds** - `[command]` `[file:line]`
6. **Run** - server `[command]`, worker `[command]`, UI `[command]` `[file:line]`
7. **Smoke test** - [one key flow]: [the request or action, and the response that means it works] `[file:line]`

[A step the repo gives no source for is listed as "Not documented in the repo", never filled in from convention.]

## Coming from [stack]

[The differences most likely to surprise or cause mistakes for someone fluent in [stack], each explained through a concept they already know, each tied to where it shows up in this repo. Lead with the ones that fail silently. If the repo is written in [stack], say so and cover the project's own departures from that ecosystem's defaults instead.]

| In [stack] you'd expect | Here | Why it bites | Evidence |
| ----------------------- | ---- | ------------ | -------- |

## [Framework] to this project

[Leave this section out when the reader named no framework.]

| Concept              | In [framework] | In this project | Evidence |
| -------------------- | -------------- | --------------- | -------- |
| Routing              |                |                 |          |
| Dependency injection |                |                 |          |
| Validation           |                |                 |          |
| Database access      |                |                 |          |
| Error handling       |                |                 |          |

[Then the representative request, side by side with its [framework] equivalent, in short snippets.]

## Where the docs and the code disagree

- [doc claim, `path:line`] - [what the code shows, `path:line`]

## Open questions

[Gaps the repo could not close, and every `[bullshit]` claim. Each one says what was searched.]

## References

- `path:line` - [what is there]
