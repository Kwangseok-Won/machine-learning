# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/so101_토크.py (instructor calculation for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""For the SO-101 (old calib 0 degrees = arm stretched out level), compute the torque the shoulder lift joint must hold,
and the extra weight the servo torque can still lift at the tip.
torque tau = sum of m_i * g * r_i  (r_i = horizontal distance from the joint axis to the center of mass)"""
import mujoco, numpy as np
g = 9.81
m = mujoco.MjModel.from_xml_path('/tmp/soarm/Simulation/SO101/so101_old_calib.xml')
d = mujoco.MjData(m); mujoco.mj_forward(m, d)
jid = {m.joint(j).name: j for j in range(m.njnt)}
tip = d.site_xpos[1]                               # gripper site (the tip)
def hold(joint):
    a = d.xanchor[jid[joint]]                      # position of the joint axis
    b0 = m.jnt_bodyid[jid[joint]]                  # the body this joint moves
    tau = 0.0
    for b in range(b0, m.nbody):                   # that body and its descendant bodies
        r = abs(d.xipos[b][1] - a[1])              # horizontal (y) distance
        tau += m.body_mass[b] * g * r
        print(f'   {m.body(b).name:20s} m={m.body_mass[b]:.3f}kg r={r:.4f}m  m*g*r={m.body_mass[b]*g*r:.4f}')
    rt = abs(tip[1] - a[1])
    return tau, rt
kgcm = 9.81 / 100                                  # 1 kg.cm = 0.0981 Nm
for joint in ['shoulder_lift', 'elbow_flex', 'wrist_flex']:
    print('==', joint)
    tau, rt = hold(joint)
    print(f'   torque of its own weight = {tau:.4f} Nm = {tau/kgcm:.2f} kg.cm,  distance to the tip {rt:.4f} m')
    for name, T in [('stall 19.5kg.cm@7.4V', 19.5), ('stall 16.5kg.cm@6V', 16.5), ('rated 6.5kg.cm@6V', 6.5)]:
        Tn = T * kgcm
        extra = (Tn - tau) / (g * rt)
        print(f'   {name}: {Tn:.3f} Nm -> extra weight the tip can lift {extra*1000:.0f} g')
print('19.5 kg.cm =', 19.5*kgcm, 'Nm;  30 kg.cm =', 30*kgcm)
print('0.192 s/60 deg ->', 60/0.192, 'deg/s =', 60/0.192/360*60, 'RPM')
print('360/4096 =', 360/4096, 'deg;  at 0.4 m, 1 step =', 0.4*np.radians(360/4096)*1000, 'mm')
print('gear 1:345 -> motor RPM =', 52*345)
