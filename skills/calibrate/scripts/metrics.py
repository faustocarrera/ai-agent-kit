#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Measure a skill, a sub-agent or a command, so two calibrations of it can be compared by numbers.

Finds the file by name (or takes a path), reads it from the working tree or at a git revision, and
counts its size, its steps, its emphatic words and the sub-agents, skills and files it names. With
`--compare REV` it prints the same measures at REV and now, side by side, with what was added and
removed. With `--json --calibrations DIR` it also reports the newest calibration of the file in
DIR and the path the next calibration should be written to there. With `--list` it prints every
skill, sub-agent and command it can find, so a caller can offer them when no name is given.

Only reads: it never writes a file, and it runs only `git log`, `git status`, `git show` and
`git rev-parse`. Standard library only.

Where a name is looked for (every match is reported; more than one is an error):

    <project>/.claude/skills/<name>/SKILL.md     skill
    <project>/.claude/agents/<name>.md           sub-agent
    <project>/.claude/commands/<name>.md         command
    <project>/skills|agents|commands/...         when <project> is a plugin (.claude-plugin/plugin.json)
    ~/.claude/skills|agents|commands/...         the user's own

Usage:
    metrics.py my-skill
    metrics.py my-agent --json
    metrics.py my-agent --json --calibrations reviews/calibrations
    metrics.py .claude/skills/my-skill            # a folder, a SKILL.md or an agent's .md
    metrics.py my-skill --at f9b6f19
    metrics.py my-skill --compare f9b6f19
    metrics.py --list                             # every skill, sub-agent and command it can find

Exit codes: 0 ok, 1 the file does not exist at that revision, 2 usage error (no name, an unknown or
ambiguous name, --at with --compare, a revision outside git).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

EXIT_OK = 0
EXIT_NOT_FOUND = 1
EXIT_USAGE = 2

# `### Step 3: ...` headings (## to ####), or a top-level `3. **Bold title**` list item
STEP = re.compile(r"^(#{2,4} Step \d+\b|\d+\. \*\*)", re.M)
SECTION = re.compile(r"^## ", re.M)
EMPHATIC = re.compile(r"\b(MUST|NEVER|ALWAYS|MANDATORY|IMPORTANT|CRITICAL|REQUIRED)\b")
# "Exit 1 means ...", "exit code 2", "exits 1": a branch the run takes on a command's exit code
EXIT_BRANCH = re.compile(r"\bexits? (?:code )?\d\b", re.I)
# a run of characters a path can be written with; placeholders are filtered out afterwards
PATH_TOKEN = re.compile(r"[A-Za-z0-9_.~/<>*{}$@:+=-]+")
PLACEHOLDER = set("<>*{}$@:+=")
FILE_NAME = re.compile(r"[\w.-]+\.(md|py|sh|json|jsonl|ya?ml|toml|txt|js|mjs|cjs|ts|rb|go|rs|"
                       r"ini|cfg|csv|html|sql)$")

# measure name -> what it counts, in the order the tables print them
COUNTS = {
    "lines": "Lines",
    "words": "Words",
    "description_words": "Description words",
    "sections": "`##` sections",
    "steps": "Numbered steps",
    "emphatic": "Emphatic words (MUST, NEVER, ALWAYS, ...)",
    "exit_branches": "Exit-code branches",
}
NAMES = {
    "allowed_tools": "Allowed tools",
    "sub_agents": "Sub-agents",
    "skills": "Other skills and commands",
    "files": "Files it names",
    "missing": "Paths it names that do not exist",
}

# where each kind lives under a base folder (.claude/, a plugin root, ~/.claude/)
LAYOUT = (("skill", "skills/{}/SKILL.md"), ("sub-agent", "agents/{}.md"),
          ("command", "commands/{}.md"))


class UsageError(Exception):
    "A problem with the arguments: exit 2"


def git(cwd: Path, *args: str) -> tuple[int, str]:
    "A git command's exit code and stripped stdout, run in `cwd`"
    try:
        done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    except (FileNotFoundError, NotADirectoryError):
        return 1, ""
    return done.returncode, done.stdout.strip()


def project_root(cwd: Path) -> Path:
    "The git work tree holding `cwd`, or `cwd` itself outside git"
    code, top = git(cwd, "rev-parse", "--show-toplevel")
    return Path(top) if code == 0 and top else cwd.resolve()


def bases(project: Path) -> list[tuple[str, Path]]:
    "The folders skills, sub-agents and commands are looked for in, with their scope"
    found = [("project", project / ".claude")]
    if (project / ".claude-plugin" / "plugin.json").is_file():
        found.append(("plugin", project))
    home = Path.home() / ".claude"
    if home.resolve() != (project / ".claude").resolve():
        found.append(("user", home))
    return found


