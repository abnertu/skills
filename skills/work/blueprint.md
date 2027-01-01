# Blueprint

A blueprint fixes the target before the code: the **behaviors** that the change must show and the **evidence** that proves each one. The change is done when all evidence passes. A review finds defects that the evidence misses. A review does not decide when the work is done.

## The file

Keep each blueprint in `.blueprints/<slug>.md` at the repo root. Add `.blueprints/` to the file that `git rev-parse --git-path info/exclude` names. Outside a Git repo, ask the user where to keep it.

```markdown
# <title>

Status: planning | approved | implementing | verifying | waiting | done | cancelled
Base: <commit at approval>
Review: full | light
Parent: <path of the parent blueprint, or none>

## Goal
## Scope
## Out of scope
## Behaviors
- [ ] B1: Given <context>, when <action>, then <observable result>.
  Evidence: <existing | check | test> on <surface>: <command>. Result: <result>
## Steps
- [ ] <step>. Serves: B1
- [ ] Spike: <question>. Pass: <criteria>. Time box: <duration>. Fallback: <change to the blueprint>. Serves: B1
## Next
## Decisions
- <who decided>, <date>: <choice>. <reason>
## Backlog
## Review log
```

A blueprint is **open** until its status is `done` or `cancelled`. Set `cancelled` when the user drops it or a split replaces it, and write the reason in **Next**. Set `waiting` when only the user can do the next action.

The next agent continues from the file and Git alone, in Claude Code or in Codex, after a compact or a reboot:

