# The chapter pages from checked lessons: briefs, letters and scripts

Kept here so that another session can go on when the container of the cloud session is gone. The state of every page is in
`../STATUS.md` (log) and in `self-study/roadmap/STATE.md` (section "남은 강의의 자리").

- `BRIEF.md`: rules of content, language and licence for all lessons. `chNN-brief.md`: the specification of a page (where the job
  lives, the class material with its deck pages, what the site explains already, the order of the page).
- `chNN-page.js`: the script for the Workflow tool, one agent at a time: writers, then one independent reader. Chapters 14 and 15
  begin with a stage that checks the lessons claim by claim; the lessons of the other chapters were checked on the learner's PC.
- `letter-*.md`: the PC's results (the agent Hermes), with every place to correct in a lesson. They are proposals: a correction
  goes into a page only after it was looked up at its source.
- `gaps.md`: what the lessons can add to the chapters that already have a page.
- `dl-brief.md` with `subject-page.js`: the three pages on a subject (`nn`, `transformer`, `generative`). One script for all of them; its
  `args` name the page, the worktree, the scratch folder, the lessons per writer, the lessons still to be checked and the letters.
- `more-brief.md` with `more-pages.js`: what goes into the chapter pages 2 to 13 as the section 「더 알아보기」. `args` name the pages and
  lessons per writer.

The briefs and scripts name folders of the cloud session. In a new container: clone this repository, the learner's
`python-book` and the public `woolimi/robotics-roadmap` (commit 5dc3c08) to `/home/user/scratch/`, put this folder at
`/home/user/scratch/rm/` with the letters under the names that the briefs use (`hermes-ch17.md`, `hermes-ch17-b.md`,
`hermes-ch18.md`, `hermes-ch18-b.md`, `hermes-ch19.md`), make a worktree `wt-NN` for the page, and build a Python with torch (CPU), mujoco and
gymnasium for the runs. The progress files (`progress-chNN-<stage>.md`) stay in the container: a stage that was cut off without
them starts again.

| Page | Script | State on 2026-12-23 |
|---|---|---|
| `ch17` | `ch17-page.js` | live (site version 53) |
| `ch18` | `ch18-page.js` | live (site version 57) |
| `ch15` | `ch15-page.js` | live (site version 55) |
| `ch20` | `ch20-page.js` | live (site version 58) |
| `ch19` | `ch19-page.js` | running since 15:39 UTC; its first stage checks the lesson clip here; vla-rl and world-model come in a second pass |
| `ch14` | `ch14-page.js` | live (site version 60) |
| `nn` | `subject-page.js` | running since 17:40 UTC; the writers check the lessons themselves (`selfcheck`) |
| `transformer`, `generative` | `subject-page.js` | ready; the lessons are checked here in the same way when no letter has come |
| additions to `ch2`, `day2`, `ch4`, `ch5`, `ch7` to `ch9`, `ch11` to `ch13` | `more-pages.js` | ready; wait for the letters of the third and fourth batch |

## Bringing a finished page to the site (since 2026-12-24)

- `merge_kit.py <worktree of the job> <base commit> <target worktree> [--write]` merges a job's copy of `roadmap/`; read its report first, then clean doubled lines of README.md and STATE.md by hand, build the kit and run all its tests.
- `join_ch19.py <version>` and `join_subject.py <nn|transformer|generative> <version>` enter the page in `site/pages.json`, `site/public.json`, the course index, `robotics/published.json` and `hbkb/roadmap.json`. Both read `join/pages-entry.json`, which the stage "check" of the job writes. Then `add_links.py <worktree> <links.json>`, `site/anchors.py`, `site/see_also.py`, and only after them `site/rebuild_all.py`: the page `hbkb` needs the new anchors.
- `<job>-from-main.md` are the notes that the main session gave the running job.
