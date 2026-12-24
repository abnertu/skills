# skills

Agent skills for Claude Code and Codex: behavior-first blueprints, code quality, repository docs, demo recordings and agent preferences.

[![Validate](https://github.com/abnertu/skills/actions/workflows/validate-skills.yml/badge.svg?branch=main)](https://github.com/abnertu/skills/actions/workflows/validate-skills.yml?query=branch%3Amain)

## What it does

- Each skill is a `SKILL.md` file with the scripts and references that it needs.
- One plugin, `abnertu-skills`, installs all skills in Claude Code and in Codex.
- The agent loads `code-quality` by itself when it writes code. Each other skill runs only when you invoke it.

## Skills

| Skill | Purpose |
| --- | --- |
| [`blueprint`](skills/blueprint/SKILL.md) | Write the behaviors of a change and their evidence first, then build it until all evidence passes |
| [`code-quality`](skills/code-quality/SKILL.md) | Keep code formatted, linted and separated by blank lines, and generate the reference docs from it |
| [`record-demo`](skills/record-demo/SKILL.md) | Record a README GIF or screenshot of real behavior, in a disposable environment and from a pushed commit |
| [`setup-agent-prefs`](skills/setup-agent-prefs/SKILL.md) | Apply abnertu's preferences to Claude Code and Codex |
| [`setup-repo-docs`](skills/setup-repo-docs/SKILL.md) | Write a repo's user-facing `README.md` and agent-facing `AGENTS.md`, and set its description, topics and license |

## Install

Claude Code:

```sh
claude plugin marketplace add abnertu/skills
claude plugin install abnertu-skills@abnertu
```

Codex:

```sh
codex plugin marketplace add abnertu/skills
codex plugin add abnertu-skills@abnertu
```

## Usage

Invoke a skill by its name:

| Agent | Command |
| --- | --- |
| Claude Code | `/abnertu-skills:blueprint add a retry to the upload` |
| Codex | `$blueprint add a retry to the upload`, or pick it from `/skills` |

For `blueprint`:

- Append the task.
- Append `codex` to use Codex for reviews and delegated work.
- Append nothing or `status` to list the open blueprints.
- To continue a blueprint in a new session, in either runtime, invoke `blueprint` with the same task.

The `codex` option needs Claude Code with [codex-plugin-cc](https://github.com/openai/codex-plugin-cc).

To set up or audit the formatters, linters and generated docs of a repo, invoke `code-quality` with that task:

| Agent | Command |
| --- | --- |
| Claude Code | `/abnertu-skills:code-quality audit this repo` |
| Codex | `$code-quality audit this repo`, or pick it from `/skills` |

For `setup-repo-docs`, append a mode. Optionally, append a README language. Without it, the skill keeps the language of the existing README:

- `rewrite` replaces the existing docs with the skill's structure.
- `optimize` keeps the repo's conventions and asks before it writes.

| Agent | Command |
| --- | --- |
| Claude Code | `/abnertu-skills:setup-repo-docs optimize English` |
| Codex | `$setup-repo-docs optimize English`, or pick it from `/skills` |

For `record-demo`, append the story to show. Without it, the skill proposes the main workflow of the README:

| Agent | Command |
| --- | --- |
| Claude Code | `/abnertu-skills:record-demo build, deploy and show an empty plan` |
| Codex | `$record-demo build, deploy and show an empty plan`, or pick it from `/skills` |

## License

[MIT](LICENSE)
