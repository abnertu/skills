#!/usr/bin/env python3
"""List the AGENTS.md template rules that a file lacks, holds differently or holds against their condition.

Usage: check-template.py [--template PATH] [--with NAME[,NAME...]] FILE

NAME is a condition of the template other than `always`. `github` or `gitlab`
implies `ci`. Without --template, the shipped agents-template.md is read.

A rule is one list item of a template block. Its first sentence identifies it.
Prints one line for each of these cases, with the section and the conditions:

  FILE: missing [...]: rule             applicable, no item with that first sentence
  FILE:LINE: differs [...]: rule        applicable, the item differs after it
  FILE:LINE: not applicable [...]: rule the block does not apply, the item exists

A lead is the paragraph above the list of a template block. The same three
cases print for it as `missing lead`, `differs lead` and `not applicable lead`,
matched against the paragraphs of the file. One more line prints for a section
of the file whose paragraphs above its list hold more than three sentences:

  FILE:LINE: long lead [section]: N sentences

Exits 0 after the list: the output is a review list, not a verdict.
Exits 2 with a message when a name, the file or the template cannot be used.
"""

import argparse
import importlib.util
import pathlib
import re
import sys
from typing import Any, TypedDict

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "agents-template.md"
CONDITIONS = ("releases", "ci", "github", "gitlab", "secrets")
ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+\.)\s+(.*)$")
FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>]*>")
# A continuation line starts with text, not with a list marker of another kind.
CONTINUATION = re.compile(r"^[\w`\"'(\[<$*_]")
# Lines that end an item although they follow it: a comment, a table row, a break or an underline.
NO_CONTINUATION = re.compile(r"^(<!--|\||([-*_=])(\s*\2){2,}\s*$)")
# A placeholder value: code spans, parentheses and text with no sentence end.
VALUE = r"(?:`[^`]*`|\([^)]*\)|[^.!?`(]|[.!?](?!\s+\S))+?"
LEAD_SENTENCES = 3


def load(name: str) -> Any:
    """A script beside this one as a module. Its hyphen bars an import, so it has no types here."""
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / name)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


_sentences = load("check-sentences.py")

Item = tuple[int, str]
Paragraph = tuple[int, str, str | None, bool]


class Block(TypedDict):
    """One `###` block of the template."""

    line: int
    section: str
    kind: str | None
    conditions: list[str]
    lead: str | None
    source: list[str]
    rules: list[Item]
    closed: bool


class Refused(Exception):
    """An input that the checker cannot use."""


def first_sentence(text: str) -> str:
    first: str = next(_sentences.sentences(text))

    return first.strip()


def indent(line: str) -> int:
    return len(line.expandtabs(4)) - len(line.expandtabs(4).lstrip())


def normal(text: str) -> str:
    return " ".join(text.split())


def pattern(text: str) -> re.Pattern[str]:
    """A regex for a template text, in which each placeholder matches any text."""
    parts: list[str] = []
    last = 0
    for match in PLACEHOLDER.finditer(text):
        parts.append(re.escape(text[last : match.start()]))
        parts.append(VALUE)
        last = match.end()

    parts.append(re.escape(text[last:]))

    return re.compile("".join(parts))


def closes(line: str, fence: str) -> bool:
    match = FENCE.match(line)
    return bool(
        match
        and match.group(2)[0] == fence[0]
        and len(match.group(2)) >= len(fence)
        and not match.group(3).strip()
    )


def items(lines: list[str], first_number: int = 1) -> list[Item]:
    """Each list item as (line number, item text), also items inside fenced code.

    The item text ends at the first nested item, fence, blank line or heading.
    A line right after the item text continues it, also without an indent.
    """
    found: list[tuple[int, int, list[str]]] = []
    current: tuple[int, int, list[str]] | None = None
    for number, line in enumerate(lines, first_number):
        match = ITEM.match(line)
        if match:
            current = (number, indent(line), [match.group(2)])
            found.append(current)

            continue

        text = line.strip()
        if (
            current is not None
            and text
            and not FENCE.match(line)
            and not text.startswith("#")
            and CONTINUATION.match(text)
            and not NO_CONTINUATION.match(text)
        ):
            current[2].append(line.strip())
            continue

        current = None

    return [(number, normal(" ".join(text))) for number, _, text in found]


