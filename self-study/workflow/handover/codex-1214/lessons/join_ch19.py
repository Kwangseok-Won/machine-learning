"""Join the page ch19 (roadmap/) to the site in the side worktree. Run once, after roadmap/ of the job is merged there and out/ch19.html is built.
usage: join_ch19.py <version> [<worktree>]; the summary and the words of the search come from rm/ch19/join/pages-entry.json"""
import json, re, sys
from pathlib import Path
VERSION = sys.argv[1]; T = Path(sys.argv[2] if len(sys.argv) > 2 else '/home/user/scratch/wt-fix'); R = T / 'self-study'; SITE = 'https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a'
J = json.loads(Path('/home/user/scratch/rm/ch19/join/pages-entry.json').read_text(encoding='utf-8'))
def sub(rel, pairs):
    p = T / rel; s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:100]); s = s.replace(old, new)
    p.write_text(s, encoding='utf-8'); print('ok', rel, len(pairs))
built = (R / 'roadmap/out/ch19.html').read_text(encoding='utf-8')
OURS = {k: f'ch19#{k}' for k in ('clip', 'rt1', 'vla-tokens', 'pi0', 'groot', 'vla-rl', 'world-model') if f'id="{k}"' in built}; print('lessons on the page:', list(OURS))
assert len(OURS) >= 5, OURS
for a in ['ch19-sessions-map', 'ch19-sessions-19', 'ch19-sessions-20']: assert f'id="{a}"' in built, a
TITLE = J.get('title') or '19장 로봇 파운데이션 모델과 언어 지시'; LABEL = J.get('label') or '19장 파운데이션 모델'; print(TITLE, '|', LABEL)
# ---- pages.json: ch19 between ch18 and ch20
P = R / 'site/pages.json'; s = P.read_text(encoding='utf-8')
e = {"key": "ch19", "title": TITLE, "label": LABEL, "url": f"{SITE}#ch19", "source": "roadmap/out/ch19.html", "assets": None,
  "site_path": "ch19/index.html", "group": "장별 자습", "joined": True, "keywords": J['keywords'], "summary": J['summary']}
i = s.index('   "key": "ch18",'); j = s.index('\n  },\n', i) + len('\n  },\n')
s = s[:j] + '  ' + json.dumps(e, ensure_ascii=False, indent=1).replace('\n', '\n  ') + ',\n' + s[j:]
keys = [p['key'] for p in json.loads(s)['pages']]; assert keys[keys.index('ch18'):][:3] == ['ch18', 'ch19', 'ch20'], keys; P.write_text(s, encoding='utf-8'); print('ok pages.json')
sub('self-study/site/public.json', [('  "ch18": true,\n', '  "ch18": true,\n  "ch19": true,\n')])
# ---- the course index: chapter 19, its page, its note, the two sessions of learn4
sub('self-study/robotics/course-index/gen_data.py', [
 ('"수업 기록이 아직 없습니다.", [("learn4", [19, 20])], []),\n', '"수업 기록이 아직 없습니다.", [("learn4", [19, 20])], ["ch19"]),\n'),
 ('    "ch20": ("robotics", "ch20", "20장 자습"),\n', '    # 2026-12-24: chapter 19 from checked lessons of the Robotics Roadmap and a finder table of the class (SP/roadmap).\n    "ch19": ("robotics", "ch19", "19장 자습"),\n    "ch20": ("robotics", "ch20", "20장 자습"),\n'),
 ('    "ch18": "18장 자습 페이지입니다.', '    "ch19": "19장 자습 페이지입니다. 1절은 학습과 현장 4일차의 19~20차시에서 배우는 것을 찾아가는 표와 차시별 풀이이고, 뒤의 절들은 그림과 글을 잇는 CLIP, 로봇의 동작을 토큰으로 내는 RT-1과 VLA, 흐름 맞추기로 동작을 내는 π0, 두 시스템으로 나눈 GR00T를 다룹니다.",\n    "ch18": "18장 자습 페이지입니다.'),
 ('    **{("learn4", n): ("ch18", f"ch18-sessions-{n}") for n in (16, 17, 18)},\n', '    **{("learn4", n): ("ch18", f"ch18-sessions-{n}") for n in (16, 17, 18)},\n    **{("learn4", n): ("ch19", f"ch19-sessions-{n}") for n in (19, 20)},\n'),
])
# ---- published.json
P = R / 'robotics/published.json'; s = P.read_text(encoding='utf-8'); indent = re.search(r'\n( +)"ch20": \{', s).group(1)
v = {"file": "C:/opt/sesac/machine-learning-self-study/self-study/roadmap/out/ch19.html", "built": "2026-12-24", "site_path": "ch19/index.html",
  "note": "No artifact of its own: the page lives only in the site, in the group 장별 자습 between ch18 and ch20. Its address outside the site is the site's deep link, <index url>#ch19. Chapter 19 (foundation models and language instructions): a finder table of the class sessions 19 and 20 in our own words and checked lessons of the Robotics Roadmap (CLIP, RT-1, VLA tokens, pi0, GR00T). Made and checked by the workflow chapter-19-page of the cloud session on 2026-12-23 and 24. Built by SP/roadmap/build.py.",
  "site_version": VERSION}
