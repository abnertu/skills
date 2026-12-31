---
name: setup-repo-docs
description: Write a repo's README.md (user-facing) and AGENTS.md (agent-facing), verify the README claims, and set the repository description, topics and license. Append a mode (`rewrite` or `optimize`) and optionally a README language, e.g. `optimize 中文`.
argument-hint: "[rewrite|optimize] [language]"
disable-model-invocation: true
---

Write `README.md` for users and `AGENTS.md` for agents in the current repo. Reconcile the other docs with them. `<skill-dir>` is the directory of this `SKILL.md`.

## 1. Settle the mode and README language

Read the mode and the language from the text after the skill name. If a value is missing and this step gives no default, ask for it in one question and wait.

- **Mode** applies when a `README.md` or `AGENTS.md` exists. If neither exists, write both fresh and skip the mode.
  - `rewrite` (`重寫`): this skill is authoritative. Its structure and rules replace the existing docs. The existing docs still supply facts.
  - `optimize` (`優化`): the repo is authoritative. Keep what is still accurate and merge it into the new structure. If a repo convention conflicts with the template, keep the repo's convention. List the conflict for the user. A line on the subject of a template rule that adds nothing specific to the repo comes from an older template. Update it to the template.
  - Some rules need judgment: which sections to split, which docs need pointers, how complete a list is and which badges to show. If the existing docs already made such a call, keep it in both modes.
- **Language** sets the README language (`中文`, `English`, `日本語`, ...). If no language is given, use the language of the existing `README.md`. Match the script of the keyword: `中文` is Traditional Chinese and `中文简体` is Simplified Chinese. Write `AGENTS.md` in English always.

## 2. Survey the repo

1. Read the package manifest, such as `package.json`, `pyproject.toml` or `Cargo.toml`. Lockfiles and CI files are not manifests.
2. Read the existing docs, the CI config and the entry points.
3. Read the repository metadata as [`metadata.md`](metadata.md) describes.
4. Note each image and recording in the README, and whether it shows the current behavior.
5. Collect what the project is, how to install it and how to use it.
   Note the basis of each claim that the docs make: code, a test, a measurement or a source.
6. Collect the secrets that the repo reads or stores, and the commands that validate each kind of change.

Identify the host from `git remote get-url origin`. It is GitHub or GitLab, either gitlab.com or a self-hosted instance. A `.gitlab-ci.yml` also signals GitLab. Note the owner or namespace, the project name and the default branch. GitLab namespaces can contain subgroups. If there is no remote, or the host is neither, ask the user.

Settle each condition of [`agents-template.md`](agents-template.md) from the files, as its table says. Record the source of each value: a file, a tag or the remote URL. Ask about each of `releases` and `ci` that the files leave false. Ask in one question, only in these cases:

- The repo has no docs yet.
- Its docs name a release or a CI that does not exist yet.

Dig for `AGENTS.md` facts: unwritten conventions, gotchas and the reasons behind choices. Look in these places:

- Git history: reverts, repeated fixes to one spot and commit bodies that explain a choice.
- Code signals:
  - `HACK`
  - `FIXME`
  - Comments that say "must" or "never".
  - `scripts/`
  - `.env.example`
  - Unusual CI steps.
- The existing docs.

Sort each other project that the docs or the code name into one relation:

- A **dependency**: this repo needs it, or integrates with it as an option.
- A **consumer**: it uses this repo, and this repo does not need it.

When this repo combines dependencies, find each task that two layers can both do. Examples are starting a process, writing a file and setting an environment variable. Note which layer does each task now.

Keep only **general rules** as candidates. A general rule changes how an agent does later, unrelated tasks. A fact about one place or one failure is a **record**. Propose a home at its source for each record:

- A comment at the code that it explains.
- A test that guards the fixed failure, and a commit body that gives the cause.
- An ADR or a doc under `docs/` for a decision.
- An issue for an open problem.

Show the candidates to the user with their sources. Ask which candidates hold and what else is unwritten. Only confirmed general rules go into `AGENTS.md`.

This step is done when all of these are true:

- You can state the project's purpose in one sentence.
- You can name the install and usage commands from the files. Ask the user for what the files do not settle, as in a new repo.
- You can name the host, the namespace, the project and the default branch.
- Each condition of the template has a value and a source.
- Each candidate fact has a source: a `file:line`, a commit or the user.
- Each named project has a relation.
- You know the current description, topics and license of the repo.

## 3. Plan the other docs

Sort each other doc into one kind and plan its action:

