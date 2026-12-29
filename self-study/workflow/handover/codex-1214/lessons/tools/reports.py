"""reports.py <run folder> <page>: the reports of the finished stages of one page, from the journal of a workflow run"""
import json, sys
run, page = sys.argv[1:3]; limit = int(sys.argv[3]) if len(sys.argv) > 3 else 650
labels = {}
for l in open(f'/root/.claude/projects/-home-user/0e5d2a5f-8c3e-591b-9899-f986ee836b6d/subagents/workflows/{run}/journal.jsonl', encoding='utf-8'):
    d = json.loads(l); r = d.get('result')
    if not (isinstance(r, dict) and 'summary' in r): continue
    if f'/{page}.html' not in json.dumps(r) and f'more/{page}' not in json.dumps(r) and f' {page} ' not in r['summary']: continue
    print('=====', d.get('agentId', ''), 'done:', r.get('done')); print(r['summary'][:3000])
    for k in ('corrections', 'decisions', 'tests', 'open'):
        print('--', k)
        for x in r[k]: print('  *', x[:limit])
