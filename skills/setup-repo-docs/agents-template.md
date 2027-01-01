# AGENTS.md template

## Use

Apply the blocks below as step 5 of `SKILL.md` says.

- Start a new file with the heading `# AGENTS Instructions`.
- Below the heading, state in one or two sentences what the repo is and who runs it. An agent reads each rule against this purpose.
- Put each block under its `##` section. The `###` title of a block names that section.
- A block can start with a lead: one paragraph above its list. Copy the lead with the list, directly below the `##` heading. No block has one now: a comparison with a small model showed no gain.
- Write the lead of a repo section as the `### Docs` block says.
- Order the sections, and the blocks inside `## CI`, as the blocks stand below.
- Put the repo's own topic sections between `## Secrets` and `## Git`.
- A slot has no fixed rules. Write the repo's facts in it when its `Slot:` line applies. Leave out a slot that does not apply, with its heading.
- Fill a slot from the survey and give each source in the report. A slot needs no confirmation, as a candidate rule does.
- A Validation line names the commands that an agent runs, also when the CI config runs them too.
- Replace `<tag-pattern>` with the repo's tag format.
- In `optimize` mode, keep an existing CI layout that implements the same rule.

A block applies when each of its conditions is true. `always` is always true. The survey settles the other conditions:

| Condition | True when |
| --- | --- |
| `releases` | A release tag or a release or publish job exists. Or the user answers that a release is planned. |
| `ci` | A CI config exists. Or the user answers that one is planned. |
| `github`, `gitlab` | `ci` is true and the host is that one. |
| `secrets` | The repo reads or stores a credential: a token, a password or a private key. |

A release or publish job runs on a tag, creates a release on the host or publishes a package with a version. A job that deploys each push of a branch, such as a site deploy, is none.
A `version` field in a manifest alone does not make `releases` true.

## Blocks

### Scope

Condition: always

```markdown
- Build only the parts that the user named. A part is a command, an option, a package, a tool or a guide.
- Write each part that a review finding or your own idea asks for as a question to the user. Do not build it. A project otherwise grows beyond its purpose.
```

### Ownership

Slot: when the survey found a consumer, or a task that the repo and a dependency can both do. State the owner of each such task, as free text or a table.

### Secrets

Condition: secrets

```markdown
- Never read or print <the kinds of secret that this repo handles>.
- Keep them out of Git, command arguments, logs and error messages.
- Use fake values in tests and fixtures.
```

### Git

Condition: always

```markdown
- Write commits in [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) format.
- Start the type, the scope and the description in lowercase. Keep the case of code identifiers and proper nouns.
- For a non-trivial change, write a commit body that explains why.
- Mark a breaking change with `!` and a `BREAKING CHANGE:` footer.
- Author commits as the user alone. Add no agent trailers or links, such as `Co-Authored-By` or a session URL.
- Commit as the plan progresses.
- Before you push, squash related commits into one commit to keep the history clean.
- Push only after the user approves that push. A push is public and starts pipelines.
```

### Releases

Condition: releases

```markdown
- Version releases with [Semantic Versioning 2.0.0](https://semver.org/).
- Name each release tag with the bare version, such as `1.2.3`. If the repo already uses a tag prefix, such as `v`, keep it.
- When you create a changelog, use [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) format. Keep the format of an existing changelog.
- Release in this order:
  1. Update the version files and the changelog in one commit, such as `chore(release): prepare 1.2.3`.
  2. Push the commit to the default branch.
  3. Wait until the branch pipeline of that commit passes. The tag pipeline runs no checks.
  4. Tag that commit with an annotated tag: `git tag -a 1.2.3 -m "Release 1.2.3" <commit>`. Tag a release candidate as `1.2.3-rc.1`.
  5. Push the tag alone: `git push origin 1.2.3`. The tag pipeline creates the release and publishes any package.
- Push the commit and the tag in separate pushes. Do not use `git push --follow-tags`. One push starts two overlapping pipelines, and a single runner queues the tag pipeline.
```

### Tests

Condition: always

```markdown
- Add a test to the repo only when it guards behavior that no existing test covers.
- The test must fail when that behavior breaks. Weigh this before you add each test. A test that cannot fail hides the break that it claims to guard.
- Run throwaway tests freely to check your work.
- Keep throwaway tests out of the repo unless they meet the bar above.
```

### Validation

Condition: always

```markdown
- Load the `code-quality` skill before you change code.
- Prove a result on the program that the user runs, in its version. A test with another copy can pass while the program of the user fails.
```

### Validation

Slot: when the repo has a check command. Write one line for each kind of change that has its own command set, such as a docs-only change. Name the entry-point command, not the tools that it runs.

### CI

Condition: ci

```markdown
- Keep a CI check only when it catches a concrete failure that no existing check covers.
- Identify that failure before you add or keep the check.
- Apply the test rules to CI checks too.
- Run the repo's entry points against real inputs or isolated fixtures.
- Reject duplicate checks, source-text assertions, copied inventories and checks that only prove that a command or file exists. Such a check adds run time and catches no failure.
- Propagate command failures.
- Count a missing prerequisite or skipped required coverage as a failure. A skipped check otherwise reports success.
- After you change these rules, audit the repo against them.
- Validate changes locally. Then verify the required CI on the pushed commit. The CI environment differs from the local one.
- Set a time limit for each job, such as `timeout-minutes` or `timeout`. A hung job otherwise holds a runner until the host limit.
- Report each uncovered contract and each unavailable check.
```

