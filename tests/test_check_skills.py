# pyright: standard
"""Check the README skill table through the CLI of the metadata checker, in a repo that the test writes."""

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts/check-skills.py"
README = [
    "# Repo",
    "",
    "## Skills",
    "",
    "| Skill | Purpose |",
    "| --- | --- |",
    "",
    "## Install",
]


class SkillTableTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        (self.root / ".claude-plugin").mkdir()
        (self.root / ".claude-plugin/marketplace.json").write_text("{}")
        self.add("auto", "description: Read before a change. More text.")
        self.add(
            "manual", "description: Record a demo.\ndisable-model-invocation: true"
        )
        (self.root / "README.md").write_text("\n".join(README) + "\n")

    def add(self, name, front_matter):
        skill = self.root / "skills" / name
        (skill / "agents").mkdir(parents=True)
        (skill / "SKILL.md").write_text(f"---\nname: {name}\n{front_matter}\n---\n")
        (skill / "agents/openai.yaml").write_text(
            "policy:\n  allow_implicit_invocation: false\n"
        )
        names = sorted(path.name for path in (self.root / "skills").iterdir())
        (self.root / ".claude-plugin/plugin.json").write_text(
            json.dumps({"skills": [f"./skills/{name}" for name in names]})
        )

    def run_checker(self, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *options, str(self.root)],
            capture_output=True,
            text=True,
        )

    def test_a_table_that_lacks_a_skill_fails_and_names_the_command_that_writes_it(
        self,
    ):
        self.assertEqual(self.run_checker("--write").returncode, 0)
        table = (self.root / "README.md").read_text().splitlines()[4:8]
        self.assertEqual(
            table,
            [
                "| Skill | Purpose | Started by |",
                "| --- | --- | --- |",
                "| [`auto`](skills/auto/SKILL.md) | Read before a change | The agent |",
                "| [`manual`](skills/manual/SKILL.md) | Record a demo | You |",
            ],
        )
        self.assertEqual(self.run_checker().returncode, 0)
        self.add("new", "description: Do a new thing.\ndisable-model-invocation: true")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("scripts/validate.sh --fix", result.stderr)


if __name__ == "__main__":
    unittest.main()
