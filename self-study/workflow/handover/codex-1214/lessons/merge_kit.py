"""Bring the kit copy of a chapter job (self-study/roadmap) into another worktree, file by file.
usage: merge_kit.py <job worktree> <its base commit> <target worktree> [--write]

A file that only the job changed is copied. A file that both sides changed is merged three ways (git merge-file); converted.json is
merged as data, and terms.tsv keeps one row per English term (the target's). out/ is left alone: build it again. Without --write
the script only says what it would do."""
import json, subprocess, sys
from pathlib import Path
A, BASE, T = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); WRITE = '--write' in sys.argv; K = 'self-study/roadmap/'
def git(w, *a): return subprocess.run(['git', '-C', str(w), *a], capture_output=True, check=True).stdout
def base(f):
    r = subprocess.run(['git', '-C', str(T), 'show', f'{BASE}:{f}'], capture_output=True); return r.stdout if r.returncode == 0 else None
files = [l[3:] for l in git(A, '-c', 'core.quotepath=false', 'status', '--porcelain', '-uall', '--', K).decode().splitlines()]
files = [f for f in files if '__pycache__' not in f and not f.startswith(K + 'out/')]
outside = [l for l in git(A, 'status', '--porcelain', '-uall').decode().splitlines() if K not in l and '__pycache__' not in l]
if outside: print('CHANGED OUTSIDE THE KIT', outside[:5])
S = Path('/tmp/claude-0/-home-user/cb152771-e815-5dd3-aada-b0bbfb41082f/scratchpad/merge'); S.mkdir(parents=True, exist_ok=True)
copied, merged, trouble = [], [], []
def put(f, data):
    if WRITE: p = T / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
for f in files:
    mine = (A / f).read_bytes() if (A / f).exists() else None; have = (T / f).read_bytes() if (T / f).exists() else None; b = base(f)
    if mine is None: trouble.append(f'deleted in the job: {f}'); continue
    if have is None or have == b: put(f, mine); copied.append(f); continue
    if have == mine: continue
    if f.endswith('converted.json'):
        x, y = json.loads(have), json.loads(mine); u = {**y, **x}; put(f, (json.dumps(u, ensure_ascii=False, indent=1, sort_keys=True) + '\n').encode()); merged.append(f'{f}: {len(x)} + {len(u) - len(x)}'); continue
    for n, d in (('have', have), ('base', b or b''), ('mine', mine)): (S / n).write_bytes(d)
    union = f.endswith(('.tsv', '.md')) and '/lessons/' not in f and '/check/' not in f
    r = subprocess.run(['git', 'merge-file', '-p', *(['--union'] if union else []), '-L', 'target', '-L', 'base', '-L', 'job', str(S / 'have'), str(S / 'base'), str(S / 'mine')], capture_output=True)
    out = r.stdout
    if f.endswith('terms.tsv'):
        seen, keep, gone = set(), [], []
        for l in out.decode().split('\n'):
            k = l.split('\t')[0].strip().lower()
            if l and not l.startswith('#') and '\t' in l:
                if k in seen: gone.append(k); continue
                seen.add(k)
            keep.append(l)
        out = '\n'.join(keep).encode(); merged.append(f'{f}: rows that stood already: {gone}')
    elif r.returncode and not union: trouble.append(f'{r.returncode} conflicts in {f}')
    else: merged.append(f + (' (union: read it)' if union else ''))
    put(f, out)
print(len(copied), 'copied:', ', '.join(x.removeprefix(K) for x in copied)); print('merged:', *merged, sep='\n  '); print('TROUBLE:' if trouble else 'no trouble', *trouble, sep='\n  ')
