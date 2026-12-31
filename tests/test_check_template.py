# pyright: standard
"""Check the template checker through its CLI, with templates that the tests write."""

import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/setup-repo-docs/scripts/check-template.py"
)

FENCE = "`" * 3
OUTER = "`" * 4

TEMPLATE = textwrap.dedent(
    f"""\
    # Test template

    ## Use

    Apply the blocks.

    ## Blocks

    ### Git

    Condition: always

    {OUTER}markdown
    - Push only after approval. A push is public.
    - Tag releases as <tag-pattern>.
    - Release in this order:
      1. Update the files.
      2. Push the commit.
    - Extend this job:
      {FENCE}yaml
      rules:
        - when: never
      {FENCE}
    {OUTER}

    ### Ownership

    Slot: when the repo has a consumer.

    ### CI

    Condition: ci

    {FENCE}markdown
    - Propagate failures.
    {FENCE}

    ### CI

    Condition: ci, releases

    {FENCE}markdown
    - Run checks in branch pipelines.
    {FENCE}

    ### CI

    Condition: github

    {FENCE}markdown
    - Run the checks on pull_request.
    {FENCE}
    """
)

HELD = [
    "- Push only after approval. A push is public.",
    "- Tag releases as 1.2.3.",
    "- Release in this order:",
    "  1. Update the files.",
    "  2. Push the commit.",
    "- Extend this job:",
]


