"""Tests of the notebook pages: python -X utf8 test_notebooks.py [--from-pages]. Last line: ALL CHECKS PASSED.

Builds the pages in memory with build_notebooks.py and checks
0. the pages in out/ are what the source builds now (a change of the source without a build shows here);
1. every notebook is on its page with all its cells, in order, with the learner's execution counts;
2. ids are unique, every link inside a page lands, links between the notebook pages land on an id there;
3. every picture has width and height that match the PNG, and the per-page manifests list exactly the pictures;
4. privacy: on the pages, in the runner's files (base64 on the page) and in the records of runs/notebooks/ no private
   name, no e-mail address but the made-up examples and no invitation; on the pages and in the runner's files no user
   folder, course folder, members folder or session folder; on the pages no line of a Programmers statement and no
   value of any cell or notebook metadata; our own sentences keep the writing rules;
5. the Markdown renderer and the highlighter on unit cases, and every code cell highlighted without loss;
6. the runner: its config (Pyodide pinned, the files as the exercise repository has them), the inlined sources equal
   the files in nb/, the answers for input() equal the kernel run's, nothing that makes the site attach its editor
   at load, no MathJax, the claude:search line after the title;
7. the records of the two runs (kernel.json, browser.json) cover every code cell, and the page says of a cell what
   they say;
8. with node: nb/pure.js gives the same HTML as the build's Python helpers on every saved output.

--from-pages reads the notebooks from out/ (see build_notebooks.py) and leaves out what needs the repository: the
metadata values of 4, the bytes of the runner's files in 6, and 8.
"""

from __future__ import annotations

import base64
import importlib.util
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build_notebooks", HERE / "build_notebooks.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

FAILS: list[str] = []
COUNT = 0


def check(ok: bool, what: str) -> None:
    global COUNT
    COUNT += 1
    if not ok:
        FAILS.append(what)
        print("FAIL:", what)


def section_of(page: str, stem: str) -> str:
    m = re.search(r'<section class="nb" data-nb="' + re.escape(stem) + r'">(.*?)</section>', page, re.DOTALL)
    return m.group(1) if m else ""


FROM_PAGES = "--from-pages" in sys.argv[1:]
R = B.build(FROM_PAGES)
D, PAGES, PICS = R["data"], R["pages"], R["pictures"]
FILE_OF = {key: fname for key, fname, *_ in B.PAGES}
check(not B.PROBLEMS.items, f"build problems: {B.PROBLEMS.items}")
check(len(D.notebooks) == 47, f"{len(D.notebooks)} notebooks")

# 0. out/ and the source
for fname, page in PAGES.items():
    built = B.OUT / fname
    check(built.exists() and built.read_bytes().decode("utf-8") == page, f"out/{fname} is not what the source builds: build again")

# 1. notebooks and cells
for n in D.notebooks:
    page = PAGES[FILE_OF[n["page"]]]
    sec = section_of(page, n["stem"])
    check(bool(sec), f"{n['stem']}: no section on {n['page']}")
    cells = n["nb"]["cells"]
    code = [c for c in cells if c["cell_type"] == "code"]
    check(sec.count('<div class="cell code"') == len(code), f"{n['stem']}: code cells")
    check(sec.count('<div class="cell md"') == len(cells) - len(code), f"{n['stem']}: markdown cells")
    shown = re.findall(r'<span class="pr">In \[([^\]]*)\]:</span>', sec)
    want = [str(c.get("execution_count")) if c.get("execution_count") else " " for c in code]
    check(shown == want, f"{n['stem']}: execution counts")
    ids = re.findall(r'<div class="cell code" id="([^"]+)"', sec)
    check(ids == [f"{n['anchor']}-c{i}" for i, c in enumerate(cells) if c["cell_type"] == "code"],
          f"{n['stem']}: cell ids")
    check(f'<h2 id="{n["anchor"]}">' in sec or f'<h2 id="{n["anchor"]}">' in page, f"{n['stem']}: heading id")
    for i, c in enumerate(cells):  # the answers for input() are the kernel run's
        if c["cell_type"] != "code" or not B.uses_input("".join(c["source"])):
            continue
        m = re.search(r'id="' + re.escape(f"{n['anchor']}-c{i}") + r"\"[^>]*data-answers='([^']*)'", sec)
        check(bool(m), f"{n['stem']} cell {i}: input() cell without data-answers")
        if m:
            got = json.loads(B.html.unescape(m.group(1)))
            fed = [a for _p, a in n["kernel"]["fed"].get(str(i), [])]
            check(got == fed and bool(fed), f"{n['stem']} cell {i}: answers {got} != fed {fed}")
