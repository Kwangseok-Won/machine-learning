"""Enter the additions of a chapter page (roadmap/more/<page>.md) in the site. Run once per page, after its worktree is merged and
roadmap/out/<page>.html is built. usage: join_more.py <page> <site version> [<proposal folder>]
Reads links.json, keywords.json and notes.tsv of the proposal (default /home/user/scratch/rm/more/<page>/join). It changes site/pages.json
(source, keywords, summary), site/links.json, decks/read/notes.tsv, hbkb/roadmap.json ("ours") and robotics/published.json."""
import json, re, subprocess, sys
from pathlib import Path
KEY, VERSION = sys.argv[1:3]; J = Path(sys.argv[3] if len(sys.argv) > 3 else f'/home/user/scratch/rm/more/{KEY}/join')
T = Path('/home/user/machine-learning'); R = T / 'self-study'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def write_like(p, d, old):
    """Write JSON in the layout the file has."""
    for ind in (1, 2):
        if json.dumps(json.loads(old), ensure_ascii=False, indent=ind).strip() == old.strip(): break
    else: raise SystemExit(f'{p}: unknown layout')
    p.write_text(json.dumps(d, ensure_ascii=False, indent=ind) + '\n', encoding='utf-8')
head = re.match(r'---\n(.*?)\n---', (R / f'roadmap/more/{KEY}.md').read_text(encoding='utf-8'), re.S).group(1)
meta = dict(l.split(': ', 1) for l in head.split('\n')); lessons = [x.partition(':')[0].strip() for x in meta['lessons'].split(';')]
built = (R / f'roadmap/out/{KEY}.html').read_text(encoding='utf-8')
for a in ('more', *lessons): assert f'id="{a}"' in built, a
# ---- site/pages.json
P = R / 'site/pages.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s); e = next(p for p in d['pages'] if p['key'] == KEY)
assert e['source'] in (meta['base'], f'roadmap/out/{KEY}.html'), e['source']; e['source'] = f'roadmap/out/{KEY}.html'
k = load(J / 'keywords.json') if (J / 'keywords.json').exists() else {}; words = k if isinstance(k, list) else k.get('keywords', []); add = '' if isinstance(k, list) else k.get('summary_add', '')
new = [w for w in words if w.lower() not in {x.lower() for x in e['keywords']} and not re.search('[\uac00-\ud7a3]', w)]; e['keywords'] += new
if not add: print('NO summary_add; the proposal has', [n for n in k] if isinstance(k, dict) else 'a list')
if add and add not in e['summary']: e['summary'] = e['summary'].rstrip() + ' ' + add
write_like(P, d, s); print('pages.json:', len(new), 'keywords;', e['summary'][-160:])
# ---- links and slide notes
if (J / 'links.json').exists(): print(subprocess.run([sys.executable, '/home/user/scratch/rm/add_links.py', str(T), str(J / 'links.json')], capture_output=True, text=True).stdout.strip() or 'LINKS FAILED')
N = R / 'decks/read/notes.tsv'
if (J / 'notes.tsv').exists():
    have = N.read_text(encoding='utf-8'); rows = [l for l in (J / 'notes.tsv').read_text(encoding='utf-8').split('\n') if l.strip() and not l.startswith('#') and not l.startswith('deck\t')]
    rows = [r for r in rows if r not in have]; assert all(len(r.split('\t')) == 5 for r in rows), rows
    N.write_text(have.rstrip('\n') + '\n' + ''.join(r + '\n' for r in rows), encoding='utf-8'); print('notes.tsv:', len(rows), 'rows')
# ---- hbkb: the lesson table leads to our own text
P = R / 'hbkb/roadmap.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s); order = [x for c in d['chapters'] for x in c['lessons']]
for l in lessons: assert l in d['lessons'], l; d['ours'][l] = f'{KEY}#{l}'
d['ours'] = dict(sorted(d['ours'].items(), key=lambda x: order.index(x[0]) if x[0] in order else 999)); write_like(P, d, s); print('roadmap.json:', len(d['ours']), 'lessons are ours')
# ---- published.json
P = R / 'robotics/published.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s)
d[KEY]['more'] = f"Since site version {VERSION} the site takes SP/roadmap/out/{KEY}.html: this page with the section 「더 알아보기」 before its glossary, made by SP/roadmap/build.py from SP/roadmap/more/{KEY}.md (lessons of the Robotics Roadmap: {', '.join(lessons)})."
write_like(P, d, s); print('published.json ok')
