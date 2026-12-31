#!/usr/bin/env python3
"""Bring the template rules that an AGENTS.md copies to the text of the template.

Usage: sync-template.py [--template PATH] [--base PATH] [--with NAME[,NAME...]] [--write] [--record] FILE

Compares three texts of each rule and each lead of the applicable blocks: the
template now, FILE, and the template at the last sync. The record
`.agents-template.json` beside FILE holds a hash of each rule at the last sync,
the conditions and the exceptions. --base names an older template for a FILE
without a record. A top-level list item with its nested lines is one rule.

Prints one line for each difference, then a diff of the planned changes:

  FILE:LINE: update [...]: rule               FILE holds the text of the last sync
  FILE: add [...]: rule                       the rule is new in the template
  FILE:LINE: remove [...]: rule               the template dropped the rule
  FILE:LINE: changed in the repo [...]: rule  FILE differs from the last sync: never written
  FILE: left out in the repo [...]: rule      FILE lacks a rule of the last sync: never written
  FILE: unknown [...]: rule                   FILE differs, with no record and no --base: never written
  FILE: no section [...]: rule                FILE has no `##` heading for the rule

Without --write, no file changes. --write writes the planned changes and the
record. --record stores each line of the last four kinds as an exception of the
repo: it prints again only when the template changes that rule. Rules of the
repo, their order and each other line stay as they are. Exits 0 after the
list, and 2 when an input cannot be used.
"""

import argparse
import difflib
import hashlib
import importlib.util
import json
import pathlib
import re
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
RECORD = ".agents-template.json"

Span = tuple[int, int]
Unit = tuple[str, str, str, str, list[str]]
Hashes = dict[str, str]
Edits = tuple[dict[int, tuple[int, list[str]]], dict[int, list[str]]]

_spec = importlib.util.spec_from_file_location(
    "check_template", HERE / "check-template.py"
)
assert _spec is not None and _spec.loader is not None
# The hyphen in the file name bars an import, so the checker has no types here.
ct: Any = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ct)


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def canonical(lines: list[str]) -> str:
    return "\n".join(line.rstrip() for line in lines if line.strip())


def chunks(lines: list[str]) -> list[Span]:
    """Each top-level list item outside fenced code as (start, end), with its nested lines."""
    found: list[Span] = []
    fence: str | None = None
    index = 0
    while index < len(lines):
        line = lines[index]
        opened = ct.FENCE.match(line)
        if fence is not None:
            fence = None if ct.closes(line, fence) else fence
        elif opened:
            fence = opened.group(2)
        elif ct.ITEM.match(line) and not ct.indent(line):
            end = last = index + 1
            while end < len(lines) and (
                not lines[end].strip() or ct.indent(lines[end])
            ):
                end += 1
                last = end if lines[end - 1].strip() else last

            found.append((index, last))
            index = last

            continue

        index += 1

    return found


def units(blocks: list[Any], active: set[str]) -> list[Unit]:
    """The leads and rules of the applicable blocks as (key, label, section, kind, lines).

    The key is the first sentence. It identifies the unit in FILE and in the record.
    """
    found: list[Unit] = []
    for block in blocks:
        if not all(name == "always" or name in active for name in block["conditions"]):
            continue

        label = f"[{block['section']}; {', '.join(block['conditions'])}]"
        source = block["source"]
        spans = chunks(source)
        if block["lead"]:
            lead = [line for line in source[: spans[0][0]] if line.strip()]
            key = ct.first_sentence(block["lead"])
            found.append((key, label, block["section"], "lead", lead))

        for start, end in spans:
            key = ct.first_sentence(ct.normal(ct.ITEM.match(source[start]).group(2)))
            found.append((key, label, block["section"], "rule", source[start:end]))

    return found


def locate(kind: str, key: str, lines: list[str], spans: list[Span]) -> Span | None:
    """The (start, end) of the item or the paragraph of FILE that starts with the key."""
    head = re.compile(ct.pattern(key).pattern + r"(?=\s|$)")
    if kind == "rule":
        for start, end in spans:
            if head.match(ct.normal(ct.ITEM.match(lines[start]).group(2))):
                return start, end

        return None

    found: list[tuple[int, str, str | None, bool]] = ct.paragraphs(lines)
    for number, paragraph, _, _ in found:
        if head.match(paragraph):
            end = number
            while end < len(lines) and lines[end].strip():
                end += 1

            return number - 1, end

    return None


