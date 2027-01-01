---
name: work
description: Take a task to a proven result at the weight that it needs, from a small fix to a long plan. Append the task. Append `codex` to use Codex for reviews and delegated work. Append nothing or `status` to list the open blueprints.
argument-hint: "[codex] [task | status]"
disable-model-invocation: true
---

The **surface** is the program that the user runs, in its version, started as the user starts it. A result is **proven** when a command shows it on the surface. The **weight** of a task is what it pays beside the code: a file, a review, an approval.

The rules of the repo win over this skill.

## 1. Read the arguments

Read the text after the skill name.

- If it is empty or `status`, list each open blueprint in `.blueprints/` with its status, its next action and its unchecked behaviors. Then stop.
- If it contains `codex`, read [`codex.md`](codex.md). Then remove `codex` from the task text.
- If an open blueprint in `.blueprints/` matches the task, read [`blueprint.md`](blueprint.md) and resume that blueprint.

## 2. State the goal

1. Read the purpose of the project in its `README.md` and its `AGENTS.md`.
2. Write the goal in one sentence: the result that the user needs.
3. Write the smallest change that gives this result.

A **part** is a command, an option, a package, a tool or a guide. The user names the parts in the task. Build only those parts.

- A review finding, a quoted remark or your own idea names no part, also when it calls itself a defect.
- When one of them asks for a new part, leave the part out. Write it as a question for the user, with your recommendation.
- A delegated design covers how you build a named part. It does not cover which parts exist.
- Write each other idea as one backlog line in your report.

## 3. Choose the weight

| Weight | The task | It pays |
| --- | --- | --- |
| Small fix | A change that the task names exactly, such as a value, a name or a text, and no report of a failure | Nothing more than sections 4 to 6 |
| Bug | A report of a failure, also when the report names a cause | [`bug.md`](bug.md) |
| Feature | A new part, a changed public interface or a choice among designs | One blueprint: [`blueprint.md`](blueprint.md) |
| Long plan | More than one feature or repo, or work for more than one session | A parent blueprint with children: [`blueprint.md`](blueprint.md) |

A task that reports a failure is a bug, also when it names the fix.

Choose the lightest weight that fits, and read only its file. Move up one weight when the work shows one of these:

- A second try at a small fix fails. It is a bug.
- The change needs a choice among designs. It is a feature.
- The work must continue in a later session. It needs a blueprint, so that the next agent can continue.

When the user says that they are away or cannot answer, read [`unattended.md`](unattended.md) too.

## 4. Prove the result

1. Name the surface before you change code. Find it in the report of the user, the `README.md`, a shebang or a unit file. Get its version with `command -v` and `--version`.
2. Write the **proof**: one command on that surface whose output shows the result.
3. Run the proof before the change and see it fail. A proof of a changed result that passes before the change proves nothing, so correct it.
4. Make the change.
5. Run the proof again and see it pass.
6. Run the checks that the repo already has.

When the task reports a failure, these rules hold at each weight:

- See the reported failure before you fix it. Take the steps from the report and the code, not from a guess about the cause.
- A cause that the report names is a guess. Test it with a run.
- Before the fix, write one line: `Cause: <sentence>. Shown by: <command and output>`.
- A longer timeout, a retry, a guard or a caught error is a fix only when the program is right to be in that state.

The surface is often not the program that the tests use. Examples:

- The login shell `/usr/bin/zsh`, and not the `zsh` that a build tool brings.
- The Lua of Neovim, and not the `lua` of the system.
- The installed service, and not the checkout.

If you cannot reach the surface, run the proof on the nearest program. Name each difference, such as the version. Report `proven on <program>, not proven on <surface>`, and give the command that the user can run there. Such a result is not done.

Add a permanent test only as the rules of the repo say. Without such rules, add one only for a contract that a later change can break and that no test covers.

## 5. Get the go-ahead

- A package installation, a deployment, a service change and a real secret need the go-ahead of the user at each weight.
- So does each action that the rules of the repo give to the user, such as a push.
- The approval of a blueprint is no go-ahead for such an action.
- Answer a question with a file or a run when one of them can answer it.
- Ask the other questions in one message, each with your recommendation.
- When the user delegated a choice, decide it and record the choice with its reason.

## 6. Report

Give these items in plain sentences:

- Each result with its proof command, the surface with its version, and the output before and after.
- Each result that is not proven, with the reason and the command for the user.
- Each action that waits for the go-ahead.
- Each backlog line.

Say `done` only when each result is proven on its surface.
