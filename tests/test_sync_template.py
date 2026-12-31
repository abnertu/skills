# pyright: standard
"""Check the template sync through its CLI, with templates and files that the tests write."""

import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/setup-repo-docs/scripts/sync-template.py"
)
FENCE = "`" * 3


def template(*rules, lead=""):
    body = "\n".join(f"- {rule}" for rule in rules)
    return f"## Blocks\n\n### Git\n\nCondition: always\n\n{FENCE}markdown\n{lead}{body}\n{FENCE}\n"


OLD = template("Push after approval. A push is public.", "Squash commits.")
FILE = [
    "# AGENTS",
    "",
    "## Git",
    "",
    "- Push after approval. A push is public.",
    "- Sign each commit of this repo.",
    "- Squash commits.",
    "",
    "## Docs",
    "",
    "- Keep docs short.",
]


class SyncTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        self.file = self.root / "AGENTS.md"
        self.write(FILE)

    def write(self, lines):
        self.file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def lines(self):
        return self.file.read_text(encoding="utf-8").splitlines()

    def sync(self, new, *options, base: str | None = OLD):
        (self.root / "new.md").write_text(new, encoding="utf-8")
        command = [sys.executable, str(SCRIPT), "--template", str(self.root / "new.md")]
        if base:
            (self.root / "old.md").write_text(base, encoding="utf-8")
            command += ["--base", str(self.root / "old.md")]

        result = subprocess.run(
            [*command, *options, str(self.file)], capture_output=True, text=True
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""))

        return [
            line.replace(str(self.file), "F")
            for line in result.stdout.splitlines()
            if line.startswith(str(self.file))
        ]

    def test_a_changed_template_rule_is_shown_first_and_written_on_request(self):
        new = template(
            "Push after approval. A push starts pipelines.", "Squash commits."
        )
        expected = ["F:5: update [Git; always]: Push after approval."]
        self.assertEqual(self.sync(new), expected)
        self.assertEqual(self.lines(), FILE)
        self.assertFalse((self.root / ".agents-template.json").exists())
        self.assertEqual(self.sync(new, "--write"), expected)
        self.assertEqual(
            self.lines(),
            [*FILE[:4], "- Push after approval. A push starts pipelines.", *FILE[5:]],
        )
        # The record replaces --base, and a second run changes nothing.
        written = self.file.read_bytes()
        self.assertEqual(self.sync(new, "--write", base=None), [])
        self.assertEqual(self.file.read_bytes(), written)

    def test_a_rule_that_the_repo_changed_is_reported_and_never_written(self):
        changed = [*FILE[:4], "- Push after approval. Ask in the chat.", *FILE[5:]]
        self.write(changed)
        new = template(
            "Push after approval. A push starts pipelines.", "Squash commits."
        )
        self.assertEqual(
            self.sync(new, "--write"),
            ["F:5: changed in the repo [Git; always]: Push after approval."],
        )
        self.assertEqual(self.lines(), changed)

    def test_a_new_rule_goes_after_its_block_and_a_dropped_rule_goes(self):
        new = template("Push after approval. A push is public.", "Tag each release.")
        self.assertEqual(
            self.sync(new, "--write"),
            [
                "F: add [Git; always]: Tag each release.",
                "F:7: remove [dropped by the template]: Squash commits.",
            ],
        )
        self.assertEqual(
            self.lines(), [*FILE[:5], "- Tag each release.", FILE[5], *FILE[7:]]
        )

    def test_a_rule_that_the_repo_left_out_stays_out_until_the_template_changes_it(
        self,
    ):
        self.write([*FILE[:6], *FILE[7:]])
        left_out = ["F: left out in the repo [Git; always]: Squash commits."]
        self.assertEqual(self.sync(OLD, "--write"), left_out)
        self.assertEqual(self.lines(), [*FILE[:6], *FILE[7:]])
        self.assertEqual(self.sync(OLD, "--record", base=None), left_out)
        self.assertEqual(self.sync(OLD, base=None), [])
        new = template(
            "Push after approval. A push is public.", "Squash commits. Always."
        )
        self.assertEqual(self.sync(new, base=None), left_out)

    def test_a_difference_without_a_record_or_a_base_is_never_written(self):
        new = template(
            "Push after approval. A push starts pipelines.", "Tag each release."
        )
        self.assertEqual(
            self.sync(new, "--write", base=None),
            [
                "F:5: unknown [Git; always]: Push after approval.",
                "F: unknown [Git; always]: Tag each release.",
            ],
        )
        self.assertEqual(self.lines(), FILE)

    def test_a_nested_item_and_a_lead_belong_to_their_rule_and_block(self):
        base = template("Release in this order:\n  1. Tag.\n  2. Push.")
        self.write(
            [
                *FILE[:4],
                "- Release in this order:",
                "  1. Tag.",
                "  2. Push.",
                *FILE[7:],
            ]
        )
        new = template(
            "Release in this order:\n  1. Tag.\n  2. Wait.",
            lead="A push is public.\n\n",
        )
        self.sync(new, "--write", base=base)
        self.assertEqual(
            self.lines(),
            [
                *FILE[:4],
                "A push is public.",
                "",
                "- Release in this order:",
                "  1. Tag.",
                "  2. Wait.",
                *FILE[7:],
            ],
        )


if __name__ == "__main__":
    unittest.main()
