"""Build wiki-ko.html: the Korean translations in content/*.txt, the licence blocks and the demos, in one page.

usage: python build.py
Inputs (this folder): page.template.html, style.css, demos.js, page.js, content/<key>.txt,
sources/<key>.rev.json (revision id and timestamp fetched from the Wikipedia API), code/*.py with code/*.out.txt,
and ../published.json for the day-2 page URL.

content/*.txt markup (one block per line group):
  @key/@en/@ko/@why     header fields          @anchor ID   id for the next heading
  ## / ### / ####       section headings       $$ ... $$    display TeX (kept verbatim)
  - item / 1. item      lists                  | a | b |    table, first row is the header
  ::note text           translator note        ::fig text   description of an original figure (not reproduced)
  ::skip title | line   section left out       ::class anchor | text   link to the day-2 page
  ::demo name           interactive demo       ::code path  English code file with its recorded output
  [^1]: text            footnote; [^1] inline  inline: $tex$, **bold**, *em*, `code`, [text](url)
"""
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
OUT = HERE / "wiki-ko.html"
ORDER = ["tm", "dh", "er", "cos", "sin", "invtrig", "jac", "gl"]
DEMOS = {"cos", "sines", "atan2", "dh", "rodrigues", "jacobian", "compose2d", "gimbal"}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def inline(text: str, key: str) -> str:
    """Escape HTML, keep $tex$ for MathJax as \\( \\), and apply the small inline markup."""
    parts = re.split(r"(\$[^$]+\$)", text)
    out = []
    for part in parts:
        if part.startswith("$") and part.endswith("$") and len(part) > 2:
            out.append("\\(" + html.escape(part[1:-1], quote=False) + "\\)")
            continue
        codes = []

        def keep_code(m):
            codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
            return f"\x00{len(codes) - 1}\x00"

        t = re.sub(r"`([^`]+)`", keep_code, part)
        t = html.escape(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<!\*)\*(?![\s*])(.+?)(?<![\s*])\*(?!\*)", r"<em>\1</em>", t)
        t = re.sub(r"\[\^(\d+)\]", lambda m: f'<sup><a href="#{key}-fn{m.group(1)}">{m.group(1)}</a></sup>', t)

        def link(m):
            label, url = m.group(1), m.group(2)
            ext = "" if url.startswith("#") else ' target="_blank" rel="noopener"'
            return f'<a href="{html.escape(url)}"{ext}>{label}</a>'

        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)
        t = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)
        out.append(t)
    return "".join(out)


def math_block(tex: str) -> str:
    return '<div class="math-block">\\[' + html.escape(tex.strip("\n"), quote=False) + "\\]</div>"


