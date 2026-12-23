"""Write midterm/data/sources.json: the map of sources for the midterm expansion.

    python -I -X utf8 midterm/tools/gen_sources.py

Inputs (all read-only):
- midterm/web/manifest.json and the manuscripts (fetch_manuscripts.py), headings via headings.py
- site/anchors.json (section ids of every site page), site/out/site.json (joined pages)
- robotics/course-index/data.json (chapters, decks, sessions), decks/data/<id>.json (slide text)
- robotics/<set>/notes.md (section line ranges), robotics/en/<NN-name>/ (code, README.md, outputs/)
- the course folders C:/opt/sesac/machine-learning (vol. 2) and C:/opt/sesac/robotics (vol. 3), listed only

The hand-made part is the tables below: which site sections teach a vol. 1 or vol. 2 chapter, which
extra site sections serve a vol. 3 chapter, and which course files verify a chapter. Every site id is
checked against site/anchors.json and every local path for existence; the script stops on a miss.
"""

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from headings import chapter_files, chapter_headings  # noqa: E402

MID = Path(__file__).resolve().parent.parent
SP = MID.parent
R = SP / "robotics"
ML = Path("C:/opt/sesac/machine-learning")
ROB = Path("C:/opt/sesac/robotics")
REPO = "playideas/python-book"


def fail(msg: str) -> None:
    sys.exit("gen_sources: " + msg)


