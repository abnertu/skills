# Toolchains

Each command checks and changes nothing. Read the entries of the languages that the repo holds. The settings are the ones that differ from the default for a reason.

For blank lines, a tool **adds** them, **keeps** the ones that you write, or **reports** a missing one. Where a tool only keeps them, review enforces the rule.

## Python

- Format: `ruff format --check .`
- Lint: `ruff check .`, and `mypy --strict` or `pyright` for types.
- Blank lines: `python3 scripts/blank-lines.py PATH...` reports, and `--fix` adds. Ruff keeps them.
- Settings: select at least `E`, `F`, `W`, `I`, `B`, `UP`, `SIM` and `RUF`. Ignore `E501`, because the formatter owns the line length.

## Rust

- Format: `cargo fmt --all --check`
- Lint: `cargo clippy --workspace --all-targets -- --deny warnings`
- Blank lines: rustfmt keeps them and adds none, so review enforces the rule.
- Settings: set the lint levels in `[workspace.lints]` of `Cargo.toml`, and the exceptions for tests in `clippy.toml`.

## Lua

- Format: `stylua --check .`
- Lint: `luacheck .`
- Blank lines: StyLua keeps them with `block_newline_gaps = "Preserve"`. The formatter of `lua-language-server` adds them after a block. It runs only through an editor, before StyLua.
- Settings: `syntax` names the Lua version. Declare host globals, such as `vim`, in `.luacheckrc`.

## Nix

- Format: `nixfmt --check FILE...`
- Lint: `statix check .` and `deadnix --fail .`
- Blank lines: nixfmt keeps them.

## Shell

- Format: `shfmt --diff .`, with its options in `.editorconfig`.
- Lint: `shellcheck -x FILE...`
- Blank lines: shfmt keeps them.
- Files without an extension: list them by their shebang with `shfmt --find .`.

## PowerShell

- Format: compare each file with the output of `Invoke-Formatter -ScriptDefinition (Get-Content -Raw FILE) -Settings PSScriptAnalyzerSettings.psd1`.
- Lint: `Invoke-ScriptAnalyzer -Path . -Recurse -Settings PSScriptAnalyzerSettings.psd1 -EnableExit`
- Blank lines: the formatter keeps them. A script can add them through the parser of PowerShell, `[System.Management.Automation.Language.Parser]::ParseInput`.

## QML

- Format: compare each file with the output of `qmlformat FILE`. It has no check mode.
- Lint: `qmllint -W 0 FILE...`, with `-I` for each module path. Use the Qt 6 tools. On Arch, `/usr/bin/qmllint` is Qt 5 and the Qt 6 tools are in `/usr/lib/qt6/bin`.
- Blank lines: qmlformat keeps them.

## JavaScript and TypeScript

- Format: `prettier --check .`
- Lint: `eslint --max-warnings 0 .`, with the `strictTypeChecked` set of `typescript-eslint` for TypeScript.
- Blank lines: `@stylistic/padding-line-between-statements` reports, and `eslint --fix` adds. Prettier keeps them. The second entry has no statement count, so it also splits a block of two statements. Use these entries:

  ```js
  { blankLine: 'always', prev: 'multiline-block-like', next: '*' },
  { blankLine: 'always', prev: '*', next: 'return' },
  ```

## C#

- Format: `dotnet format --verify-no-changes`
- Lint: the Roslyn analyzers in the build, with `<EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>`, `<AnalysisLevel>latest-recommended</AnalysisLevel>` and `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`.
- Blank lines: `dotnet format` adds them after a block. It needs both lines in `.editorconfig`:

  ```ini
  dotnet_style_allow_statement_immediately_after_block_experimental = false
  dotnet_diagnostic.IDE2003.severity = warning
  ```

## Markdown

- Format: `rumdl fmt --check .`
- Lint: `rumdl check .`, and `lychee --offline --include-fragments '**/*.md'` for relative links and anchors.
- Blank lines: rumdl adds them around headings, fences and lists.
- Fenced Markdown: `rumdl fmt` also formats Markdown inside a code fence, and `rumdl check` does not report it. Run both commands in the validation. Read `rumdl fmt --diff .` before the first format. When a fenced template must keep its layout, turn off the rules that change it in `per-file-ignores`. Write the reason beside the entry.
- Settings: turn `MD013` off when the repo writes one sentence on each line. Exclude files that a program reads as text, such as prompts.

## YAML and GitHub Actions

- Format: `yamlfmt -lint .`
- Lint: `yamllint --strict .`, and `actionlint` for workflows.
- Blank lines: yamlfmt deletes them by default. Set `retain_line_breaks_single: true` under `formatter` to keep them.

## TOML

- Format: `taplo fmt --check`
- Lint: `taplo lint`
- Blank lines: taplo keeps them.

## JSON

- Format: `prettier --check '**/*.json'`
- Lint: `check-jsonschema --schemafile SCHEMA FILE...` when a schema exists. Otherwise the formatter reports a syntax error.
- Blank lines: none.
- Exclude lock files that a tool writes.
