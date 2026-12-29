"""The runs in MuJoCo behind the lesson mujoco-sim (needs mujoco 4.0.1 and MuJoCo Menagerie; under a minute).

    python check/mujoco-sim_run.py <mujoco_menagerie>/robotstudio_so101/so101.xml > check/mujoco-sim_runs.txt

The model was taken at commit 0b8773a (2026-12-22). check/mujoco-sim.py and check/mujoco-sim-figures.py read what is printed here.
"""
import math
import sys

import mujoco
import numpy as np

SO101 = sys.argv[1]
np.set_printoptions(suppress=True)


def model_of(xml: str) -> tuple[mujoco.MjModel, mujoco.MjData]:
    m = mujoco.MjModel.from_xml_string(xml)
    return m, mujoco.MjData(m)


def full_mass(m, d) -> np.ndarray:
    out = np.zeros((m.nv, m.nv))
    mujoco.mj_fullM(m, d, out)
    return out


print("mujoco", mujoco.__version__)
print("[two links] a 1 kg weight at the elbow and one at the tip, both 0.5 m apart, no gravity")
m, d = model_of("""<mujoco><option gravity="0 0 0"/><worldbody><body><joint axis="0 1 0"/><geom size="0.001" pos="0.5 0 0" mass="1"/>
<body pos="0.5 0 0"><joint axis="0 1 0"/><geom size="0.001" pos="0.5 0 0" mass="1"/></body></body></worldbody></mujoco>""")
for elbow in (0, 90):
    for torque in ((1, 0), (0, 1)):
        d.qpos[1], d.qfrc_applied[:] = np.deg2rad(elbow), torque
        mujoco.mj_forward(m, d)
        print(f"elbow {elbow} torque {torque}: M {full_mass(m, d).ravel().round(3).tolist()} acceleration {d.qacc.round(2).tolist()}")
d.qvel[:], d.qfrc_applied[:] = [2, 0], 0
mujoco.mj_forward(m, d)
print("elbow 90, shoulder at 2 rad/s: qfrc_bias", d.qfrc_bias.round(3).tolist())

print("[SO-101] all angles 0")
arm = mujoco.MjModel.from_xml_path(SO101)
d = mujoco.MjData(arm)
mujoco.mj_forward(arm, d)
M = full_mass(arm, d)
free = lambda A: 1 / np.diag(np.linalg.inv(A))                      # what a joint feels while the others may give way  # noqa: E731
print("options", arm.opt.timestep, arm.opt.integrator, arm.opt.cone, arm.opt.impratio, arm.opt.iterations, "mass", arm.body_subtreemass[0].round(3))
print("qfrc_bias", d.qfrc_bias.round(3).tolist())
print("armature", arm.dof_armature.tolist())
print("inertia with armature", free(M).round(4).tolist())
print("inertia without", free(M - np.diag(arm.dof_armature)).round(5).tolist())
print("gripperframe", d.site("gripperframe").xpos.round(4).tolist())
goal = np.array([0, -0.5, 0.5, 0.5, 0, 0])


def hold(armature: float | None, ramp: float = 0, integrator=None) -> tuple[np.ndarray, np.ndarray]:
    m = mujoco.MjModel.from_xml_path(SO101)
    if armature is not None:
        m.dof_armature[:] = armature
    if integrator is not None:
        m.opt.integrator = integrator
    d, q, torque = mujoco.MjData(m), [], []
    for k in range(400):                                            # 2 s in steps of 5 ms
        d.ctrl[:] = goal * (min(1, k * 0.005 / ramp) if ramp else 1)
        mujoco.mj_step(m, d)
        q.append(np.rad2deg(d.qpos))
        torque.append(d.actuator_force.copy())
    return np.array(q), np.array(torque)


for name, keys in (("as it is", {"armature": None}), ("armature 0", {"armature": 0}), ("armature 0, goal in 1 s", {"armature": 0, "ramp": 1}),
                   ("armature 0, integrator discrete", {"armature": 0, "integrator": mujoco.mjtIntegrator.mjINT_DISCRETE})):
    q, torque = hold(**keys)
    print(f"{name}: last 0.5 s, swing (deg) {np.ptp(q[-100:], axis=0).round(2).tolist()} largest torque {np.abs(torque[-100:]).max(0).round(2).tolist()}")
    if keys in ({"armature": None}, {"armature": 0}):
        print("elbow torque, last 40 steps", torque[-40:, 2].round(3).tolist())

