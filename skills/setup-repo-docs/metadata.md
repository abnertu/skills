# Repository metadata

The metadata is what the host shows next to the README: the description, the topics, the license and the archive state.
A metadata edit changes the host directly and makes no commit. Apply each edit after the user approves it.

## Read

| Host | Command |
| --- | --- |
| GitHub | `gh repo view --json description,repositoryTopics,homepageUrl,licenseInfo,isArchived` |
| GitLab | `glab api projects/:fullpath`, then read `description`, `topics` and `archived` |

## Plan

- **Description**: use the one-line description of the README, in the README language. Use the same line in the manifest. Each claim in it has a basis in the survey.
- **Topics**: choose three to eight lowercase words that a user searches for. Examples are the language, the platform and the kind of tool.
- **License**: the license file must match the SPDX `license` field of the manifest.
  - If only the field exists, plan a `LICENSE` file with the text of that license.
  - If only the file exists, plan the field.
  - If both are absent, ask the user. A repo without a license gets no license line and no license badge.
  - Ask the user for the holder line, or copy its form from a repo of the same owner.
- **Replaced repo**: when a different repo replaces this repo, plan a notice and then an archive, in this order:
  1. Commit a notice at the top of the README. It names the replacement and links to it.
  2. Push the commit and verify CI.
  3. Set the description and the topics.
  4. Verify each earlier action. An archived repo rejects pushes and metadata edits.
  5. Archive the repo as the last action.

## Apply

Show the user the old and the new value of each item, and each command.

| Action | GitHub | GitLab |
| --- | --- | --- |
| Description | `gh repo edit --description "<text>"` | `glab repo update --description "<text>"` |
| Topics | `gh repo edit --add-topic <a>,<b> --remove-topic <c>` | `glab api --method PUT projects/:fullpath -f "topics[]=<a>" -f "topics[]=<b>"` |
| Archive | `gh repo archive <owner>/<repo> --yes` | `glab repo update --archive` |

`glab repo archive` downloads a source archive. It does not archive the project.
The GitLab topics command replaces the whole list, so give each topic that stays.

## Verify

1. Read the metadata again. Compare each value with the plan.
2. After the license commit is on the default branch, read the license that the host detects.
   On GitHub, `gh api repos/<owner>/<repo>/license --jq .license.spdx_id` prints the SPDX identifier.
