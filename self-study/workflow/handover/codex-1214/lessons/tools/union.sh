#!/bin/bash
# union.sh "<lessons line of pages/ch19.md>": keep both sides of the conflicts in the shared lists
cd ${KIT:-/home/user/machine-learning/self-study/roadmap}
for f in $(git diff --name-only --diff-filter=U --relative); do
  case $f in
    STATE.md|sources.md) git show :2:./$f > /tmp/STATE.ours; sed -i -e '/^<<<<<<< /d' -e '/^>>>>>>> /d' -e 's/^=======$//' $f;;
    terms.tsv) sed -i -e '/^<<<<<<< /d' -e '/^>>>>>>> /d' -e '/^=======$/d' $f;;
    pages/ch19.md) python3 - $f "$1" <<'P'
import re,sys
p,l=sys.argv[1:];s=open(p,encoding='utf-8').read()
s=re.sub(r'<<<<<<< .*?>>>>>>> [^\n]*\n',l+'\n',s,flags=re.S);open(p,'w',encoding='utf-8').write(s)
P
    ;;
    converted.json) for n in 1 2 3; do git show :$n:./$f > /tmp/c$n.json; done; python3 - $f <<'P'
import json,sys
b,o,t=[json.load(open(f'/tmp/c{n}.json',encoding='utf-8')) for n in (1,2,3)]
def m(b,o,t):
    if o==t: return o
    if isinstance(o,dict) and isinstance(t,dict):
        b=b if isinstance(b,dict) else {}
        r={}
        for k in list(o)+[k for k in t if k not in o]:
            if k in o and k in t: r[k]=m(b.get(k),o[k],t[k])
            elif k in o:
                if k not in b: r[k]=o[k]
            elif k not in b: r[k]=t[k]
        return r
    if o==b: return t
    if t==b: return o
    raise SystemExit('both sides changed: %r'%(o,))
raw=open('/tmp/c2.json',encoding='utf-8').read()
out=m(b,o,t)
ind=len(raw.split('\n')[1])-len(raw.split('\n')[1].lstrip())
for kw in ({'indent':ind},{'indent':ind,'ensure_ascii':False}):
    if json.dumps(o,**kw).strip()==raw.strip(): break
else: print('format differs')
open(sys.argv[1],'w',encoding='utf-8').write(json.dumps(out,**kw)+('\n' if raw.endswith('\n') else ''))
print('converted',len(b),len(o),len(t),len(out))
P
    ;;
    README.md) git diff -- $f; echo "BY HAND: $f";;
  esac
done
grep -rnE '^(<<<<<<<|>>>>>>>)' STATE.md terms.tsv pages converted.json | head
