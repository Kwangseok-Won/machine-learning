"""Report the state of a workflow run, for automatic resumption (AUTO_RESUME.md). The run is robotics-next
unless --state names the state file of another run (refs-1202.state.json since 2026-12-02).

Usage:
  python next_status.py [--state FILE]        print one line: the state and what to do
  python next_status.py [--state FILE] --record-launch TASK_ID OUTPUT_FILE [RUN_ID JOURNAL]
                                              add a launch to the state file (and set a new run)
  python next_status.py [--state FILE] --unfinished [MODEL]
                                              the stages without a result, as the object for args.models

States (first word of the line):
  NOT_STARTED   the state file names no run yet
  RUNNING       a file of the run changed within ACTIVE_MINUTES: do nothing
  WAIT          the last launch stopped on a usage limit that has not reset yet: do nothing
  HOLD          the last launch returned RUN_STATE_HELD: it stopped before a wave that its args hold back
                (the state file's "hold" says what releases it)
  DONE          the last launch returned RUN_STATE_COMPLETE
  STUCK         a stage started MAX_ATTEMPTS times without a result, not counting the starts that a usage limit
                cut (the launches' output files name those): do not resume, tell the learner
  RESUME        the last launch ended (or died) and the run is not complete: resume it

The state file (robotics-next.state.json beside this script by default) holds the script, the args file, the run
id, the run's journal and every launch with its task output file. Standard library only.
"""

import json
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = HERE / "robotics-next.state.json"
ACTIVE_MINUTES = 15
MAX_ATTEMPTS = 4
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def reset_time(text: str, now: datetime) -> datetime | None:
    """The time of the last 'resets ...' in the text: 'resets 2:10am (Asia/Seoul)', 'resets 9pm (...)',
    'resets Tue 3am (...)', 'resets Dec 8, 3am (...)'. now is when the run stopped: a time without a date is the
    first such time after it."""
    found = re.findall(r"resets ([^(\"\\]+?) \(", text)
    if not found:
        return None
    raw = found[-1]
    clock = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap]m)", raw, re.IGNORECASE)
    if not clock:
        return None
    hour = int(clock.group(1)) % 12 + (12 if clock.group(3).lower() == "pm" else 0)
    target = now.replace(hour=hour, minute=int(clock.group(2) or 0), second=0, microsecond=0)
    month_day = re.search(r"\b([A-Z][a-z]{2}) (\d{1,2})\b", raw)
    weekday = re.search(r"\b(" + "|".join(DAYS) + r")\b", raw)
    if month_day:
        try:
            target = target.replace(month=datetime.strptime(month_day.group(1), "%b").month,
                                    day=int(month_day.group(2)))
        except ValueError:
            return None
        if target < now - timedelta(days=1):
            target = target.replace(year=target.year + 1)
    elif weekday:
        target += timedelta(days=(DAYS.index(weekday.group(1)) - target.weekday()) % 7)
        if target <= now:
            target += timedelta(days=7)
    else:
        while target <= now:
            target += timedelta(days=1)
    return target


def attempts(journal: Path) -> dict:
    """Per stage label: how often it started and whether it has a result."""
    labels, counts = {}, {}
    try:
        lines = journal.read_text(encoding="utf-8").splitlines()
    except OSError:
        return counts
    for raw in lines:
        try:
            rec = json.loads(raw)
        except ValueError:
            continue
        kind, agent_id = rec.get("type"), rec.get("agentId")
        if kind == "started":
            label = rec.get("label") or (rec.get("opts") or {}).get("label") or "?"
            labels[agent_id] = label
            counts.setdefault(label, {"started": 0, "results": 0})["started"] += 1
        elif kind == "result" and agent_id in labels:
            counts[labels[agent_id]]["results"] += 1
    return counts


LIMIT_CUT = re.compile(r"\[([^\]\s]+)\] failed: You.{0,6}ve hit your")


