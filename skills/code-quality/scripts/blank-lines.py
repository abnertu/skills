#!/usr/bin/env python3
"""Check or insert the blank lines that separate blocks in Python code.

A blank line follows a compound statement (if, for, while, with, try, match)
when another statement comes next in the same block. A blank line precedes
return, raise, break and continue after two or more statements in the block.

A comment directly above a statement moves with it. The checker skips a
statement with "# blank-lines: skip" on its first line. It also skips the code
below "# fmt: off", up to "# fmt: on" or the end of the block. It never removes
a line.

In a Git worktree, a directory stands for its files that Git does not ignore.

Exit status: 0 clean or fixed, 1 missing blank lines, 2 error.
"""

import argparse
import ast
import io
import os
import re
import subprocess
import sys
import tokenize
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

VERSION = "1.0.0"
COMPOUND = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.With,
    ast.AsyncWith,
    ast.Try,
    getattr(ast, "TryStar", ast.Try),
    ast.Match,
)
SKIP = re.compile(r"#\s*blank-lines:\s*skip\b")
OFF = re.compile(r"#\s*(fmt:\s*off|yapf:\s*disable)\s*$")
ON = re.compile(r"#\s*(fmt:\s*on|yapf:\s*enable)\s*$")
LAYOUT = {
    tokenize.NL,
    tokenize.NEWLINE,
    tokenize.INDENT,
    tokenize.DEDENT,
    tokenize.ENDMARKER,
}
JUMPS = (ast.Return, ast.Raise, ast.Break, ast.Continue)
ERRORS = (OSError, SyntaxError, ValueError, RecursionError, tokenize.TokenError)


class Comments(NamedTuple):
    """The comments that change where a blank line goes."""

    columns: dict[int, int]
    """The column of each comment that stands alone, by line."""
    exempt: set[int]
    """The lines that a marker exempts."""


def read_comments(source: bytes) -> Comments:
    """Collect the standalone comments and the exempt lines."""
    columns: dict[int, int] = {}
    exempt: set[int] = set()
    region: tuple[int, int] | None = None
    last = 0
    for token in tokenize.tokenize(io.BytesIO(source).readline):
        line, column = token.start
        if token.type == tokenize.COMMENT:
            alone = not token.line[:column].strip()
            if alone:
                columns[line] = column

            if SKIP.search(token.string):
                exempt.add(line)
            elif alone and region is None and OFF.match(token.string):
                region = (line, column)
            elif region and ON.match(token.string):
                exempt.update(range(region[0], line + 1))
                region = None
        elif token.type not in LAYOUT:
            # A region ends with the block that holds it.
            if region and column < region[1]:
                exempt.update(range(region[0], last + 1))
                region = None

            last = token.end[0]

    if region:
        exempt.update(range(region[0], last + 1))

    return Comments(columns, exempt)


def blocks(tree: ast.AST) -> Iterator[list[ast.stmt]]:
    """Yield each list of statements that share one block."""
    for node in ast.walk(tree):
        for _, value in ast.iter_fields(node):
            if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                yield value


def first_line(statement: ast.stmt) -> int:
    """Return the line where a statement starts, with its decorators."""
    decorators: list[ast.expr] = getattr(statement, "decorator_list", [])

    return min([statement.lineno, *(item.lineno for item in decorators)])


def missing_lines(source: bytes) -> list[int]:
    """Return each line that needs a blank line above it."""
    if b"\r" in source and b"\n" not in source:
        raise ValueError("line endings of CR only are not supported")

    comments = read_comments(source)
    lines = source.splitlines()
    missing: list[int] = []
    for block in blocks(ast.parse(source)):
        for index, (previous, statement) in enumerate(pairwise(block), start=1):
            jump = index >= 2 and isinstance(statement, JUMPS)
            if not (jump or isinstance(previous, COMPOUND)):
                continue

            start = target = first_line(statement)
            end = previous.end_lineno or previous.lineno
            if start == end or start in comments.exempt:
                continue

            above = target - 1
            while (
                comments.columns.get(above) == statement.col_offset
                and above not in comments.exempt
            ):
                target, above = above, above - 1

            if all(lines[line - 1].strip() for line in range(target - 1, start)):
                missing.append(target)

    return sorted(missing)


def insert_lines(source: bytes, missing: list[int]) -> bytes:
    """Insert a blank line above each given line."""
    lines = source.splitlines(keepends=True)
    for line in reversed(missing):
        above = lines[line - 2]
        lines.insert(line - 1, above[len(above.rstrip(b"\r\n")) :])

    return b"".join(lines)


def below(directory: Path) -> list[Path]:
    """Return the Python files below a directory, without ignored or hidden ones."""
    command = ["git", "-C", str(directory), "ls-files", "-z", "-co"]
    try:
        listing = subprocess.run(
            [*command, "--exclude-standard", "--", "*.py"],
            capture_output=True,
            check=True,
        )
        found = [
            Path(os.fsdecode(name)) for name in listing.stdout.split(b"\0") if name
        ]
        found = [file for file in found if (directory / file).is_file()]
    except (OSError, subprocess.CalledProcessError):
        found = [file.relative_to(directory) for file in directory.rglob("*.py")]

    return [
        directory / file
        for file in sorted(set(found))
        if not any(part.startswith(".") for part in file.parts)
    ]


def python_files(paths: list[Path]) -> Iterator[Path]:
    """Yield the given files, and the Python files below the given directories."""
    for path in paths:
        if not path.is_dir():
            yield path
            continue

        found = below(path)
        if not found:
            raise ValueError(f"{path}: no Python file")

        yield from found


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("paths", metavar="PATH", nargs="+", type=Path)
    parser.add_argument("--fix", action="store_true", help="insert the missing lines")
    parser.add_argument("--version", action="version", version=VERSION)
    arguments = parser.parse_args()

    results: list[tuple[Path, bytes, list[int]]] = []
    failed = False
    try:
        files = list(python_files(arguments.paths))
    except ValueError as error:
        parser.exit(2, f"{error}\n")

    for path in files:
        try:
            source = path.read_bytes()
            missing = missing_lines(source)
            if arguments.fix and missing and not os.access(path, os.W_OK):
                raise PermissionError("the file is read-only")

            results.append((path, source, missing))
        except ERRORS as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True

    if failed:
        return 2

    found = [(path, source, missing) for path, source, missing in results if missing]
    for path, source, missing in found:
        if arguments.fix:
            path.write_bytes(insert_lines(source, missing))
        else:
            for line in missing:
                print(f"{path}:{line}: missing blank line above")

    return int(bool(found) and not arguments.fix)


if __name__ == "__main__":
    sys.exit(main())
