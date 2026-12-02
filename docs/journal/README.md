# Engineering journal

A dated record of each work day: what we tried, what happened, what we learned. It is a **lab notebook**, not a to-do list (tasks live in `docs/progress/weekN.md`) and not a decision record (decisions live in `docs/decisions/`).

## Rules
1. **One file per day:** `docs/journal/YYYY-MM-DD_<what-happened>.md` (ISO date first so files sort by date; then a short name saying what the day was about). Topic explainers: `<topic>-explained_<scope>.md`. Several sessions on one day go into the same file as separate sessions.
2. **Write while working**, not from memory at the end of the week.
3. **Never delete or rewrite old entries.** If something was wrong, add a correction with the date: `> Correction 2026-12-04: ...`.
4. **Record failures too.** A failed attempt with its exact error is useful data.
5. **Enough detail to repeat:** exact commands, versions, commit hashes, parameter values, seeds.
6. **Separate facts from guesses:** label a guess as *Hypothesis* and say how it was tested.
7. **Link, do not copy:** link to logs, bags, plots, PRs, ADRs instead of pasting large output.
8. **Who:** name the author of each session (person or agent).
9. **Weekly summary:** every Friday, add 2–3 sentences at the top of that day's file: progress, biggest problem, next priority.

## Entry template
```markdown
# YYYY-MM-DD

## Summary
One to three sentences: the day's outcome.

## Session N – HH:MM–HH:MM – <author>
**Goal:** what this session tried to achieve.

**Context / environment:** machine, OS, Docker / WSL / ROS / simulator versions, commit, settings that matter.

**Hypothesis (optional):** what we expect, and why.

**Done:**
- Step, with the exact command or file changed.
- Result: numbers, pass/fail, exact error text (short).

**Result:** worked / failed / partial. Evidence: links.

**Learned:** what was surprising or new.

**Problems → fixes:** symptom → cause → fix (copy to `docs/troubleshooting.md` if reusable).

**Decisions:** none, or link to the ADR.

**Next:** concrete next steps.

**Open questions:** things to ask or check.
```

## Sources for this format
- [Nelson Elhage – Lab notebooking for the software engineer](https://blog.nelhage.com/2010/06/lab-notebooking-for-the-software-engineer/)
- [ACM Queue, Kode Vicious – debug log vs lab notebook; record hypothesis, procedure, environment](https://queue.acm.org/detail.cfm?id=3631181)
- [LSU lab notebooks – full dates, time stamps, never remove pages](https://laspace.lsu.edu/laaces/wp-content/uploads/2026/03/01.02-Lab-Notebooks.pdf)
- [Oklahoma State – enough detail to repeat, consistent template](https://info.library.okstate.edu/data/management/notebooks)
- [Purdue ECE 477 – weekly 2–3 sentence summaries](https://engineering.purdue.edu/ece477/Course/Lectures/ToSource/Slides/S-LabNotebooks.pdf)
- [Northeastern CS 4500 – markdown logs in git](https://course.ccs.neu.edu/cs4500sp21/lb.html)
- [Viget – engineering logbook](https://www.viget.com/articles/getting-organized-with-an-engineering-logbook)
