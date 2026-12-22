"""Check materials.json against user_links.txt and the course folder.

Asserts:
- every URL in materials.json appears in user_links.txt
- every link in user_links.txt appears in some group (first or more)
  (youtu.be/X and youtube.com/watch?v=X count as the same link)
- no URL is listed twice across groups
- no path contains "members"
- every course file exists
- verdict and when values come from the allowed sets
- section sizes and per-document limits from the spec
- learner-facing Korean avoids em dashes, exclamation marks and emoji
"""
import glob
import json
import os
import re
import sys
from urllib.parse import parse_qs, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "C:/opt/sesac2026"
VERDICTS = {"유지", "고침", "미룸"}
WHENS = {"지금", "과정 진도에 맞춰", "나중"}

errors = []


def need(cond, msg):
    if not cond:
        errors.append(msg)


def norm(url):
    """Normalize so youtu.be/X == youtube.com/watch?v=X; keep everything else as written."""
    u = url.strip()
    parts = urlsplit(u)
    host = parts.netloc.lower().removeprefix("www.").removeprefix("m.")
    if host == "youtu.be":
        return "yt:" + parts.path.strip("/")
    if host == "youtube.com" and parts.path == "/watch":
        vid = parse_qs(parts.query).get("v", [""])[0]
        return "yt:" + vid
    return u


data = json.load(open(os.path.join(HERE, "materials.json"), encoding="utf-8"))
raw_links = [ln.strip() for ln in open(os.path.join(HERE, "user_links.txt"), encoding="utf-8") if ln.strip()]
user = {norm(u) for u in raw_links}

# ---- links ----
groups = data["links"]
need(10 <= len(groups) <= 18, f"links: {len(groups)} groups (want 10-18)")
seen = {}
for g in groups:
    need(g["when"] in WHENS, f"link group {g['group']}: bad when {g['when']}")
    need(bool(g.get("why")), f"link group {g['group']}: empty why")
    for item in [g["first"]] + g["more"]:
        n = norm(item["url"])
        need(n in user, f"URL not in user_links.txt: {item['url']}")
        need(n not in seen, f"URL listed twice: {item['url']} ({seen.get(n)} and {g['group']})")
        need(bool(item.get("label")), f"empty label for {item['url']}")
        seen[n] = g["group"]
missing = sorted(u for u in user if u not in seen)
need(not missing, f"user links not in any group: {missing}")

# ---- plan_review ----
pr = data["plan_review"]
need(6 <= len(pr) <= 12, f"plan_review: {len(pr)} entries (want 6-12)")
for e in pr:
    need(e["verdict"] in VERDICTS, f"plan_review {e['topic']}: bad verdict {e['verdict']}")

# ---- course ----
for c in data["course"]:
    path = c["file"] if os.path.isabs(c["file"]) or re.match(r"^[A-Za-z]:", c["file"]) else os.path.join(ROOT, c["file"])
    if c["file"] == "physical AI 강의 261030.pdf":  # in the learner's tmp folder, under a longer name (gen_materials.EXTRA)
        path = next(iter(glob.glob("C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads/*" + c["file"])), "")
    need("members" not in c["file"].lower(), f"course path mentions members: {c['file']}")
    need(os.path.isfile(path), f"course file missing: {path}")
    need(c["when"] in WHENS, f"course {c['file']}: bad when {c['when']}")
    need(2 <= len(c["need"]) <= 4, f"course {c['file']}: need has {len(c['need'])} items")
    need(len(c["errors"]) <= 3, f"course {c['file']}: {len(c['errors'])} errors (max 3)")
    need(isinstance(c["pages"], int) and c["pages"] > 0, f"course {c['file']}: bad pages")

# ---- any path or URL mentioning members ----
blob = json.dumps(data, ensure_ascii=False)
need("sesac2026/members" not in blob and "sesac2026\\\\members" not in blob, "materials.json mentions sesac2026/members")

# ---- copy rules on learner-facing text ----
emoji = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
for bad, name in (("\u2014", "em dash"), ("!", "exclamation mark")):
    need(bad not in blob, f"text contains {name}")
need(not emoji.search(blob), "text contains emoji")
need("아니라" not in blob, "text uses the '아니라' construction")

if errors:
    print("FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(pr)} plan_review, {len(data['course'])} course, {len(groups)} link groups, "
      f"{len(seen)} distinct links ({len(raw_links)} lines in user_links.txt)")
