"""Add see-also links (a list of {from, to, text, why}) to site/links.json. usage: add_links.py <worktree> <links file> [--drop "<from> -> <to>" ...]
Links that stand already are left as they are. The words follow the rules of the site; see_also.py checks the anchors afterwards."""
import json, re, sys
from pathlib import Path
P = Path(sys.argv[1]) / 'self-study/site/links.json'; new = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')); new = new['links'] if isinstance(new, dict) else new
drop = {tuple(x.split(' -> ')) for x in sys.argv[4:]} if '--drop' in sys.argv else set()
s = P.read_text(encoding='utf-8'); d = json.loads(s); have = {(x['from'], x['to']) for x in d['links']}; add = []
for x in new:
    k = (x['from'], x['to'])
    if k in have or k in drop: print('left out', *k); continue
    assert set(x) == {'from', 'to', 'text', 'why'}, x; assert x['from'].split('#')[0] != x['to'].split('#')[0], k
    bad = [w for w in ('—', '–', '!', '아니라', '학습자') if w in x['text'] + x['why']]; assert not bad, (k, bad)
    assert re.search(r'(니다|세요)\.$', x['why']), (k, x['why'][-20:]); have.add(k); add.append({f: x[f] for f in ('from', 'to', 'text', 'why')})
if not add: print('nothing to add'); sys.exit()
last = json.dumps(d['links'][-1], ensure_ascii=False); assert s.count(last) == 1
s = s.replace(last, ',\n'.join([last] + [('  ' if '\n  {"from"' in s else '') + json.dumps(a, ensure_ascii=False) for a in add])); assert json.loads(s)['links'] == d['links'] + add
P.write_text(s, encoding='utf-8'); print(len(add), 'links added, now', len(d['links']) + len(add))