print("one step of 5 ms from rest, one motor at its limit, no gravity: how far its joint turns (deg)")
for armature in (0, 0.028):
    turned = []
    for joint in (2, 3):
        m = mujoco.MjModel.from_xml_path(SO101)
        m.dof_armature[:], m.opt.gravity[:] = armature, 0
        d = mujoco.MjData(m)
        d.ctrl[joint] = 0.5
        mujoco.mj_step(m, d)
        turned.append(round(float(np.rad2deg(d.qpos[joint])), 2))
    print(f"armature {armature}, one step: elbow {turned[0]}, wrist {turned[1]}")

print("the base turns to a goal 30 deg away in one jump: where its motor leaves the limit")
m = mujoco.MjModel.from_xml_path(SO101)
d = mujoco.MjData(m)
d.ctrl[0], best = np.deg2rad(30), 0.0
for _ in range(400):
    error, speed = np.rad2deg(d.ctrl[0] - d.qpos[0]), d.qvel[0]
    mujoco.mj_step(m, d)
    if best == 0 and d.actuator_force[0] < 2.939:
        print(f"{error:.2f} deg before the goal, at {speed:.2f} rad/s; torque of that step {d.actuator_force[0]:.2f} N m")
        best = -90.0
    best = max(best, np.rad2deg(d.qpos[0]) - 30) if best else best
print(f"goes past the goal by {best:.2f} deg")

print("[contact] rest depth (mm) of a box, 10 cm wide, after 3 s")


def rest(floor: float, box: float, mass: float = 1, h: float = 0.002, extra: str = "", flag: str = "") -> float:
    m, d = model_of(f"""<mujoco><option timestep="{h}">{flag}</option><worldbody><geom type="plane" size="1 1 .1" solref="{floor} 1"/>
<body pos="0 0 0.05"><freejoint/><geom type="box" size="0.05 0.05 0.05" mass="{mass}" solref="{box} 1" {extra}/></body></worldbody></mujoco>""")
    while d.time < 3:
        mujoco.mj_step(m, d)
    return (0.05 - d.qpos[2]) * 1000


print(f"both 0.02: 1 kg {rest(.02, .02):.4f}, 10 g {rest(.02, .02, .01):.4f}, 100 kg {rest(.02, .02, 100):.4f}")
for t in (0.01, 0.005):
    print(f"box {t}: floor 0.02 {rest(.02, t):.4f}, box with priority {rest(.02, t, extra='priority=' + chr(34) + '1' + chr(34)):.4f}, both {rest(t, t):.4f}")
for h in (0.002, 0.005, 0.01, 0.02):
    print(f"both 0.01, h {h}: {rest(.01, .01, h=h):.4f}, refsafe off {rest(.01, .01, h=h, flag='<flag refsafe=' + chr(34) + 'disable' + chr(34) + '/>'):.4g}")

print("[ball] let go with its underside 0.9 m above the floor")


def bounce(floor: str, ball: str, extra: str = "", h: float = 0.002) -> str:
    m, d = model_of(f"""<mujoco><option timestep="{h}"/><worldbody><geom type="plane" size="2 2 0.1" solref="{floor}"/>
<body pos="0 0 1"><freejoint/><geom type="sphere" size="0.1" solref="{ball}" {extra}/></body></worldbody></mujoco>""")
    z, used = [], None
    while d.time < 2.5:
        mujoco.mj_step(m, d)
        z.append(d.qpos[2])
        used = d.contact[0].solref.round(3).tolist() if d.ncon and used is None else used
    z = np.array(z)
    return f"contact solref {used}, rebound {max(z[int(np.argmax(z < 0.1)):].max() - 0.1, 0):.3f} m"