def paragraphs(lines: list[str]) -> list[Paragraph]:
    """Each paragraph outside fenced code as (line number, text, section, lead).

    The section is the text of the last `##` heading. `lead` is true for a
    paragraph above the first list item of a section that has a list.
    """
    found: list[tuple[int, list[str], str | None, bool]] = []
    listed: set[str | None] = set()
    fence: str | None = None
    in_item = False
    current: tuple[int, list[str], str | None, bool] | None = None
    section: str | None = None
    for number, line in enumerate(lines, 1):
        text = line.strip()
        if fence is not None:
            if closes(line, fence):
                fence = None

            continue

        opened = FENCE.match(line)
        if opened or not text or text.startswith("#"):
            fence = opened.group(2) if opened else None
            in_item = False
            current = None
            if text.startswith("## "):
                section = text[3:].strip()

            continue

        if ITEM.match(line):
            in_item = True
            current = None
            listed.add(section)

            continue

        if in_item:
            continue

        if NO_CONTINUATION.match(text):
            current = None
            continue

        if current is None:
            current = (number, [text], section, section not in listed)
            found.append(current)
        else:
            current[1].append(text)

    return [
        (number, normal(" ".join(text)), section, lead and section in listed)
        for number, text, section, lead in found
    ]


def long_leads(path: str, file_paragraphs: list[Paragraph]) -> list[str]:
    """A line for each section whose lead holds more than LEAD_SENTENCES sentences."""
    leads: dict[str | None, list[int]] = {}
    for number, text, section, lead in file_paragraphs:
        if lead:
            entry = leads.setdefault(section, [number, 0])
            entry[1] += sum(
                1 for sentence in _sentences.sentences(text) if sentence.strip()
            )

    return [
        f"{path}:{number}: long lead [{section}]: {count} sentences"
        for section, (number, count) in leads.items()
        if count > LEAD_SENTENCES
    ]


def parse_template(text: str) -> list[Block]:
    """The rule blocks of the template, each with its section, conditions, lead and rules."""
    lines = text.splitlines()
    try:
        start = lines.index("## Blocks") + 1
    except ValueError:
        raise Refused("the template has no `## Blocks` heading") from None

    blocks: list[Block] = []
    block: Block | None = None
    number = start
    while number < len(lines):
        line = lines[number]
        number += 1
        if line.startswith("## "):
            raise Refused(f"line {number}: a `##` heading below `## Blocks`: use `###`")

        if line.startswith("### "):
            if block is not None and block["kind"] == "rules" and not block["rules"]:
                raise Refused(f"line {block['line']}: the block has no rule")

            block = {
                "line": number,
                "section": line[4:].strip(),
                "kind": None,
                "conditions": [],
                "lead": None,
                "source": [],
                "rules": [],
                "closed": False,
            }
            blocks.append(block)

            continue

        if not line.strip():
            continue

        if block is None:
            raise Refused(f"line {number}: text before the first `###` heading")

        if block["kind"] is None:
            if line.startswith("Condition:"):
                names = [name.strip() for name in line[len("Condition:") :].split(",")]
                unknown = [
                    name for name in names if name not in ("always", *CONDITIONS)
                ]
                if unknown or not names:
                    raise Refused(
                        f"line {number}: unknown condition {', '.join(unknown)}"
                    )

                block["kind"], block["conditions"] = "rules", names

                continue

            if line.startswith("Slot:"):
                block["kind"] = "slot"
                continue

            raise Refused(
                f"line {block['line']}: the block has no `Condition:` or `Slot:` line"
            )

        fence = FENCE.match(line)
        if (
            block["kind"] == "rules"
            and not block["closed"]
            and fence
            and not fence.group(1)
        ):
            body: list[str] = []
            first = number
            lead: list[str] = []
            lead_open = True  # until the first item, or the blank line after the lead
            inner: str | None = None
            # The indent of the item that a continuation line can extend.
            open_item: int | None = None
            while number < len(lines):
                body_line = lines[number]
                number += 1
                # As in CommonMark, a closing line ends the outer fence, also inside a nested one.
                if (
                    closes(body_line, fence.group(2))
                    and len(body_line) - len(body_line.lstrip()) < 4
                ):
                    break

                nested = FENCE.match(body_line)
                if inner is not None:
                    if nested and closes(body_line, inner):
                        inner = None

                    body.append("")

                    continue

                if nested and open_item is not None and indent(body_line) > open_item:
                    inner = nested.group(2)
                    open_item = None
                    body.append("")

                    continue

                item = ITEM.match(body_line)
                if item:
                    open_item = indent(body_line)
                    lead_open = False
                elif not body_line.strip():
                    open_item = None
                    lead_open = lead_open and not lead
                elif lead_open and not indent(body_line):
                    lead.append(body_line)
                    body.append("")

                    continue
                elif not (
                    open_item is not None
                    and indent(body_line) > open_item
                    and CONTINUATION.match(body_line.lstrip())
                ):
                    raise Refused(
                        f"line {number}: no list item, continuation or fenced code of an item"
                    )

                body.append(body_line)
            else:
                raise Refused(f"line {number}: the fenced rule block does not close")

            block["rules"] = items(body)
            block["source"] = lines[first : number - 1]  # for sync-template.py
            block["lead"] = normal(" ".join(lead)) or None
            block["closed"] = True

            continue

        raise Refused(f"line {number}: text outside a fenced rule block")

    for block in blocks:
        if block["kind"] == "rules" and not block["rules"]:
            raise Refused(f"line {block['line']}: the block has no rule")

    return [block for block in blocks if block["kind"] == "rules"]