### CI

Condition: ci

```markdown
- Name CI files in kebab-case by purpose, such as `deploy-production.yml`.
- Keep reserved host filenames, including `.gitlab-ci.yml`.
- Name workflows in Title Case, such as `Deploy Production`.
- Keep the repository name out of workflow names.
- Name the workflow that validates the whole repository by its action alone, such as `Validate`.
- Name job IDs in snake_case, such as `build_image`.
- Preserve proper nouns and code identifiers when applying case.
- Prefer a specific purpose, such as `deploy-production.yml`, over a vague name, such as `production.yml`.
- Omit redundant host or artifact words, as in `github-action-build.yml` and `build-workflow.yml`.
- Name each workflow, job and step by its target and action.
- Keep job display names unique within the repository. Required checks select a job by its name.
- Update dispatch references, dependencies, release gates, required check contexts and badges together when renaming CI artifacts.
```

### CI

Condition: ci, releases

```markdown
- Run the checks in branch and pull request pipelines, never in tag pipelines. A tag pipeline builds and smoke-tests any package, publishes it, and then creates the release. The branch pipeline already checked the tagged commit.
- Start each release job with a check that the tagged commit is on the default branch. A tag can point at a commit that no branch pipeline checked.
- Match release jobs to the tag format of the version, such as `/^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$/`.
- Protect the release tags. Only protected refs can read the release credentials.
- A tag pipeline uses the CI config of the tagged commit. Merge a CI change to the default branch before you tag.
```

### CI

Condition: github

```markdown
- Run the checks in a workflow on `pull_request` and on `push` to branches.
- In a workflow with a `paths` filter, include each local action and each reusable workflow that the workflow uses. A change to one of them then starts the workflow.
- Start each GitHub step name with a verb, such as `Install Dependencies` or `Run Tests`.
```

### CI

Condition: github, releases

```markdown
- Run the release in a separate workflow on `push` of tags that match `<tag-pattern>`. GitHub tag filters are globs, such as `[0-9]+.[0-9]+.[0-9]+` and `[0-9]+.[0-9]+.[0-9]+-*`.
- Check out release jobs with `fetch-depth: 0`, so that the ancestry check sees the default branch.
- Keep release secrets in an environment that allows only the release tags. Protect the tags with a tag ruleset.
```

### CI

Condition: gitlab

```markdown
- Keep the dot prefix on hidden job IDs, and use snake_case after it.
- In a job with `rules: changes`, list each local file that the job uses through `include` or `extends`. A change to one of them then starts the job.
```

### CI

Condition: gitlab, releases

````markdown
- Make each check job extend `.branch_pipeline_only`:
  ```yaml
  .skip_tag_pipeline:
    rules:
      - if: $CI_COMMIT_TAG
        when: never
  .branch_pipeline_only:
    rules:
      - !reference [.skip_tag_pipeline, rules]
      - when: on_success
  ```
- A job's own `rules` replace the inherited `rules`. Start such a job's `rules` with `- !reference [.skip_tag_pipeline, rules]`. Never reference `.branch_pipeline_only` there: its last rule matches before the job's own rules.
- Run release jobs only with `if: $CI_COMMIT_TAG =~ <tag-pattern>`.
- Set `GIT_DEPTH: "0"` in release jobs. A tag pipeline fetches only the tag, so fetch `$CI_DEFAULT_BRANCH` before the ancestry check.
- Protect the release tag pattern. Protected variables reach only protected refs.
````

### Docs

Condition: always

```markdown
- Keep each doc concise and plain. Each sentence must carry information.
- Write only general rules in `AGENTS.md`. A general rule changes how an agent does later, unrelated tasks.
- Record a fact about one place or one failure at its source: a code comment, a test, a commit body, an ADR or an issue.
- Generate a reference for options, commands and an API from the code. Write Markdown by hand only for content that no declaration holds. A hand-copied table goes stale.
- Give the reason of a rule in the same list item, when an agent cannot derive it. The reason decides the cases that the rule does not name.
- Start a section of rules with a lead paragraph only when its rules share one reason or one principle. State it in one to three descriptions.
- Write no instruction in a lead. Write each rule as a list item, one rule for each item.
- A lead must decide a case that no item names. Delete a lead for which you can name no such case.
- State only what a reader can check in the code, a test, a measurement or a source. Describe a planned feature as planned.
- Leave out praise words, such as `powerful` or `seamless`. Use `all`, `each` and `never` in a claim only when the code enforces it.
- Use the word that a developer with English as a second language knows. Explain a term of the project once, at its first use.
- Write English docs in US English. Follow these rules of [ASD-STE100](https://www.asd-ste100.org/), but not its dictionary:
  - Give one instruction in each sentence.
  - Write instructions in the imperative and in the active voice.
  - Use one word for one meaning, and one meaning for one word.
  - An instruction has 20 words or fewer. A description has 25 words or fewer.
- Review each sentence over these limits. Split it if it holds more than one instruction or fact.
- Use a numbered list for three or more instructions in a fixed order, also across sentences.
- Write a set of full-sentence items, or of more than five items, as a bullet list. Otherwise, the set can stay in one sentence, even when the sentence is over the limits.
- Write a non-English doc in two passes:
  1. Write an English draft to these rules.
  2. Translate the draft:
     1. Keep its sentence boundaries and one term for each concept.
     2. Keep commands, paths and code unchanged.
     3. Use the natural word order of the target language.
```
