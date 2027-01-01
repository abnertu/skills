# Bug

A bug is fixed at its **cause**: the first place where the program does a wrong thing. The error often shows at a later place. A change at that later place hides the bug, and the next input shows it again.

1. **Reproduce.** Write the proof of section 4 of [`SKILL.md`](SKILL.md) from the report: the same surface, the same steps, the same data. Run it and see it fail.
2. If it does not fail, bring it nearer to the report: the version, the order of the steps and the state of an earlier run. Fix only a failure that you saw.
3. If you cannot reach the surface, do as section 4 of `SKILL.md` says. When the user can answer, ask for one run of your command there.
4. **Find the cause.** Follow the wrong value or state back from the error to the place that made it. Read the state with a print, a log or a debugger.
5. Write the cause line of section 4 of `SKILL.md`.
6. **Fix the cause.** Ship only the change that the cause line needs. A change for a cause that you did not see is a backlog line.
7. Search the code for the same fault in other places. Fix the places that the goal covers, and write each other place as a backlog line.
8. **Prove.** Run the proof of step 1 again on the same surface and see it pass. Then run the checks of the repo.
9. Add a regression test when the rules of the repo ask for one. See it fail without the fix.

After two fixes that did not make the proof pass, stop. Write the assumption that both fixes share. Test this assumption with a run before you write a third fix.

The report also gives the cause line.

If the `diagnosing-bugs` skill is installed, it helps with steps 1 to 4 of a hard bug.

When the fix must continue in a later session, write a blueprint as [`blueprint.md`](blueprint.md) describes.
