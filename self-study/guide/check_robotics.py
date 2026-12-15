"""Check robotics.json on its own: shapes, allowed values, files on disk, links and copy rules.

Asserts:
- three course chapters (day 1: chapters 1 and 2, day 2: chapter 3 up to 3.10); every folder, practice file and module they name exists in C:/opt/sesac/robotics
- the practice-file span and counts in "files" match the folder
- 21 book rows numbered 1..21 whose titles equal the cached manuscript headings (web/vol3), when cached;
  the rows marked as taught are the chapters with a class date in robotics/course-index/data.json (1 to 11),
  each with its first class date
- every lecture folder named exists in C:/opt/sesac/robotics_python, none is listed twice,
  and listed + later folders together are exactly the repository's folders
- python-file counts per listed folder match the disk
- when values come from the allowed set; every URL is in user_links.txt or is the book link the page already uses
- course progress: the lead states the start, the last class day of the course index (2026-12-02), chapters 1 to 11
  with chapter 11 up to session 12 (page 36 of the deck, the learner's record of that day), and that session 13 and
  chapter 12 have no class record; the class summary in the course repository covers the days up to 2026-11-26;
  the chapter-3 card follows the day-2 slides and the summary
- study pages: every link is the site's main page or its deep link to a page of the site (site/pages.json), never the
  answer key; the chapter rows (1 to 12) carry the course index dates and the lab-block counts of the built site pages
- learner-facing Korean avoids em dashes, exclamation marks, emoji and the "아니라" construction
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROB = "C:/opt/sesac/robotics"
LEC = "C:/opt/sesac/robotics_python"
VOL3 = os.path.join(HERE, "web", "vol3")
WHENS = ["지금", "과정 진도에 맞춰", "나중"]
BOOK_URL = "https://github.com/playideas/python-book/tree/main/manuscript-vol3/chapters"

errors = []


def need(cond, msg):
    if not cond:
        errors.append(msg)


data = json.load(open(os.path.join(HERE, "robotics.json"), encoding="utf-8"))
user_links = {ln.strip() for ln in open(os.path.join(HERE, "user_links.txt"), encoding="utf-8") if ln.strip()}

need(re.fullmatch(r"\d{4}-\d\d-\d\d", data["asof"]) and re.fullmatch(r"\d{4}-\d\d-\d\d", data["start"]), "bad dates")
need(data["start"] in data["lead"][0], "lead does not state the start date")

# ---- course ----
course = data["course"]
need(course["repo"] == ROB, "course repo path changed")
for rel in (course["handout"], course["slides"], course["slides2"]):
    need(os.path.isfile(os.path.join(ROB, rel)), f"missing course file {rel}")
handout = open(os.path.join(ROB, course["handout"]), encoding="utf-8").read()
need(len(course["chapters"]) == 3, "expected three course chapters")
need([(c["n"], c["day"]) for c in course["chapters"]] == [(1, 1), (2, 1), (3, 2)], "course chapters and days changed")
pdftotext = shutil.which("pdftotext")
need(bool(pdftotext), "pdftotext not found")
slides2 = subprocess.run([pdftotext, "-enc", "UTF-8", os.path.join(ROB, course["slides2"]), "-"], capture_output=True,
                         timeout=120).stdout.decode("utf-8", "replace").replace("\r\n", "\n") if pdftotext else ""
need("8차시 · 3.8 관절이 남을 때: 여유 자유도 · 예제 v3c03/b22_redundant.py" in slides2, "day-2 slides lost the 3.8 / b22 header")
need("6~10차시 · 책 3장 기구학, 4장 MuJoCo 입문" in slides2, "day-2 slide cover changed")
need("책 범위 3장 들어가며 ~ 3.3 3.4 ~ 3.6 3.7 ~ 3.11 4장 들어가며 ~ 4.4 4.5 ~ 4.11" in slides2, "day-2 timetable changed")
cidx = json.load(open(os.path.join(HERE, "..", "robotics", "course-index", "data.json"), encoding="utf-8"))
summary = open(os.path.join(ROB, "docs", cidx["summary_file"]), encoding="utf-8").read()
# indexed: every chapter of the course index. taught: those whose "dates" text starts with a class date.
indexed = {c["number"]: c for c in cidx["chapters"]}
CLASS_DATE = r"\d\d?/\d\d?"
taught = {n: c for n, c in indexed.items() if re.match(CLASS_DATE, c["dates"])}
last_day = cidx["days"][-1]["date"]
need(sorted(indexed) == list(range(1, 13))
     and [indexed[n]["course"] for n in sorted(indexed)] == ["basics"] * 7 + ["estimation"] * 5,
     "the course index no longer has chapters 1 to 7 in 로봇 기초 and 8 to 12 in 로봇 추정과 제어")
need(sorted(taught) == list(range(1, 12)), "the chapters with a class date are no longer 1 to 11")
need(last_day == cidx["today"] == "2026-12-02" and "26일(목)까지 확인된 수업 진도입니다." in summary, "the last class day changed")
last_slots = cidx["days"][-1]["slots"]
last_ref = last_slots[0]["refs"][0] if len(last_slots) == 1 and len(last_slots[0].get("refs", [])) == 1 else {}
need(last_ref.get("deck") == "slampid" and last_ref.get("until") == 36 and [c["n"] for c in last_ref.get("chips", [])] == [11, 12],
     "the record of the last class day is no longer sessions 11 and 12 up to page 36")
lead0 = data["lead"][0]
need(all(x in lead0 for x in (f"{last_day}(수)까지", "로봇 기초 과정에서 3권 1장부터 7장까지", "로봇 추정과 제어 과정에서 8장",
                              "11장 SLAM 입문까지 나갔습니다", "11장은 12차시(교안 36쪽)까지 배웠습니다",
                              "11장의 13차시와 12장 PID 제어는 수업 기록이 아직 없습니다")),
     "lead does not state the progress up to the last class day")
team_days = [d["date"] for d in cidx["days"]
             if any(s["when"] == "오후" and "team" in s.get("courses", []) for s in d["slots"])]
need("**팀프로젝트 1일차.**" in summary and team_days[:1] == ["2026-11-23"] and team_days[-1:] == ["2026-11-30"] and len(team_days) == 5
     and "수업 색인에 팀프로젝트가 적힌 오후는 11/23부터 11/30까지 다섯 번입니다" in lead0, "lead does not state the team-project afternoons")
n_must = 0
for c in course["chapters"]:
    d = os.path.join(ROB, c["dir"])
    need(os.path.isdir(d), f"missing folder {c['dir']}")
    names = sorted(f for f in os.listdir(d) if f.endswith(".py"))
    drills = [f for f in names if re.match(r"b\d\d_", f)]
    mods = [f for f in names if f not in drills]
    need(c["modules"] == mods, f"chapter {c['n']}: modules differ from disk")
    want = f"{drills[0][:3]}~{drills[-1][:3]} 실습 {len(drills)}개, 공용 모듈 {len(mods)}개"
    need(c["files"] == want, f"chapter {c['n']}: files text {c['files']!r} != {want!r}")
    need(2 <= len(c["need"]) <= 4, f"chapter {c['n']}: need has {len(c['need'])} items")
    need(len(c["topics"]) >= 5, f"chapter {c['n']}: too few topics")
    for m in c["must"]:
        need(m["file"] in drills, f"chapter {c['n']}: {m['file']} is not a practice file")
        if c["day"] == 1:
            n_must += 1
            need(m["file"] in handout, f"chapter {c['n']}: {m['file']} is not in the handout")
            need(not m["opt"] or m["opt"] in handout, f"chapter {c['n']}: option {m['opt']} is not in the handout")
        else:
            need(re.search(rf"\d차시 · 3\.\d+ [^\n]* · 예제 v3c03/(?:[^\n]*, )?{re.escape(m['file'])}", slides2) is not None,
                 f"chapter {c['n']}: {m['file']} has no example header in the day-2 slides")
    for k in ("title", "fit", "tip", "check"):
        need(bool(c.get(k)), f"chapter {c['n']}: empty {k}")
need(n_must == 5, f"expected the five required practices of day 1, found {n_must}")

c3 = course["chapters"][2]
need("**2일차 교안 마무리" in summary and "11/17 오후에 2일차 교안을 마무리했습니다" in c3["tip"]
     and "3.1절부터 3.10절까지" in c3["tip"], "chapter 3 tip does not follow the summary")
b13v = open(os.path.join(ROB, c3["dir"], "b13_velocity.py"), encoding="utf-8").read()
need("간격 = 0.001" in b13v and "# 1hz" in b13v and "'# 1hz'" in c3["check"] and "1kHz" in c3["check"], "chapter 3 check no longer matches b13_velocity.py")

# ---- study pages in the site ----
st = data["study"]
rpub = json.load(open(os.path.join(HERE, "..", "robotics", "published.json"), encoding="utf-8"))
gpub = json.load(open(os.path.join(HERE, "published.json"), encoding="utf-8"))
spages = json.load(open(os.path.join(HERE, "..", "site", "pages.json"), encoding="utf-8"))
site_url = spages["site"]["url"]
pk = {p["key"]: p for p in spages["pages"]}
need(st["site"] == {"title": spages["site"]["title"], "url": site_url} and site_url == rpub["index"]["url"],
     "study site differs from site/pages.json or robotics/published.json")
need(pk["guide"].get("separate") and pk["guide"]["url"] == gpub["guide_url"], "site/pages.json no longer keeps the guide separate")


def site_key(url):
    """The site page a study link opens: '' for the main page, else the key after '#'; None for any other url."""
    if url == site_url:
        return spages["site"]["main"]
    if url.startswith(site_url + "#"):
        return url[len(site_url) + 1:]
    return None


study_links = [x for r in st["rows"] for x in r["links"]] + st["pages"]
for x in study_links:
    k = site_key(x["url"])
    page = pk.get(k) if k else None
    need(page is not None and page.get("joined") and page.get("site_path") and not page.get("separate")
         and not page.get("link_only"), f"study link is not a page of the site: {x['url']}")
    need(page is not None and x["label"] == (page.get("panel") or page["title"]), f"study link label differs: {x['label']}")
need([site_key(x["url"]) for x in st["pages"]]
     == ["index", "day2", "ch4", "ch5", "ch6", "ch7", "ch8", "ch9", "ch10", "depth", "ch11", "ch12",
         "team", "wiki", "materials", "linalg", "labcopy"],
     "study pages are not the main page, the chapter pages, the team-project page, the three reference pages and the lab copy")
need(all(x["what"] == pk[site_key(x["url"])]["summary"] for x in st["pages"]), "study page notes differ from the site's page list")
need([r["n"] for r in st["rows"]] == list(range(1, 13)), "study rows are not chapters 1 to 12")
for r in st["rows"]:
    c = indexed[r["n"]]
    need(r["dates"] == c["dates"], f"chapter {r['n']}: dates differ from the course index")
    need([site_key(x["url"]) for x in r["links"]] == [k for k in c["study"] if k != "guide"],
         f"chapter {r['n']}: study links differ from the course index")
    key = {3: "day2", 4: "ch4", 5: "ch5", 6: "ch6", 7: "ch7"}.get(r["n"])
    if key:
        built = open(os.path.join(HERE, "..", "site", "out", pk[key]["site_path"]), encoding="utf-8").read()
        need((r["blocks"], r["examples"]) == (built.count('<div class="lab-block'), built.count('class="lab-item"'))
             and r["blocks"] > 0, f"chapter {r['n']}: lab counts differ from the site page")
    else:
        need(r["blocks"] == r["examples"] == 0, f"chapter {r['n']}: has lab counts but no chapter page with lab blocks")
        later = {8: "ch8", 9: "ch9", 10: "ch10", 11: "ch11", 12: "ch12"}.get(r["n"])
        if later:
            built = open(os.path.join(HERE, "..", "site", "out", pk[later]["site_path"]), encoding="utf-8").read()
            need(built.count('<div class="lab-block') == 0, f"chapter {r['n']}: the site page has lab blocks the row does not count")
    need(r["card"] == (r["n"] in (1, 2, 3)), f"chapter {r['n']}: card flag wrong")
blob_all = json.dumps(data)
need(gpub.get("solutions", "@@") not in blob_all and "solutions" not in blob_all, "the guide links or names the answer-key page")
en = os.path.join(HERE, "..", "robotics", "en")
need(st["en"] == "self-study/robotics/en" and os.path.isfile(os.path.join(en, "03-kinematics", "b22_redundant.py")), "English code folder missing")
en_dirs = sorted(d for d in os.listdir(en) if re.match(r"\d\d-", d))
need(en_dirs == ["02-frames-rotations", "03-kinematics", "04-mujoco-basics", "05-ros2-basics", "06-urdf", "07-hardware",
                 "08-kalman", "09-robot-vision", "10-human-pose", "11-slam", "12-pid"]
     and "3장부터 12장까지는 장마다 폴더" in st["en_note"], "English code folders differ from the note")
need("8장부터 12장까지의 자습 페이지에는 아직 블록이 없습니다" in st["lab"], "the lab sentence does not say which chapter pages lack blocks")
need("http" not in st["en_note"], "the English code folder must not get a web link")

# ---- book ----
rows = data["book"]["rows"]
need([r["n"] for r in rows] == list(range(1, 22)), "book rows are not numbered 1..21")
need([(r["n"], r["first_day"]) for r in rows if r["taught"]]
     == [(n, re.match(CLASS_DATE, taught[n]["dates"]).group(0)) for n in sorted(taught)],
     "the rows marked as taught are not the chapters with a class date, each with its first class date")
need(all(r["first_day"] == "" for r in rows if not r["taught"]), "an untaught row has a class date")
if os.path.isdir(VOL3):
    t3 = open(os.path.join(VOL3, "03-kinematics.md"), encoding="utf-8").read()
    heads3 = [m.group(1).strip() for m in re.finditer(r"^## 3\.(?:[1-9]|10) (.+)$", t3, re.M)]
    need(c3["topics"] == heads3, "chapter 3 topics differ from sections 3.1 to 3.10 of the manuscript")
if os.path.isdir(VOL3):
    files = sorted(f for f in os.listdir(VOL3) if f.endswith(".md"))
    need(len(files) == 21, f"cached manuscript has {len(files)} chapters")
    for r, f in zip(rows, files):
        text = open(os.path.join(VOL3, f), encoding="utf-8").read()
        m = re.search(r"^# Chapter (\d+)\. (.+)$", text, re.M)
        need(bool(m) and int(m.group(1)) == r["n"] and m.group(2).strip() == r["title"], f"book row {r['n']}: title differs from {f}")
    recursion = sum(open(os.path.join(VOL3, f), encoding="utf-8").read().count("재귀") for f in files)
    need(recursion == 0, f"manuscript mentions 재귀 {recursion} times but the note says none")
    t13 = open(os.path.join(VOL3, files[12]), encoding="utf-8").read()
    for word in ("BFS", "deque", "heapq"):
        need(f"{word}가 {t13.count(word)}번" in data["book"]["note"], f"note count for {word} differs from the manuscript")
    cached = "titles checked against the cached manuscript"
else:
    cached = "manuscript cache missing, titles not checked"

# ---- lecture ----
lec = data["lecture"]
need(lec["repo"] == LEC, "lecture repo path changed")
SKIP = {"images", "geogebra"}
folders = sorted(d for d in os.listdir(LEC) if os.path.isdir(os.path.join(LEC, d)) and not d.startswith(".") and d not in SKIP)
listed = []
need([g["when"] for g in lec["groups"]] == WHENS[:2], "lecture groups must be 지금 then 과정 진도에 맞춰")
for g in lec["groups"]:
    for it in g["items"]:
        listed.append(it["dir"])
        p = os.path.join(LEC, it["dir"])
        need(os.path.isdir(p), f"missing lecture folder {it['dir']}")
        n_py = sum(f.endswith(".py") for _, _, fs in os.walk(p) for f in fs)
        need(it["py"] == n_py, f"{it['dir']}: py count {it['py']} != {n_py}")
        need(re.match(r"3권 \d+장", it["book"]) is not None, f"{it['dir']}: bad book reference")
        for k in ("title", "tip"):
            need(bool(it.get(k)), f"{it['dir']}: empty {k}")
        for name in re.findall(r"[A-Za-z0-9_]+\.py", it["tip"]):
            in_lecture = any(name in fs for _, _, fs in os.walk(p))
            in_course = any(name in os.listdir(os.path.join(ROB, c["dir"])) for c in course["chapters"])
            need(in_lecture or in_course, f"{it['dir']}: tip names {name}, which is in neither repository folder")
need(len(listed) == len(set(listed)), "a lecture folder is listed twice")
need(sorted(listed + lec["later"]["dirs"]) == folders, "listed + later folders differ from the repository")
total_py = sum(f.endswith(".py") for d in folders for _, _, fs in os.walk(os.path.join(LEC, d)) for f in fs)
need(f"폴더 {len(folders)}개에 파이썬 파일 {total_py}개" in " ".join(lec["lead"]), "lead counts differ from the repository")

# ---- companion textbook (Modern Robotics) ----
comp = data["companion"]
need(len(comp["links"]) == 3 and len(comp["rows"]) >= 5, "companion: expected three links and at least five rows")
for r in comp["rows"]:
    m = re.match(r"3권 (\d+)장 ", r["book"])
    need(r["taught"] == bool(m and int(m.group(1)) in taught), f"companion: taught flag wrong for {r['book']!r}")
need(sum(bool(r["taught"]) for r in comp["rows"]) == 2, "companion: expected the rows of chapters 2 and 3 to be taught")
for k in ("title", "tip", "note", "check"):
    need(bool(comp.get(k)), f"companion: empty {k}")
site_path = os.path.join(HERE, "web", "mr", "site.html")
site = None
if os.path.isfile(site_path):
    import html as html_lib
    raw = open(site_path, encoding="utf-8", errors="replace").read()
    raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S)
    site = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", raw)))
for r in comp["rows"]:
    pairs = re.findall(r"(\d+)장 ([^,]+)", r["mr"])
    need(bool(pairs), f"companion: no Modern Robotics chapter in {r['mr']!r}")
    for n, title in pairs:
        need(site is None or f"Chapter {n} {title.strip()}" in site, f"companion: Chapter {n} {title.strip()} is not on the cached supplements page")
for v in ("3.2.1. Rotation Matrices", "3.3.1. Homogeneous Transformation Matrices", "4.1.1.", "4.1.2.", "5.1.1. Space Jacobian",
          "5.3. Singularities", "6.2. Numerical Inverse Kinematics (Part 2 of 2)"):
    need(site is None or v in site, f"companion tip video {v} is not on the cached supplements page")
    m = re.match(r"3권 (\d+)장 (.+)$", r["book"])
    if m:
        n = int(m.group(1))
        need(1 <= n <= 21 and rows[n - 1]["title"].startswith(m.group(2)), f"companion: {r['book']!r} does not match the book rows")

# ---- links ----
urls = [course["book"]["url"]] + [x["url"] for x in lec["links"]] + [x["url"] for x in comp["links"]]
for u in urls:
    need(u == BOOK_URL or u in user_links, f"URL not in user_links.txt: {u}")

# ---- copy rules ----
blob = json.dumps(data, ensure_ascii=False)
emoji = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
for bad, name in (("\u2014", "em dash"), ("\u2013", "en dash"), ("!", "exclamation mark")):
    need(bad not in blob, f"text contains {name}")
need(not emoji.search(blob), "text contains emoji")
need("아니라" not in blob, "text uses the '아니라' construction")
need("members" not in blob, "text mentions members")

if errors:
    print("FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(course['chapters'])} course chapters ({n_must} required practices), {len(rows)} book rows ({cached}), "
      f"{len(listed)} lecture folders listed + {len(lec['later']['dirs'])} later = {len(folders)}, {total_py} py files, {len(urls)} URLs")
