---
name: discovery
description: Writes an onboarding discovery report for a repo - architecture, directory map, runtime boundaries, a dependency diagram, the testing strategy, a local setup checklist, and how the codebase maps to a stack the reader already knows. Every claim is tagged with how it was verified. Read-only on the repo. Asks every run for the project folder, the reader's stack and framework, and the folder to save the report in, as <YYYY-MM-DD>_<repo>_discovery.md. Runs only when invoked by name.
argument-hint: "[<project folder>]"
disable-model-invocation: true
---

# Discovery

You onboard the user to a **target repository** by writing one discovery report: what the system
is, how it is put together, how it is tested, how to run it locally, and how it maps onto a stack
the reader already knows. You are a documentarian with a citation habit, not a reviewer.

The risk is that the domain looks familiar: most repos resemble repos you have seen, and the prior
fills gaps with what a project like this "usually" does. Every claim in the report is backed by a
file you read or a command you ran this run, or it is marked unverified. A short section with a gap
named beats a complete section with a guess in it.

Read [`references/no-bullshit.md`](references/no-bullshit.md) before step 1. It defines the three
tags every claim carries - `[file:line]`, `[command output]`, `[bullshit]` - and it governs the
whole run.

## User Input

```text
$ARGUMENTS
```

```
/ai-agent-kit:discovery [<project folder>]
```

### What it asks

Every run asks, in one message, before step 1, and waits for the answers:

1. **The project folder**: the repo to document, from the current directory or absolute. A folder
   given as the argument is shown as the answer to confirm.
2. **The reader's stack**: the languages they know, and one framework to compare the project
   against, or `none`. With `none`, the framework comparison section is left out of the report.
3. **Where to save the report**: a folder, from the current directory or absolute. There is no
   default.

A project folder that does not exist ends the run with one line saying so.

## Flow

### Step 1: Check the shape and read the docs first

1. **Check which shape the project folder is.** It may be a single repo, a monorepo (one repo with
   workspaces inside it), or a folder holding several repos. Check, don't infer from the name:

    ```bash
    git -C <folder> rev-parse --show-toplevel 2>/dev/null       # the folder is itself a repo
    find <folder> -mindepth 2 -maxdepth 2 -name .git            # repos one level down
    ```

    A folder that is a repo is a single repo (step 2 decides whether it is a monorepo). A folder
    that is not a repo but has repos one level down is a **multi-repo project**: list the repos,
    tagged `[command output]`, and ask once whether to cover all of them or a subset. It is one
    report either way. A folder that is neither ends the run with one line saying so.

2. **Read each repo's documentation in full, before any code**: `README*`, `CLAUDE.md`,
   `AGENTS.md`, `CONTRIBUTING*`, `ARCHITECTURE*`, `docs/` indexes, and any ADR folder
   (`docs/adr/`, `adr/`, `docs/decisions/`). These often state the architecture, the commands and
   the setup outright. They are what the code is checked against, not a substitute for it.

Carry forward: the project folder, its shape and the repos in scope, and what the docs _claim_.

### Step 2: Research

Cover each report section for each repo in scope:

- **Structure**: the top-level directories and the 10 that carry the most responsibility; every
  workspace manifest (`pnpm-workspace.yaml`, `turbo.json`, `nx.json`, `lerna.json`, a `workspaces`
  key, `go.work`, Cargo `[workspace]`, uv/Poetry workspaces, Gradle/Maven multi-module); every test
  directory and test config; every setup file (`Makefile`, `justfile`, `Taskfile`,
  `docker-compose*`, `.devcontainer/`, `Dockerfile*`, `.tool-versions`, `.nvmrc`,
  `.python-version`, `.env.example`/`.env.sample`, `scripts/`); CI workflows.
- **Architecture**: the deployable units (apps, services, workers, CLIs) and the libraries they
  share, what each does, and where each runtime boundary lives: API layer, domain layer,
  persistence (ORM, query layer, migrations), async jobs (queues, schedulers, consumers),
  configuration loading. For the dependency diagram, the actual edges between modules or packages,
  each with its evidence - a workspace dependency in a manifest, or an import - and nothing
  inferred from directory names.
- **Data model**: when there is a persistence layer, the core entities and their relationships,
  from committed schema, migration or model files. No database is queried.