def inventory(project: Path) -> list[dict]:
    "Every skill, sub-agent and command visible from the project, with its scope and file"
    found = []
    for scope, base in bases(project):
        for kind, pattern in LAYOUT:
            for path in sorted(base.glob(pattern.format("*"))):
                name = path.parent.name if kind == "skill" else path.stem
                found.append({"name": name, "kind": kind, "scope": scope, "file": path.resolve()})
    return found


def catalog(project: Path) -> dict[str, list[str]]:
    "Every sub-agent and every skill or command name visible from the project"
    entries = inventory(project)
    return {"agents": sorted({e["name"] for e in entries if e["kind"] == "sub-agent"}),
            "skills": sorted({e["name"] for e in entries if e["kind"] != "sub-agent"})}


def locate(target: str, project: Path) -> list[dict]:
    "The files `target` can mean: a path, or every scope where a file of that name exists"
    as_path = Path(target).expanduser()
    if not as_path.is_absolute():
        as_path = Path.cwd() / as_path
    if "/" in target or target.endswith(".md") or as_path.exists():
        if as_path.is_dir() and (as_path / "SKILL.md").is_file():
            as_path = as_path / "SKILL.md"
        if not as_path.is_file():
            return []
        as_path = as_path.resolve()
        if as_path.name == "SKILL.md":
            return [{"name": as_path.parent.name, "kind": "skill", "scope": "path", "file": as_path}]
        kind = {"agents": "sub-agent", "commands": "command"}.get(as_path.parent.name, "document")
        return [{"name": as_path.stem, "kind": kind, "scope": "path", "file": as_path}]
    matches = []
    for scope, base in bases(project):
        for kind, pattern in LAYOUT:
            path = base / pattern.format(target)
            if path.is_file():
                matches.append({"name": target, "kind": kind, "scope": scope,
                                "file": path.resolve()})
    return matches


def frontmatter(text: str) -> dict[str, str | list[str]]:
    "The YAML frontmatter's top-level keys: a string, or a list for `- item` lines"
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    fields: dict[str, str | list[str]] = {}
    key = None
    for line in text[4:end].splitlines():
        item = re.match(r"^\s+-\s+(.*)$", line)
        if item and key:
            value = fields.get(key)
            fields[key] = (value if isinstance(value, list) else []) + [item.group(1).strip()]
            continue
        pair = re.match(r"^([\w-]+):\s*(.*)$", line)
        if pair:
            key = pair.group(1)
            fields[key] = pair.group(2).strip().strip("'\"")
        elif key and line.startswith((" ", "\t")) and isinstance(fields.get(key), str):
            fields[key] = f"{fields[key]} {line.strip()}".strip()   # folded multi-line value
    return fields


def split_tools(value: str | list[str]) -> list[str]:
    "A `tools:` or `allowed-tools:` value as names: commas or spaces, but not inside ( )"
    if isinstance(value, list):
        return [v for v in value if v]
    parts, depth, current = [], 0, ""
    for char in value.strip("[]"):
        depth += (char == "(") - (char == ")")
        if depth == 0 and char in ", ":
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [p.strip().strip("'\"") for p in parts if p.strip()]


def named(text: str, name: str) -> bool:
    "Whether `name` appears as a whole name: not inside a longer hyphenated one"
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text) is not None


def paths(text: str, source: Path, project: Path) -> tuple[list[str], list[str]]:
    "The files and folders the text names that exist, and those that look like paths but do not"
    found, missing = set(), set()
    home = Path.home()
    for token in PATH_TOKEN.findall(text):
        token = token.rstrip(".,:;")
        if (not token or "://" in token or ".." in token or token.startswith(("-", "//"))
                or PLACEHOLDER & set(token)):
            continue
        has_slash = "/" in token.strip("/")
        if not has_slash and not FILE_NAME.fullmatch(token):
            continue   # a word, a slash command (`/name`) or a bare folder name
        relative = token[2:] if token.startswith("./") else token
        candidates = ([Path(token).expanduser()] if token.startswith(("~", "/"))
                      else [project / relative, source.parent / relative])
        hit = next((c for c in candidates if c.exists()), None)
        if hit is not None:
            if hit.resolve() != source:
                found.add(display(hit, project, home))
        elif token.endswith("/") or FILE_NAME.fullmatch(token.rsplit("/", 1)[-1]) \
                or token.startswith(("./", "~/", ".")):
            missing.add(token)
    return sorted(found), sorted(missing)