def deepest(kg: float, ball: str) -> float:
    """How deep (mm) the ball of b10 goes into the floor at the first hit, for another weight."""
    m, d = model_of(f"""<mujoco><worldbody><geom type="plane" size="2 2 0.1"/>
<body pos="0 0 1"><freejoint/><geom type="sphere" size="0.1" solref="{ball}" mass="{kg}"/></body></worldbody></mujoco>""")
    low = 1.0
    while d.time < 1:
        mujoco.mj_step(m, d)
        low = min(low, d.qpos[2] - 0.1)
    return round(float(-low) * 1000, 1)


def pressed(newton: float) -> float:
    m, d = model_of("""<mujoco><worldbody><geom type="plane" size="1 1 .1"/><body pos="0 0 0.05"><freejoint/><geom type="box" size=".05 .05 .05" mass="1"/></body></worldbody></mujoco>""")
    d.xfrc_applied[1, 2] = -newton
    while d.time < 3:
        mujoco.mj_step(m, d)
    return (0.05 - d.qpos[2]) * 1000


for ball in ("0.02 1", "-10000 -10"):
    print(f"b10, ball {ball}: deepest (mm) with 0.04, 4.19 and 42 kg", [deepest(kg, ball) for kg in (0.04, 4.19, 42)])
print(f"1 kg box at rest: {pressed(0):.3f} mm, pressed down with 30 N more: {pressed(30):.3f} mm")
print("floor 0.02 1, ball 0.02 0.1 (b10):", bounce("0.02 1", "0.02 0.1"))
print("both 0.02 0.1:", bounce("0.02 0.1", "0.02 0.1"))
print("ball with priority 1:", bounce("0.02 1", "0.02 0.1", 'priority="1"'))
print("floor 0.02 1, ball -10000 -10 (b10):", bounce("0.02 1", "-10000 -10"))

print("[rolling] a ball of radius 0.05 m rolls off at 0.5 m/s")
for condim, third, cone in ((3, 1e-4, "pyramidal"), (6, 1e-4, "pyramidal"), (6, 5e-3, "pyramidal"), (6, 5e-3, "elliptic")):
    m, d = model_of(f"""<mujoco><default><geom condim="{condim}" friction="1 0.005 {third}"/></default><option cone="{cone}"/><worldbody>
<geom type="plane" size="20 2 .1"/><body pos="0 0 0.05"><freejoint/><geom size="0.05" mass="0.5"/></body></worldbody></mujoco>""")
    d.qvel[0], d.qvel[4] = 0.5, 10
    still = None
    while d.time < 10:
        mujoco.mj_step(m, d)
        still = d.time if still is None and d.qvel[0] < 0.001 else still
    print(f"{cone}, condim {condim}, third number {third}: after 10 s {d.qpos[0]:.2f} m, {d.qvel[0]:.3f} m/s, stops at {still and round(still, 2)}")

print("[bar] 50 g, 12 cm, held 3 cm from its middle by two fingers with 3 N; turned (deg) after 0.1, 0.5 and 1 s")
for tip, words in (("round tip", 'type="sphere" size="0.01"'), ("flat pad", 'type="box" size="0.005 0.01 0.005"')):
    for condim, noslip, cone, impratio in ((3, 0, "elliptic", 10), (4, 0, "elliptic", 10), (6, 0, "elliptic", 10), (4, 3, "elliptic", 10),
                                           (4, 0, "pyramidal", 1)):
        m, d = model_of(f"""<mujoco><option cone="{cone}" impratio="{impratio}" integrator="implicitfast" noslip_iterations="{noslip}" gravity="0 0 0"/>
<default><geom condim="{condim}"/></default><worldbody>
<body pos="0 -0.03 0.5"><joint name="l" type="slide" axis="0 1 0" damping="5"/><geom {words} mass="0.1"/></body>
<body pos="0 0.03 0.5"><joint name="r" type="slide" axis="0 -1 0" damping="5"/><geom {words} mass="0.1"/></body>
<body name="bar" pos="0.03 0 0.5"><freejoint/><geom type="box" size="0.06 0.0195 0.01" mass="0.05"/></body>
</worldbody><actuator><motor joint="l"/><motor joint="r"/></actuator></mujoco>""")
        d.ctrl[:] = 3
        mujoco.mj_step(m, d, 150)                                   # close first, then switch gravity on
        points = d.ncon // 2
        m.opt.gravity[2], turned = -9.81, []
        for _ in range(500):
            mujoco.mj_step(m, d)
            R = d.body("bar").xmat
            turned.append(np.rad2deg(np.arctan2(-R[6], R[0])))
        print(f"{words.split(chr(34))[1]} ({tip}), {points} points a finger, condim {condim}, noslip {noslip}{'' if impratio == 10 else ', default cone and impratio'}: {[round(float(turned[k - 1]), 1) for k in (50, 250, 500)]}")