for key, fname, *_ in B.PAGES[1:]:
    on_page = re.findall(r'<section class="nb" data-nb="([^"]+)">', PAGES[fname])
    check(on_page == [n["stem"] for n in D.notebooks if n["page"] == key], f"{fname}: notebooks or their order")

# 2. ids and links
ids_of = {}
for fname, page in PAGES.items():
    ids = re.findall(r'\bid="([^"]+)"', page)
    check(len(ids) == len(set(ids)), f"{fname}: repeated ids")
    ids_of[fname] = set(ids)
    for target in re.findall(r'href="#([^"]+)"', page):
        check(target in ids_of[fname], f"{fname}: #{target} has no target")
site = D.targets.site_url
for fname, page in PAGES.items():
    for key, anchor in re.findall(re.escape(B.att(site)) + r"#(\w+)(?:/([\w-]+))?\"", page):
        if key in FILE_OF:
            check(not anchor or anchor in ids_of[FILE_OF[key]], f"{fname}: link to {key}#{anchor} lands nowhere")
        else:
            check(key in D.targets.by_key, f"{fname}: link to unknown site page {key}")
check(len(re.findall(r"<tr><td><a ", PAGES["notebooks.html"].split('id="list"')[1].split("</table>")[0])) == 47,
      "overview: the list has 47 rows")

# 3. pictures
for key, pics in PICS.items():
    page = PAGES[FILE_OF[key]]
    imgs = re.findall(r'<img src="nb-img/([^"]+)" width="(\d+)" height="(\d+)" alt="([^"]+)"', page)
    body = page.split('<script type="application/json" id="nb-config">')[0]  # the runner's sources follow
    check(len(imgs) == len(pics) == body.count("<img"), f"{key}: pictures")
    for (name, w, h, alt), p in zip(imgs, pics, strict=False):
        check(name == p.name and (int(w), int(h)) == struct.unpack(">II", p.data[16:24]), f"{key}: {name} size")
        check(bool(alt.strip()), f"{key}: {name} alt")
    manifest = B.OUT / f"{key}.files.json"
    if manifest.exists():
        listed = json.loads(manifest.read_text(encoding="utf-8"))
        check(set(listed) == {f"nb-img/{p.name}" for p in pics}, f"{key}: manifest")
        for served, rel in listed.items():
            f = B.OUT / rel
            check(f.exists() and f.read_bytes() == next(p.data for p in pics if served.endswith(p.name)),
                  f"{key}: {rel} on disk")

# 4. privacy
meta_values = set()


def strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


for n in D.notebooks:
    shown_text = json.dumps([c.get("source") for c in n["nb"]["cells"]] + [c.get("outputs") for c in n["nb"]["cells"]],
                            ensure_ascii=False)
    for v in list(strings(n["nb"].get("metadata", {}))) + [s for c in n["nb"]["cells"] for s in strings(c.get("metadata", {}))]:
        if (len(v) >= 8 and v not in shown_text and not re.fullmatch(r"[\w .:/()-]+", v)) or (len(v) >= 12 and v not in shown_text):
            meta_values.add(v)

def leaks(text: str, paths: bool = True) -> list[str]:
    """What must not reach a reader: private names, addresses, invitations and personal paths in this text."""
    found = [name for name, pattern in B.PATH_LEAKS.items() if paths and re.search(pattern, text, re.IGNORECASE)]
    if B.G.private_names(text) or B.mask_names(text) != text:
        found.append("a private name")
    found += [f"e-mail address {m.group(0)}" for m in B.G.EMAIL.finditer(text) if m.group(0) not in B.ALLOWED_EMAILS]
    if B.G.INVITE.search(text):
        found.append("an invitation link")
    return found


for fname, page in PAGES.items():
    check(not leaks(page), f"{fname}: {leaks(page)[:4]}")
    for m in re.finditer("appdata", page, re.IGNORECASE):
        check(bool(re.search(r"&lt;사용자 폴더&gt;(\\\\|\\|/)$", page[max(0, m.start() - 40):m.start()])),
              f"{fname}: AppData outside a masked user folder")
    leaked = [v for v in meta_values if v in page or B.esc(v) in page]
    check(not leaked, f"{fname}: {len(leaked)} metadata values")
    check("members" not in re.sub(r"\bmembers\b(?! *[\\/])", "", page), f"{fname}: a members path")
