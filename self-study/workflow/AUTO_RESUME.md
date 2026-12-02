# Automatic resumption of robotics-next (procedure for the main session)

The learner asked on 2026-12-02: "usage 리셋이 되돌아오는대로 중단된 작업을 이어서 진행하며, 매 번 수동으로 지시하지 않아도 자동으로 시도하도록 Schedule". Two things wake the main session for this:

- a durable cron job (CronCreate, every three hours at :23; its prompt starts with `[auto-resume: robotics-next]`), the backstop, which also survives a restart of Claude Code;
- `wait_for_reset.py`, started in the background after every launch. It costs no usage while it waits, and it exits a few minutes after the usage limit that stopped the run has reset (or at once when the run is complete or stopped for another reason). Its exit wakes the session.

When either fires, do this and nothing else. Paths are relative to `C:/opt/sesac/machine-learning-self-study/self-study/`; `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`.

1. Run `$PY -X utf8 workflow/next_status.py`. It prints one line.
2. `RUNNING` or `WAIT`: answer with that line and stop. One exception to `WAIT`: the limit it names belongs to the model the stages ran on. If the session has been switched to another model since (the learner does that; the system notes at the top of a turn name the model), the stages inherit that model and can run now: go on as under `RESUME`. The learner's rule of 2026-12-01 is to work on whichever of Fable 5.2 and Opus 5.5 has usage left, at maximum effort.
3. `RESUME`:
   1. Commit what the stopped launch left, if anything: `git add self-study` (never `tmp/`, `.claude/`, `.vscode/`, a zip or the answer key; the `.gitignore` files keep the rest out), then a short commit message that names the stages done, then `git push`.
   2. Read `workflow/robotics-next.args.json` and `workflow/robotics-next.state.json`. Call Workflow with `scriptPath` = `C:\opt\sesac\machine-learning-self-study\self-study\workflow\robotics-next.js`, `resumeFromRunId` = the state file's `run_id` and `args` = the JSON object of the args file, unchanged (the args feed the prompts: a changed byte makes finished stages run again).
      One exception, `models`: when the last launch's failures say that the weekly limit of the session model ran out (the message names a date, for example "resets Dec 8, 3am"), the learner's rule of 2026-12-01 applies ("Fable 5.2+ Max Ultracode로 작업하다가 usage가 모자라면 Opus 5.5+ Max Ultracode로 교체하여 계속 진행"). Then add `"models"` to the args file: one entry `"<stage key>": "opus"` for every stage that has no result yet (`next_status.py --unfinished` prints that object), and pass the file's object as it is then. Never name a finished stage and never set `model`: either changes finished calls, and the cache misses from the first changed call on. A 5-hour limit names no date: wait for its reset.
   3. If the tool refuses `resumeFromRunId` (it works only in the session that started the run), call it once more without `resumeFromRunId`. Stages that finished find "complete" in their progress files under `workflow/progress/` and return at once.
   4. Record the launch: `$PY -X utf8 workflow/next_status.py --record-launch <task id> <task output file>`; after a launch without `resumeFromRunId`, add `<new run id> <journal path>` (the journal is `journal.jsonl` in the transcript folder the tool names).
   5. Start the waiter in the background (Bash, `run_in_background`): `$PY -X utf8 workflow/wait_for_reset.py "<task output file>"`.
   6. Append one line to the run log in `HANDOFF.md` (time, task id, what is left), commit `HANDOFF.md` and the state file, push. Answer with one line.
4. `DONE`:
   1. Delete the cron job (CronList; the prompt starting with `[auto-resume: robotics-next]`; CronDelete).
   2. Read the report of stage `site:final` in the run's journal (`next_status.py` names the run; the journal is in the state file). Make the edits it asks of `CLAUDE.md` and `HANDOFF.md`.
   3. Sync the drafts of `robotics/team/repo` into the learner's project (`C:/opt/sesac/robo-cleaner`) as before: only files whose project copy still equals the last sync base (scratchpad `team-install-base-6` since the sync of 2026-12-02 14:27; `sync_merged.py` in the scratchpad does it, first without `--apply`), keep the project's line ends, never the learner's own documents (`docs/problem.md`, `docs/requirements.md`) and never the three Python files of the open proposal; commit and push nothing there.
   4. Commit and push this worktree. Tell the learner in Korean what was published (site version, new pages), what they should check in the viewer, and what they have to decide.
5. `STUCK`: do not resume. Delete the cron job, write the line into `HANDOFF.md`, commit and push, and tell the learner in Korean which stage failed four times and where its progress file is.
6. `NOT_STARTED`: tell the learner; do not launch on your own.

If a tool call is refused by a usage limit or by the permission check, the limit is still on: do not retry, answer with one line and stop. The next firing tries again.

## Why the run is built the way it is

The learner also asked for "정확한 결과를 보장하며 낭비하는 토큰이 없을 조건에서 여러 (sub)agent를 병렬 실행". So `robotics-next.js` runs stages in waves of at most four, and only stages with disjoint write scopes share a wave. Everything shared (the site kit, `site/out`, the course index, `published.json`, the shared glossary, every publish) belongs to one serial stage at a time. A wave is awaited as a whole, so agent calls are made in the same order on every run and a resumed run finds its finished calls in the cache. If a stage of a wave returns nothing, the run stops after that wave. A stage that is cut off continues from its progress file. `next_status.py` reports `STUCK` instead of resuming a stage that started four times without a result.