def limit_cuts(launches: list) -> dict:
    """Per stage label: in how many launches a usage limit ended that stage. Such a start says nothing against the
    stage, so STUCK does not count it."""
    cuts = {}
    for launch in launches:
        try:
            text = Path(launch["output"]).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for label in set(LIMIT_CUT.findall(text)):
            cuts[label] = cuts.get(label, 0) + 1
    return cuts


def newest_change(paths: list) -> float:
    newest = 0.0
    for path in paths:
        if path.is_dir():
            for child in path.iterdir():
                newest = max(newest, child.stat().st_mtime)
        elif path.exists():
            newest = max(newest, path.stat().st_mtime)
    return newest


def status() -> str:
    state = load_state()
    if not state.get("run_id"):
        return "NOT_STARTED: launch the workflow as AUTO_RESUME.md says"
    journal = Path(state["journal"])
    launches = state.get("launches") or []
    output = Path(launches[-1]["output"]) if launches else None
    counts = attempts(journal)
    done = sorted(k for k, v in counts.items() if v["results"])
    summary = f"run {state['run_id']}, {len(done)} of {len(state.get('stages', []))} stages done"
    idle = (time.time() - newest_change([journal.parent] + ([output] if output else []))) / 60
    text = output.read_text(encoding="utf-8", errors="replace") if output and output.exists() else ""
    ended = '"totalTokens"' in text
    if state.get("handed_over"):
        return f"HOLD: {state['handed_over']}; {summary}"
    if not text and state.get("stages") and all(key in done for key in state["stages"]):
        # The scratchpad with the launches' output files is cleaned now and then (seen 2026-12-22); the journal is not.
        return f"DONE: every stage has a result (the launch's output file is gone); {summary}"
    if "RUN_STATE_COMPLETE" in text:
        return f"DONE: {summary}"
    if "RUN_STATE_HELD" in text:
        hold = state.get("hold") or "the run stops before a wave that its args hold back"
        return f"HOLD: {hold}; {summary}"
    if not ended and idle < ACTIVE_MINUTES:
        return f"RUNNING: last change {idle:.0f} min ago; {summary}"
    cuts = limit_cuts(launches)
    stuck = sorted(k for k, v in counts.items()
                   if not v["results"] and v["started"] - cuts.get(k, 0) >= MAX_ATTEMPTS)
    if stuck:
        return (f"STUCK: {', '.join(stuck)} started {MAX_ATTEMPTS} times or more without a result, "
                f"not counting starts that a usage limit cut; {summary}")
    if ended and "hit your" in text:
        now = datetime.now()
        target = reset_time(text, datetime.fromtimestamp(output.stat().st_mtime))
        if target and now < target + timedelta(minutes=3):
            return f"WAIT: the usage limit resets {target:%Y-%m-%d %H:%M}; {summary}"
    why = "the last launch ended" if ended else f"the last launch shows no end and nothing changed for {idle:.0f} min"
    return f"RESUME: {why}; {summary}"


def main() -> None:
    global STATE
    if len(sys.argv) >= 3 and sys.argv[1] == "--state":
        STATE = Path(sys.argv[2]).resolve()
        del sys.argv[1:3]
    if len(sys.argv) >= 2 and sys.argv[1] == "--unfinished":
        # The stages without a result, as the object for args.models (AUTO_RESUME.md, step 3.2).
        state = load_state()
        counts = attempts(Path(state["journal"]))
        model = sys.argv[2] if len(sys.argv) >= 3 else "opus"
        print(json.dumps({k: model for k in state.get("stages", []) if not counts.get(k, {}).get("results")}))
        return
    if len(sys.argv) >= 4 and sys.argv[1] == "--record-launch":
        state = load_state()
        if len(sys.argv) >= 6:
            state["run_id"], state["journal"] = sys.argv[4], sys.argv[5]
        state.setdefault("launches", []).append(
            {"task_id": sys.argv[2], "output": sys.argv[3], "run_id": state.get("run_id"),
             "at": datetime.now().strftime("%Y-%m-%d %H:%M")})
        save_state(state)
        print(f"recorded launch {sys.argv[2]} of run {state.get('run_id')}")
        return
    print(status())


if __name__ == "__main__":
    main()
