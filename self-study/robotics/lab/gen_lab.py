"""Build lab/data/ from the copy of the class code lab (the zip committed in the course repository).

Run with the main checkout's Python (standard library only):

    python gen_lab.py               # reads the zip from the course repository at the pinned commit (git show)
    python gen_lab.py --zip PATH    # or from a copy of the same zip

Writes, under data/:
    lessons.json                    every lab example with English keys (see README.md)
    rec/<folder>/<stem>.json        one file per example with a class 3D recording (mj_step / mj_forward states)
    rec_check.json                  decoded values of every recorded scene, which test_lab.js compares with its decoding
    rng.json                        numpy default_rng(seed).standard_normal(200) for seeds 0 to 20 (the chapter-8 scene)
    scenes.json                     the live scenes' XML and default numbers, read from the English rewrites (embed.py)
    vendor/mujoco.js, vendor/mujoco.wasm   the MuJoCo 3.17.0 WebAssembly build the class lab used (byte for byte)
The course repository is read-only: this script only runs `git show` there.
"""
import argparse
import base64
import hashlib
import io
import json
import re
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROBOTICS = HERE.parent
EN = ROBOTICS / "en"
DAY2_OUTPUTS = ROBOTICS / "day2" / "page" / "outputs"
INDEX = ROBOTICS / "course-index" / "data.json"
DATA = HERE / "data"

COURSE_REPO = Path("C:/opt/sesac/robotics")
ZIP_COMMIT = "5042734beb0eb956680feb8c0ee1c28e7e3793e5"
ZIP_IN_REPO = "mujoco_webasm/강의코드실험실-사본-전체-2026-11-25.zip"
ZIP_SIZE = 13212796
WASM_SIZE = 10927842
RNG_SEEDS = range(21)
RNG_COUNT = 200

# The deck whose session numbers each chapter page uses for its section headings.
PAGE_DECK = {
    "03-kinematics": "basics2", "04-mujoco-basics": "mujoco", "05-ros2-basics": "ros2",
    "06-urdf": "urdf", "07-hardware": "hw", "08-kalman": "est",
}

sys.path.insert(0, str(HERE))
import embed  # noqa: E402  (scene sources come from the English rewrites)


def fail(message: str) -> None:
    sys.exit("gen_lab.py: " + message)


def read_zip(path: str | None) -> zipfile.ZipFile:
    if path:
        blob = Path(path).read_bytes()
    else:
        run = subprocess.run(["git", "-C", str(COURSE_REPO), "show", f"{ZIP_COMMIT}:{ZIP_IN_REPO}"],
                             capture_output=True, check=False)
        if run.returncode != 0:
            fail("git show failed: " + run.stderr.decode("utf-8", "replace").strip())
        blob = run.stdout
    if len(blob) != ZIP_SIZE:
        fail(f"zip has {len(blob)} bytes, expected {ZIP_SIZE}")
    archive = zipfile.ZipFile(io.BytesIO(blob))
    archive.sha256 = hashlib.sha256(blob).hexdigest()
    return archive


class Lab:
    """Files of the extracted lab, addressed by their path under the top folder."""

    def __init__(self, archive: zipfile.ZipFile):
        self.archive = archive
        lessons = [n for n in archive.namelist() if n.endswith("/api/lessons.json") and n.count("/") == 2]
        if len(lessons) != 1:
            fail("zip has no single <top>/api/lessons.json")
        self.top = lessons[0][: -len("api/lessons.json")]
        self.names = set(archive.namelist())

    def has(self, rel: str) -> bool:
        return self.top + rel in self.names

    def bytes(self, rel: str) -> bytes:
        return self.archive.read(self.top + rel)

    def json(self, rel: str):
        return json.loads(self.bytes(rel).decode("utf-8"))

    def text(self, rel: str) -> str:
        return self.bytes(rel).decode("utf-8")


# ---------------------------------------------------------------- English rewrites
HEADER_URL = re.compile(r"^# English rewrite of https://github\.com/playideas/python-book/blob/main/build-src/vol3/v3c\d\d/(\S+)")
HEADER_REPO = re.compile(r"^# English rewrite of (?:the course repository file|the class version of) src/([^/]+)/(.+?\.py) \(")


def english_map() -> dict:
    """{folder: {path of the class file inside the folder: English path relative to robotics/}} from the header lines."""
    found: dict[str, dict[str, str]] = {}
    for path in sorted(EN.glob("*/**/*.py")):
        if "__pycache__" in path.parts or "outputs" in path.parts:
            continue
        folder = path.relative_to(EN).parts[0]
        first = path.read_text(encoding="utf-8").split("\n", 1)[0]
        m = HEADER_URL.match(first)
        if m:
            original = unquote(m.group(1))
        else:
            m = HEADER_REPO.match(first)
            if not m:
                continue
            if m.group(1) != folder:
                fail(f"{path}: header names folder {m.group(1)}")
            original = m.group(2)
        rel = path.relative_to(ROBOTICS).as_posix()
        mapping = found.setdefault(folder, {})
        # Several English files can come from one class file (a copy in a subfolder); keep the shortest path.
        if original not in mapping or len(rel) < len(mapping[original]):
            mapping[original] = rel
    return found


