"""words.py <page key> <word>...: how often each word stands in the text of a page of the site (tags and scripts left out), with the first two places."""
import html, json, re, sys
from pathlib import Path
S = Path('/home/user/machine-learning/self-study'); d = {p['key']: p for p in json.loads((S / 'site/pages.json').read_text(encoding='utf-8'))['pages']}
k, words = sys.argv[1], sys.argv[2:]; s = (S / d[k]['source']).read_text(encoding='utf-8')
s = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', s); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))
print('==', k, len(t), 'characters')
for w in words:
    m = [x.start() for x in re.finditer(re.escape(w), t, re.I)]
    print(f'{w}: {len(m)}', ' || '.join('...' + t[max(0, i - 45):i + 60] + '...' for i in m[:2]))