print("[integrator] the spring of b19 (1 kg, 10000 N/m, let go at 0.1 m), farthest within 0.5 s, and farthest in the last period before that")
for name in ("Euler", "implicitfast", "discrete"):
    for h in (0.002, 0.021):
        m, d = model_of(f"""<mujoco><option timestep="{h}" gravity="0 0 0" integrator="{name}"/><worldbody><body><joint type="slide" stiffness="10000"/>
<geom size="0.05" mass="1"/></body></worldbody></mujoco>""")
        d.qpos[0], places = 0.1, [0.1]
        while d.time < 0.5:
            mujoco.mj_step(m, d)
            places.append(abs(d.qpos[0]))
        last = max(places[-math.ceil(2 * math.pi / 100 / h):])           # one period is 0.063 s
        print(f"{name}, h {h}: {max(places):.4g} m, {last:.2g} m")

print("[cup] a ball of radius 0.015 m dropped into a cup 0.1 m high (floor 0.01 m thick); height of its middle after 2 s")
W, T, H = 0.05, 0.005, 0.05
walls = [((0, 0, T), (W, W, T)), ((W, 0, H), (T, W, H)), ((-W, 0, H), (T, W, H)), ((0, W, H), (W, T, H)), ((0, -W, H), (W, T, H))]
corners = " ".join(f"{p[i] + s[i] * side[i]}" for p, s in walls for side in np.ndindex(2, 2, 2) for i in range(3) for side in [tuple(2 * np.array(side) - 1)])
ball = '<body pos="0 0 .3"><freejoint/><geom size=".015"/></body>'
say = lambda v: " ".join(map(str, v))                               # noqa: E731
for name, asset, cup in (("one mesh", f'<asset><mesh name="cup" inertia="convex" vertex="{corners}"/></asset>', '<geom type="mesh" mesh="cup"/>'),
                         ("five boxes", "", "".join(f'<geom type="box" pos="{say(p)}" size="{say(s)}"/>' for p, s in walls))):
    m, d = model_of(f"<mujoco>{asset}<worldbody>{cup}{ball}</worldbody></mujoco>")
    while d.time < 2:
        mujoco.mj_step(m, d)
    print(f"{name}: {d.qpos[2]:.4f} m")

print("[mixing] what the contact of a small ball on a floor uses")
for floor, ball in (('friction="1"', 'friction="0.05"'), ('friction="1" priority="1"', 'friction="2"'), ('friction="0.3"', 'friction="1" priority="1"')):
    m, d = model_of(f'<mujoco><worldbody><geom type="plane" size="1 1 .1" {floor}/><body pos="0 0 .0999"><freejoint/><geom size=".1" {ball}/></body></worldbody></mujoco>')
    mujoco.mj_forward(m, d)
    print(f"floor {floor}, ball {ball}: {d.contact[0].friction[0]:g}")

print("[delay] a motor told to push from the first step on, delay 0.02 s, 10 samples, steps of 2 ms")
m, d = model_of("""<mujoco><option gravity="0 0 0"/><worldbody><body><joint name="j"/><geom size="0.05" pos="0.3 0 0" mass="1"/></body></worldbody>
<actuator><motor joint="j" nsample="10" delay="0.02"/></actuator></mujoco>""")
d.ctrl[0] = 1
while d.actuator_force[0] == 0 and d.time < 1:
    mujoco.mj_step(m, d)
print(f"the first torque comes in the step that starts at {d.time - 0.002:.3f} s")