| Kind | Examples | Action |
| --- | --- | --- |
| Agent instructions that tools load for this repo | `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md` | Merge them into `AGENTS.md`. Reduce `CLAUDE.md` to the single line `@AGENTS.md`. Propose to delete the others. |
| User docs that overlap the README | `docs/installation.md`, `docs/usage.md` | Keep the short form in the README and link to the doc. |
| Contributor docs that overlap `AGENTS.md` | `CONTRIBUTING.md`, `docs/development.md` | Put each shared rule in one of the two files. Link to it from the other. |
| All other docs | `CHANGELOG.md`, `SECURITY.md`, ADRs, API docs, files that the repo installs elsewhere | Keep their content. Note the problems you find, such as stale commands or contradictions, for the report. |

Everyday readers skip some sections completely. Move such a section from the README or `AGENTS.md` to `docs/` and leave a one-line link.

Rewrite the wording of each other doc to the writing rules in the `## Docs` block of [`agents-template.md`](agents-template.md). Change only the wording and the list format, not the facts or the rules. Keep these parts unchanged:

- Headings, because links point to their anchors.
- Code blocks, and text that tests or tools read.
- Measured data and release history.
- Generated files, such as a changelog that a tool builds from commits.

Plan the description, the topics, the license and the archive of a replaced repo with [`metadata.md`](metadata.md).

This step is done when each doc has a kind and a planned action, and each metadata item has a planned value.

## 4. Draft `README.md`

Write for a reader who decides whether to use the project, and then uses it:

1. Title and one-line description.
2. Badges. Build them with [`badges.md`](badges.md).
3. Install. List the requirements that users install separately. Base system utilities are not requirements.
4. Usage: the shortest real example that works.

- Write each README shell command without a shell prompt sign, such as `$`.
- Keep `$` when it is part of the command or invocation, such as `$setup-repo-docs` or `$HOME`.
- Show command output, if any, in a separate code block.

Add a section only when users need it, such as configuration or supported platforms. Put the contributor workflow in `AGENTS.md`.

- When the repo generates a reference, link to it. A copied table goes stale. When it has no generator, propose the `code-quality` skill in the report.
- Add a license line only when a license file exists.
- Leave the media to the `record-demo` skill. Keep an existing image or recording that still shows the current behavior.
- If the README needs a new or a replaced recording, tell the user to run `record-demo`.

Name a project only from the side that depends on it:

- Name each dependency. Remove each mention of a consumer.
- State the contract of this repo instead: what it does, and what it leaves to the projects that use it.
- When this repo combines dependencies, add a section that gives one owner to each shared task. Then no two layers do the same task.

For a non-English README:

1. Write the English draft.
2. Translate it as the `## Docs` block of [`agents-template.md`](agents-template.md) describes.
3. Write only the translation to the repo.

Write each claim of the description and the README from its basis in the survey:

- Leave out a claim without a basis. Leave out praise words.
- Describe a planned feature as planned, in a place apart from the features that exist.
- Explain a term of the project at its first use, in common words.

This step is done when each command, each path and each claim in the draft comes from the survey.

## 5. Draft `AGENTS.md`

Start from the blocks in [`agents-template.md`](agents-template.md). Apply each block whose conditions are all true. In `optimize` mode, a conflicting repo convention replaces the template rule.

Compare an existing `AGENTS.md` with the template through the checker, not by a read against the template:

```sh
python3 <skill-dir>/scripts/check-template.py --with <conditions> AGENTS.md
```

`<conditions>` lists each true condition other than `always`. The checker lists each applicable rule that the file lacks or words differently after its first sentence. It also lists each rule that the file holds from a block whose condition is false. It lists the lead of a block in the same way, and each lead of the file over three sentences.

Bring the copied rules of an existing `AGENTS.md` to the template with the sync script, not by hand:

```sh
python3 <skill-dir>/scripts/sync-template.py --with <conditions> AGENTS.md
```

1. Read its list and its diff. It writes nothing without `--write`.
2. For a file without the record `.agents-template.json`, add `--base <older template>`. Take that file from the Git history of this skill.
3. Run it with `--write`. It never writes a rule that the repo changed or left out. It lists that rule.
4. Decide each listed rule with the user. Then run it with `--record`, which stores the rest as exceptions of the repo.
5. Commit `.agents-template.json` with `AGENTS.md`. A later run needs no option and prints nothing while the template is unchanged.