def display(path: Path, project: Path, home: Path) -> str:
    "A path relative to the project, under ~, or absolute"
    path = path.resolve()
    for root, prefix in ((project.resolve(), ""), (home.resolve(), "~/")):
        try:
            return prefix + path.relative_to(root).as_posix() + ("/" if path.is_dir() else "")
        except ValueError:
            continue
    return path.as_posix()


def measure(text: str, name: str, source: Path, project: Path) -> dict:
    "Every measure of one file's text; `name` itself is not counted as named"
    meta = frontmatter(text)
    names = catalog(project)
    files, missing = paths(text, source, project)
    tools = meta.get("tools", meta.get("allowed-tools", ""))
    description = meta.get("description", "")
    return {
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "description_words": len(" ".join(description).split() if isinstance(description, list)
                                 else description.split()),
        "sections": len(SECTION.findall(text)),
        "steps": len(STEP.findall(text)),
        "emphatic": len(EMPHATIC.findall(text)),
        "exit_branches": len(EXIT_BRANCH.findall(text)),
        "allowed_tools": split_tools(tools) if tools else [],
        "sub_agents": [a for a in names["agents"] if a != name and named(text, a)],
        "skills": [s for s in names["skills"] if s != name and named(text, s)],
        "files": files,
        "missing": missing,
    }


def read_source(entry: dict, revision: str | None, project: Path) -> dict:
    "The file now or at `revision`, measured, with where it came from"
    path: Path = entry["file"]
    code, top = git(path.parent, "rev-parse", "--show-toplevel")
    repo = Path(top) if code == 0 and top else None
    relative = path.relative_to(repo).as_posix() if repo else None
    if revision is None:
        text = path.read_text(encoding="utf-8")
        commit = git(repo, "log", "-1", "--format=%h", "--", relative)[1] if repo else ""
        dirty = bool(git(repo, "status", "--porcelain", "--", relative)[1]) if repo else False
    else:
        if repo is None:
            raise UsageError(f"{path} is not in a git repository: --at and --compare need one")
        code, text = git(repo, "show", f"{revision}:{relative}")
        if code != 0:
            raise FileNotFoundError(f"{relative} does not exist at {revision}")
        text += "\n"   # git show's output was stripped; the file ends with a newline
        commit = git(repo, "log", "-1", "--format=%h", revision, "--", relative)[1]
        dirty = False
    references = sorted(display(p, project, Path.home()) for p in path.parent.rglob("*")
                        if p.is_file() and p != path) if entry["kind"] == "skill" else []
    return {
        "name": entry["name"],
        "kind": entry["kind"],
        "scope": entry["scope"],
        "path": display(path, project, Path.home()),
        "references": references,
        "in_git": repo is not None,
        "revision": revision or "working tree",
        "commit": commit,
        "dirty": dirty,
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "frontmatter": frontmatter(text),
        "metrics": measure(text, entry["name"], path, project),
    }


def calibrations(name: str, project: Path, folder: str) -> dict:
    "The newest calibration of `name` and the path the next one should be written to"
    directory = project / Path(folder).expanduser()   # an absolute or ~ path stays as it is
    pattern = re.compile(rf"^(\d{{4}}-\d{{2}}-\d{{2}})_{re.escape(name)}_calibration(?:_(\d+))?\.md$")
    found = []
    if directory.is_dir():
        for path in directory.iterdir():
            match = pattern.match(path.name)
            if match:
                found.append((match.group(1), int(match.group(2) or 1), path))
    found.sort()
    previous = None
    if found:
        path = found[-1][2]
        meta = frontmatter(path.read_text(encoding="utf-8"))
        previous = {"path": display(path, project, Path.home()),
                    **{k: meta.get(k, "") for k in ("source_commit", "source_sha256",
                                                    "source_dirty", "date")}}
    today = datetime.date.today().isoformat()
    taken = [n for date, n, _ in found if date == today]
    suffix = f"_{max(taken) + 1}" if taken else ""
    output = directory / f"{today}_{name}_calibration{suffix}.md"
    return {"previous": previous, "output": display(output, project, Path.home())}


def render(result: dict) -> str:
    "One file's measures as markdown"
    source = f"`{result['path']}` ({result['kind']}) at {result['revision']}"
    source += f", last commit `{result['commit']}`" if result["commit"] else ", not in git"
    if result["dirty"]:
        source += " (uncommitted changes)"
    lines = [source, f"sha256 `{result['sha256'][:12]}`", "",
             "| Measure | Value |", "| --- | --- |"]
    metrics = result["metrics"]
    lines += [f"| {label} | {metrics[key]} |" for key, label in COUNTS.items()]
    lines += [f"| {label} | {len(metrics[key])}: {names(metrics[key])} |"
              for key, label in NAMES.items()]
    return "\n".join(lines)


