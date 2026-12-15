"""Wait for a workflow run to end; if its agents hit a usage limit, sleep until the reset, then exit.

Run it in the background from the Claude session with the run's task output file as the argument.
Its exit wakes the session, which then resumes the workflow (AUTO_RESUME.md; next_status.py).
Waiting costs no usage. Prints one line at the end:
  DONE                 the run returned RUN_STATE_COMPLETE (robotics-next.js and later scripts)
  RESET_PASSED <time>  the last limit named in the output has reset (time includes a 3-minute margin)
  NO_LIMIT             the run ended without a usage-limit error
"""

import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

MARGIN = timedelta(minutes=3)
FALLBACK = timedelta(minutes=60)
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def reset_time(text: str, now: datetime) -> datetime | None:
    """Parse 'resets 2:10am (Asia/Seoul)', 'resets 9pm (...)', 'resets Tue 3am (...)', 'resets Nov 24, 3am (...)'."""
    found = re.findall(r"resets ([^(\"\\]+?) \(", text)
    if not found:
        return None
    raw = found[-1]  # the last limit message is the one that stopped the run
    clock = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap]m)", raw, re.IGNORECASE)
    if not clock:
        return None
    hour = int(clock.group(1)) % 12 + (12 if clock.group(3).lower() == "pm" else 0)
    target = now.replace(hour=hour, minute=int(clock.group(2) or 0), second=0, microsecond=0)
    month_day = re.search(r"\b([A-Z][a-z]{2}) (\d{1,2})\b", raw)
    weekday = re.search(r"\b(" + "|".join(DAYS) + r")\b", raw)
    if month_day:
        try:
            month = datetime.strptime(month_day.group(1), "%b").month
            target = target.replace(month=month, day=int(month_day.group(2)))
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


def main() -> None:
    output = Path(sys.argv[1])
    while True:
        text = output.read_text(encoding="utf-8", errors="replace") if output.exists() else ""
        if '"totalTokens"' in text:
            break
        time.sleep(30)
    # Since 2026-12-02 (robotics-next.js) a run says itself whether it is complete; an earlier stage's limit message
    # in the same output does not matter then.
    if "RUN_STATE_COMPLETE" in text:
        print("DONE: the run is complete. Follow self-study/workflow/AUTO_RESUME.md (state DONE).")
        return
    if "hit your" not in text:
        print("NO_LIMIT: the run stopped without a usage limit. Follow self-study/workflow/AUTO_RESUME.md.")
        return
    now = datetime.now()
    target = (reset_time(text, now) or now + FALLBACK) + MARGIN
    while datetime.now() < target:
        time.sleep(min(300.0, max(1.0, (target - datetime.now()).total_seconds())))
    print(f"RESET_PASSED {target:%Y-%m-%d %H:%M}: follow self-study/workflow/AUTO_RESUME.md to resume the run.")


if __name__ == "__main__":
    main()
