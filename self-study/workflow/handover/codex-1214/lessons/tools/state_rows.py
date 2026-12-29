"""state_rows.py <site version> <done page>...: the table 남은 강의의 자리 of roadmap/STATE.md after a merge: one row per chapter page with
additions, one common row for the pages that are left, no doubled rows or paragraphs."""
import re, sys
from pathlib import Path
P = Path('/home/user/machine-learning/self-study/roadmap/STATE.md'); s = P.read_text(encoding='utf-8'); V, done = sys.argv[1], sys.argv[2:]
L = {'ch2': 'vectors-matrices, transforms', 'day2': 'forward-kinematics, inverse-kinematics', 'ch4': 'mujoco-sim', 'ch5': 'ros2-basics', 'ch7': 'ros2-control',
     'ch8': 'derivatives, probability, kalman-filter', 'ch9': 'camera-geometry, lidar-perception, hand-eye-calibration', 'ch11': 'visual-slam, particle-filter, lidar-slam',
     'ch12': 'pid-control', 'ch13': 'motion-planning, trajectory-generation, path-planning'}
N = {'day2': '3장'}; name = lambda k: N.get(k, k[2:] + '장')
FILES = '사이트 한 판에는 파일이 511개까지 들어갑니다.'
i = s.index('## 남은 강의의 자리'); j = s.index('\n## ', i + 5); block, rest = s[i:j], s[j:]
old = {m.group(1): m.group(2) for m in re.finditer(r'(?m)^\| `(\w+)`의 끝 .*\| ([^|]*) \|$', block)}
drop = lambda t: re.sub(r'(?m)^사이트 한 판에는 파일이 511개까지[^\n]*\n?', '', re.sub(r'(?m)^\| (?:있는 장 페이지의 끝|`\w+`의 끝) [^\n]*\n?', '', t))
block, rest = drop(block).rstrip('\n'), re.sub(r'\n{3,}', '\n\n', drop(rest))
rows = [f"| `{k}`의 끝 (「더 알아보기」) | {L[k]} | {old.get(k) if k in old and '판' in old[k] else f'그 페이지에 없던 부분만 넣고 확인 끝 (판 {V})'} |" for k in L if k in done or ('판' in old.get(k, ''))]
left = [k for k in L if not any(f'`{k}`의 끝' in r for r in rows)]
if left: rows.append(f"| 있는 장 페이지의 끝 (「더 알아보기」) | {' '.join(f'{name(k)} {L[k]}.' for k in left)} | 하는 중. 그 페이지에 없는 것만 절로 더하고, 이미 있는 것은 그 절로 가는 링크를 적습니다 |")
s = s[:i] + block + '\n' + '\n'.join(rows) + '\n\n' + FILES + ' 「더 알아보기」는 있던 페이지에 들어가므로 파일이 늘지 않습니다. 교안이 더 오면 그림 교안의 쪽 그림 묶음을 합쳐 자리를 만듭니다.\n' + rest
s = s.replace(' 사이트에는 아직.', '').replace('- 남은 것: 사이트에 넣기(`../site/pages.json`의 `source`), ROS 2와', '- 남은 것: ROS 2와')
s = s.replace('- 2장 페이지의 머리에 있는 차시 목록은 손으로 쓴 것이라 새 절이 나오지 않습니다. 사이트를 맡은 세션이 정할 일입니다.', '- 2장 페이지의 머리에 있는 차시 목록은 손으로 쓴 것입니다. 새 절로 가는 링크를 2026-12-29에 더했습니다(`../robotics/intro/ch2.html`).')
P.write_text(s, encoding='utf-8'); print(len(rows), 'rows;', 'left:', left)
