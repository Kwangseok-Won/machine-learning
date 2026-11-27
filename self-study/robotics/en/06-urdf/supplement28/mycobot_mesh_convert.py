# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/mycobot_메시변환.py (instructor tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Convert the DAE meshes of the myCobot 280 M5 to STL (MuJoCo cannot read DAE)."""
import trimesh, os, re
S = '/tmp/myros2/mycobot_description/urdf/mycobot_280_m5/'
for n in ['G_base', 'joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6', 'joint7']:
    sc = trimesh.load(S + n + '.dae', force='scene')
    mesh = sc.dump(concatenate=True) if hasattr(sc, 'dump') else sc
    mesh.export(f'mycobot/{n}.stl')
    print(n, mesh.bounds.round(4).tolist(), len(mesh.faces))
u = open(S + 'mycobot_280_m5.urdf').read()
u = re.sub(r'package://mycobot_description/urdf/mycobot_280_m5/(\w+)\.dae', r'\1.stl', u)
open('mycobot/mycobot.urdf', 'w').write(u)