def check(
    blocks: list[Block],
    active: set[str],
    path: str,
    file_items: list[Item],
    file_paragraphs: list[Paragraph],
) -> list[str]:
    out: list[str] = []
    for block in blocks:
        applies = all(
            name == "always" or name in active for name in block["conditions"]
        )
        label = f"[{block['section']}; {', '.join(block['conditions'])}]"
        texts = [("", rule, file_items) for _, rule in block["rules"]]
        if block["lead"]:
            found = [(number, text) for number, text, _, _ in file_paragraphs]
            texts.insert(0, (" lead", block["lead"], found))

        for kind, rule, candidates in texts:
            # A placeholder value can hold a sentence end, so the first sentence is matched as a prefix.
            head = re.compile(pattern(first_sentence(rule)).pattern + r"(?=\s|$)")
            whole = pattern(rule)
            same = [(n, text) for n, text in candidates if head.match(text)]
            held = [(n, text) for n, text in same if whole.fullmatch(text)]
            if applies:
                if not same:
                    out.append(f"{path}: missing{kind} {label}: {rule}")
                elif not held:
                    out.append(f"{path}:{same[0][0]}: differs{kind} {label}: {rule}")
            elif same:
                number = (held or same)[0][0]
                out.append(f"{path}:{number}: not applicable{kind} {label}: {rule}")

    return out + long_leads(path, file_paragraphs)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        add_help=True, usage=(__doc__ or "").splitlines()[2][len("Usage: ") :]
    )
    parser.add_argument("--template", default=str(TEMPLATE))
    parser.add_argument("--with", dest="names", action="append", default=[])
    parser.add_argument("file")
    args = parser.parse_args(argv)
    try:
        names = [name for value in args.names for name in value.split(",") if name]
        unknown = [name for name in names if name not in CONDITIONS]
        if unknown:
            raise Refused(
                f"unknown name {', '.join(unknown)}: use {', '.join(CONDITIONS)}"
            )

        if "github" in names and "gitlab" in names:
            raise Refused("name one host: github or gitlab")

        active = set(names)
        if active & {"github", "gitlab"}:
            active.add("ci")

        try:
            template = pathlib.Path(args.template).read_text(encoding="utf-8")
            text = pathlib.Path(args.file).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise Refused(str(error)) from None

        try:
            blocks = parse_template(template)
        except Refused as error:
            raise Refused(f"{args.template}: {error}") from None

        file_lines = text.splitlines()
        lines = check(
            blocks, active, args.file, items(file_lines), paragraphs(file_lines)
        )
    except Refused as error:
        print(f"check-template.py: {error}", file=sys.stderr)
        return 2

    for line in lines:
        print(line)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
