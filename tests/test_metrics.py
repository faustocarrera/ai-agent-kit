"""Tests for skills/calibrate/scripts/metrics.py. Run with: python3 -m unittest discover tests"""
import json
import os
import subprocess
import tempfile
import textwrap
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "calibrate" / "scripts" / "metrics.py"

SKILL = textwrap.dedent("""\
    ---
    name: release-notes
    description: Writes release notes from the merged pull requests.
    allowed-tools: Bash(git log:*) Read, Grep
    ---

    # Release Notes

    You MUST read `docs/style.md` and NEVER edit `CHANGELOG.md`.

    ## Steps

    ### Step 1: Collect

    Run `scripts/collect.sh`. Exit 1 means no tag. Dispatch the `pr-reader` sub-agent.

    ### Step 2: Write

    Use the `changelog-format` skill and `templates/notes.md`, then save to `out/<date>.md`.
    """)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class MetricsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home = root / "home"
        self.project = root / "project"
        self.home.mkdir()
        self.project.mkdir()
        p = self.project
        write(p / ".claude/skills/release-notes/SKILL.md", SKILL)
        write(p / ".claude/skills/release-notes/scripts/collect.sh", "#!/bin/sh\n")
        write(p / ".claude/skills/changelog-format/SKILL.md", "---\nname: changelog-format\n---\n")
        write(p / ".claude/agents/pr-reader.md", "---\nname: pr-reader\ntools: Read, Grep\n---\n")
        write(p / "docs/style.md", "style\n")
        write(p / "CHANGELOG.md", "log\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "first")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        return subprocess.run(["git", *args], cwd=self.project, check=True, env=env,
                              capture_output=True, text=True).stdout.strip()

    def run_script(self, *args, cwd=None):
        env = {**os.environ, "HOME": str(self.home)}
        return subprocess.run([str(SCRIPT), *args], cwd=cwd or self.project, env=env,
                              capture_output=True, text=True)

    def measure(self, *args):
        done = self.run_script(*args, "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_measures_a_skill_by_name(self):
        result = self.measure("release-notes")
        self.assertEqual(result["kind"], "skill")
        self.assertEqual(result["path"], ".claude/skills/release-notes/SKILL.md")
        self.assertEqual(result["references"], [".claude/skills/release-notes/scripts/collect.sh"])
        self.assertFalse(result["dirty"])
        self.assertTrue(result["commit"])
        m = result["metrics"]
        self.assertEqual(m["sections"], 1)
        self.assertEqual(m["steps"], 2)
        self.assertEqual(m["emphatic"], 2)
        self.assertEqual(m["exit_branches"], 1)
        self.assertEqual(m["description_words"], 8)
        self.assertEqual(m["allowed_tools"], ["Bash(git log:*)", "Read", "Grep"])
        self.assertEqual(m["sub_agents"], ["pr-reader"])
        self.assertEqual(m["skills"], ["changelog-format"])
        self.assertEqual(m["files"], [".claude/skills/release-notes/scripts/collect.sh",
                                      "CHANGELOG.md", "docs/style.md"])
        self.assertEqual(m["missing"], ["templates/notes.md"])

    def test_measures_a_sub_agent_and_a_path(self):
        self.assertEqual(self.measure("pr-reader")["metrics"]["allowed_tools"], ["Read", "Grep"])
        by_path = self.measure(".claude/skills/release-notes")
        self.assertEqual(by_path["name"], "release-notes")
        self.assertEqual(by_path["scope"], "path")

    def test_finds_user_skills(self):
        write(self.home / ".claude/skills/personal/SKILL.md", "---\nname: personal\n---\n")
        result = self.measure("personal")
        self.assertEqual((result["scope"], result["in_git"]), ("user", False))
        self.assertEqual(result["path"], "~/.claude/skills/personal/SKILL.md")

    def test_unknown_and_ambiguous_names_are_usage_errors(self):
        done = self.run_script("nope")
        self.assertEqual(done.returncode, 2)
        self.assertIn("available: changelog-format, pr-reader, release-notes", done.stderr)
        write(self.home / ".claude/agents/release-notes.md", "---\nname: release-notes\n---\n")
        done = self.run_script("release-notes")
        self.assertEqual(done.returncode, 2)
        self.assertIn("matches more than one file", done.stderr)

    def test_lists_everything_it_can_find(self):
        write(self.home / ".claude/commands/deploy.md", "---\nname: deploy\n---\n")
        done = self.run_script("--list", "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), [
            {"name": "changelog-format", "kind": "skill", "scope": "project",
             "path": ".claude/skills/changelog-format/SKILL.md"},
            {"name": "release-notes", "kind": "skill", "scope": "project",
             "path": ".claude/skills/release-notes/SKILL.md"},
            {"name": "pr-reader", "kind": "sub-agent", "scope": "project",
             "path": ".claude/agents/pr-reader.md"},
            {"name": "deploy", "kind": "command", "scope": "user",
             "path": "~/.claude/commands/deploy.md"},
        ])
        table = self.run_script("--list").stdout
        self.assertIn("| pr-reader | sub-agent | project | `.claude/agents/pr-reader.md` |", table)

    def test_no_name_is_a_usage_error(self):
        done = self.run_script()
        self.assertEqual(done.returncode, 2)
        self.assertIn("--list", done.stderr)

    def test_no_calibrations_folder_means_no_previous_or_output(self):
        write(self.project / "docs/calibrations/2026-01-01_release-notes_calibration.md", "---\n---\n")
        result = self.measure("release-notes")
        self.assertEqual((result["previous"], result["output"], result["unchanged"]),
                         (None, None, False))

    def test_previous_calibration_and_next_output(self):
        today = date.today().isoformat()
        first = self.measure("release-notes", "--calibrations", "docs/calibrations")
        self.assertIsNone(first["previous"])
        self.assertEqual(first["output"], f"docs/calibrations/{today}_release-notes_calibration.md")
        calibration = (f"---\nname: release-notes\nsource_commit: {first['commit']}\n"
                       f"source_sha256: {first['sha256']}\nsource_dirty: false\n---\n")
        write(self.project / f"docs/calibrations/2026-01-01_release-notes_calibration.md", "---\n---\n")
        write(self.project / f"docs/calibrations/{today}_release-notes_calibration.md", calibration)
        write(self.project / f"docs/calibrations/{today}_release-notes-v2_calibration.md", "x")
        second = self.measure("release-notes", "--calibrations", "docs/calibrations")
        self.assertEqual(second["previous"]["path"],
                         f"docs/calibrations/{today}_release-notes_calibration.md")
        self.assertTrue(second["unchanged"])
        self.assertEqual(second["output"], f"docs/calibrations/{today}_release-notes_calibration_2.md")

    def test_compare_with_an_earlier_revision(self):
        first = self.git("rev-parse", "--short", "HEAD")
        skill = self.project / ".claude/skills/release-notes/SKILL.md"
        write(skill, SKILL + "\n### Step 3: Publish\n\nIt ALWAYS asks first.\n")
        done = self.run_script("release-notes", "--compare", first)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("| Numbered steps | 2 | 3 | +1 |", done.stdout)
        self.assertIn("uncommitted changes", done.stdout)
        self.assertEqual(self.measure("release-notes", "--at", first)["metrics"]["steps"], 2)

    def test_missing_revision_and_bad_flags(self):
        self.assertEqual(self.run_script("release-notes", "--at", "nope").returncode, 1)
        self.assertEqual(self.run_script("release-notes", "--at", "HEAD",
                                         "--compare", "HEAD").returncode, 2)

    def test_plugin_layout(self):
        write(self.project / ".claude-plugin/plugin.json", "{}")
        write(self.project / "skills/bundled/SKILL.md", "---\nname: bundled\n---\nUses `pr-reader`.\n")
        result = self.measure("bundled")
        self.assertEqual(result["scope"], "plugin")
        self.assertEqual(result["metrics"]["sub_agents"], ["pr-reader"])


if __name__ == "__main__":
    unittest.main()