j = s.index(f'\n{indent}"ch20": {{')
s = s[:j] + f'\n{indent}"ch19": ' + json.dumps(v, ensure_ascii=False, indent=2).replace('\n', '\n' + indent) + ',' + s[j:]; json.loads(s); P.write_text(s, encoding='utf-8'); print('ok published.json')
# ---- hbkb: the lesson table leads to our own text
P = R / 'hbkb/roadmap.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s)
c = [c for c in d['chapters'] if c['label'].startswith('19장')]; assert len(c) == 1 and c[0]['lessons'] == ['clip', 'vla-tokens', 'pi0', 'groot'], c
c[0]['page'] = 'ch19'; c[0]['lessons'] = ['clip', 'rt1', 'vla-tokens', 'pi0', 'groot'] + [k for k in ('vla-rl', 'world-model') if k in OURS]
order = [k for c in d['chapters'] for k in c['lessons']]; d['ours'] = dict(sorted({**d['ours'], **OURS}.items(), key=lambda x: order.index(x[0]) if x[0] in order else 999))
ROWS = {'rt1': {"title": "RT-1", "ko": "카메라와 지시를 받아 동작을 토큰으로 내는 로봇 트랜스포머를 다룹니다."},
  'vla-rl': {"title": "VLA + RL", "ko": "시연으로 배운 VLA를 강화 학습으로 더 다듬는 법을 다룹니다."},
  'world-model': {"title": "World Model", "ko": "행동의 결과를 미리 그려 보는 모델과 그것으로 계획하고 배우는 법을 다룹니다."}}
new_rows = {k: ROWS[k] for k in c[0]['lessons'] if k not in d['lessons']}; at = list(d['lessons']).index('vla-tokens'); items = list(d['lessons'].items()); d['lessons'] = dict(items[:at] + list(new_rows.items()) + items[at:]); print('new rows of lessons:', list(new_rows))
assert all(k in d['lessons'] for k in c[0]['lessons'])
ind = 1 if s.startswith('{\n "') else 2; new = json.dumps(d, ensure_ascii=False, indent=ind) + '\n'; assert abs(len(new) - len(s)) < 700, (len(new), len(s)); P.write_text(new, encoding='utf-8'); print('ok roadmap.json', len(d['ours']))
# ---- CLAUDE.md
sub('CLAUDE.md', [
 ('`ch4` to `ch15`, `ch17`, `ch18`, `ch20`) with the explainers', '`ch4` to `ch15`, `ch17` to `ch20`) with the explainers'),
 ('chapters 14, 15, 17, 18 and 20 have pages from `roadmap/`', 'chapters 14, 15 and 17 to 20 have pages from `roadmap/`'),
 ('and `ch20` (sim2real:', '`ch19` (foundation models: the class sessions 19 and 20, CLIP, RT-1, VLA tokens, pi0, GR00T) and `ch20` (sim2real:'),
])
