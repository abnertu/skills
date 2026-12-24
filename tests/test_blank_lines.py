"""Check the blank-line rules through the CLI of the checker."""

import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/code-quality/scripts/blank-lines.py"
)

# Each case: name, source, lines that need a blank line above, fixed source.
BROKEN = [
    (
        "after a compound statement",
        """\
        if a:
            b()
        else:
            c()
        d()
        """,
        [5],
        """\
        if a:
            b()
        else:
            c()

        d()
        """,
    ),
    (
        "before a jump after two statements",
        """\
        def f():
            a()
            b()
            return 1
        """,
        [4],
        """\
        def f():
            a()
            b()

            return 1
        """,
    ),
    (
        "nested blocks and try clauses",
        """\
        try:
            for x in y:
                x()
            z()
        except E:
            a()
            b()
            raise
        finally:
            with c:
                d()
            e()
        """,
        [4, 8, 12],
        """\
        try:
            for x in y:
                x()

            z()
        except E:
            a()
            b()

            raise
        finally:
            with c:
                d()

            e()
        """,
    ),
    (
        "a comment stays with the statement below it",
        """\
        while a:
            b()
            # end of the block
        # about c
        c()
        """,
        [4],
        """\
        while a:
            b()
            # end of the block

        # about c
        c()
        """,
    ),
    (
        "fmt: off ends with its block, and does not start behind code",
        """\
        def f():
            # fmt: off
            if a:
                b()
            c()
        x = [1]  # fmt: off
        if a:
            b()
        c()
        """,
        [9],
        """\
        def f():
            # fmt: off
            if a:
                b()
            c()
        x = [1]  # fmt: off
        if a:
            b()

        c()
        """,
    ),
    (
        "fmt: on belongs to its region",
        """\
        # fmt: off
        if a:
            b()
        # fmt: on
        c()
        """,
        [5],
        """\
        # fmt: off
        if a:
            b()
        # fmt: on

        c()
        """,
    ),
    (
        "decorators and strings over several lines",
        '''\
        def f():
            if a:
                x = """
        # not a comment

        """
            @g
            def h(): ...
        ''',
        [7],
        '''\
        def f():
            if a:
                x = """
        # not a comment

        """

            @g
            def h(): ...
        ''',
    ),
]

CLEAN = {
    "a short block keeps its jump": "def f():\n    a()\n    return 1\n",
    "clauses stay attached": "if a:\n    b()\nelif c:\n    d()\nelse:\n    e()\n",
    "a shared line": "def f():\n    a = 1; b = 2; return a\n",
    "the marker": "if a:\n    b()\nc()  # blank-lines: skip\n",
    "the marker after another one": "if a:\n    b()\nc()  # noqa: X  # blank-lines: skip\n",
    "fmt: off": "# fmt: off\nif a:\n    b()\nc()\n# fmt: on\n",
    "fmt:off up to the end": "# fmt:off\nif a:\n    b()\nc()\n",
}


class BlankLinesTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        self.path = self.root / "input.py"

    def run_checker(self, *arguments):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, arguments)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_reports_and_fixes_each_missing_line(self):
        for name, source, lines, fixed in BROKEN:
            with self.subTest(name):
                self.path.write_text(textwrap.dedent(source))
                report = self.run_checker(self.path)
                self.assertEqual(report.returncode, 1, report.stderr)
                places = [line.split(": ")[0] for line in report.stdout.splitlines()]
                self.assertEqual(places, [f"{self.path}:{line}" for line in lines])

                self.assertEqual(self.run_checker("--fix", self.path).returncode, 0)
                self.assertEqual(self.path.read_text(), textwrap.dedent(fixed))
                self.assertEqual(self.run_checker(self.path).returncode, 0)

    def test_accepts_clean_and_exempt_code(self):
        for name, source in CLEAN.items():
            with self.subTest(name):
                self.path.write_text(source)
                result = self.run_checker(self.path)
                self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_fix_keeps_line_endings(self):
        self.path.write_bytes(b"if a:\r\n    b()\r\nc()\r\n")
        self.assertEqual(self.run_checker("--fix", self.path).returncode, 0)
        self.assertEqual(self.path.read_bytes(), b"if a:\r\n    b()\r\n\r\nc()\r\n")

    def test_directory_covers_each_visible_file(self):
        source = "if a:\n    b()\nc()\n"
        for name in ("one.py", "deep/two.py", ".venv/three.py", "text.txt"):
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(source)

        result = self.run_checker(self.root)
        self.assertEqual(result.returncode, 1)
        found = {line.split(":")[0] for line in result.stdout.splitlines()}
        self.assertEqual(found, {f"{self.root}/one.py", f"{self.root}/deep/two.py"})

    def test_an_error_changes_no_file(self):
        source = "if a:\n    b()\nc()\n"
        self.path.write_text(source)
        broken = self.root / "broken.py"
        broken.write_text("def f(:\n")
        empty = self.root / "empty"
        empty.mkdir()

        read_only = self.root / "read_only.py"
        read_only.write_text(source)
        read_only.chmod(0o444)

        for bad in (broken, self.root / "missing.py", empty, read_only):
            with self.subTest(bad.name):
                result = self.run_checker("--fix", self.path, bad)
                self.assertEqual(result.returncode, 2)
                self.assertIn(str(bad), result.stderr)
                self.assertEqual(self.path.read_text(), source)


if __name__ == "__main__":
    unittest.main()