check(FROM_PAGES or len(meta_values) > 0, "metadata values found to test against")
for f in sorted((B.EXD / "runs" / "notebooks").iterdir()):
    found = leaks(f.read_text(encoding="utf-8"), paths=False)  # the survey of 2026-12-08 kept the paths it printed
    check(not found, f"runs/notebooks/{f.name}: {found[:4]}")
for n in D.notebooks:
    for i, c in enumerate(n["nb"]["cells"]):
        if c["cell_type"] != "code":
            continue
        shown = re.search(r'id="' + re.escape(f"{n['anchor']}-c{i}") + r'"[^>]*>.*?<pre class="nbcode">(.*?)</pre>',
                          PAGES[FILE_OF[n["page"]]], re.DOTALL)
        lines = B._plain(shown.group(1)).split("\n")
        check(B.cut_statements("\n".join(lines)) == "\n".join(lines), f"{n['stem']} cell {i}: a line of a statement")
# Our own sentences: everything outside the cells, the scripts and the style.
for fname, page in PAGES.items():
    own = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.DOTALL)
    own = re.sub(r'<div class="cell .*?(?=\n<div class="cell |\n</section>)', " ", own, flags=re.DOTALL)
    own = B.html.unescape(re.sub(r"<[^>]+>", " ", own))
    for pattern, what in ((r"[\u2013\u2014]", "dash"), (r"!", "exclamation mark"), (r"[이가] 아니라", "'A가 아니라 B'"),
                          (r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "emoji")):
        m = re.search(pattern, own)
        check(not m, f"{fname}: {what} in our text: {own[max(0, m.start() - 30):m.end() + 30]!r}" if m else "")

# 5. renderers
MD = [
    ("# T", '<p class="mdh mdh1" role="heading" aria-level="3">T</p>'),
    ("### T ###", '<p class="mdh mdh3" role="heading" aria-level="5">T</p>'),
    ("T\n===", '<p class="mdh mdh1" role="heading" aria-level="3">T</p>'),
    ("T\n---", '<p class="mdh mdh2" role="heading" aria-level="4">T</p>'),
    ("a\n\n---\n\nb", "<p>a</p>\n<hr>\n<p>b</p>"),
    ("- a\n- b", "<ul>\n<li>a</li>\n<li>b</li>\n</ul>"),
    ("1. a\n2. b", "<ol>\n<li>a</li>\n<li>b</li>\n</ol>"),
    ("3. a", '<ol start="3">\n<li>a</li>\n</ol>'),
    ("- a\n  - b\n- c", "<ul>\n<li>a\n<ul>\n<li>b</li>\n</ul></li>\n<li>c</li>\n</ul>"),
    ("- a\nlazy", "<ul>\n<li>a\nlazy</li>\n</ul>"),
    ("| a | b |\n|:--|--:|\n| 1 | 2 |",
     ('<div class="tbl"><table><thead><tr><th>a</th><th class="r">b</th></tr></thead><tbody><tr><td>1</td>'
      '<td class="r">2</td></tr></tbody></table></div>')),
    ("<details>\n<summary>힌트</summary>\n\n`x`\n\n</details>",
     "<details>\n<summary>힌트</summary>\n<p><code>x</code></p>\n</details>"),
    ("**b** *i* _i_ __b__ ***bi***",
     "<p><strong>b</strong> <em>i</em> <em>i</em> <strong>b</strong> <strong><em>bi</em></strong></p>"),
    ("snake_case_name and 2_000", "<p>snake_case_name and 2_000</p>"),
    ("`` a`b ``", "<p><code>a`b</code></p>"),
    ("<p>raw</p> <br>", "<p>&lt;p&gt;raw&lt;/p&gt; &lt;br&gt;</p>"),
    ("see https://example.com/a_(b).",
     '<p>see <a href="https://example.com/a_(b)" target="_blank" rel="noopener">https://example.com/a_(b)</a>.</p>'),
    ("[doc](https://docs.python.org/3/)",
     '<p><a href="https://docs.python.org/3/" target="_blank" rel="noopener">doc</a></p>'),
    ("[https://a.example/b](https://a.example/b)",  # one link, not a link inside a link
     '<p><a href="https://a.example/b" target="_blank" rel="noopener">https://a.example/b</a></p>'),
    ("```python\nx = 1 < 2\n```", "<pre><code>x = 1 &lt; 2</code></pre>"),
    ("> q\n> r", "<blockquote><p>q\nr</p></blockquote>"),
    ("a \\*b\\*", "<p>a *b*</p>"),
]
for src, want in MD:
    got = B.render_md(src)
    check(got == want, f"render_md({src!r}) = {got!r}, want {want!r}")