def english_output(folder: str, en_rel: str | None) -> str | None:
    if not en_rel:
        return None
    stem = Path(en_rel).stem
    for candidate in (EN / folder / "outputs" / f"{stem}.txt", DAY2_OUTPUTS / f"{stem}.txt"):
        if candidate.exists() and (folder == "03-kinematics" or candidate.parent.parent.name == folder):
            return candidate.relative_to(ROBOTICS).as_posix()
    return None


# ---------------------------------------------------------------- book sections and deck sessions
def section_key(token: str, chapter: int) -> tuple | None:
    token = token.replace("절", "").strip()
    if not token:
        return None
    if "들어가며" in token:
        return (chapter, 0)
    m = re.fullmatch(r"(\d+)\.(\d+)", token)
    if not m:
        fail(f"cannot read book section {token!r}")
    return (int(m.group(1)), int(m.group(2)))


def book_ranges(book: str, chapter: int) -> list:
    ranges = []
    for part in book.split(","):
        if not part.strip():
            continue
        lo, _, hi = part.partition("~")
        lo_key = section_key(lo, chapter)
        ranges.append((lo_key, section_key(hi, chapter) if hi else lo_key))
    return ranges


def deck_sessions(index: dict) -> dict:
    """{lab group anchor: [deck session, ...]} from course-index/data.json."""
    linked: dict[str, list] = {}
    for deck in index["decks"]:
        for s in deck.get("sessions", []):
            lab = s.get("lab")
            if not lab:
                continue
            chapter = int(lab["anchor"].split("-")[1])
            linked.setdefault(lab["anchor"], []).append({
                "deck": deck["id"], "deck_name": deck["name"], "deck_short": deck["short"], "deck_file": deck["file"],
                "session": s["n"], "page": s["page"], "book": s["book"], "ranges": book_ranges(s["book"], chapter),
            })
    return linked


# ---------------------------------------------------------------- class runs
PATH_IN_TEXT = re.compile(r"[A-Za-z]:\\\\?(?:[^\\'\"\s]+\\\\?)+([^\\'\"\s]+)")


def last_error_line(stderr: str) -> str:
    lines = [line.rstrip() for line in stderr.replace("\r", "").split("\n")]
    lines = [line for line in lines if line.strip() and not line.startswith("[기록기]")]
    if not lines:
        return ""
    # Hide the class server's absolute paths: keep the file name only.
    return PATH_IN_TEXT.sub(lambda m: m.group(1), lines[-1].strip())


def reason_ko(status: str, last: str, skip: str) -> str | None:
    if status == "skipped":
        mods = re.search(r"\(([^)]*)\)", skip or "")
        return f"ROS 2 모듈({mods.group(1)})이 필요해 강의실 서버에서 실행하지 않았습니다." if mods else "강의실 서버에서 실행하지 않았습니다."
    if status == "timeout":
        return "강의실 서버의 60초 시간 제한에 걸려 멈췄습니다."
    if status != "failed":
        return None
    m = re.search(r"No module named '([^']+)'", last)
    if m:
        return f"{m.group(1)} 모듈이 설치되어 있지 않아 멈췄습니다."
    if "has no attribute 'openpty'" in last:
        return "Windows에는 os.openpty가 없어 가상 직렬 포트를 만들지 못했습니다."
    if "[WinError 2]" in last:
        return "실행하려던 외부 프로그램을 찾지 못해 멈췄습니다."
    m = re.search(r"FileNotFoundError: (?:\[Errno 2\] No such file or directory: )?'?([^']+?)'?(?: not found\.)?$", last)
    if m:
        return f"읽을 파일({m.group(1)})이 없어 멈췄습니다."
    return "오류로 멈췄습니다."


def run_info(run: dict | None) -> dict:
    if run is None:
        return {"status": "none"}
    skip = run.get("건너뜀")
    code = run.get("종료코드")
    if skip:
        status = "skipped"
    elif code == 0:
        status = "ok"
    elif code == -1:
        status = "timeout"
    else:
        status = "failed"
    last = "" if status in ("ok", "skipped") else last_error_line(run.get("오류") or "")
    info = {"status": status, "seconds": run.get("걸린시간"), "exit_code": code}
    if status == "skipped":
        info["reason"] = skip
    elif last:
        info["reason"] = last
    korean = reason_ko(status, last, skip)
    if korean:
        info["reason_ko"] = korean
    return info