def render_inventory(entries: list[dict]) -> str:
    "The skills, sub-agents and commands found, as a markdown table"
    if not entries:
        return "No skill, sub-agent or command found."
    lines = ["| Name | Kind | Scope | Path |", "| --- | --- | --- | --- |"]
    lines += [f"| {e['name']} | {e['kind']} | {e['scope']} | `{e['path']}` |" for e in entries]
    return "\n".join(lines)


def render_comparison(before: dict, after: dict) -> str:
    "Two revisions' measures side by side, with the names added and removed"
    b, a = before["metrics"], after["metrics"]
    dirty = ", uncommitted changes" if after["dirty"] else ""
    lines = [f"`{after['path']}`: `{before['commit']}` ({before['revision']}) → "
             f"`{after['commit']}` ({after['revision']}{dirty})",
             "", "| Measure | Before | After | Change |", "| --- | --- | --- | --- |"]
    for key, label in COUNTS.items():
        lines.append(f"| {label} | {b[key]} | {a[key]} | {signed(a[key] - b[key])} |")
    for key, label in NAMES.items():
        added = [n for n in a[key] if n not in b[key]]
        removed = [n for n in b[key] if n not in a[key]]
        change = ", ".join([f"+{n}" for n in added] + [f"−{n}" for n in removed]) or "—"
        lines.append(f"| {label} | {len(b[key])} | {len(a[key])} | {change} |")
    if before["sha256"] == after["sha256"]:
        lines += ["", "The file is identical at both revisions."]
    return "\n".join(lines)


def names(values: list[str]) -> str:
    return ", ".join(f"`{v}`" for v in values) or "—"


def signed(n: int) -> str:
    return f"+{n}" if n > 0 else ("0" if n == 0 else f"−{-n}")


def parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="metrics.py",
        description="Measure a skill, sub-agent or command: a name, or a path to its file or folder.")
    parser.add_argument("target", nargs="?", help="a skill, sub-agent or command name, or a path")
    parser.add_argument("--at", metavar="REV", dest="revision", help="measure the file at a git revision")
    parser.add_argument("--compare", metavar="REV", help="compare the file at REV with the working tree")
    parser.add_argument("--json", action="store_true", dest="as_json", help="print JSON instead of markdown")
    parser.add_argument("--list", action="store_true", dest="list_all",
                        help="list every skill, sub-agent and command it can find, and exit")
    parser.add_argument("--calibrations", metavar="DIR",
                        help="with --json: the folder calibrations are kept in, from the project root; "
                             "adds the newest one and the next output path")
    return parser.parse_args(argv)


def run(args: argparse.Namespace, cwd: Path) -> str:
    project = project_root(cwd)
    if args.list_all:
        entries = [{**{k: e[k] for k in ("name", "kind", "scope")},
                    "path": display(e["file"], project, Path.home())} for e in inventory(project)]
        return json.dumps(entries, indent=2) if args.as_json else render_inventory(entries)
    if not args.target:
        raise UsageError("give a skill, sub-agent or command name or path, or --list")
    if args.revision and args.compare:
        raise UsageError("--at and --compare cannot be combined")
    matches = locate(args.target, project)
    if not matches:
        known = catalog(project)
        available = ", ".join(sorted(set(known["agents"] + known["skills"]))) or "none"
        raise UsageError(f"no skill, sub-agent or command {args.target!r} "
                         f"(available: {available}); pass a path to calibrate another file, "
                         "or --list to see where each one is")
    if len(matches) > 1:
        listed = "; ".join(f"{m['kind']} {display(m['file'], project, Path.home())}"
                           for m in matches)
        raise UsageError(f"{args.target!r} matches more than one file ({listed}): pass its path")
    entry = matches[0]
    if args.compare:
        before = read_source(entry, args.compare, project)
        after = read_source(entry, None, project)
        if args.as_json:
            return json.dumps({"before": before, "after": after}, indent=2, ensure_ascii=False)
        return render_comparison(before, after)
    result = read_source(entry, args.revision, project)
    if args.as_json:
        result["project"] = project.as_posix()
        result.update(calibrations(entry["name"], project, args.calibrations)
                      if args.calibrations else {"previous": None, "output": None})
        previous = result["previous"]
        result["unchanged"] = bool(previous and previous["source_sha256"] == result["sha256"])
        return json.dumps(result, indent=2, ensure_ascii=False)
    return render(result)


def main(argv: list[str] | None = None) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    try:
        print(run(args, Path.cwd()))
    except UsageError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_USAGE
    except FileNotFoundError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_NOT_FOUND
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