def rel(p: Path) -> str:
    """SP-relative path for files under self-study, absolute otherwise."""
    try:
        return "SP/" + p.resolve().relative_to(SP.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


anchors = json.loads((SP / "site" / "anchors.json").read_text(encoding="utf-8"))
joined = set(
    json.loads((SP / "site" / "out" / "site.json").read_text(encoding="utf-8"))[
        "joined"
    ]
)
course = json.loads((R / "course-index" / "data.json").read_text(encoding="utf-8"))
manifest = json.loads((MID / "web" / "manifest.json").read_text(encoding="utf-8"))
COMMIT = manifest["commit"]


def heading(key: str, aid: str) -> str:
    if key not in joined:
        fail(f"{key} is not a joined site page")
    for a in anchors[key]["anchors"]:
        if a["id"] == aid:
            return a["heading"]
    fail(f"no anchor {key}#{aid}")
    return ""


def page_all(key: str, why: str = "이 장의 자습 페이지 전체") -> dict:
    """Every titled section of a page (the chapter pages and depth)."""
    if key not in joined:
        fail(f"{key} is not a joined site page")
    return {
        "key": key,
        "why": why,
        "anchors": [
            {"id": a["id"], "heading": a["heading"]}
            for a in anchors[key]["anchors"]
            if a["heading"] and a["id"] != "toc-details"
        ],
    }


def page_some(key: str, ids: list[str], why: str) -> dict:
    return {
        "key": key,
        "why": why,
        "anchors": [{"id": i, "heading": heading(key, i)} for i in ids],
    }


# ---------------------------------------------------------------- hand-made tables
# Vol. 3: extra site sections beyond the chapter's own page (read and confirmed 2026-12-07).
VOL3_EXTRA = {
    1: [
        page_all("ch1"),
        page_some(
            "index",
            ["chapters", "deck-basics1"],
            "주 페이지의 장별 자료와 1일차 교안 목록",
        ),
    ],
    2: [
        page_all("ch2"),
        page_some(
            "wiki",
            [
                "a-tm",
                "tm-s7",
                "tm-s12",
                "tm-s14",
                "tm-s16",
                "a-er",
                "er-s6",
                "er-s7",
                "a-gl",
                "gl-s9",
            ],
            "변환 행렬, 오일러-로드리게스 공식(축-각, 쿼터니언), 짐벌 락(2.4절 오일러 각)",
        ),
        page_some(
            "materials",
            [
                "a-guide",
                "guide-s2",
                "a-ece",
                "ece-s1",
                "ece-s2",
                "ece-s4",
                "a-mih",
                "mih-s2",
                "a-rod",
                "rod-s1",
                "a-png",
            ],
            "동차 변환과 회전 표현을 다른 교재의 표기로 비교",
        ),
        page_some(
            "index",
            ["chapters", "deck-basics1"],
            "주 페이지의 장별 자료와 1일차 교안 목록",
        ),
    ],
    3: [
        page_all("day2"),
        page_some(
            "wiki",
            [
                "a-dh",
                "dh-s3",
                "dh-s4",
                "dh-s7",
                "a-cos",
                "a-sin",
                "a-invtrig",
                "invtrig-atan2",
                "a-jac",
                "jac-s3",
                "jac-s4",
            ],
            "DH 매개변수, 코사인 법칙(2링크 역기구학), atan2, 야코비안",
        ),
        page_some(
            "materials",
            ["a-dh", "dh-s6", "dh-s7", "dh-s9", "guide-s3", "a-mr", "mr-s2"],
            "DH 관례의 두 가지와 Modern Robotics 대응",
        ),
        page_some(
            "linalg", ["s12"], "야코비 행렬의 랭크와 특이 자세, 영공간과 여유 자유도"
        ),
        page_some(
            "rank",
            ["s12-1", "s12-2"],
            "특이 자세는 랭크가 떨어지는 자세, 여유 자유도는 영공간",
        ),
        page_some("detgrad", ["s7", "s9"], "야코비 행렬, 행렬식이 0이 되는 특이 자세"),
    ],
    8: [
        page_some("detgrad", ["s7"], "야코비 행렬(8.5절 EKF의 선형화)"),
        page_some("wiki", ["a-jac", "jac-s3"], "야코비안 행렬(EKF의 F, H)"),
    ],
    10: [
        page_all(
            "depth",
            "10.6절의 예제 하나를 그림으로 푼 페이지(한 장의 사진에 맞는 네 팔 자세)",
        )
    ],
    11: [
        page_some(
            "symbols", ["s12-4", "s12-1"], "로그 오즈와 시그모이드(11.4절 점유 격자)"
        )
    ],
}

# Vol. 1 and 2: site sections that teach the chapter's topic (read and confirmed 2026-12-07).
VOL12_SITE = {
    (1, 8): [
        page_some(
            "trainer",
            ["frame-title"],
            "deque로 꺼내는 순서(BFS), Counter로 경우의 수 세기",
        )
    ],
    (1, 9): [
        page_some(
            "trainer",
            ["frame-title"],
            "재귀 호출과 스택, nonlocal(DFS, 이진 탐색, 괄호 만들기)",
        )
    ],
    (1, 10): [
        page_some(
            "trainer", ["frame-title"], "중첩 함수에서 바깥 변수 고치기(nonlocal)"
        )
    ],
    (2, 3): [
        page_some(
            "symbols",
            ["s10", "s10-2", "s10-3", "s12-1"],
            "시그모이드, 로짓, 로지스틱 회귀와 이진 크로스 엔트로피",
        ),
        page_some("ch11", ["s12-4b"], "확률, 오즈, 로그 오즈를 숫자로"),
    ],
    (2, 4): [
        page_some("linalg", ["s5", "s6"], "행렬과 Ax, 내적"),
        page_some("rank", ["s5", "s6"], "행렬은 기저의 도착지, 내적"),
    ],
    (2, 5): [
        page_some(
            "detgrad",
            ["s3", "s5", "s5-2", "s6", "s6-1", "s6-4", "s8"],
            "편미분, 그레이디언트, 연쇄 법칙, 역전파, 경사 하강법과 학습률",
        ),
        page_some("symbols", ["s4"], "그레이디언트의 노름, 멈춤 조건"),
    ],
    (2, 6): [
        page_some(
            "symbols",
            ["s7", "s7-1", "s8", "s8-2", "s8-3", "s10", "s12-2"],
            "소프트맥스, 크로스 엔트로피(s-y), 안정한 계산, 시그모이드 활성화",
        ),
        page_some("rank", ["s11-1"], "선형 층 y=Wx의 출력은 열공간 안"),
    ],
    (2, 8): [
        page_some(
            "symbols", ["s4"], "가중치 감쇠(L2 규제)와 그레이디언트 클리핑의 노름"
        ),
        page_some("detgrad", ["s8"], "학습률과 보폭의 상한"),
    ],
    (2, 9): [
        page_some(
            "ch9",
            ["s8"],
            (
                "로봇 수업에서 쓰는 CNN 검출기(Faster R-CNN, MobileNetV3): "
                "8차시 뒷부분의 9.8절"
            ),
        ),
        page_some("ch10", ["s9-2", "s9-3"], "Keypoint R-CNN(ResNet-50 FPN)과 히트맵"),
    ],
    (2, 10): [
        page_some(
            "ch10", ["s9-2"], "사전학습 모델을 불러 쓰는 법(2권 10장과 같은 방법)"
        ),
        page_some(
            "ch9",
            ["s8"],
            "COCO로 학습한 가중치를 그대로 쓰는 검출기: 8차시 뒷부분의 9.8절",
        ),
    ],
    (2, 11): [
        page_some(
            "symbols",
            ["s12-2", "s12-3"],
            "시그모이드 미분의 곱과 기울기 소실, LSTM과 GRU의 게이트",
        )
    ],
    (2, 12): [
        page_some("symbols", ["s7-4", "s9"], "소프트맥스의 온도, 어텐션 가중치"),
        page_some("rank", ["s11-4"], "소프트맥스와 어텐션의 랭크"),
    ],
    (2, 13): [page_some("rank", ["s11-1"], "임베딩 벡터와 코사인 유사도")],
    (2, 14): [
        page_some("rank", ["s11-3"], "LoRA: 낮은 랭크로 고칠 부분만"),
        page_some("linalg", ["s11"], "LoRA가 줄이는 학습 수"),
    ],
    (2, 21): [page_some("rank", ["s11-3"], "행렬 완성(추천 시스템의 낮은 랭크)")],
}

# Course material for verification only (the site cannot link it).
EX = ML / "docs" / "dl" / "예제코드"
VOL2_COURSE = {
    1: ["docs/25AI-2-ML분류.pdf", "docs/lecture1_basic.ipynb"],
    2: ["docs/2026-10-27-sklearn.ipynb", "docs/2026-10-28.ipynb"],
    3: [
        "docs/2026-10-27-sklearn.ipynb",
        "docs/2026-10-29.ipynb",
        "docs/2026-11-04.ipynb",
        "docs/25AI-4-지도학습.pdf",
    ],
    4: [
        "docs/2026-11-02.ipynb",
        "docs/pytorch/tensorqs_tutorial.ipynb",
        "docs/pytorch/tensors_deeper_tutorial.ipynb",
        "docs/2026-10-27-numpy.ipynb",
        "docs/numpy.ipynb",
        "docs/lecture1_basic.ipynb",
    ],
    5: [
        "docs/체인룰과_오차역전파_슬라이드_1022_v2.pdf",
        "docs/퍼셉트론_학습_슬라이드_1020.pdf",
        "docs/2026-11-04.ipynb",
        "src/perceptron.py",
    ],
    6: [
        "docs/lecture2_DNN_09071530_CM.ipynb",
        "docs/2026-10-13-torch.ipynb",
        "docs/25AI-3-퍼셉트론.pdf",
    ],
    7: [
        "docs/Lecture7_Data_augmentation_new.ipynb",
        "docs/lecture4_Labelling and Test.ipynb",
    ],
    8: [
        "src/overfitting/과적합막기.pdf",
        "src/overfitting/code",
        "docs/lecture5_transferLearning.ipynb",
    ],
    9: [
        "docs/CNN_합성곱신경망_261022.pdf",
        "docs/CNN_실습1_이진분류_고양이vs개.ipynb",
        "docs/CNN_실습2_다중분류_FashionMNIST.ipynb",
        "docs/lecture3_imageClassification_new.ipynb",
        "docs/25AI-6-시각인공지능.pdf",
    ],
    10: [
        "docs/lecture5_transferLearning.ipynb",
        "docs/transfer_learning",
        "src/transfer_learning.py",
    ],
    11: ["docs/rnn", "docs/25AI-7-시계열인공지능.pdf"],
    12: [
        "docs/transformer",
        "docs/lecture11_Attention.ipynb",
        "docs/book",
        "docs/success_transformer",
    ],
    13: ["docs/25AIS-2-HF.pdf"],
    14: ["docs/25AIS-2-HF.pdf"],
    15: [
        "docs/lecture6_GAN.ipynb",
        "docs/lecture8_dimension reduction and segmentation.ipynb",
        "docs/25AI-5-비지도학습.pdf",
        "src/dcgan_faces_tutorial.py",
    ],
    19: ["docs/lecture9_NetworkAnalysis.ipynb"],
}


# ---------------------------------------------------------------- books
books = {}
for vol, path, entry in chapter_files():
    heads = chapter_headings(path)
    title = next(h["text"] for h in heads if h["level"] == 1)
    m = re.match(r"Chapter (\d+)[.:] (.+)", title)
    if not m:
        fail(f"{path.name}: no chapter title")
    books.setdefault(vol, []).append(
        {
            "n": int(m.group(1)),
            "file": rel(path),
            "url": f"https://github.com/{REPO}/blob/{COMMIT}/{entry['path']}",
            "title": m.group(2),
            "sha256": entry["sha256"],
            "headings": heads,
        }
    )
for vol, chs in books.items():
    chs.sort(key=lambda c: c["n"])
    if [c["n"] for c in chs] != list(range(1, len(chs) + 1)):
        fail(f"vol{vol}: chapter numbers are not 1..n")

# ---------------------------------------------------------------- decks
deck_by_id = {d["id"]: d for d in course["decks"]}


def slide_titles(deck_id: str, first: int, last: int) -> list:
    data = json.loads(
        (SP / "decks" / "data" / f"{deck_id}.json").read_text(encoding="utf-8")
    )
    out = []
    for n in range(first, last + 1):
        text = data["pages"][n - 1]["text"]
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        out.append([n, " ".join(lines[:2])[:70]])
    return out


def deck_ranges(chapter: dict) -> list:
    out = []
    for ref in chapter["refs"]:
        deck = deck_by_id[ref["deck"]]
        sess = deck["sessions"]
        for i, s in enumerate(sess):
            if not (ref["first"] <= s["n"] <= ref["last"]):
                continue
            last = sess[i + 1]["page"] - 1 if i + 1 < len(sess) else deck["pages"]
            out.append(
                {
                    "id": deck["id"],
                    "deck": deck["name"],
                    "pages": [s["page"], last],
                    "session": f"{s['n']}차시",
                    "covers": f"{s['topic']} (원고 {s['book']})",
                    "titles": slide_titles(deck["id"], s["page"], last),
                }
            )
    return out


# ---------------------------------------------------------------- notes and code
SET_OF = {
    2: None,
    3: "day2",
    4: "ch4",
    5: "ch5",
    6: "ch6",
    7: "ch7",
    8: "ch8",
    9: "ch9",
    10: "ch10",
    11: "ch11",
    12: "ch12",
}


def notes_sections(path: Path) -> list:
    lines = path.read_text(encoding="utf-8").splitlines()
    heads, fence = [], False
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence and re.match(r"#{2,3} ", line):
            heads.append(
                [line.split(" ", 1)[0].count("#"), line.split(" ", 1)[1].strip(), i]
            )
    out = []
    for k, (level, text, start) in enumerate(heads):
        end = len(lines)
        for lv2, _, s2 in heads[k + 1 :]:
            if lv2 <= level:
                end = s2 - 1
                break
        out.append({"level": level, "heading": text, "lines": [start, end]})
    return out


site = []
for ch in course["chapters"]:
    n = ch["number"]
    pages = []
    if SET_OF.get(n) and SET_OF[n] != "day2":
        pages.append(page_all(SET_OF[n]))
    pages += VOL3_EXTRA.get(n, [])
    code, notes = [], []
    if ch["en"]:
        en = R / "en" / ch["folder"]
        code += [
            rel(en / name) for name in ("README.md", "outputs") if (en / name).exists()
        ]
        code.append(rel(en))
    if n in (2, 3):
        code += [rel(R / "en" / "README.md")]
    if n == 3:
        code.append(rel(R / "day2" / "page" / "outputs"))
    s = SET_OF.get(n) or ("day2" if n == 2 else None)
    if s:
        npath = R / s / "notes.md"
        notes.append({"path": rel(npath), "sections": notes_sections(npath)})
        if (R / s / "STATE.md").exists():
            notes.append({"path": rel(R / s / "STATE.md"), "sections": []})
    if n == 10:
        notes.append({"path": rel(SP / "depth" / "README.md"), "sections": []})
        code.append(rel(SP / "depth" / "data.json"))
    site.append(
        {
            "vol": 3,
            "chapter": n,
            "title": ch["title"],
            "class_dates": ch["dates"],
            "pages": pages,
            "decks": deck_ranges(ch),
            "code": code,
            "notes": notes,
            "github_code": ch["code"].replace("/tree/main/", f"/tree/{COMMIT}/"),
        }
    )
for (vol, n), pages in sorted(VOL12_SITE.items()):
    site.append(
        {
            "vol": vol,
            "chapter": n,
            "title": books[vol][n - 1]["title"],
            "pages": pages,
            "decks": [],
            "code": [],
            "notes": [],
        }
    )
site.sort(key=lambda e: (e["vol"], e["chapter"]))

# ---------------------------------------------------------------- course material
VOL1_PDF = (ML / "docs" / "python-encyclopedia-vol1-python.pdf").as_posix()
courses = [{"vol": 1, "chapter": c["n"], "paths": [VOL1_PDF]} for c in books[1]]
for c in books[2]:
    paths = [(ML / "docs" / "python-encyclopedia-vol2-pytorch.pdf").as_posix()]
    folder = EX / Path(c["file"]).stem
    if folder.is_dir():
        paths.append(folder.as_posix())
    paths += [(ML / p).as_posix() for p in VOL2_COURSE.get(c["n"], [])]
    courses.append({"vol": 2, "chapter": c["n"], "paths": paths})
for ch in course["chapters"]:
    paths = [(ROB / "src" / ch["folder"]).as_posix()]
    paths += sorted(
        {deck_by_id[r["deck"]]["path"].replace("\\", "/") for r in ch["refs"]}
    )
    courses.append({"vol": 3, "chapter": ch["number"], "paths": paths})
for c in courses:
    for p in c["paths"]:
        if not Path(p).exists():
            fail(f"missing course path {p}")
for e in site:
    for p in e["code"] + [x["path"] for x in e["notes"]]:
        if not (SP / p[3:]).exists():
            fail(f"missing {p}")

out = {
    "made": "2026-12-07",
    "commit": COMMIT,
    "repo": REPO,
    "notes": [
        "book anchors follow GitHub's rule; checked against GitHub's Markdown API on 19 chapters",
        "SP = C:/opt/sesac/machine-learning-self-study/self-study",
        "course paths are read-only and serve verification only; the site cannot link them",
        (
            "deck titles are the first two lines of the raw slide text (decks/data); covers comes from "
            "robotics/course-index/data.json"
        ),
    ],
    "books": [{"vol": v, "chapters": books[v]} for v in sorted(books)],
    "site": site,
    "course": courses,
}
dst = MID / "data" / "sources.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(
    "wrote",
    dst,
    f"({dst.stat().st_size // 1024} KB):",
    {f"vol{v}": len(books[v]) for v in books},
    "site entries",
    len(site),
    "course entries",
    len(courses),
)