def english_recording(rec: dict, example: str, job: str) -> dict:
    """The class recording with English keys. Arrays stay base64 (float32 positions, int32 mesh faces)."""
    models = {}
    for key, m in rec["모델"].items():
        models[key] = {
            "ngeom": m["ngeom"], "nq": m["nq"], "timestep": m["timestep"], "type": m["type"], "size": m["size"],
            "rgba": m["rgba"], "group": m["group"], "dataid": m["dataid"],
            "meshes": {i: {"v": mesh["v"], "f": mesh["f"]} for i, mesh in m.get("메시", {}).items()},
        }
    scenes = []
    for s in rec["장면"]:
        if s["모델"] not in models:
            fail(f"{example}: scene refers to missing model {s['모델']}")
        scenes.append({"model": s["모델"], "frames": s["프레임"], "funcs": s["함수"], "t": s["t"],
                       "xpos": s["xpos"], "xmat": s["xmat"], "qpos": s.get("qpos", "")})
    return {"example": example, "source": "class run", "job": job, "scenes": scenes, "models": models,
            "skipped": rec.get("생략", 0)}


def f32(text: str) -> list:
    raw = base64.b64decode(text)
    return list(struct.unpack(f"<{len(raw) // 4}f", raw))


# ---------------------------------------------------------------- titles
def clean_title(title: str, file: str) -> str | None:
    title = (title or "").strip()
    if not title or title == Path(file).stem:
        return None
    title = title.replace("\u2014", ": ").replace("\u2013", ", ").replace("!", "")  # em and en dashes
    title = re.sub(r"\s+", " ", title).strip()
    if "아니라" in title:
        print(f"note: title needs rewording by hand: {title}")
    return title


def slug(rel: str) -> str:
    return rel[:-3].replace("/", "-") if rel.endswith(".py") else rel.replace("/", "-")


