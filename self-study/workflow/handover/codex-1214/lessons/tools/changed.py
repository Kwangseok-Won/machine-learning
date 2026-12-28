"""changed.py <saved answer of list_files>: which files of site/out differ from what the claude.ai site serves, in parts of at most 60 MiB"""
import re, hashlib, pathlib, sys, json
t = open(sys.argv[1], encoding='utf-8').read()
s = {m[0]: m[1] for m in re.findall(r'"path":"([^"]+)","size":\d+,"content_type":"[^"]*","sha256":"([0-9a-f]{64})"', t)}
O = pathlib.Path('/home/user/machine-learning/self-study/site/out')
o = {str(p.relative_to(O)): p for p in O.rglob('*') if p.is_file()}
ch = sorted(k for k, p in o.items() if s.get(k) != hashlib.sha256(p.read_bytes()).hexdigest())
print('served', len(s), 'local', len(o), 'changed or new', len(ch), 'new', [k for k in ch if k not in s], 'only served', [k for k in s if k not in o])
size = lambda x: sum(o[k].stat().st_size for k in x) / 2**20
A = [k for k in ch if k.startswith('decks/') or (not k.endswith('index.html') and k != 'site.json')]; B = [k for k in ch if k not in A]
for n, x in (('A', A), ('B', B)):
    print(n, len(x), round(size(x), 1), 'MiB'); json.dump([{'as': k, 'path': str(o[k])} for k in x], open(f'/home/user/scratch/t/publish-{n}.json', 'w'), ensure_ascii=False)
print('live version', re.search(r'"version":"([^"]+)"', t).group(1))
