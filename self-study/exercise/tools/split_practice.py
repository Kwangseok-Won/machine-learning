"""Split the four practice notebooks into problems with stable ids.

Usage: python split_practice.py <EX> <W results dir> <out.json>
Id: p<NN>-<part>-<k> for '### 문제 <part>-<k>.' and p<NN>-c<k> for the challenge problems.
Records cell indices (notebook cell numbers, markdown included), not the text.
"""
import json
import re
import sys
from pathlib import Path

EX, RES, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
NBS = {
    "01": "docs/py-practice-01-datatypes-control.ipynb",
    "02": "docs/py-practice-02-datatypes-control.ipynb",
    "03": "docs/함수_예제/py-practice-03-function.ipynb",
    "04": "docs/함수_예제/py-practice-04-function.ipynb",
}
HEAD = re.compile(r"^###\s+문제\s*([\d★]+)-(\d+)\.\s*(.+?)(?:\s*·\s*(\d+)분)?\s*$", re.M)
problems = []
for nn, rel in NBS.items():
    nb = json.loads((EX / rel).read_text(encoding="utf-8"))
    cells = nb["cells"]
    run = json.loads((RES / (Path(rel).stem + ".json")).read_text(encoding="utf-8"))
    now = {c["cell"]: c for c in run["cells"]}
    part = None
    cur = None

    def close():
        if cur:
            problems.append(cur)

    for i, c in enumerate(cells):
        src = "".join(c["source"])
        if c["cell_type"] == "markdown":
            mpart = re.search(r"^##\s+(Part\s+\d+.*|도전 문제.*)$", src, re.M)
            if mpart:
                close()
                cur = None
                part = mpart.group(1).strip()
                continue
            m = HEAD.search(src)
            if m:
                close()
                partno, k, title, minutes = m.groups()
                pid = f"p{nn}-{partno}-{k}" if partno != "★" else f"p{nn}-c{k}"
                target = re.search(r"\*\*(?:목표 변수|목표 함수|만들 함수)\*\*\s*:\s*(.+)", src)
                cur = {"id": pid, "notebook": rel, "part": part, "title": title.strip(),
                       "minutes": int(minutes) if minutes else None,
                       "target": target.group(1).strip() if target else None,
                       "statement_cell": i, "solution_cells": [], "grading_cell": None}
                continue
            if cur and "채점" in src and src.strip().startswith("**채점"):
                cur["_grading_md"] = i
                continue
            if src.strip().startswith(("---", "## 다 풀었다면")):
                continue
        elif cur:
            if "_grading_md" in cur and cur["grading_cell"] is None:
                cur["grading_cell"] = i
            elif "_grading_md" not in cur:
                cur["solution_cells"].append(i)
    close()

    for p in problems:
        if p["notebook"] != rel or "saved_pass" in p:
            continue
        g = p["grading_cell"]
        gcell = cells[g] if g is not None else None
        saved = ""
        if gcell:
            for o in gcell.get("outputs", []):
                saved += "".join(o.get("text", "")) + (o.get("ename", "") or "")
        p["saved_pass"] = "통과" in saved
        p["saved_run"] = bool(gcell and gcell.get("execution_count"))
        r = now.get(g)
        p["now_pass"] = bool(r and "통과" in r["now"])
        p["now_error"] = r["error"] if r else None
        sol = "\n".join("".join(cells[k]["source"]) for k in p["solution_cells"])
        p["unanswered"] = bool(re.search(r"^\s*\w[\w, ]*=\s*\.\.\.\s*(#.*)?$", sol, re.M)) or "← 이 줄을 지우고" in sol
        p.pop("_grading_md", None)

OUT.write_text(json.dumps(problems, ensure_ascii=False, indent=1), encoding="utf-8")
for p in problems:
    print(p["id"], "|", p["part"], "|", p["title"], "|", p["target"], "| saved", p["saved_pass"],
          "now", p["now_pass"], "unans" if p["unanswered"] else "", (p["now_error"] or "")[:50])
print(len(problems))