# ---------------------------------------------------------------- main
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", help="path of a copy of the lab zip (default: git show from the course repository)")
    args = parser.parse_args()

    archive = read_zip(args.zip)
    lab = Lab(archive)
    lessons = lab.json("api/lessons.json")
    manifest = lab.json("manifest.json")
    status = lab.json("api/status.json")
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    linked = deck_sessions(index)
    en_map = english_map()

    rec_dir = DATA / "rec"
    if rec_dir.exists():
        for old in rec_dir.rglob("*.json"):
            old.unlink()
    (DATA / "vendor").mkdir(parents=True, exist_ok=True)

    examples, folders, rec_check = [], [], []
    for chapter in lessons:
        folder = chapter["폴더"]
        number = int(folder[:2])
        anchors = set()
        groups = []
        for gi, group in enumerate(chapter["차시"]):
            group_anchor = f"lab-{folder}-{gi}"
            sessions = linked.get(group_anchor, [])
            groups.append({"index": gi, "label": group["이름"], "book": group.get("책", ""), "anchor": group_anchor,
                           "deck_sessions": [{k: s[k] for k in ("deck", "session", "page")} for s in sessions]})
            for item in group.get("예제", []):
                rel = item["경로"].split("/", 1)[1]
                en_rel = en_map.get(folder, {}).get(rel)
                key = section_key(item.get("절", ""), number) if item.get("절") else None
                if key is not None:
                    matches = [s for s in sessions if any(lo <= key <= hi for lo, hi in s["ranges"])]
                    if sessions and not matches:
                        print(f"note: {folder}/{rel} section {item['절']} is outside every deck session of its group")
                else:
                    matches = list(sessions)
                primary = {}
                for s in sorted(matches, key=lambda s: s["session"]):
                    primary.setdefault(s["deck"], s["session"])
                stem_rel = en_rel.split("/", 2)[2] if en_rel else rel
                anchor = f"lab-{folder[:2]}-{slug(stem_rel)}"
                if anchor in anchors:
                    fail(f"duplicate anchor {anchor}")
                anchors.add(anchor)
                run_rel = f"api/run/{folder}/{rel}.json"
                run = lab.json(run_rel) if lab.has(run_rel) else None
                record = (run or {}).get("기록") or {}
                rec_info = None
                if record.get("장면"):
                    rec_name = f"rec/{folder}/{slug(stem_rel)}.json"
                    english = english_recording(record, f"{folder}/{rel}", str(run.get("작업", "")))
                    out = DATA / rec_name
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(json.dumps(english, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
                    frames = [s["frames"] for s in english["scenes"]]
                    rec_info = {"file": rec_name, "scenes": len(frames), "frames": frames,
                                "duration": max(s["t"][-1] for s in english["scenes"]), "skipped": english["skipped"],
                                "bytes": out.stat().st_size}
                    # Python's decoding of every scene, which test_lab.js compares with the kit's decoding.
                    for si, scene in enumerate(english["scenes"]):
                        model = english["models"][scene["model"]]
                        values = f32(scene["qpos"]) if scene["qpos"] else []
                        rec_check.append({"file": rec_name, "scene": si, "nq": model["nq"], "ngeom": model["ngeom"],
                                          "timestep": model["timestep"], "frames": scene["frames"],
                                          "t_last": scene["t"][-1], "qpos_first": values[:model["nq"]],
                                          "qpos_last": values[len(values) - model["nq"]:],
                                          "xpos_last": f32(scene["xpos"])[-3:]})
                examples.append({
                    "folder": folder, "chapter": number, "file": item["파일"], "path": rel, "present": bool(item["있음"]),
                    "title": clean_title(item.get("제목", ""), item["파일"]), "book_section": item.get("절", ""),
                    "lab_session": {"index": gi, "label": group["이름"], "book": group.get("책", "")},
                    "deck_sessions": [{k: s[k] for k in ("deck", "session", "page")} for s in matches],
                    "primary": primary, "en_file": en_rel, "en_output": english_output(folder, en_rel),
                    "run": run_info(run) if item["있음"] else {"status": "missing"},
                    "figures": list((run or {}).get("그림") or []), "recording": rec_info,
                    "scene": item.get("장면") or None, "anchor": anchor,
                })
        folders.append({"folder": folder, "chapter": number, "title": chapter["장"], "course": chapter["과정"],
                        "page_deck": PAGE_DECK.get(folder), "groups": groups})

    decks = {d["id"]: {"name": d["name"], "short": d["short"], "file": d["file"], "pages": d["pages"]}
             for d in index["decks"] if d.get("sessions")}
    wasm = lab.bytes("vendor/mujoco/mujoco.wasm")
    glue = lab.bytes("vendor/mujoco/mujoco.js")
    if len(wasm) != WASM_SIZE:
        fail(f"mujoco.wasm has {len(wasm)} bytes, expected {WASM_SIZE}")
    (DATA / "vendor" / "mujoco.wasm").write_bytes(wasm)
    (DATA / "vendor" / "mujoco.js").write_bytes(glue)

    rng = {}
    for seed in RNG_SEEDS:
        values = lab.json(f"api/rng/{seed}.json")
        if len(values) < RNG_COUNT:
            fail(f"rng/{seed}.json has {len(values)} values")
        rng[str(seed)] = values[:RNG_COUNT]
    (DATA / "rng.json").write_text(json.dumps({"formula": "numpy.random.default_rng(seed).standard_normal(200)",
                                               "source": "class lab api/rng (checked against numpy by verify_lab.py)",
                                               "seeds": rng}, separators=(",", ":")), encoding="utf-8")
    (DATA / "rec_check.json").write_text(json.dumps(rec_check, indent=1), encoding="utf-8")
    (DATA / "scenes.json").write_text(json.dumps(embed.scene_sources(), ensure_ascii=False, indent=1), encoding="utf-8")

    counts: dict[str, int] = {}
    for e in examples:
        counts[e["run"]["status"]] = counts.get(e["run"]["status"], 0) + 1
    meta = {
        "source": {
            "zip": ZIP_IN_REPO, "commit": ZIP_COMMIT, "bytes": ZIP_SIZE, "sha256": archive.sha256,
            "origin": manifest.get("원본"), "copied": manifest.get("가져온_시각"),
            "class_server": {"python": status.get("버전"), **status.get("판", {})},
            "three": manifest.get("three"), "scenes": manifest.get("장면"),
        },
        "vendor": {"mujoco.js": {"bytes": len(glue), "sha256": hashlib.sha256(glue).hexdigest()},
                   "mujoco.wasm": {"bytes": len(wasm), "sha256": hashlib.sha256(wasm).hexdigest()}},
        "counts": counts, "decks": decks, "folders": folders, "examples": examples,
    }
    (DATA / "lessons.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    recs = [e for e in examples if e["recording"]]
    print(f"examples {len(examples)} {counts}; recordings {len(recs)} "
          f"({sum(e['recording']['bytes'] for e in recs) / 1e6:.2f} MB); scenes {sum(1 for e in examples if e['scene'])}")
    for folder in sorted({e["folder"] for e in examples}):
        sub = [e for e in examples if e["folder"] == folder and e["present"]]
        print(f"  {folder}: present {len(sub)}, English {sum(1 for e in sub if e['en_file'])}, "
              f"3D {sum(1 for e in sub if e['recording'])}, figures {sum(1 for e in sub if e['figures'])}")
    print("OK")


if __name__ == "__main__":
    main()
