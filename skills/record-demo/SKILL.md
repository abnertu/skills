---
name: record-demo
description: Record a README GIF or screenshot of real behavior, in a disposable environment and from a clean pushed commit. Append the story to show. Append nothing to plan the story from the repo.
argument-hint: "[story]"
disable-model-invocation: true
---

Record the media that a README shows: a terminal GIF or a screenshot. Three terms hold the work together:

- The recording is **real**. Each visible command runs, and each visible result comes from that run.
- The **recorder** is one entry point in the repo. It makes the media again from a pushed commit.
- The **gates** are checks in the recorder. A gate that fails publishes nothing.

The work has two pushes. The first push holds the recorder. The second push holds the media that the recorder made from the first.

## 1. Plan the story

1. Read the repo's `AGENTS.md`, the README, the entry points and any existing recorder.
2. Read the story from the text after the skill name. If it is empty, propose one behavior that only this project has. If the repo has none to show, propose no media and stop.
3. Write the story as **beats**. A beat is one typed command, the output that must appear and the expected exit status. Leave out a beat that shows only that a command runs, such as `--version`.
4. Show the input of the result, such as the declaration, in a beat before the result.
5. End the story on a proof beat. Examples are a second plan with 0 changes and a probe of a created file.
6. Set a **budget** for each asset: its size in pixels, its longest duration and its largest file size.
7. Choose the [environment](#the-environment) and the recording tool, such as VHS with ffmpeg.

Show the user the beats, the budgets, the environment and the tool. Continue after the user approves.

This step is done when each beat has a command, an expected output and an expected status, and each asset has a budget.

## The environment

Record in a **disposable** environment: a container, a virtual machine, a hosted CI runner, or private directories and namespaces. Private directories fit a program that reads only its own configuration, such as an editor.

- The environment keeps each change inside itself. The host gets no package, no service change and no privileged command.
- Give it a neutral account and hostname, such as `demo`. Then the output needs no redaction.
- Run the real program in it. A fake command, a stub that prints a result and edited output are not real. An external service can get a [stand-in](#a-stand-in).
- An environment can lack a part, as a container lacks a kernel. Keep the output that reports this part off camera.
- State each such limit in the recorder's README. State it in the [caption](#the-caption) too only when its absence misleads the reader.
- Pin the recording tools through the repo's lock file or a fixed revision.

## A stand-in

A stand-in replaces an external service in the environment. Use a stand-in only when all of these are true:

- The service is not the subject of the story, and it cannot run in the environment.
- The stand-in is a real server, and the program speaks the real protocol of the service to it.
- No beat shows an answer of the stand-in as a result of the service. A beat that needs the service stays out of the story.
- The [caption](#the-caption) names the stand-in and the action that does not run. A reader otherwise takes the stand-in for the service.
- The recorder's README states what the stand-in answers.

Example: in gitlab-runnerctl, a local HTTPS server with a real certificate chain stands in for GitLab. The status shows `registration=absent`, and the caption states that no registration runs.

## 2. Spike

Run a spike before you write the recorder. A spike answers each open question of the plan at a low cost.

1. Write the **pass criteria** as results that you can observe. Examples:
   - The tool installs and runs in the environment.
   - The whole story ends with the expected statuses.
   - A wait for screen text matches in a full-screen program.
2. Set a time box.
3. Write the **fallback**: a shorter story, a different environment, a screenshot in place of the GIF, or no media.
4. Run the whole story one time without the recording tool.
5. Record one beat with the recording tool.
6. Measure the run time of each beat, the rows and columns that the output needs, and the size of the trial GIF.
7. Judge the results against the pass criteria. If a criterion fails or the time box ends, take the fallback.

- Keep the spike files outside the repo.
- For a spike on a CI runner, use a temporary branch with a push-triggered copy of the workflow. Delete the branch afterward.
- Record the verdict and the measured values. If a blueprint of the `work` skill is open, record them there.

This step is done when each pass criterion has a result, and the plan holds the story that passed or the fallback.

## 3. Write the recorder

Write the recorder in a language that the repo's rules allow. It does these actions in order:

1. Stop unless `git status --porcelain` is empty and `HEAD` is an ancestor of the remote default branch.
2. Clone the commit into a temporary directory with `git clone --no-hardlinks`. Give the environment this clone, not the worktree.
3. Start the environment and run the hidden setup.
4. Record each tape. Write the full transcript and the exit status of each command to files outside the environment.
5. Remove the environment.
6. Run the gates.
7. Replace the published media only when each gate passes. Replace all files or none.

Give the recorder a rehearsal option. It records a commit that is not pushed into an output directory, and it publishes nothing.

The recorder has these gates:

| Gate | It rejects the recording when |
| --- | --- |
| Clean trees | A checkout inside the environment has an uncommitted change before or after a tape. |
| Statuses | A command ends with a status other than the expected one. |
| Story | The transcript lacks a beat or its expected output, or a plan lists a change line other than the expected ones. |
| Identifiers | The transcript holds one of the patterns below. |
| Budgets | An asset is outside its size in pixels, its duration or its file size. |

The **identifier** gate reads the full transcript with the terminal controls removed. The text output of the recording tool can hold only the last screen. The gate searches for these patterns:

- `-dirty`.
- The home path of the real account, such as `/home/<account>` and `C:\Users\<account>`.
- `<account>@` and `@<hostname>`.
- An email address other than `git@<host>`.
- Each private path or name that the user gives.

The gate follows these rules:

- Read the real account and hostname from the host at run time. Keep them out of the repo.
- Search for a bare account name or hostname only when it is not a public name or a common word.
- Give the gate no exception list. Change the story or the environment when the gate finds a pattern.

Then publish the recorder:

1. Write the recorder's README. It states these facts:
   - The requirements.
   - The command.
   - The hidden setup.
   - The limits of the environment.
   - Each speed factor other than 1.
   - Each [stand-in](#a-stand-in) and what it answers.
2. Probe both refusals in a throwaway clone. With an untracked file, the recorder must fail. With a commit that is not pushed, it must fail.
3. Run the repo's checks.
4. Commit the recorder, the tapes and the fixtures as one unit. Follow the repo's commit rules.
5. Push after the user approves. This is the first push.
6. Verify that CI passes on the pushed commit.

This step is done when both probes fail without a media change, and CI passes on the pushed recorder commit.

## 4. Record and publish

1. Run the recorder from the clean, pushed commit.
2. Extract frames into a temporary directory, such as `ffmpeg -i demo.gif -vf fps=1 frame-%02d.png`.
3. View the first frame, the middle frame, the last frame and the frame of each proof beat yourself, as images.
4. Check each viewed frame against this list:
   - Each colored line has the color that the terminal showed.
   - Each line of a beat is on the screen, and no line is cut off.
   - No frame shows an identifier of the gate or a `-dirty` revision.
5. If a frame fails, fix the recorder, push it and record again. Never edit a frame or the output.
6. Add the media to the README and to each other doc that shows it. Write each caption to the rule of [the caption](#the-caption).
7. Commit the media. Write `Recorded from commit <sha>.` in the commit body, with the commit that the recorder ran from.
8. Push after the user approves. This is the second push.
9. Verify that CI passes, and that the host serves the media at the README's URL.

Keep the recorded commit out of tracked files. The commit body holds it, so the worktree stays clean.

For a screenshot, follow the same steps with these differences:

- Capture a lossless image from the same recording tool, so that the picture matches the GIF.
- Pin the fonts, and confirm that each font name resolves to the pinned file.
- Reduce an image over its budget with a palette tool, such as `pngquant`, before you make it smaller.

This step is done when each gate passed in the published run, you viewed the frames, and the media commit names a pushed commit.

Report the two commits, the CI results, the measured size and duration of each asset, and each fallback that you took.

## The caption

This rule applies to each doc that shows the media, such as the README or a guide.
Show the media without a link to the recorder. The recorder's README states the method and each fact below.
The caption states one of these facts only when its absence misleads the reader:

- A speed factor other than 1.
- A limit of the environment.
- A hidden preparation that makes a visible command faster.
- A [stand-in](#a-stand-in) and the action that does not run. A viewer cannot see that the action is absent, so the caption always states it.

Real speed needs no statement, because a reader expects it.
A sentence that describes what the media shows is content of the doc, and this rule does not limit it.
Example: a reader takes a container for a booted machine. So the Forma caption states that the container has no kernel of its own.

## Pitfalls

- **Palette**: `palettegen` with `stats_mode=diff` counts only pixels that change. With few colors, the colors of static lines turn gray. Use `palettegen=max_colors=256:stats_mode=full` with `paletteuse=dither=none:diff_mode=rectangle`.
- **Font size**: measure the rows and columns in the spike. Choose the font size at which the longest beat fits one screen. If the output is still too long, shorten the fixture.
- **GIF source**: make the GIF from the GIF output of the recording tool. A GIF made from a video is about twice as large, because video noise defeats GIF compression.
- **Scenes**: change the speed of a whole scene only, with one tape for each scene. Multiply the typing delay and each sleep by the same factor. Join the scene GIFs, not MP4 files.
- **Fresh clone**: a worktree can hold untracked agent files, and a private `HOME` hides the global ignore file that covers them. Record from the fresh clone, and run the clean-tree check before you set the private environment.
- **Clone on tmpfs**: `git clone --local` fails across file systems. Use `--no-hardlinks`.
- **Still screens**: run a slow preparation, such as a download, in the hidden setup. State it in the recorder's README. When it makes a visible command faster, state it in the caption too only when its absence misleads the reader.
- **Waits**: wait for the prompt or for screen text after a command with a variable run time. A fixed sleep cuts the output or wastes the budget.
- **Order of tape lines**: the hidden line that enters the environment comes before each visible typed line. Then no visible command runs on the host.
- **User state**: a fresh environment lacks the state of a real user, such as a file history. Seed that state in the hidden setup. Restore the seed before each tape, because the tape before it can change the state. Add a gate that compares the entries and their order with the expected list. Without the gate, missing state gives wrong media and no error. When the program sorts by time, give each entry its own timestamp.
