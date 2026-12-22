"""build_solutions.py - builds solutions.html (the answer-key page).

Reads ../ladder.json (titles, links, stage order) and ../solutions.py (code).
Never reads ../lessons/. Output: solutions.html next to this file.

    python -I -B -X utf8 build_solutions.py
"""
import ast
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = HERE.parent
SRC = (G / "solutions.py").read_text(encoding="utf-8")
LADDER = json.loads((G / "ladder.json").read_text(encoding="utf-8"))
TREE = ast.parse(SRC)
LINES = SRC.splitlines()


def segment(node):
    return "\n".join(LINES[node.lineno - 1:node.end_lineno])


# module-level pieces a solution may depend on
imports = {}   # imported name -> import line
helpers = {}   # helper name -> (order, source)
funcs = {}     # lesson id -> FunctionDef
for i, node in enumerate(TREE.body):
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        for alias in node.names:
            imports[alias.asname or alias.name] = segment(node)
    elif isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name):
                helpers[t.id] = (i, segment(node))
    elif isinstance(node, ast.FunctionDef):
        if node.name.startswith("s") and node.name[1:].isdigit():
            funcs[int(node.name[1:])] = node
        else:
            helpers[node.name] = (i, segment(node))


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | \
           {n.value.id for n in ast.walk(node) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}


def without_docstring(node):
    """The function as written in solutions.py without its docstring: that is the problem's title, which the page shows above it."""
    first = node.body[0]
    if len(node.body) > 1 and isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        return "\n".join(LINES[node.lineno - 1:first.lineno - 1] + LINES[first.end_lineno:node.end_lineno])
    return segment(node)


def snippet(node):
    """The function (without_docstring()), preceded by the imports and helpers it uses."""
    used = names_in(node)
    need = set()
    todo = [h for h in used if h in helpers]
    while todo:
        h = todo.pop()
        if h in need:
            continue
        need.add(h)
        hnode = TREE.body[helpers[h][0]]
        todo += [x for x in names_in(hnode) if x in helpers and x not in need]
        used |= names_in(hnode)
    imp = []
    for name, line in imports.items():
        if name in used and line not in imp:
            imp.append(line)
    parts = []
    if imp:
        parts.append("\n".join(imp))
    for h in sorted(need, key=lambda k: helpers[k][0]):
        parts.append(helpers[h][1])
    parts.append(without_docstring(node))
    return "\n\n\n".join(parts) if len(parts) > 1 else parts[0]


e = html.escape
stages_html = []
done = set()
for st in LADDER["stages"]:
    cards = []
    for it in st["items"]:
        pid = it["id"]
        node = funcs.get(pid)
        done.add(pid)
        code = snippet(node) if node else None
        body = ('<pre class="code" id="code-%d" hidden><code>%s</code></pre>' % (pid, e(code))) if code else \
               '<p class="missing">solutions.py에 이 문제의 풀이가 없습니다.</p>'
        btn = ('<button type="button" class="reveal" id="btn-%d" aria-expanded="false" aria-controls="code-%d">풀이 보기</button>'
               % (pid, pid)) if code else ""
        search = " ".join(str(x) for x in (pid, it["title"], it.get("tool", ""), st["title"], "Lv.%s" % it["level"]))
        cards.append(
            '<article class="prob" data-search="%s">'
            '<div class="row"><span class="lv">Lv.%s</span><h3>%s</h3>%s</div>'
            '<div class="meta"><span class="fn">s%d</span>%s'
            '<a href="%s" target="_blank" rel="noopener">문제 열기 (프로그래머스)</a></div>'
            '<div class="actions">%s</div>%s</article>'
            % (e(search.lower()), it["level"], e(it["title"]),
               ('<span class="tool">%s</span>' % e(it["tool"])) if it.get("tool") else "",
               pid, "", e(it["url"]), btn, body))
    stages_html.append(
        '<section class="stage" data-stage="%d"><header class="stage-head"><span class="step">%d단계</span>'
        '<h2>%s</h2><span class="count">%d문제</span></header><div class="probs">%s</div></section>'
        % (st["n"], st["n"], e(st["title"]), len(st["items"]), "".join(cards)))

extra = sorted(set(funcs) - done)
if extra:
    cards = []
    for pid in extra:
        doc = ast.get_docstring(funcs[pid]) or ""
        cards.append(
            '<article class="prob" data-search="%s"><div class="row"><h3>%s</h3></div>'
            '<div class="meta"><span class="fn">s%d</span>'
            '<a href="https://school.programmers.co.kr/learn/courses/30/lessons/%d" target="_blank" rel="noopener">문제 열기 (프로그래머스)</a></div>'
            '<div class="actions"><button type="button" class="reveal" id="btn-%d" aria-expanded="false" aria-controls="code-%d">풀이 보기</button></div>'
            '<pre class="code" id="code-%d" hidden><code>%s</code></pre></article>'
            % (e(("%d %s" % (pid, doc)).lower()), e(doc), pid, pid, pid, pid, pid, e(snippet(funcs[pid]))))
    stages_html.append('<section class="stage"><header class="stage-head"><h2>사다리에 없는 문제</h2>'
                       '<span class="count">%d문제</span></header><div class="probs">%s</div></section>'
                       % (len(extra), "".join(cards)))

total = sum(len(s["items"]) for s in LADDER["stages"]) + len(extra)
template = (HERE / "solutions.template.html").read_text(encoding="utf-8")
out = template.replace("{{STAGES}}", "\n".join(stages_html)).replace("{{TOTAL}}", str(total)) \
              .replace("{{NSTAGES}}", str(len(LADDER["stages"])))
(HERE / "solutions.html").write_text(out, encoding="utf-8")
print("solutions.html: %d problems in %d stages, %d extra, %d bytes"
      % (total, len(LADDER["stages"]), len(extra), len(out.encode("utf-8"))))