h = B.highlight('def f(x):\n    return "a" + str(x)  # c\n')
check('<span class="hl-k">def</span> <span class="hl-f">f</span>' in h, "highlight: def name")
check('<span class="hl-s">"a"</span>' in h and '<span class="hl-c"># c</span>' in h, "highlight: string and comment")
check('<span class="hl-b">str</span>' in h, "highlight: builtin")
check('ax.set(' in B.highlight("ax.set(xticklabels=[])\n"), "highlight: a method named like a builtin stays plain")
check('<span class="hl-s">f"{x:&gt;3} {y!r}"</span>' in B.highlight('print(f"{x:>3} {y!r}")\n'), "highlight: f-string")
for n in D.notebooks:
    for i, c in enumerate(n["nb"]["cells"]):
        if c["cell_type"] == "code":
            src = B.scrub("".join(c["source"]).replace("\r\n", "\n"))
            check(B._plain(B.highlight(src)) == src, f"{n['stem']} cell {i}: highlighting changed the code")
check(not B.HIGHLIGHT_FALLBACK, f"cells left plain: {B.HIGHLIGHT_FALLBACK}")

# 6. the runner
examples = {}
SOURCES = {name: (B.SRC / name).read_bytes().decode("utf-8").replace("\r\n", "\n")
           for name in ("worker.js", "kernel.py", "pure.js", "runner.js", "nb.css")}
for key, fname, *_ in B.PAGES:
    page = PAGES[fname]
    check(not re.search(r"tex-svg|window\.MathJax", page), f"{fname}: MathJax")
    check(bool(re.search(r"<title>[^<]+</title>\n<meta name=\"claude:search\" content=\"[^\"]{40,600}\">", page)),
          f"{fname}: claude:search after the title")
    for bad in ("<pre data-lang=", "data-code-src", '<figure class="code">', '<pre class="src'):
        check(bad not in page, f"{fname}: {bad} would make the site load its editor at once")
    check(SOURCES["nb.css"] in page, f"{fname}: nb.css")
    if key == "notebooks":
        check('id="nb-config"' not in page, "overview: no runner")
        continue
    for name in ("worker.js", "kernel.py", "pure.js", "runner.js"):
        check(SOURCES[name] in page, f"{fname}: {name} inlined")
    cfg = json.loads(re.search(r'<script type="application/json" id="nb-config">(.*?)</script>', page, re.DOTALL).group(1))
    check(cfg["pyodide"] == B.PYODIDE["url"] and re.fullmatch(r"https://cdn\.jsdelivr\.net/pyodide/v[\d.]+/full/",
                                                               cfg["pyodide"]), f"{fname}: Pyodide url")
    check(page.count('<script defer src="../editor.js"></script>') == 1, f"{fname}: shared editor script")
    names = (B.SP / "decks/interactive/runtime_names.py").read_text(encoding="utf-8")
    check(f'{SOURCES["kernel.py"]}\n{names}</script>' in page, f"{fname}: completion helper in kernel")
    check(all(re.fullmatch(r"(docs|src)/[\w./-]+", p) and ".env" not in p and "owm_test" not in p for p in cfg["files"]),
          f"{fname}: runner file paths")
    for p, b64 in cfg["files"].items():
        raw = base64.b64decode(b64)
        check(FROM_PAGES or raw == (B.EX / p).read_bytes(), f"{fname}: {p} differs from the repository")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("cp949")
        check(not leaks(text), f"{fname}: {p}: {leaks(text)[:4]}")  # base64 hides it from the check of the page
    for cell_id, source in cfg["examples"].items():
        check(cell_id not in examples and f'class="cell code" id="{cell_id}"' in page, f"{fname}: example {cell_id}")
        check(not B.skip_reason(source), f"{cell_id}: example uses a network request")
        examples[cell_id] = source
    check(cfg["why"] == B.WHY_KO, f"{fname}: the reasons in the runner's config")
    check(page.count('<div class="nbrun" hidden>') == page.count('<section class="nb"'), f"{fname}: run bars")
    check("ctools" not in page.split("<script")[0].split("<style")[0], f"{fname}: cell tools in the static page")

check(examples == B.EXAMPLES, "all examples belong to a notebook page")