class TemplateCheckerTests(unittest.TestCase):
    def run_checker(
        self, lines, conditions=None, template=TEMPLATE, file_name="AGENTS.md"
    ):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            template_path = root / "template.md"
            template_path.write_text(template, encoding="utf-8")
            path = root / file_name
            if lines is not None:
                path.write_text("\n".join(lines) + "\n", encoding="utf-8")

            command = [sys.executable, str(SCRIPT), "--template", str(template_path)]
            for names in (
                [conditions] if isinstance(conditions, str) else conditions or []
            ):
                command += ["--with", names]

            result = subprocess.run(
                [*command, str(path)], capture_output=True, text=True
            )

            return (
                result.returncode,
                result.stdout.replace(str(path), "F"),
                result.stderr,
            )

    def assert_lists(self, lines, expected, conditions=None):
        code, stdout, stderr = self.run_checker(lines, conditions)
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(stdout.splitlines(), expected)

    def assert_refused(self, lines, conditions=None, template=TEMPLATE, mention=""):
        code, stdout, stderr = self.run_checker(lines, conditions, template)
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn(mention, stderr)
        self.assertNotEqual(stderr.strip(), "")

    def test_a_held_rule_prints_nothing_and_a_missing_rule_prints_missing(self):
        self.assert_lists(
            [*HELD[:4], HELD[5]], ["F: missing [Git; always]: Push the commit."]
        )

    def test_an_item_inside_fenced_code_counts_as_held(self):
        self.assert_lists(["```markdown", *HELD, "```"], [])

    def test_an_item_that_differs_after_its_first_sentence_prints_differs(self):
        lines = ["# AGENTS", "", "- Push only after approval.", *HELD[1:]]
        self.assert_lists(
            lines,
            ["F:3: differs [Git; always]: Push only after approval. A push is public."],
        )

    def test_a_wrapped_item_with_another_marker_matches(self):
        lines = ["* Push only after approval.", "  A push is public.", *HELD[1:]]
        self.assert_lists(lines, [])

    def test_a_placeholder_needs_text(self):
        lines = [HELD[0], "- Tag releases as .", *HELD[2:]]
        self.assert_lists(
            lines, ["F: missing [Git; always]: Tag releases as <tag-pattern>."]
        )

    def test_a_changed_nested_item_prints_only_itself(self):
        lines = [*HELD[:3], "  1. Update the files. Then wait.", *HELD[4:]]
        self.assert_lists(lines, ["F:4: differs [Git; always]: Update the files."])

    def test_a_lazy_or_tab_wrapped_item_matches(self):
        self.assert_lists(
            ["- Push only after", "approval. A push is public.", *HELD[1:]], []
        )
        self.assert_lists(
            ["- Push only after", "\tapproval. A push is public.", *HELD[1:]], []
        )

    def test_a_placeholder_value_can_hold_a_sentence_end_in_parentheses(self):
        lines = [HELD[0], "- Tag releases as 1.2.3 (or rc. See docs).", *HELD[2:]]
        self.assert_lists(lines, [])

    def test_a_comment_table_or_break_after_an_item_is_no_continuation(self):
        for extra in ("<!-- note -->", "| a | b |", "***", "==="):
            with self.subTest(extra):
                self.assert_lists([HELD[0], extra, *HELD[1:]], [])

    def test_text_after_a_placeholder_sentence_differs(self):
        lines = [HELD[0], "- Tag releases as 1.2.3. Except on Fridays.", *HELD[2:]]
        self.assert_lists(
            lines, ["F:2: differs [Git; always]: Tag releases as <tag-pattern>."]
        )

    def test_a_rule_of_a_block_that_does_not_apply_prints_not_applicable(self):
        lines = [
            *HELD,
            "- Run checks in branch pipelines.",
            "- Run the checks on pull_request. Always.",
        ]
        self.assert_lists(
            lines,
            [
                "F:7: not applicable [CI; ci, releases]: Run checks in branch pipelines.",
                "F:8: not applicable [CI; github]: Run the checks on pull_request.",
            ],
        )

    def test_a_host_implies_ci(self):
        self.assert_lists(
            [*HELD, "- Run the checks on pull_request."],
            ["F: missing [CI; ci]: Propagate failures."],
            conditions="github",
        )

    def test_repeated_with_options_add_up(self):
        self.assert_lists(
            [
                *HELD,
                "- Run the checks on pull_request.",
                "- Run checks in branch pipelines.",
            ],
            ["F: missing [CI; ci]: Propagate failures."],
            conditions=["github", "releases"],
        )

    def test_names_that_it_cannot_use_exit_2(self):
        self.assert_refused(HELD, "weekly", mention="releases")
        self.assert_refused(HELD, "always", mention="releases")
        self.assert_refused(HELD, "github,gitlab")

    def test_a_file_that_does_not_exist_exits_2(self):
        self.assert_refused(None)

    def test_a_file_that_is_not_utf8_exits_2(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "AGENTS.md"
            path.write_bytes(b"- Rule \xff.\n")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True
            )

        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertNotIn("Traceback", result.stderr)

    def test_a_template_that_does_not_exist_exits_2(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "AGENTS.md"
            path.write_text("- Rule.\n", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--template",
                    str(path) + ".none",
                    str(path),
                ],
                capture_output=True,
                text=True,
            )

        self.assertEqual((result.returncode, result.stdout), (2, ""))

    def test_a_template_that_does_not_parse_exits_2(self):
        def broken(old, new):
            self.assertIn(old, TEMPLATE)
            return TEMPLATE.replace(old, new, 1)

        cases = {
            "no condition": broken("Condition: always\n", ""),
            "unknown condition": broken("Condition: always", "Condition: weekly"),
            "no rule": broken("- Propagate failures.\n", ""),
            "no fenced block": broken(
                f"{FENCE}markdown\n- Propagate failures.\n{FENCE}\n", ""
            ),
            "fence before a heading": broken(
                "## Blocks\n", f"## Blocks\n\n{FENCE}markdown\n- Rule.\n{FENCE}\n"
            ),
            "wrong list marker": broken(
                "- Propagate failures.", "- Propagate failures.\n• Second rule."
            ),
            "indented wrong marker": broken(
                "- Propagate failures.", "- Propagate failures.\n  • Child rule."
            ),
            "paragraph after a blank line": broken(
                "- Propagate failures.", "- Propagate failures.\n\n  A lost reason."
            ),
            "indented line before the first item": broken(
                "- Propagate failures.", "  Lost rule.\n- Propagate failures."
            ),
            "second-level heading below blocks": broken(
                "### Ownership", "## Ownership"
            ),
            "text at the indent of a nested item": broken(
                "- Propagate failures.",
                "- Propagate failures.\n  1. Child rule.\n  Child text.",
            ),
            "fence after a blank line": broken(
                "- Push only after approval. A push is public.\n",
                f"- Push only after approval. A push is public.\n\n  {FENCE}yaml\n  - a: 1\n  {FENCE}\n",
            ),
            "outer fence closed early": broken(
                "- Propagate failures.\n",
                f"- Propagate failures:\n  {FENCE}yaml\n  a: 1\n  {FENCE}\n- Next rule.\n",
            ),
        }
        for name, template in cases.items():
            with self.subTest(name):
                self.assert_refused(HELD, template=template)

    def test_a_lead_of_a_block_is_matched_against_the_paragraphs(self):
        template = TEMPLATE.replace(
            "- Propagate failures.",
            "A check must fail on a break. A skipped check reports success.\n\n- Propagate failures.",
        )
        held = [*HELD, "", "## CI", "", "- Propagate failures."]
        lead = "A check must fail on a break. A skipped check reports success."
        label = "[CI; ci]: " + lead
        cases = {
            "held": (
                ["A check must fail on a break.", "A skipped check reports success."],
                "ci",
                [],
            ),
            "missing": ([], "ci", ["F: missing lead " + label]),
            "an item is no paragraph": (
                ["- " + lead],
                "ci",
                ["F: missing lead " + label],
            ),
            "differs": (
                ["A check must fail on a break."],
                "ci",
                ["F:9: differs lead " + label],
            ),
            "not applicable": (
                [lead],
                None,
                [
                    "F:9: not applicable lead " + label,
                    "F:12: not applicable [CI; ci]: Propagate failures.",
                ],
            ),
        }
        for name, (paragraph, conditions, expected) in cases.items():
            with self.subTest(name):
                lines = [*held[:8], *paragraph, "", *held[8:]]
                code, stdout, stderr = self.run_checker(lines, conditions, template)
                self.assertEqual((code, stderr), (0, ""))
                self.assertEqual(stdout.splitlines(), expected)

    def test_a_template_lead_is_one_paragraph(self):
        template = TEMPLATE.replace(
            "- Propagate failures.",
            "A lead.\n\nA second lead.\n\n- Propagate failures.",
        )
        self.assert_refused(HELD, template=template)

    def test_a_lead_over_three_sentences_prints_long_lead(self):
        def section(*lead):
            return [
                *HELD,
                "",
                "## Topic",
                "",
                *lead,
                "",
                "- A rule.",
                "",
                "After the list. B. C. D. E.",
            ]

        self.assert_lists(section("One. Two.", "Three."), [])
        self.assert_lists(
            section("One. Two.", "", "Three. Four."),
            ["F:10: long lead [Topic]: 4 sentences"],
        )
        # A section without a list has no lead.
        self.assert_lists([*HELD, "", "## Topic", "", "One. Two. Three. Four."], [])

    def test_the_shipped_template_parses_for_each_host(self):
        for host in ("github", "gitlab"):
            with self.subTest(host):
                with tempfile.TemporaryDirectory() as directory:
                    path = pathlib.Path(directory) / "AGENTS.md"
                    path.write_text("", encoding="utf-8")
                    result = subprocess.run(
                        [
                            sys.executable,
                            str(SCRIPT),
                            "--with",
                            f"{host},releases,secrets",
                            str(path),
                        ],
                        capture_output=True,
                        text=True,
                    )

                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertIn(": missing [", result.stdout)


if __name__ == "__main__":
    unittest.main()