def plan(
    now: list[Unit],
    base: dict[str, str] | None,
    exceptions: dict[str, str],
    lines: list[str],
    path: str,
) -> tuple[list[str], Edits, tuple[Hashes, Hashes, Hashes]]:
    """Compare each unit. Return the report, the edits, and the hashes for the record.

    The edits are `replace` as {start: (end, lines)} and `insert` as {index: lines}.
    `synced` holds the units that FILE has, `planned` those that the edits bring,
    and `refused` those that only --record can settle.
    """
    out: list[str] = []
    replace: dict[int, tuple[int, list[str]]] = {}
    insert: dict[int, list[str]] = {}
    synced: dict[str, str] = {}
    planned: dict[str, str] = {}
    refused: dict[str, str] = {}
    spans = chunks(lines)
    headings = [index for index, line in enumerate(lines) if line.startswith("## ")]
    sections = {lines[index][3:].strip(): index for index in headings}
    placed: dict[
        str, int
    ] = {}  # the end of the last rule of each block in FILE: a new rule goes there
    for key, label, section, kind, unit in now:
        theirs = canonical(unit)
        where = locate(kind, key, lines, spans)
        ours = canonical(lines[where[0] : where[1]]) if where else None
        at = f"{path}:{where[0] + 1}" if where else path
        if where and kind == "rule":
            placed[label] = where[1]

        if ours is not None and (ours == theirs or ct.pattern(theirs).fullmatch(ours)):
            synced[key] = digest(theirs)
            continue

        if exceptions.get(key) == digest(theirs):
            continue

        state = None
        if base is None:
            state = "unknown"
        elif ours is None and key in base:
            state = "left out in the repo"
        elif ours is not None and (
            base.get(key) != digest(ours) or ct.PLACEHOLDER.search(theirs)
        ):
            state = "changed in the repo"
        elif ours is None:
            if section not in sections:
                state = "no section"
            elif kind == "lead":
                insert.setdefault(sections[section] + 1, []).extend(["", *unit])
            else:
                end = min(
                    [i for i in headings if i > sections[section]], default=len(lines)
                )
                first = [s for s, _ in spans if sections[section] < s < end]
                if label in placed or first:
                    index = placed[label] if label in placed else first[0]
                    insert.setdefault(index, []).extend(unit)
                else:
                    state = "no section"

        if state:
            out.append(f"{at}: {state} {label}: {key}")
            refused[key] = digest(theirs)
        else:
            out.append(f"{at}: {'update' if where else 'add'} {label}: {key}")
            planned[key] = digest(theirs)
            if where:
                replace[where[0]] = (where[1], list(unit))

    held = {key for key, *_ in now}
    for key, old in (base or {}).items():
        where = key not in held and (
            locate("rule", key, lines, spans) or locate("lead", key, lines, spans)
        )
        if where and digest(canonical(lines[where[0] : where[1]])) == old:
            out.append(
                f"{path}:{where[0] + 1}: remove [dropped by the template]: {key}"
            )
            lead = not ct.ITEM.match(lines[where[0]])
            blank = lead and where[1] < len(lines) and not lines[where[1]].strip()
            replace[where[0]] = (where[1] + blank, [])

    return out, (replace, insert), (synced, planned, refused)


def apply(
    lines: list[str],
    replace: dict[int, tuple[int, list[str]]],
    insert: dict[int, list[str]],
) -> list[str]:
    new: list[str] = []
    index = 0
    while index <= len(lines):
        new.extend(insert.get(index, []))
        if index in replace:
            end, added = replace[index]
            new.extend(added)
            index = end
        else:
            new.extend(lines[index : index + 1])
            index += 1

    return new


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        usage=(__doc__ or "").splitlines()[2][len("Usage: ") :]
    )
    parser.add_argument("--template", default=str(ct.TEMPLATE))
    parser.add_argument("--base")
    parser.add_argument("--with", dest="names", action="append", default=[])
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("file")
    args = parser.parse_args(argv)
    path = pathlib.Path(args.file)
    record_path = path.parent / RECORD
    try:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            record: dict[str, Any] | None = None
            if record_path.exists():
                record = json.loads(record_path.read_text(encoding="utf-8"))

            template = ct.parse_template(
                pathlib.Path(args.template).read_text(encoding="utf-8")
            )
            older = args.base and ct.parse_template(
                pathlib.Path(args.base).read_text(encoding="utf-8")
            )
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ct.Refused(str(error)) from None

        given: list[str] = args.names or [(record or {}).get("conditions", "")]
        names = [name for value in given for name in value.split(",") if name]
        unknown = [name for name in names if name not in ct.CONDITIONS]
        if unknown or {"github", "gitlab"} <= set(names):
            raise ct.Refused(f"cannot use the names {', '.join(names)}")
    except ct.Refused as error:
        print(f"sync-template.py: {error}", file=sys.stderr)
        return 2

    active = set(names)
    if active & {"github", "gitlab"}:
        active.add("ci")

    base: Hashes | None = record["rules"] if record else None
    if older:
        base = {
            key: digest(canonical(unit)) for key, _, _, _, unit in units(older, active)
        }

    exceptions: Hashes = (record or {}).get("exceptions", {})
    now = units(template, active)
    out, (replace, insert), (synced, planned, refused) = plan(
        now, base, exceptions, lines, args.file
    )
    new = apply(lines, replace, insert)
    for line in out:
        print(line)

    sys.stdout.writelines(
        difflib.unified_diff(
            [line + "\n" for line in lines],
            [line + "\n" for line in new],
            args.file,
            args.file,
        )
    )
    if args.write and new != lines:
        path.write_text("\n".join(new) + "\n", encoding="utf-8")

    if args.write or args.record:
        # A unit that this run did not bring to the template keeps the hash of the last sync.
        open_units = {**refused, **({} if args.write else planned)}
        last = base or {}
        rules: Hashes = {key: last[key] for key in open_units if key in last}
        rules.update(synced)
        rules.update(planned if args.write else {})
        kept = {
            key: exceptions[key]
            for key, *_ in now
            if key in exceptions and key not in rules
        }
        data = {
            # One string: formatters disagree on the layout of a short list.
            "conditions": ",".join(sorted(names)),
            "exceptions": {**kept, **(refused if args.record else {})},
            "rules": rules,
        }
        record_path.write_text(
            json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