def parse(path: Path, day2: str, used_demos: list) -> tuple[dict, str]:
    meta, body = {}, []
    lines = read(path).splitlines()
    key = None
    para, items, list_tag, table, skips = [], [], None, [], []
    anchor = None
    counters = [0]

    def flush_para():
        if para:
            body.append("<p>" + inline(" ".join(para), key) + "</p>")
            para.clear()

    def flush_list():
        nonlocal list_tag
        if items:
            body.append(f"<{list_tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{list_tag}>")
            items.clear()
        list_tag = None

    def flush_table():
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table]
            head = "".join(f"<th>{inline(c, key)}</th>" for c in rows[0])
            rest = "".join("<tr>" + "".join(f"<td>{inline(c, key)}</td>" for c in r) + "</tr>" for r in rows[1:])
            body.append(f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{rest}</tbody></table></div>')
            table.clear()

    def flush_skips():
        if skips:
            lis = "".join(f"<li><b>{inline(t, key)}</b>: {inline(d, key)}</li>" for t, d in skips)
            body.append(f'<div class="skips"><p>옮기지 않은 절</p><ul>{lis}</ul></div>')
            skips.clear()

    def flush_all(keep_skips=False):
        flush_para(); flush_list(); flush_table()
        if not keep_skips:
            flush_skips()

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        if line.startswith("@") and not body and not para and line.split(" ", 1)[0] in ("@key", "@en", "@ko", "@why"):
            k, v = line[1:].split(" ", 1)
            meta[k] = v
            key = meta.get("key", key)
            i += 1
            continue
        if line.startswith("@anchor "):
            anchor = line.split(" ", 1)[1].strip()
            i += 1
            continue
        if line == "$$":
            j = i + 1
            while j < len(lines) and lines[j].rstrip() != "$$":
                j += 1
            if j >= len(lines):
                sys.exit(f"{path.name}:{i + 1}: unclosed $$")
            block = math_block("\n".join(lines[i + 1:j]))
            if items:  # display maths that belongs to the current list item
                items[-1] += block
            else:
                flush_para(); flush_table(); flush_skips()
                body.append(block)
            i = j + 1
            continue
        if not line.strip():
            flush_para(); flush_table()
            if items and i + 1 < len(lines) and not re.match(r"^(- |\d+\. )", lines[i + 1]):
                flush_list()
            i += 1
            continue
        m = re.match(r"^(#{2,4}) (.+)$", line)
        if m:
            flush_all()
            level = len(m.group(1)) + 1
            counters[0] += 1
            hid = anchor or f"{key}-s{counters[0]}"
            anchor = None
            body.append(f'<h{level} id="{hid}">{inline(m.group(2), key)}</h{level}>')
            i += 1
            continue
        if line.startswith("::skip "):
            flush_para(); flush_list(); flush_table()
            title, _, desc = line[7:].partition(" | ")
            skips.append((title.strip(), desc.strip()))
            i += 1
            continue
        if line.startswith("::"):
            flush_all()
            kind, _, rest = line[2:].partition(" ")
            rest = rest.strip()
            if kind == "note":
                body.append(f'<aside class="tnote"><span class="tag">역주</span>{inline(rest, key)}</aside>')
            elif kind == "fig":
                body.append(f'<p class="fig"><span class="tag">그림</span>{inline(rest, key)}</p>')
            elif kind == "class":
                anc, _, label = rest.partition(" | ")
                body.append(f'<p class="classlink"><a href="{day2}#{anc.strip()}" target="_blank" rel="noopener">'
                            f'<span>수업 페이지</span> {inline(label.strip(), key)}</a></p>')
            elif kind == "demo":
                if rest not in DEMOS:
                    sys.exit(f"{path.name}:{i + 1}: unknown demo {rest}")
                used_demos.append(rest)
                body.append(f'<figure class="demo" data-demo="{rest}" id="demo-{rest}"><p>데모를 불러오는 중입니다.</p></figure>')
            elif kind == "code":
                src = HERE / rest
                outp = src.with_suffix(".out.txt")
                code = html.escape(read(src).rstrip("\n"), quote=False)
                res = html.escape(read(outp).rstrip("\n"), quote=False) if outp.exists() else "(no recorded output)"
                body.append(f'<figure class="code"><figcaption>{html.escape(src.name)} (영문 코드)</figcaption>'
                            f'<pre><code>{code}</code></pre><p class="outlabel">실행 결과 (Python 3.14, NumPy, SciPy)</p>'
                            f'<pre><code>{res}</code></pre></figure>')
            else:
                sys.exit(f"{path.name}:{i + 1}: unknown directive ::{kind}")
            i += 1
            continue
        m = re.match(r"^\[\^(\d+)\]: (.+)$", line)
        if m:
            flush_all()
            body.append(f'<p class="fn" id="{key}-fn{m.group(1)}"><sup>{m.group(1)}</sup> {inline(m.group(2), key)}</p>')
            i += 1
            continue
        if line.startswith("|"):
            flush_para(); flush_list(); flush_skips()
            table.append(line)
            i += 1
            continue
        m = re.match(r"^(- |\d+\. )(.*)$", line)
        if m:
            flush_para(); flush_table(); flush_skips()
            tag = "ul" if m.group(1) == "- " else "ol"
            if list_tag and list_tag != tag:
                flush_list()
            list_tag = tag
            items.append(inline(m.group(2), key))
            i += 1
            continue
        if items and not para:  # continuation line of a list item
            items[-1] += " " + inline(line.strip(), key)
            i += 1
            continue
        flush_list(); flush_table(); flush_skips()
        para.append(line.strip())
        i += 1
    flush_all()
    for need in ("key", "en", "ko", "why"):
        if need not in meta:
            sys.exit(f"{path.name}: missing @{need}")
    return meta, "\n".join(body)


def licence(meta: dict, rev: dict) -> str:
    page = next(iter(rev["query"]["pages"].values()))
    title = page["title"]
    r = page["revisions"][0]
    revid, ts = r["revid"], r["timestamp"]
    when = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    slug = quote(title.replace(" ", "_"), safe="")
    url = f"https://en.wikipedia.org/wiki/{slug}"
    perma = f"https://en.wikipedia.org/w/index.php?title={slug}&oldid={revid}"
    hist = f"https://en.wikipedia.org/w/index.php?title={slug}&action=history"
    return (
        '<div class="lic"><dl>'
        f"<dt>원문</dt><dd>{html.escape(title)} (영어 위키백과) "
        f'<a href="{url}" target="_blank" rel="noopener">{html.escape(url)}</a></dd>'
        f'<dt>번역한 판</dt><dd>revision <a href="{perma}" target="_blank" rel="noopener">{revid}</a>, '
        f"{when:%Y-%m-%d %H:%M} UTC</dd>"
        f'<dt>저작자</dt><dd>위키백과 기여자들 (<a href="{hist}" target="_blank" rel="noopener">문서 역사</a>)</dd>'
        '<dt>라이선스</dt><dd><a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ko" target="_blank" rel="noopener">'
        "CC BY-SA 4.0</a></dd></dl>"
        "<p>이 글은 위 판을 옮긴 비공식 한국어 번역입니다. 일부 절을 생략했고(아래 점선 상자에 목록), 역주와 데모를 덧붙였습니다. "
        "이 번역도 원문과 같은 CC BY-SA 4.0 라이선스로 공유합니다.</p></div>"
    ), revid, ts, title


def main():
    pub = json.loads(read(HERE.parent / "published.json"))
    day2 = pub["day2"]["url"]
    used_demos, articles, toc, shelf, record = [], [], [], [], []
    for n, key in enumerate(ORDER, 1):
        meta, body = parse(HERE / "content" / f"{key}.txt", day2, used_demos)
        # MathJax 3 sets \operatorname{atan2} as "atan 2" (a gap before the digit); this spelling renders "atan2".
        body = body.replace(r"\operatorname{atan2}", r"\mathop{\mathrm{atan2}}\nolimits")
        if meta["key"] != key:
            sys.exit(f"{key}.txt: @key is {meta['key']}")
        rev = json.loads(read(HERE / "sources" / f"{key}.rev.json"))
        lic, revid, ts, title = licence(meta, rev)
        if title != meta["en"]:
            sys.exit(f"{key}: title {title!r} != @en {meta['en']!r}")
        record.append({"key": key, "title": title, "revid": revid, "timestamp": ts})
        aid = f"a-{key}"
        articles.append(
            f'<article class="wiki" id="{aid}" lang="ko"><header><p class="num">문서 {n} / {len(ORDER)}</p>'
            f'<h2>{html.escape(meta["ko"])}</h2><p class="en" lang="en">{html.escape(meta["en"])}</p>'
            f'<p class="why"><b>수업과의 관계</b> (역주): {inline(meta["why"], key)}</p>{lic}</header>\n{body}\n</article>')
        toc.append(f'<li><a href="#{aid}">{html.escape(meta["ko"])}<small lang="en">{html.escape(meta["en"])}</small></a></li>')
        demos_here = re.findall(r'data-demo="(\w+)"', body)
        shelf.append(f'<li><a href="#{aid}"><b>{html.escape(meta["ko"])}</b><span lang="en">{html.escape(meta["en"])}</span>'
                     f'<em>{"데모 " + str(len(demos_here)) + "개" if demos_here else "읽기"}</em></a></li>')
    missing = DEMOS - set(used_demos)
    if missing:
        sys.exit(f"demos never placed: {sorted(missing)}")
    page = read(HERE / "page.template.html")
    page = (page.replace("{{CSS}}", read(HERE / "style.css"))
            .replace("{{TOC}}", "\n".join(toc))
            .replace("{{SHELF}}", "\n".join(shelf))
            .replace("{{CONTENT}}", "\n".join(articles))
            .replace("{{DAY2}}", day2)
            .replace("{{DEMOS_JS}}", read(HERE / "demos.js"))
            .replace("{{PAGE_JS}}", read(HERE / "page.js")))
    left = re.findall(r"\{\{[A-Z_0-9]+\}\}", page)
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    OUT.write_text(page, encoding="utf-8")
    (HERE / "sources" / "revisions.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(page):,} chars, {len(ORDER)} articles, demos {sorted(set(used_demos))}")


if __name__ == "__main__":
    main()
