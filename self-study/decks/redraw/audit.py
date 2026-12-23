"""Look for pages of ../redrawn/<id>.json that a rule may have read wrong. usage: audit.py [<deck id> ...]"""
import html, json, re, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "redrawn"
CODE = re.compile(r"^\s*(?:def \w+|return\b|import \w+|from \w+ import|for .+ in .+:|\w[\w.\[\], ]* = [\w.]+\(|print\()")
strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s))


def faults(page):
    h, out = page["html"], []
    for m in re.finditer(r'<svg viewBox="0 0 (\d+) (\d+)" style="--w:(\d+)"[^>]*>(.*?)</svg>', h, re.S):
        w, hh, pw, body = int(m[1]), int(m[2]), int(m[3]), m[4]
        k = w / max(pw, 1)
        n = len(re.findall(r"<(?:rect|path|circle|ellipse)", body)); t = len(re.findall(r"<text", body))
        if hh / k < 12 or pw < 14: out.append(f"stray figure {pw}x{hh / k:.0f}")
        elif n <= 2 and t: out.append(f"figure of {n} shapes with {t} texts, {pw}x{hh / k:.0f}")
        words = sum(len(strip(x)) for x in re.findall(r"<text[^>]*>.*?</text>", body))
        if words > 420: out.append(f"figure with {words} letters")
        if len(m[0]) > 350_000: out.append(f"figure of {len(m[0]) // 1000} KB")
    prose = re.sub(r"<(pre|svg|table)\b.*?</\1>", "", h, flags=re.S)
    lines = [strip(x) for x in re.split(r"</?p[^>]*>|<br>", prose)]
    c = sum(bool(CODE.match(x)) for x in lines)
    if c >= 2: out.append(f"{c} lines of code outside pre")
    for x in re.findall(r"(?<=[.?!])(?:</[bi]>)?<b[^>]*>[^<]{2,}", prose): out.append("heading glued to a sentence: " + strip(x)[:24])
    if page["kind"] == "slide" and "<h3>" not in h: out.append("no title")
    for tb in re.findall(r"<table>.*?</table>", h, re.S):
        rows = re.findall(r"<tr>(.*?)</tr>", tb, re.S)
        cells = [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S) for r in rows]
        spans = [sum(int(v) for v in re.findall(r'colspan="(\d+)"', r)) + len([1 for x in re.findall(r"<t[dh][^>]*>", r) if "colspan" not in x]) for r in rows]
        if "rowspan" not in tb and len(set(spans)) > 1: out.append(f"table rows of {min(spans)} to {max(spans)} cells")
        empty = sum(not strip(x).strip() for r in cells for x in r); total = sum(len(r) for r in cells)
        if total and empty > 0.34 * total: out.append(f"table with {empty} of {total} cells empty")
        if max(map(len, cells), default=0) == 1 and len(rows) > 1: out.append("table of one column")
    if len(re.findall(r'class="cols"', h)) > 5: out.append(f"{len(re.findall('class=.cols', h))} column groups")
    return out


for path in sorted(OUT.glob("*.json")):
    if sys.argv[1:] and path.stem not in sys.argv[1:]: continue
    pages = json.loads(path.read_text(encoding="utf-8"))["pages"]
    bad = [(p["n"], f) for p in pages if (f := faults(p))]
    print(f"== {path.stem}: {len(pages)} pages, {len(bad)} to look at, {sum(len(p['html'].encode()) for p in pages):,} bytes")
    for n, f in bad: print(f"  {n}: {'; '.join(f)}")
