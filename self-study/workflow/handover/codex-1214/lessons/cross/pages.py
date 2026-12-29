"""pages.py <out folder>: the text of every page of the site as one line per heading, paragraph, list item, table row and code block: <page key>.txt with
lines `#<anchor of the section>\t<text>`. Formulas stay as TeX. For searching facts across pages; the sources to edit are named in sources.tsv."""
import html, json, re, sys
from pathlib import Path
S = Path('/home/user/scratch/wt-x/self-study'); O = Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True)
rows = []
for p in json.loads((S / 'site/pages.json').read_text(encoding='utf-8'))['pages']:
    src = p.get('source')
    if not src or not (S / src).exists(): continue
    s = (S / src).read_text(encoding='utf-8'); s = re.sub(r'(?s)<(script|style|svg)\b.*?</\1>', ' ', s)
    out, here = [], ''
    for m in re.finditer(r'(?s)<(h[1-6]|p|li|tr|pre|figcaption|summary|dt|dd)\b([^>]*)>(.*?)(?=<(?:h[1-6]|p|li|tr|pre|figcaption|summary|dt|dd|/section|/table|/ul|/ol|/dl)\b)', s):
        a = re.search(r'\bid="([^"]+)"', m[2])
        if m[1][0] == 'h' and a: here = a[1]
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m[3]))).strip()
        if t: out.append(f'#{here}\t{t}')
    (O / f"{p['key']}.txt").write_text('\n'.join(out) + '\n', encoding='utf-8'); rows.append(f"{p['key']}\t{src}\t{len(out)} lines\t{sum(map(len, out))} characters")
(O / 'index.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8'); print(len(rows), 'pages')