# 7. the two runs
check(set(D.browser["notebooks"]) == {n["stem"] for n in D.notebooks}, "browser.json: notebooks")
for n in D.notebooks:
    sec = section_of(PAGES[FILE_OF[n["page"]]], n["stem"])
    code = {str(i) for i, c in enumerate(n["nb"]["cells"]) if c["cell_type"] == "code"}
    for name in ("kernel", "browser"):
        run = n[name]
        check(set(run["cells"]) == code, f"{n['stem']}: {name}.json covers other cells")
        counts = {k: sum(1 for c in run["cells"].values() if c["compare"] == k) for k in run["compare"]}
        check(counts == run["compare"] and sum(counts.values()) == len(code), f"{n['stem']}: {name}.json counts")
    for i, c in n["browser"]["cells"].items():
        m = re.search(r'id="' + re.escape(f"{n['anchor']}-c{i}") + r'"([^>]*)>', sec)
        if c["status"] != "ok":
            # In practice worksheets the learner's answer precedes a heading and the grading cell.
            index = int(i)
            source = "".join(n["nb"]["cells"][index]["source"])
            grading = n["stem"].startswith("py-practice-") and "assert " in source
            target = index - 2 if grading else index
            check(f"{n['anchor']}-c{target}" in examples, f"{n['stem']} cell {i}: missing example")
            if grading:
                check(f"{n['anchor']}-c{i}" not in examples, f"{n['stem']} cell {i}: replaced the grader")
        why = re.search(r'data-why="([^"]*)"', m.group(1))
        check((why.group(1) if why else None) == c["why"], f"{n['stem']} cell {i}: the reason")
        check(c["why"] is None or c["why"] in B.WHY_KO, f"{n['stem']} cell {i}: unknown reason {c['why']}")
        # each_run stands also under a cell that matched by chance; the runner shows it only where the outputs differ
        check(c["why"] in (None, "each_run") or c["compare"] not in ("same", "skipped"), f"{n['stem']} cell {i}: a reason for no difference")
        check((c["status"] == "error") == (n["kernel"]["cells"][i]["status"] == "error"),
              f"{n['stem']} cell {i}: an error in one run only")
    check(f"{n['kernel']['compare']['same']}개(브라우저에서는 {n['browser']['compare']['same']}개)" in sec,
          f"{n['stem']}: the counts in the heading")

# 8. nb/pure.js against the build's Python helpers on every saved output
node = shutil.which("node")
if FROM_PAGES:
    print("from the pages: the metadata values, the runner's files and the comparison with nb/pure.js were skipped")
elif node:
    cases = {"ansi": [], "cr": [], "table": [], "skip": []}
    for n in D.notebooks:
        for c in n["nb"]["cells"]:
            if c["cell_type"] == "code":
                cases["skip"].append("".join(c["source"]))
            for o in c.get("outputs", []):
                if o.get("output_type") == "error":
                    cases["ansi"].append("\n".join(o.get("traceback") or []))
                elif o.get("output_type") == "stream":
                    cases["cr"].append("".join(o.get("text", "")))
                    cases["ansi"].append("".join(o.get("text", "")))
                elif "text/html" in o.get("data", {}):
                    cases["table"].append("".join(o["data"]["text/html"]))
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.json", Path(tmp) / "out.json"
        src.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
        run = subprocess.run([node, str(HERE / "test_notebooks.js"), "--compare", str(src), str(dst)],
                             capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=120,
                             check=False)
        check(run.returncode == 0 and dst.exists(), f"node --compare failed: {run.stdout[-300:]} {run.stderr[-300:]}")
        if dst.exists():
            js = json.loads(dst.read_text(encoding="utf-8"))
            py = {"ansi": [B.ansi_to_html(t) for t in cases["ansi"]], "cr": [B.apply_cr(t) for t in cases["cr"]],
                  "table": [B.sanitize_table(t) for t in cases["table"]], "skip": [B.skip_reason(t) for t in cases["skip"]]}
            for kind in cases:
                diff = [i for i, (a, b) in enumerate(zip(py[kind], js[kind], strict=True)) if a != b]
                check(not diff, f"pure.js and the build differ on {len(diff)} {kind} cases, first {diff[:3]}")
            check(len(cases["table"]) > 0 and any(t is not None for t in py["table"]), "saved tables to compare")
            print(f"compared with pure.js: {', '.join(f'{k} {len(v)}' for k, v in cases.items())}")
else:
    print("node not found: the comparison with nb/pure.js was skipped")

if FAILS:
    print(f"{len(FAILS)} of {COUNT} checks FAILED")
    sys.exit(1)
print(f"{COUNT} checks; ALL CHECKS PASSED")
