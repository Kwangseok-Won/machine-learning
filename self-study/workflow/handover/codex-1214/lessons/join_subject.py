"""Join a page on a subject (roadmap/: nn, transformer, generative) to the site in the side worktree. Run once per page, after roadmap/ of the job is merged there and out/<key>.html is built.
usage: join_subject.py <key> <version> [<worktree>]; the summary and the words of the search come from rm/<folder>/join/pages-entry.json"""
import json, re, sys
from pathlib import Path
KEY, VERSION = sys.argv[1:3]; T = Path(sys.argv[3] if len(sys.argv) > 3 else '/home/user/scratch/wt-fix'); R = T / 'self-study'; SITE = 'https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a'
P3 = {  # key: title, label, folder of the job, lessons, what it is (English, for published.json)
 'nn': ('딥러닝 기초: 직선 맞추기에서 ResNet까지', '딥러닝 기초', 'nn', ['linear-regression', 'perceptron', 'autograd', 'pytorch-mlp', 'cnn', 'resnet'], 'the basics of deep learning (linear regression, perceptron, backpropagation, the training loop, CNN, ResNet)'),
 'transformer': ('트랜스포머: 토큰에서 정책까지', '트랜스포머', 'tf', ['tokenizer', 'transformer', 'gpt', 'vit'], 'transformers (tokenizer, attention, GPT, ViT)'),
 'generative': ('생성 모델: VAE에서 한 걸음 생성까지', '생성 모델', 'gen', ['vae', 'ddpm', 'flow-matching', 'one-step-flow'], 'generative models (VAE, DDPM, flow matching, one-step flow)'),
}
ORDER = list(P3); TITLE, LABEL, FOLDER, LESSONS, WHAT = P3[KEY]
ROWS = {  # the lesson table of the page hbkb: the lesson's own title and our line
 'linear-regression': ('Linear Regression', '점들에 직선을 맞추며 손실과 경사 하강법과 학습률을 다룹니다.'),
 'perceptron': ('Perceptron', '입력을 곱해 더한 값으로 둘 가운데 하나를 고르는 가장 작은 신경망을 다룹니다.'),
 'autograd': ('Backpropagation', '출력에서 입력 쪽으로 거꾸로 가며 모든 가중치의 기울기를 한 번에 구하는 계산을 다룹니다.'),
 'pytorch-mlp': ('PyTorch Training Loop', '데이터를 조금씩 꺼내 계산하고 고치기를 되풀이하는 학습 코드를 다룹니다.'),
 'cnn': ('CNN', '작은 필터를 사진 위에서 옮겨 가며 특징을 찾는 신경망을 다룹니다.'),
 'resnet': ('ResNet', '입력을 출력에 더하는 지름길로 층을 깊게 쌓은 신경망을 다룹니다.'),
 'tokenizer': ('BPE Tokenizer', '글을 토큰 번호로 바꾸는 법과 로봇의 행동을 토큰으로 바꾸는 두 방식을 다룹니다.'),
 'transformer': ('Transformer', '토큰들이 서로의 정보를 가져오는 어텐션과 그것을 쌓은 구조를 다룹니다.'),
 'gpt': ('GPT-2', '다음 토큰을 맞히며 배우고 하나씩 뽑아 글을 잇는 모델을 다룹니다.'),
 'vit': ('ViT', '사진을 조각으로 잘라 토큰으로 넣는 트랜스포머를 다룹니다.'),
 'vae': ('VAE', '데이터를 짧은 숫자로 줄였다가 되살리며 새 표본을 만드는 모델을 다룹니다.'),
 'ddpm': ('DDPM', '잡음을 조금씩 걷어 내며 표본을 만드는 확산 모델을 다룹니다.'),
 'flow-matching': ('Flow Matching', '잡음에서 데이터로 가는 속도를 배워 몇 걸음 만에 표본을 만드는 법을 다룹니다.'),
 'one-step-flow': ('One-step Flow', '그 걸음을 한 번으로 줄이는 학습법들을 다룹니다.'),
}
J = json.loads(Path(f'/home/user/scratch/rm/{FOLDER}/join/pages-entry.json').read_text(encoding='utf-8')); TITLE = J.get('title') or TITLE; LABEL = J.get('label') or LABEL; print(TITLE, '|', LABEL)
def sub(rel, pairs):
    p = T / rel; s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:100]); s = s.replace(old, new)
    p.write_text(s, encoding='utf-8'); print('ok', rel, len(pairs))
