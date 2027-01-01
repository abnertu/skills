# Unattended work

The user reads the result later and cannot answer now. So each stop costs hours, and each wrong guess about scope costs the work that follows it.

1. Before the first change, write the **exit condition**: the commands that must pass, each on its surface. For a blueprint, it is the evidence of each behavior.
2. Keep the scope as it is. Write each new idea and each finding outside the goal as a backlog line.
3. Write a question about the scope under `Waits for the user`, and build the task as the user named it.
4. Decide each choice that the user delegated. Record it with its reason. Between two near choices, take the one that is easier to undo.
5. Do no action that needs the go-ahead. Write it under `Waits for the user` with its exact command, and continue with the work that does not depend on it.
   - With a blueprint, `Waits for the user` is a list in **Next**. Without one, it is a list in the report.
   - Approve a blueprint yourself only when the user delegated the approval. Otherwise, the written blueprint is the result: stop there.
   - With `codex`, take the model and the effort of `~/.codex/config.toml`.
6. After each step, commit. With a blueprint, update **Next** too. A usage limit or a reboot can end the session at each moment.
7. Keep the exit condition and each proof as strong as you wrote them. If a proof is wrong, correct it and record the reason.
8. Stop when one of these is true:
   - The exit condition passes.
   - Only the items under `Waits for the user` are left.
   - A proof still fails after two fixes and a test of their shared assumption. Report what you saw.

The report lists the results as section 6 of [`SKILL.md`](SKILL.md) says, then each recorded choice, then the items under `Waits for the user`.
