# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/so101_계산.py (instructor calculation for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Compute lengths, masses and torques from the SO-101 MJCF (old calib: 0 degrees = arm stretched out level)."""
import mujoco, numpy as np
P = '/tmp/soarm/Simulation/SO101/'
for f in ['so101_old_calib.xml', 'so101_new_calib.xml']:
    m = mujoco.MjModel.from_xml_path(P + f); d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    print('==', f)
    print('sites:', [m.site(i).name for i in range(m.nsite)])
    tot = 0
    for b in range(1, m.nbody):
        print(f'  body {m.body(b).name:22s} mass {m.body_mass[b]:.3f} kg  pos {np.round(d.xpos[b],4)}')
        tot += m.body_mass[b]
    print('  total mass', round(tot, 3))
    for j in range(m.njnt):
        print(f'  joint {m.joint(j).name:14s} anchor {np.round(d.xanchor[j],4)} range(deg) {np.round(np.degrees(m.jnt_range[j]),1)}')
    for s in range(m.nsite):
        print('  site', m.site(s).name, np.round(d.site_xpos[s], 4))
