"""Build materials-ko.html: Korean study translations of the learner's reference PDFs, the Modern Robotics map,
and the demos, in one page.

usage: python build.py
Inputs (this folder): page.template.html, extra.css, demos.js, content/<key>.txt, code/*.py with code/*.out.txt.
Shared with the wiki page (read only): ../wiki/style.css, ../wiki/page.js and the helper block of ../wiki/demos.js.
Links: ../published.json (day-2 page and wiki page URLs).

content/*.txt markup (one block per line group):
  @key/@ko/@en/@why/@badge  header fields         @info label | value   one row of the source card
  @anchor ID                id for the next heading
  ## / ### / ####           section headings       $$ ... $$    display TeX (kept verbatim)
  - item / 1. item          lists                  | a | b |    table, first row is the header
  ::note text               translator note        ::fig text   description of an original figure
  ::diff text               one item of the "교재와 다른 점" box (consecutive lines share one box)
  ::skip title | line       part left out          ::class anchor | text   link to the day-2 page
  ::wiki anchor | text      link to the wiki page  ::demo name  interactive demo
  ::code path               English code file with its recorded output
  [^1]: text                footnote; [^1] inline  inline: $tex$, **bold**, *em*, `code`, [text](url)
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
WIKI = HERE.parent / "wiki"
OUT = HERE / "materials-ko.html"
ORDER = ["guide", "mr", "dh", "ece", "persp", "mih", "png", "rod", "mit"]
DEMOS = {"dhcompare", "displace", "persp"}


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


def parse(path: Path, links: dict, used_demos: list) -> tuple[dict, str]:
    meta, info, body = {}, [], []
    lines = read(path).splitlines()
    key = None
    para, items, list_tag, table, skips, diffs = [], [], None, [], [], []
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
            body.append(f'<div class="skips"><p>옮기지 않은 부분</p><ul>{lis}</ul></div>')
            skips.clear()

    def flush_diffs():
        if diffs:
            lis = "".join(f"<li>{x}</li>" for x in diffs)
            body.append(f'<aside class="diff"><p class="diff-h">교재와 다른 점</p><ul>{lis}</ul></aside>')
            diffs.clear()

    def flush_all():
        flush_para(); flush_list(); flush_table(); flush_skips(); flush_diffs()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("@info "):
            label, _, value = line[6:].partition(" | ")
            info.append((label.strip(), value.strip()))
            i += 1
            continue
        if line.startswith("@") and not body and not para and line.split(" ", 1)[0] in ("@key", "@en", "@ko", "@why", "@badge"):
            k, v = line[1:].split(" ", 1)
            meta[k] = v
            key = meta.get("key", key)
            i += 1
            continue
        if line.startswith("@anchor "):
            anchor = line.split(" ", 1)[1].strip()
            i += 1
            continue
        if line == "```":
            j = i + 1
            while j < len(lines) and lines[j].rstrip() != "```":
                j += 1
            if j >= len(lines):
                sys.exit(f"{path.name}:{i + 1}: unclosed code fence")
            flush_all()
            code = html.escape("\n".join(lines[i + 1:j]), quote=False)
            body.append(f'<figure class="code"><figcaption>원문 코드 (Mathematica, 원문 그대로)</figcaption>'
                        f'<pre lang="en"><code>{code}</code></pre></figure>')
            i = j + 1
            continue
        if line == "$$":
            j = i + 1
            while j < len(lines) and lines[j].rstrip() != "$$":
                j += 1
            if j >= len(lines):
                sys.exit(f"{path.name}:{i + 1}: unclosed $$")
            block = math_block("\n".join(lines[i + 1:j]))
            if items:
                items[-1] += block
            else:
                flush_para(); flush_table(); flush_skips(); flush_diffs()
                body.append(block)
            i = j + 1
            continue
        if not line.strip():
            flush_para(); flush_table()
            if items and i + 1 < len(lines) and not re.match(r"^(- |\d+\. |\$\$)", lines[i + 1]):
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
            flush_para(); flush_list(); flush_table(); flush_diffs()
            title, _, desc = line[7:].partition(" | ")
            skips.append((title.strip(), desc.strip()))
            i += 1
            continue
        if line.startswith("::diff "):
            flush_para(); flush_list(); flush_table(); flush_skips()
            diffs.append(inline(line[7:].strip(), key))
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
            elif kind in ("class", "wiki"):
                anc, _, label = rest.partition(" | ")
                base, tag = (links["day2"], "수업 페이지") if kind == "class" else (links["wiki"], "위키 번역")
                body.append(f'<p class="classlink"><a href="{base}#{anc.strip()}" target="_blank" rel="noopener">'
                            f'<span>{tag}</span>{inline(label.strip(), key)}</a></p>')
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
                            f'<pre><code>{code}</code></pre><p class="outlabel">실행 결과 (Python 3.14, NumPy)</p>'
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
            flush_para(); flush_list(); flush_skips(); flush_diffs()
            table.append(line)
            i += 1
            continue
        m = re.match(r"^(- |\d+\. )(.*)$", line)
        if m:
            flush_para(); flush_table(); flush_skips(); flush_diffs()
            tag = "ul" if m.group(1) == "- " else "ol"
            if list_tag and list_tag != tag:
                flush_list()
            list_tag = tag
            items.append(inline(m.group(2), key))
            i += 1
            continue
        if items and not para:
            items[-1] += " " + inline(line.strip(), key)
            i += 1
            continue
        flush_list(); flush_table(); flush_skips(); flush_diffs()
        para.append(line.strip())
        i += 1
    flush_all()
    for need in ("key", "en", "ko", "why", "badge"):
        if need not in meta:
            sys.exit(f"{path.name}: missing @{need}")
    meta["info"] = info
    return meta, "\n".join(body)


def source_card(meta: dict) -> str:
    if not meta["info"]:
        return ""
    rows = "".join(f"<dt>{html.escape(k)}</dt><dd>{inline(v, meta['key'])}</dd>" for k, v in meta["info"])
    return f'<div class="lic"><dl>{rows}</dl></div>'


def wiki_helpers() -> str:
    """The helper block of the wiki demos (DOM/SVG builders, sliders, 2-D and 3-D math), reused verbatim."""
    src = read(WIKI / "demos.js")
    start = src.index("  const NS = ")
    end = src.index("  // ---------- 1. law of cosines")
    return src[start:end]


def main():
    pub = json.loads(read(HERE.parent / "published.json"))
    links = {"day2": pub["day2"]["url"], "wiki": pub["wiki"]["url"]}
    used_demos, articles, toc, shelf = [], [], [], []
    for n, key in enumerate(ORDER, 1):
        meta, body = parse(HERE / "content" / f"{key}.txt", links, used_demos)
        body = body.replace(r"\operatorname{atan2}", r"\mathop{\mathrm{atan2}}\nolimits")
        if meta["key"] != key:
            sys.exit(f"{key}.txt: @key is {meta['key']}")
        aid = f"a-{key}"
        articles.append(
            f'<article class="wiki" id="{aid}" lang="ko"><header><p class="num">{html.escape(meta["badge"])}</p>'
            f'<h2>{html.escape(meta["ko"])}</h2><p class="en" lang="en">{html.escape(meta["en"])}</p>'
            f'<p class="why"><b>수업과의 관계</b>: {inline(meta["why"], key)}</p>{source_card(meta)}</header>\n{body}\n</article>')
        toc.append(f'<li><a href="#{aid}">{html.escape(meta["ko"])}<small lang="en">{html.escape(meta["en"])}</small></a></li>')
        demos_here = re.findall(r'data-demo="(\w+)"', body)
        shelf.append(f'<li><a href="#{aid}"><b>{html.escape(meta["ko"])}</b><span lang="en">{html.escape(meta["en"])}</span>'
                     f'<em>{html.escape(meta["badge"])}{" · 데모 " + str(len(demos_here)) + "개" if demos_here else ""}</em></a></li>')
    missing = DEMOS - set(used_demos)
    if missing:
        sys.exit(f"demos never placed: {sorted(missing)}")
    demos_js = read(HERE / "demos.js").replace("/*{{WIKI_HELPERS}}*/", wiki_helpers())
    page = read(HERE / "page.template.html")
    page = (page.replace("{{CSS}}", read(WIKI / "style.css") + "\n" + read(HERE / "extra.css"))
            .replace("{{TOC}}", "\n".join(toc))
            .replace("{{SHELF}}", "\n".join(shelf))
            .replace("{{CONTENT}}", "\n".join(articles))
            .replace("{{DAY2}}", links["day2"])
            .replace("{{WIKI}}", links["wiki"])
            .replace("{{DEMOS_JS}}", demos_js)
            .replace("{{PAGE_JS}}", read(WIKI / "page.js")))
    left = re.findall(r"\{\{[A-Z_0-9]+\}\}", page)
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.name}: {len(page):,} chars, {len(ORDER)} blocks, demos {sorted(set(used_demos))}")


if __name__ == "__main__":
    main()
