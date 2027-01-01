---
name: code-quality
description: Read before you write or change code in any language. Covers blank lines between blocks, the repo's formatter and linter, and descriptions that generated docs read. Also use to set up or audit formatters, linters and generated reference docs in a repo.
---

A formatter owns the layout, a linter finds the defects, and a generator turns code and comments into the reference. A person writes only what no tool can produce.

`<skill-dir>` is the directory of this `SKILL.md`. The rules of the repo win over this skill. Report a conflict.

## Blank lines

A blank line shows where one thought ends:

- Put one blank line after a block, such as `if`, a loop, `with`, `try` or `switch`, when a statement follows. `else`, `catch` and similar clauses stay attached.
- Put one blank line before a jump, such as `return`, `throw` or `break`, after two or more statements in its block.
- Put a comment directly above its statement. The blank line goes above the comment.
- Separate groups of statements that do different things.

## Write code

1. Find the format, lint and generation commands of the repo in its `AGENTS.md`, its task runner and its CI.
2. Write the code with the [blank lines](#blank-lines) above.
3. Describe each public option, command and type at its declaration, in the place that the generator reads. A comment gives a reason or a limit that the code cannot show.
4. Run the formatter, the linter and the generator. Fix each finding at its cause. If one place needs a suppression, name the rule and give the reason beside it.
5. For Python in a repo without a blank-line check, run `python3 <skill-dir>/scripts/blank-lines.py --fix FILE...` on the files that you changed.

This is done when each command passes on the final files. If a language that you changed has no formatter or linter, say so and offer the setup below. Leave the setup out of an unrelated change.

## Set up or audit a repo

1. **List the languages.** Sort the output of `git ls-files` by extension, and include markup, configuration and CI files. For each language, record its formatter, its linter, its blank-line rule and the command that runs them. Mark each gap.
2. **List the hand-written references.** Find each table or list in the docs that repeats options, commands, defaults or a schema.
3. **Fill each tool gap** from [`toolchains.md`](toolchains.md). Keep a working tool that the repo already has. Choose each setting on purpose, and write the reason beside a setting that surprises. Pin each tool version in the lockfile of the repo.
4. **Wire one validation command** that checks every tracked file of each language. It changes no file. It fails when a tool is missing or finds no input. CI runs the same command. Add a second command that formats.
5. **Reformat** in a commit of its own, without other changes. Prove that the behavior stays the same. Run the tests, and compare the syntax trees where the language can print them.
6. **Fix the lint findings** in a later commit. A rule that stays off gets a reason in the configuration.
7. **Generate the references** as [`generated-docs.md`](generated-docs.md) describes, and replace each copied table with a link.
8. **Update `AGENTS.md`**: the validation, format and generation commands, and when to run each. Add the rule to load the `code-quality` skill before a code change. Small models skip a skill that no rule names.

For Python, copy `scripts/blank-lines.py` into the scripts of the repo and exclude the copy from the repo's own tools. In an audit, compare an existing copy with the skill's file and replace an old one.

This is done when both of these are true:

- Each language from step 1 has a formatter, a linter, a blank-line rule and, where the language has one, a type check. A gap that you reported with its reason counts too.
- The validation command passes, and you saw it fail on a break of each kind: format, lint, blank line and stale reference.
