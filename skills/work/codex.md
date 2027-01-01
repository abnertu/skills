# Codex

The `codex` option needs Claude Code with codex-plugin-cc. In another runtime, tell the user and continue without Codex.

Ask the user in one question which model and which effort Codex uses. Offer the `model` and `model_reasoning_effort` of `~/.codex/config.toml` as the default. The efforts are `none`, `minimal`, `low`, `medium`, `high` and `xhigh`.

Run Codex through the `codex:codex-rescue` subagent. Pass `--model <model> --effort <effort>` in each request.

- **Review**: ask for a read-only run with the input of the review in [`blueprint.md`](blueprint.md#review). Pass `--fresh` for the first round and `--resume` for a delta round. `--resume` continues the last Codex thread. Fix the findings of a review yourself, so that the review thread stays the last thread.
- **Delegated work**: ask for a write run for one blueprint step, with the items of [Delegation](blueprint.md#delegation). Then check the result as that section describes.