- Give each rule that a repo convention replaces an entry in the conflict list, with the repo line.
- In `optimize` mode, remove each line of a block whose condition is false. Keep such a line when it adds something specific to the repo, and name it in the conflict list. The checker misses a line whose first sentence differs, so also read the file once by subject.
- Keep the heading of such a section while a repo line stays under it. Remove the heading with its last line.
- Name each block that you left out, with its condition, in the report. The user then runs this skill again when the condition becomes true.
- Add the confirmed repo facts that an agent cannot find by looking.
- When the survey has the reason of a confirmed repo rule, write the reason in the same list item.
- Join an item that holds only the reason of the item above it to that item.
- Write a lead for a repo section as the `## Docs` block of the template says. For each lead, note one case that it decides and that no item names. A section without such a case gets no lead.
- Move a reason that two or more items of a section repeat into its lead. Keep the reason of one item in that item.
- Write no lead for a section with fewer than three rules, and none that only names the topic.
- A lead adds no rule and removes none. In `optimize` mode, list each item whose words you changed for a lead in the conflict list.
- Leave out a line that only restates the manifest, the config or the directory layout. Keep a line that adds a reason, an intent or a prohibition. In `rewrite` mode, apply this rule to the existing lines too.
- Move each existing record to its source, in both modes. List each move in the report.
- Below the title, state what the repo is and who runs it, in one or two sentences.
- Fill the slots of the template. In `## Ownership`, state what the repo leaves to the projects that use it, or which dependency owns each shared task.
- Put a fact about Git, releases, tests or CI in that section. Group the other facts under `##` headings by topic. Existing lines and sections keep their place, except for the moves that this step names. A line that a slot holds moves into that slot. A line that an answer of the user makes false gets the corrected fact. Change only its false part. List each repo line that you move or correct in the conflict list.
- Under `## Docs`, give one pointer to each doc that an agent needs, other than `README.md`. A directory of similar guides gets one pointer. Example: `Read docs/architecture.md before you change module boundaries.` Move such pointers to `## Docs` from other parts of the file.
- Put the sources in your report to the user, not in the file.

This step is done when the checker, run on the draft, lists only the rules that the conflict list names. Each added fact must be confirmed.

## 6. Review

1. Run `python3 <skill-dir>/scripts/check-sentences.py FILE...` on each English doc that you drafted or rewrote. For a translated doc, check its English draft in a temporary file outside the repo. The script lists the sentences over 20 words. It also lists praise words and rare words that have a common one.

2. Read the drafts again and check these points:

   - Each sentence carries information.
   - Each sentence in the script output is a description of 25 words or fewer, or a set of five or fewer items. Split the others.
   - Each word in the script output is replaced, or it is the name of a thing.
   - Each claim has a basis in the survey. No claim states more than its basis shows.
   - Each rare word is a term of the project with one meaning in the code, explained at its first use. A common term of computing needs no explanation. Replace a rare word that is only a habit with the common word.
   - Each draft obeys the other writing rules in the `## Docs` block of the template.
   - README commands, invocations and output follow the formatting rules in step 4.
   - A prohibition that only repeats the positive instruction before it is deleted. A prohibition stays when it names a case or an item that the instruction does not name.
   - The README is in the settled language. A translation reads naturally and uses one term for each concept.
   - The checker, run on the `AGENTS.md` draft, lists only the rules that the conflict list names.
   - `AGENTS.md` holds no record.
   - Each lead of `AGENTS.md` holds no instruction, and you can name the case that it decides. The checker lists no `long lead`.
   - The doc pointers are under `## Docs`.
   - Each action from step 3 is done.
   - The docs name no consumer, and each shared task has one owner.

3. Verify each README claim against the repo:

   - Run each README command in a temporary directory, from a new clone.
   - Run a command that changes the system in a disposable environment, such as a container.
   - Compare each inventory and each table with the code that defines it.
   - Compare each default value, name and path with its source.
   - Fix each false claim. List each claim that you could not verify for the report.

4. Verify each badge as [`badges.md`](badges.md) describes.

## 7. Write and commit

In `rewrite` mode, or when no docs exist, write the docs directly. In `optimize` mode, show the diff and the listed conflicts. Write after the user approves.

To create, move or delete any other file, get approval in each mode. List each file with its reason.

After a move, merge or deletion, search the repo for links to the old paths and anchors. Fix those links.

When a heading moves or goes, its anchor dies in other repos too:

1. Search each consumer repo from the survey for links to the old anchor, such as `<repo>#<anchor>`.
2. Report each link that you find. A link check inside one repo cannot see it.
3. Fix a link in a consumer repo only after the user approves, and by that repo's rules.

Then check, commit and publish the changes:

1. Run `git diff --check`.
2. Run the checks that the repo's `AGENTS.md` prescribes for doc changes. If it names none, run its general validation.
3. Fix the failures.
4. Commit the license file and the manifest's license field in one commit.
5. Commit the docs in a second commit, with a Conventional Commits `docs:` message.
6. In `optimize` mode, the repo's own commit convention replaces these messages.
7. Push only after the user approves.
8. Apply the metadata edits after the user approves them, as [`metadata.md`](metadata.md) describes. Then verify them.

Report the settled conditions with their sources and the blocks that step 5 left out. Report the case that each lead decides, and the basis of each claim in the description. Report the commits, the metadata results, the badge results, the fact sources and the problems that you noted in the other docs. List each claim that you could not verify and each dead link in a consumer repo. List each consumer mention that you removed. The user can then document the boundary in that consumer's repo.
