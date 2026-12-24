# Generated docs

A reference has one source: the declaration in the code. The generator copies it into Markdown, and a check keeps the copy fresh.

## Sources

| Content | Source at the declaration |
| --- | --- |
| Settings | Type, default, limits and description of the field: Pydantic `Field`, a Nix `mkOption`, LuaDoc `---@field`, a JSON Schema |
| Commands | The `--help` text of the real parser |
| API | Type annotations, and docstrings or doc comments |
| Inventories, such as tools, packages or modules | The registry that the program itself reads |
| Changelog | Commit messages |

Write a missing description at the declaration, never in the output. Prefer the generator that the ecosystem has. Write a small script when the source is a schema or a registry that the program can load.

## Generator

- Load the declarations through the program. Do not parse the source text.
- Make the output the same on each machine: a fixed width, a fixed order, and no user name, home directory, date or environment value. Show a default that depends on the environment as its rule, such as `$XDG_STATE_HOME/app`.
- Write the files to `docs/reference/`, with a first line that names the command that generates them.
- Commit the output, so that a reader on the host sees it.

## Stale check

The validation generates the files again and compares them with the committed files. On a difference, it fails and names the command to run. Compare the set of files too, so that a removed page fails.

## Hand-written docs

Write Markdown by hand only for content that no declaration holds:

- What the project is, how to install it and the shortest example.
- A task that crosses several commands.
- A concept, a limit or a decision with its reason.

Link to the reference for each option, default and flag. A fact about one place belongs in a comment at that place.