- **Next** holds the next action, the work that is not committed, the gotchas of the session and each action that waits for the user.
- **Next** lists each [result file](#delegation) that the blueprint does not hold yet.
- Write each evidence as a shell command or a file state, never as a tool of one runtime.
- Record the result of a reviewer or a delegate in the file, because its thread does not survive.

## Evidence

Each behavior has one evidence. It names the surface on which its command runs, as section 4 of [`SKILL.md`](SKILL.md) defines it. Choose the first kind that proves the behavior:

1. **existing**: a test, build or lint that the repo already runs covers the behavior on the surface. Run it.
2. **check**: a one-off command or a run of an entry point proves the behavior. Record its output as the result. Keep the check out of the repo.
3. **test**: a permanent test in the repo. Write one only when all of these are true:
   - The behavior is a contract that a later change can break.
   - No existing test covers it.
   - The test fails when the behavior breaks.

A test proves a behavior only when you saw it fail first. Test a behavior through its public interface, with one test for each behavior. If the rules of the repo set another bar for tests, follow the repo.

## 1. Write

1. Read the `AGENTS.md` of the repo, the code that the task touches and its tests.
2. Write **Goal** from section 2 of `SKILL.md`. **Scope** names the parts of that section and the files that change. **Out of scope** names the near work that stays.
3. Keep a part that only a finding or your own idea asks for out of **Scope**. Write it under **Next** as a question for the user.
4. Write each behavior as a result that a user, a caller or a file can observe. A behavior names no implementation.
5. Give each behavior its evidence.
6. Write the steps. Each step is small enough for one commit. It names its files and the behaviors that it serves.
7. **Probe** each claim about existing code, a tool or a version on which a step depends. Run a command and write its output beside the claim.
8. Put a [spike](#spike) before the steps that depend on a claim that no short command can settle.
9. Record each choice in **Decisions** with who decided it, the date and the reason. Record a delegated choice as `<agent> (delegated by user)`.

For a long plan, the parent blueprint holds the goal, the decisions and one row for each child. Write a child when its work starts, because an earlier child changes what a later one needs. A child names its **Parent** and takes its decisions.

This step is done when each behavior has an evidence, each step serves a behavior, and each probed claim has its output.

## 2. Approve

Set **Review**, and record the reason in **Decisions**:

- **full**: the change can lose data or secrets, changes what an existing command does, crosses modules or repos, or has more than three steps.
- **light**: each other blueprint.

A full blueprint gets one [review](#review) of the file. A light blueprint gets none.

Then show the blueprint to the user. After the approval, set **Status** to `approved` and record **Base**. When the user delegated the approval, record it as delegated and continue.

A child that keeps the scope and the decisions of its approved parent needs no approval of its own.

## 3. Implement

1. Set **Status** to `implementing`.
2. Do the steps in order. Before the code of a step, run each evidence of its behaviors. An evidence of a new or changed behavior must fail now. An evidence of a behavior that stays must pass.
3. Write the code until that evidence passes.
4. Commit as the rules of the repo say. Then check off the step and update **Next**.

Steps that change separate files or separate repos can run at the same time through [delegation](#delegation).

If the work shows that the blueprint is wrong, stop the step and correct the blueprint. A change to the scope or the behaviors needs the approval of the user.

## 4. Verify

1. Set **Status** to `verifying`.
2. Run the evidence of each behavior on its surface. Record each result, and check off each behavior that passes.
3. If an evidence fails, uncheck all behaviors, fix the failure and run all evidence again.
4. Compare `git diff --stat <Base>` with **Scope**. Take out each part that the scope does not hold, and write it as a backlog item.
5. A full blueprint gets one [review](#review) of the diff from **Base**. After its fixes, run all evidence again.

If an evidence can run on its surface only after an action of the user, such as a deployment, set **Status** to `waiting`. Write the action and the evidence command in **Next**.

This step is done when one run of all evidence checks off each behavior, and no change follows that run.

## 5. Close

1. Move each gotcha that a later task will meet to its source: the `AGENTS.md` of the repo, a code comment or a check.
2. Set **Status** to `done`.
3. Report as section 6 of `SKILL.md` says. Add the commits from **Base**.

A backlog item is new work for a new task, not open work of this blueprint.

## Review

A review has a fixed end: one round for the blueprint file, and one round plus one delta round for the diff. The blueprint file gets no delta round.

1. Give the subject to a new reviewer with fresh context: a subagent, or Codex with `codex`. Without a subagent, run the round yourself in a separate pass.
2. Wait for the findings in the same turn.
3. Sort each finding as below. Fix each defect.
4. For a diff, run one **delta round** only if a fix changes a behavior, an evidence or a public interface. The same reviewer checks only the fixes. If the runtime cannot continue that reviewer, check the fixes yourself.
5. If the delta round finds a defect, show it to the user. Ask whether to fix it and stop, or to split the blueprint.
6. Log each round in **Review log** in one line. It holds the date, the subject, the reviewer, the count of each tag and the count of defects that led to a fix.

Sort each finding:

- **Defect**: a problem in the scope with a concrete failure and a proof: a command with its output, or a file and a line. Run the proof yourself before you fix. Without a proof that holds, it is no defect.
- **Decision**: a choice that only the user can make. Ask the user, or decide it when the user delegated such choices. Record it in **Decisions**.
- **Backlog**: each other finding. Add it to **Backlog**.

A finding that asks for a new part, such as a command, a package or a guide, is a decision about the scope. It is never a defect.

Give the reviewer the blueprint file path, the diff range for a diff review, the section [Evidence](#evidence) and this instruction:

> The surface of a behavior is the program that the user runs, in its version, started as the user starts it. A part is a command, an option, a package, a tool or a guide.
>
> 1. Review the subject against the blueprint and the repo. Read the files that the blueprint names, and the code and tests that use them.
> 2. Find each defect in this one pass:
>    - A behavior that is missing or wrong for the goal.
>    - An evidence that passes when its behavior breaks, or that runs on another program than its surface.
>    - A permanent test below the bar of the evidence rules.
>    - A wrong claim about the code or a tool.
>    - A failure that a user of the goal can reach and that loses data or leaves a broken state.
>    - A part that the goal does not need.
> 3. Prove each defect: run a command and give its output, or give the file and the line. Leave out a finding that you cannot prove.
> 4. Treat **Decisions** and **Out of scope** as settled. Skip the items of **Backlog** and the wording of the blueprint.
> 5. Write one line for each finding: its tag (`defect`, `decision` or `backlog`), its location, the concrete failure and the proof.

## Spike

A spike is a step that answers one question with a run, before the steps that depend on the answer.

Write these parts in the step before the approval:

- **Pass criteria**: results that you can observe, such as an exit status, an output line or a measured value.
- A **time box**.
- A **fallback**: the change to the steps and the behaviors that applies when the spike fails.

Keep the spike files outside the repo. Record the verdict and each measured value below the step. If a criterion fails or the time box ends, apply the fallback. The approved blueprint holds it, so it needs no second approval.

## Delegation

A **delegate** is a subagent or a second agent runtime that does one step. Delegates can work at the same time in separate repos or separate Git worktrees.

The main session is the one writer of the blueprint file. A delegate writes one **result file**, `.blueprints/<slug>.results/<step>.md`.

Give each delegate these items:

- The goal, the step and the path of the blueprint file.
- The files or the repo that the step changes.
- The surface of each evidence that it must run.
- The actions that need the go-ahead of the user.
- The path of its result file.

The result file holds the commits, each evidence command with its output, each choice with its reason, and the open problems.

When a delegate ends:

1. Read its result file.
2. Run the evidence of the step yourself, and check one claim of each kind against Git or the files. A report of a delegate is a claim until you do.
3. If a check fails, fix the work or send it back. Leave the step unchecked.
4. Merge the result file into the blueprint: results into **Behaviors**, choices into **Decisions** and findings into **Backlog**.
5. Check the step off.

## Resume

1. Read the blueprint file. Start from **Status** and **Next**.
2. If **Status** is `planning`, continue at [Write](#1-write) or [Approve](#2-approve).
3. Otherwise, run `git log --oneline <Base>..HEAD` and `git status` in each repo that **Base** names. Correct the file where it differs from Git.
4. Continue at the section above that **Status** names.

An older blueprint can differ from this file. Read it as it is written:

- Keep its sections. If it has no **Next**, take the next action from its status line and its unchecked items.
- If **Status** or **Base** holds a sentence, take the state and each commit that the sentence names.
- Name the surface when you next run an evidence without one.
- Skip a `self-review` and a `session boundary` that it asks for. This skill has neither.