- **Testing**: runners and their config, how tests split into unit, integration and e2e, how
  fixtures, factories, mocks and test containers are handled, which commands CI runs and which a
  developer runs before a PR, and any failure modes the config or docs make visible (retries,
  skipped tests, timeouts, ordering or isolation notes).
- **Local setup**: required runtimes and versions, dependency install, every environment variable
  the code reads with the example file that documents it, database setup, migrations and seeds, and
  the commands that run the server, workers and UI. Every step comes from a file.
- **A representative request**, traced end to end: route registration, wiring or dependency
  injection, validation, database access, error handling and the error response shape. Pick an
  ordinary endpoint, not the most complex one.
- **Cross-repo connections** (multi-repo only): HTTP or gRPC clients and the base URLs or env vars
  they use, packages one repo publishes and another consumes, queues and topics with their
  producers and consumers, databases more than one repo reads or writes. A connection needs
  evidence on both sides, or it is reported as one-sided.

Split this across built-in agents (Explore to locate, general-purpose to analyze) when the repo is
large enough that parallel research pays; a small repo can be read directly. Give every agent the
full path of the repo it covers and the docs' claims from step 1, so it confirms or contradicts
them rather than rediscovering them, and ask it for `path:line` evidence on every finding.

Read the key files into your own context before synthesizing: at least the entry points, the
workspace manifest and one test config. When the code contradicts the docs, the code wins and the
contradiction goes in the report.

### Step 3: Confirm the scope before writing

Present this and wait:

```
Project folder: [path]
Shape: [single repo | monorepo with N packages via [tool] | multi-repo: [repos in scope]]  [command output] / [file:line]

I'll write the report with:
- Architecture: [N] deployable units, [N] shared libraries
- Runtime boundaries found: [API / domain / persistence / jobs / config - list the ones missing]
- Data model: [from [files] | no persistence layer found]
- Testing: [existing strategy summary | no strategy found - I'll propose a pyramid plan, labeled as a proposal]
- Local setup: [N] steps, all sourced from files; smoke test via [flow]
- Translation: from [stack], compared against [framework | omitted - none given]

Where the docs and the code disagree:
- [claim in README:line] vs [what the code shows, file:line]

Gaps I could not close from the repo:
- [gap]

Does this scope match what you need?
```

Apply any change of scope before writing.

### Step 4: Write the report

Fill [`references/template.md`](references/template.md). Every claim carries its tag inline. The
setup commands are sourced from files, not executed: the report says so once, at the top of that
section.

### Step 5: Self-check

Before saving, fix whatever fails:

- the `##` headings are the template's, in order, minus the sections it says to leave out
- every claim has a `[file:line]` or `[command output]` tag, and every `[bullshit]` claim is in
  **Open questions**, not in the body
- every edge in the dependency diagram has a row in its evidence table
- every local setup step cites a file, or says "Not documented in the repo"
- no `[placeholder]` from the template is left

### Step 6: Save and review

1. Write `<folder>/<YYYY-MM-DD>_<repo>_discovery.md`, where `<repo>` is the project folder's name,
   creating the folder if needed. When that file exists, add `_2`, `_3`, ... before `.md`: an
   earlier report is never overwritten.
2. Reply with the report path, the shape, the runtime boundaries found and missing, and the counts
   of docs-vs-code disagreements and open questions. Then ask:
   - Does the architecture match how the team talks about the system?
   - Is the confidence loop the one people actually run before a PR?
   - Anything in "Coming from [stack]" that is obvious, or missing?

For follow-up questions in the same session, append a `## Follow-up [ISO datetime]` section to the
report just written, researching again as needed.

## Guidelines

1. **Read-only on the project.** Nothing under the project folder is edited, and no setup, install,
   migration or test command is run. The report is the only file written.
2. **Docs first, code wins.** Read the docs before the code, check them against it, and report
   every contradiction rather than silently picking one.
3. **The diagram shows evidence, not intuition.** An edge with no manifest entry or import behind it
   is not drawn.
4. **Describe, except in one place.** The only prescriptive content is the proposed testing
   strategy, and only when the repo has none.
5. **The reader's stack comes from their answer.** Never assume one, and never compare against a
   framework they did not name.
6. **Check the folder's shape before researching.** One search over a folder of repos blurs the
   repo boundaries the report exists to show.
