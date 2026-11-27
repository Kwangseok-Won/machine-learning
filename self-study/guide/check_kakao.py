"""Check kakao.json against the KakaoTalk Downloads folder.

Asserts:
- every file named in groups and items exists in the folder
- every image in the folder appears exactly once in items
- kind and when use the allowed values, date matches the file name
- no string anywhere matches a phone-number pattern
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
KINDS = {"슬라이드", "도표", "코드", "사진", "문서", "기타"}
WHENS = {"지금", "과정 진도에 맞춰", "나중"}
PHONE = [
    re.compile(r"(?<!\d)(?:\+82[-\s.]?|0)1[016789][-\s.]?\d{3,4}[-\s.]?\d{4}(?!\d)"),
    re.compile(r"(?<!\d)0\d{1,2}[-\s.)]\d{3,4}[-\s.]\d{4}(?!\d)"),
    re.compile(r"\+\d{1,3}[-\s.]?\(?\d{1,4}\)?[-\s.]?\d{3,4}[-\s.]?\d{4}(?!\d)"),
]
NAME_RE = re.compile(r"^KakaoTalk_(\d{4})(\d{2})(\d{2})_")


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def main():
    data = json.loads((HERE / "kakao.json").read_text(encoding="utf-8"))
    on_disk = {p.name for p in SRC.iterdir() if p.is_file()}
    images = {n for n in on_disk if Path(n).suffix.lower() in IMAGE_EXT}

    items = data["items"]
    groups = data["groups"]
    item_files = [it["file"] for it in items]
    group_files = [f for g in groups for f in g["files"]]

    for name in item_files + group_files:
        assert name in on_disk, f"missing file: {name}"
    assert len(item_files) == len(set(item_files)), "duplicate item"
    missing = images - set(item_files)
    assert not missing, f"images without item: {sorted(missing)}"
    assert set(group_files) == set(item_files), "groups and items disagree"
    assert len(group_files) == len(set(group_files)), "file in two groups"

    for it in items:
        f = it["file"]
        assert it["kind"] in KINDS, f"bad kind {it['kind']} in {f}"
        assert it["when"] in WHENS, f"bad when {it['when']} in {f}"
        assert 2 <= len(it["points"]) <= 4, f"points count in {f}"
        assert it["title"] and it["fit"], f"empty title or fit in {f}"
        m = NAME_RE.match(f)
        assert m and it["date"] == "-".join(m.groups()), f"date mismatch in {f}"
    for g in groups:
        for f in g["files"]:
            m = NAME_RE.match(f)
            assert g["date"] == "-".join(m.groups()), f"group date mismatch {g['title']}"

    for s in strings(data):
        for pat in PHONE:
            assert not pat.search(s), f"phone-like string: {s[:40]}"
        assert "\u2014" not in s and "!" not in s, f"em dash or ! in: {s[:40]}"

    pdfs = sorted(n for n in on_disk if n.lower().endswith(".pdf"))
    print(f"folder files {len(on_disk)}, images {len(images)}, pdf {len(pdfs)} (skipped)")
    print(f"items {len(items)}, groups {len(groups)}")
    print("kinds", {k: sum(i['kind'] == k for i in items) for k in KINDS if any(i['kind'] == k for i in items)})
    print("when", {w: sum(i['when'] == w for i in items) for w in WHENS})
    print("checks", sum(1 for i in items if i["check"]))
    print("OK")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print("FAIL:", e)
        sys.exit(1)