built = (R / f'roadmap/out/{KEY}.html').read_text(encoding='utf-8'); OURS = {k: f'{KEY}#{k}' for k in LESSONS}
for a in OURS: assert f'id="{a}"' in built, a
# ---- pages.json: the group 딥러닝 between 참고 자료 and 수학 기초, its pages in the order of ORDER
P = R / 'site/pages.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s)
if '딥러닝' not in d['groups']:
    m = re.search(r'\n( *)"수학 기초",', s); assert m; s = s[:m.start()] + f'\n{m.group(1)}"딥러닝",' + s[m.start():]
e = {"key": KEY, "title": TITLE, "label": LABEL, "url": f"{SITE}#{KEY}", "source": f"roadmap/out/{KEY}.html", "assets": None,
  "site_path": f"{KEY}/index.html", "group": "딥러닝", "joined": True, "keywords": J['keywords'], "summary": J['summary']}
have = [p['key'] for p in d['pages']]; later = [k for k in ORDER[ORDER.index(KEY) + 1:] if k in have] + ['detgrad']
i = s.index(f'   "key": "{later[0]}",'); i = s.rindex('  {\n', 0, i)
s = s[:i] + '  ' + json.dumps(e, ensure_ascii=False, indent=1).replace('\n', '\n  ') + ',\n' + s[i:]
n = json.loads(s); assert n['groups'][n['groups'].index('딥러닝') + 1] == '수학 기초'; g = [n['groups'].index(p['group']) for p in n['pages']]; assert g == sorted(g), g
print([p['key'] for p in n['pages'] if p['group'] == '딥러닝']); P.write_text(s, encoding='utf-8'); print('ok pages.json')
sub('self-study/site/public.json', [(f'  "{later[0]}": true,\n', f'  "{KEY}": true,\n  "{later[0]}": true,\n')])
# ---- the course index: the list of pages outside the chapters
G = 'self-study/robotics/course-index/gen_data.py'; src = (T / G).read_text(encoding='utf-8'); first = '# 2026-12-24: pages on a subject of deep learning from checked lessons of the Robotics Roadmap (SP/roadmap).'
sub(G, [
 ('    "linalg": ("robotics", "linalg", "노름과 랭크"),\n', ('' if first in src else f'    {first}\n') + f'    "{KEY}": ("robotics", "{KEY}", "{LABEL}"),\n    "linalg": ("robotics", "linalg", "노름과 랭크"),\n'),
 ('    ("page", "detgrad", None),\n', f'    ("page", "{KEY}", None),\n    ("page", "detgrad", None),\n'),
])
# ---- published.json
P = R / 'robotics/published.json'; s = P.read_text(encoding='utf-8'); indent = re.search(r'\n( +)"detgrad": \{', s).group(1)
v = {"file": f"C:/opt/sesac/machine-learning-self-study/self-study/roadmap/out/{KEY}.html", "built": "2026-12-24", "site_path": f"{KEY}/index.html",
  "note": f"No artifact of its own: the page lives only in the site, in the group 딥러닝. Its address outside the site is the site's deep link, <index url>#{KEY}. A page on a subject, {WHAT}: checked lessons of the Robotics Roadmap beside the textbook's volume 2. Made and checked by the workflow subject-page of the cloud session. Built by SP/roadmap/build.py.",
  "site_version": VERSION}
j = s.index(f'\n{indent}"detgrad": {{')
s = s[:j] + f'\n{indent}"{KEY}": ' + json.dumps(v, ensure_ascii=False, indent=2).replace('\n', '\n' + indent) + ',' + s[j:]; json.loads(s); P.write_text(s, encoding='utf-8'); print('ok published.json')
# ---- hbkb: a row of the lesson table for the subject, and our own text
P = R / 'hbkb/roadmap.json'; s = P.read_text(encoding='utf-8'); d = json.loads(s)
for k in LESSONS: d['lessons'].setdefault(k, dict(zip(('title', 'ko'), ROWS[k])))
assert not [c for c in d['chapters'] if c['page'] == KEY]; d['chapters'].append({"label": LABEL, "page": KEY, "lessons": LESSONS})
order = [k for c in d['chapters'] for k in c['lessons']]; d['ours'] = dict(sorted({**d['ours'], **OURS}.items(), key=lambda x: order.index(x[0]) if x[0] in order else 999))
ind = 1 if s.startswith('{\n "') else 2; new = json.dumps(d, ensure_ascii=False, indent=ind) + '\n'; P.write_text(new, encoding='utf-8'); print('ok roadmap.json', len(d['ours']), len(new) - len(s))
print('CLAUDE.md by hand: the group 딥러닝 in the list of groups, the pages of roadmap/')
