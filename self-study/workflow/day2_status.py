"""Report which stages of workflow/robotics-day2.js are finished, for automatic resumption.

Prints one line:
  RUNNING <minutes>  a workflow agent wrote to its transcript within the last ACTIVE_MINUTES
  DONE               every stage has its result on disk
  RESUME <json>      the finished stages, to pass to the workflow as args.skip
"""

import json
import time
from pathlib import Path

SP = Path(__file__).resolve().parents[1]
R = SP / "robotics"
G = SP / "guide"
PROJECTS = Path.home() / ".claude" / "projects" / "c--opt-sesac-machine-learning-self-study"
ACTIVE_MINUTES = 20


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def stage_checks() -> dict[str, bool]:
    rp = load(R / "published.json")
    gp = load(G / "published.json")
    day2 = rp.get("day2", {})
    page = R / "day2" / "page"
    return {
        "notes": (R / "day2" / "notes.md").exists() and (R / "day2" / "duckai-review.md").exists(),
        "english": (R / "en" / "README.md").exists(),
        "page": bool(day2.get("url")),
        "runner": (page / "runner.js").exists() and (page / "publish_files.json").exists(),
        "runner_publish": bool(day2.get("runner_published")),
        "solutions": "solutions" in gp,
        "wiki": "wiki" in rp,
        "materials": "materials" in rp,
        "guide": "guide_day2" in rp,
        "review": (R / "review.md").exists(),
    }


def newest_workflow_write() -> float:
    newest = 0.0
    for run_dir in PROJECTS.glob("*/subagents/workflows/wf_*"):
        for f in run_dir.iterdir():
            newest = max(newest, f.stat().st_mtime)
    return newest


def main() -> None:
    age = (time.time() - newest_workflow_write()) / 60
    if age < ACTIVE_MINUTES:
        print(f"RUNNING {age:.0f}")
        return
    checks = stage_checks()
    done = [name for name, ok in checks.items() if ok]
    print("DONE" if len(done) == len(checks) else "RESUME " + json.dumps(done))


if __name__ == "__main__":
    main()
