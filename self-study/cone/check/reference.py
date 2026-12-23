"""An independent recomputation of the page's numbers, compared with data.json.

    python -X utf8 check/reference.py        (from the cone folder; numpy and mujoco; last line "OK: ...", about 15 s)

It does not use gen_data.py, the class code or its English rewrite: the scene below is typed by hand in plain numbers, and
the readings go other ways. Contact forces are decoded here from efc_force and the contact frame and checked with
Newton's second law; the least grip force and the friction limits come from bisections on the speed; the slope turns
gravity instead of the plane; Coulomb's law is integrated on its own.
"""
import json
import math
from pathlib import Path

import mujoco
import numpy as np

D = json.loads((Path(__file__).resolve().parent.parent / "data.json").read_text(encoding="utf-8"))
G, MASS, DT = 9.81, 0.2, 0.002
OPTION = {"pyr1": "", "ell1": 'cone="elliptic"', "pyr10": 'impratio="10"', "ell10": 'cone="elliptic" impratio="10"'}
GRIPS = [0.8, 0.95, 1.0, 1.1, 1.5, 3.0, 10.0]
START = 0.4 + 0.05 / 2        # as the class adds it: with 0.425, one unit less in the last place, the box touches the table one step
count = 0                     # earlier, and the run at the very edge (1.00 N with the pyramid and impratio 10) ends 0.3 mm elsewhere


def near(got, want, tol, what) -> None:
    global count
    worst = float(np.max(np.abs(np.asarray(got, float) - np.asarray(want, float))))
    assert worst <= tol, f"{what}: got {got}, want {want}, off by {worst:.3g} (tolerance {tol})"
    count += 1


def scene(grip: float, mass: float, option: str, integrator: str = "implicitfast", dt: float = DT) -> str:
    return f"""<mujoco><option timestep="{dt}" integrator="{integrator}" {option}/><worldbody>
  <geom name="table" type="box" pos="0 0 0.2" size="0.3 0.3 0.2" friction="0.5 0.005 0.0001"/>
  <body pos="0 0 {START + 0.06}" quat="0 1 0 0" gravcomp="1"><joint name="lift" type="slide" axis="0 0 -1"/>
    <body gravcomp="1"><geom type="box" pos="0 0 0.01" size="0.02 0.05 0.01" mass="0.1"/><site name="tcp" pos="0 0 0.06"/>
      <body pos="0 0.006 0.02" gravcomp="1"><joint name="fl" type="slide" axis="0 1 0" range="0 0.04" damping="10" armature="0.01"/>
        <geom name="pad_l" type="box" pos="0 0 0.03" size="0.01 0.006 0.03" friction="1.0 0.005 0.0001" mass="0.02"/></body>
      <body pos="0 -0.006 0.02" gravcomp="1"><joint name="fr" type="slide" axis="0 -1 0" range="0 0.04" damping="10" armature="0.01"/>
        <geom name="pad_r" type="box" pos="0 0 0.03" size="0.01 0.006 0.03" friction="1.0 0.005 0.0001" mass="0.02"/></body></body></body>
  <body name="box" pos="0 0 {START}"><freejoint/><geom name="box" type="box" size="0.04 0.025 0.025" mass="{mass}" friction="0.5 0.005 0.0001"/></body>
</worldbody><equality><joint joint1="fl" joint2="fr"/></equality>
<tendon><fixed name="width"><joint joint="fl" coef="1"/><joint joint="fr" coef="1"/></fixed></tendon>
<actuator><position name="lift" joint="lift" kp="2000" dampratio="1"/>
  <position name="grip" tendon="width" kp="2000" dampratio="1" ctrlrange="0 0.08" forcelimited="true" forcerange="-{grip} {grip}"/></actuator></mujoco>"""


class Bench:
    def __init__(self, grip: float, option: str, mass: float = MASS, **more) -> None:
        self.m = mujoco.MjModel.from_xml_string(scene(grip, mass, option, **more))
        self.d = mujoco.MjData(self.m)
        self.d.joint("fl").qpos = self.d.joint("fr").qpos = 0.04
        self.d.ctrl[1] = 0.08
        self.box, self.dt = self.m.geom("box").id, self.m.opt.timestep
        self.pads = [self.m.geom("pad_l").id, self.m.geom("pad_r").id]
        self.z = self.m.joint("lift").qposadr[0], self.m.jnt_qposadr[self.m.body("box").jntadr[0]]
        mujoco.mj_forward(self.m, self.d)
        self.d.ctrl[1] = 0.0

    def slip(self) -> float:                                             # from the class's readings (one step behind)
        return float(self.d.site("tcp").xpos[2] - self.d.body("box").xpos[2]) * 1000

    def slip_now(self) -> float:                                         # from the state itself
        return float(0.425 + self.d.qpos[self.z[0]] - self.d.qpos[self.z[1] + 2]) * 1000

    def run(self, seconds: float, each=None) -> None:
        for _ in range(round(seconds / self.dt)):
            mujoco.mj_step(self.m, self.d)
            if each:
                each()

    def raise_box(self, height: float, wait: float = 0.5, each=None) -> None:
        t0 = self.d.time
        for _ in range(round((1 + wait) / self.dt)):
            s = min(self.d.time - t0, 1.0)
            self.d.ctrl[0] = height * s * s * (3 - 2 * s)
            mujoco.mj_step(self.m, self.d)
            if each:
                each()

    def forces(self) -> list[tuple[int, np.ndarray, np.ndarray, np.ndarray]]:
        """(pad, force in the contact frame, frame, force on the box in world axes) of every pad contact, from efc_force."""
        out = []
        for c in self.d.contact[:self.d.ncon]:
            pad = next((p for p in self.pads if {int(c.geom1), int(c.geom2)} == {p, self.box}), None)
            if pad is None or c.efc_address < 0:
                continue
            e = self.d.efc_force[c.efc_address:c.efc_address + 4]
            f = e[:3].copy() if self.m.opt.cone == mujoco.mjtCone.mjCONE_ELLIPTIC else np.array([e.sum(), (e[0] - e[1]) * c.friction[0], (e[2] - e[3]) * c.friction[1]])
            frame = c.frame.reshape(3, 3).copy()
            out.append((pad, f, frame, frame.T @ f * (1 if int(c.geom2) == self.box else -1)))
        return out


# ---------------- the slips of the four settings; while the pads slide along the box on the table, the force is on the edge
for key, option in OPTION.items():
    got, least_edge, most, is_round = [], 9.0, 0.0, key.startswith("ell")
    for grip in GRIPS:
        b = Bench(grip, option)
        b.run(0.5)
        start = b.slip()

        def look(b=b, start=start, grip=grip, is_round=is_round) -> None:
            global least_edge, most
            for _, f, _, _ in b.forces():
                if f[0] > 0.005:
                    size = math.hypot(f[1], f[2]) if is_round else abs(f[1]) + abs(f[2])
                    most = max(most, size / f[0])
                    if grip < MASS * G / 2 and b.slip() - start > 0.5:
                        least_edge = min(least_edge, size / f[0])
        b.raise_box(0.065, each=look)
        got.append(b.slip() - start)
    near(got, D["grid"][key], 1e-5, f"slips, {key}")
    near([least_edge, most], [1, 1], 1e-3, f"tangential/(mu normal) while sliding, and its largest value, {key}")

# ---------------- the arrows of page 34, with Newton's second law for the box
for a in D["arrows"]:
    b = Bench(a["grip"], OPTION["ell10"])
    b.run(0.5)
    b.raise_box(0.03)
    mujoco.mj_forward(b.m, b.d)
    left, right = (sum(w for p, _, _, w in b.forces() if p == pad) for pad in b.pads)
    dof = b.m.body("box").dofadr[0]
    near(left + right, MASS * (b.d.qacc[dof:dof + 3] + np.array([0, 0, G])), 1e-6, "Newton: the pads carry the box")
    n, t = abs(left[1]), math.hypot(left[0], left[2])
    near([n, t, t / n, math.degrees(math.atan2(t, n))], [a["normal"], a["tangential"], a["ratio"], a["angle"]], 1e-5, f"arrow at {a['grip']} N")
    near([t, n], [MASS * G / 2, a["grip"]], 1e-5, "half the weight, and the grip force")
    frames = [f for p, _, f, _ in b.forces() if p == b.pads[0]]
    near(frames, [D["frames"]["left"]] * D["frames"]["per_pad"], 1e-6, "all contacts of a pad share one frame")

# ---------------- held in the air and pulled sideways with its own weight: the cone holds, the pyramid lets the box slide to the table
for key in ("ell10", "pyr10"):
    want = D["side"]["runs"][key]
    b = Bench(1.6, OPTION[key])
    b.run(0.5)
    b.raise_box(0.03)
    body, table = b.m.body("box").id, b.m.geom("table").id
    x0, landed = b.d.xpos[body].copy(), []
    b.d.xfrc_applied[body, 0] = MASS * G
    for k in range(100):
        mujoco.mj_step(b.m, b.d)
        if not landed and any({int(c.geom1), int(c.geom2)} == {b.box, table} for c in b.d.contact[:b.d.ncon]):
            landed = [k * DT, 1000 * float(np.linalg.norm(b.d.xpos[body] - x0))]
    near(len(b.forces()), want["pad_contacts"], 0, f"pulled sideways: contacts with the pads after 0.2 s, {key}")
    if want["landed"]:
        near(landed, [want["landed"]["after"], want["landed"]["moved"]], 0.5, "pulled sideways: when and where the box of the pyramid reaches the table")
        near(landed[0], want["landed"]["after"], 2.1 * DT, "pulled sideways: the time of it")
    else:
        assert not landed, "the box of the cone stays in the air"
        near(1000 * float(np.linalg.norm(b.d.xpos[body] - x0)), want["moved"], 2e-3, "pulled sideways: the box of the cone")

# ---------------- creep: speed, proportional to the load, no way back when the load is gone, the source of the negative slips
for key, option in OPTION.items():
    b = Bench(10.0, option)
    b.run(0.5)
    b.raise_box(0.065)
    speeds = []
    for load in (1.0, 0.5, 0.25):
        b.m.opt.gravity[2] = -G * load
        b.run(0.3)
        s0 = b.slip_now()
        b.run(0.5)
        speeds.append((b.slip_now() - s0) / 0.5 / load)
    near(speeds, [D["creep_rate"][key][6]] * 3, 2e-3, f"creep speed divided by the load, {key}")
    b.m.opt.gravity[2] = 0.0
    b.run(0.3)
    s0 = b.slip_now()
    b.run(1.0)
    near(b.slip_now(), s0, 1e-3, f"without a load the box stays where it is, {key}")
    # nearer to the edge (1.5 N): faster with more load in every setting; in proportion with the cone, more than that with the pyramid
    b = Bench(1.5, option)
    b.run(0.5)
    b.raise_box(0.065)
    speeds = []
    for load in (0.25, 0.5, 0.75, 1.0):
        b.m.opt.gravity[2] = -G * load
        b.run(0.2)
        s0 = b.slip_now()
        b.run(0.2)
        speeds.append((b.slip_now() - s0) / 0.2)
    near(speeds[3], D["creep_rate"][key][4], 2e-2, f"creep speed at 1.5 N, {key}")
    assert speeds == sorted(speeds) and (abs(speeds[3] / speeds[0] - 4) < 0.02 if key.startswith("ell") else speeds[3] / speeds[0] > 5.5), f"{key}: {speeds}"
for integrator, low in (("implicitfast", -D["creep"]["ahead"]), ("Euler", 0.0)):
    b = Bench(10.0, OPTION["ell10"], integrator=integrator)
    b.run(0.5)
    s0, seen = b.slip_now(), [0.0]
    b.raise_box(0.065, each=lambda b=b, s0=s0, seen=seen: seen.append(b.slip_now() - s0))
    near(min(seen), low, 5e-3, f"most negative slip on the way up, {integrator}")

# ---------------- the least grip force by bisection: does the box gain speed against the fingers? no table, gravity g + a
for mass, accel, want in ((0.2, 0.0, D["need"]["base"]), (0.2, D["need"]["accel0"], D["need"]["at_start"]), (0.2, 2.0, D["need"]["accel2"]), (0.5, 0.0, D["need"]["lab39"])):
    lo, hi = 0.8 * want, 1.2 * want
    for _ in range(12):
        grip = (lo + hi) / 2
        b = Bench(grip, OPTION["ell10"], mass)
        b.m.geom("table").contype = b.m.geom("table").conaffinity = 0
        b.d.joint("fl").qpos = b.d.joint("fr").qpos = 0.0251
        b.m.opt.gravity[2] = 0.0
        b.run(0.5)
        b.m.opt.gravity[2] = -(G + accel)
        b.run(0.2)
        way = [b.slip_now()]
        for _ in range(2):
            b.run(0.15)
            way.append(b.slip_now())
        lo, hi = (grip, hi) if way[2] - way[1] > way[1] - way[0] + 0.05 else (lo, grip)      # faster and faster: it runs away
    near(grip / want, 1, 4e-3, f"least grip force for {mass} kg, {accel} m/s2")

# ---------------- page 39's box of 0.5 kg: with the class setting it stays between the pads from 2.6 N on; with the default it is lifted and lost
for i, want in enumerate(D["lab2_default"]):
    b = Bench(want["grip"], OPTION["ell10"], 0.5)
    b.run(0.5)
    start = b.slip()
    b.raise_box(0.065)
    near(b.slip() - start, D["lab2"][i]["slip"], 0.05 + 1e-9, f"page 39, class setting, {want['grip']} N")
    b = Bench(want["grip"], OPTION["pyr1"], 0.5)
    b.run(0.5)
    start, z0, way = b.slip(), float(b.d.body("box").xpos[2]), []
    b.raise_box(0.065, each=lambda b=b, way=way: way.append((b.d.time - 0.5, float(b.d.body("box").xpos[2]), b.slip(), [f for _, f, _, _ in b.forces()])))
    near([b.slip() - start, 1000 * (max(z for _, z, _, _ in way) - z0)], [want["slip"], 1000 * want["top"]], 0.02, f"page 39, default setting, {want['grip']} N: slip and height")
    if want["out"] is not None:
        held = [(t, max((abs(f[1]) + abs(f[2])) / f[0] for f in fs if f[0] > 0.005)) for t, _, s, fs in way if any(f[0] > 0.005 for f in fs) and s - start > 0.95]
        near(held[-1][0], want["out"], 2.1 * DT, "when the box leaves the pads")
        share = sorted(r for _, r in held[:-2])                             # without the last moment, when the pads run off the box's edge
        assert share[len(share) // 2] < 0.98 and (want["grip"] < 3 or share[-1] < 0.95), "the force lies inside the cone while the box creeps down"

# ---------------- Coulomb's law alone at 1.00 N: the box is pulled up by 2 mu N until it is as fast as the fingers
v, slip, t = 0.0, 0.0, 0.0
while (fingers := 0.065 * 6 * t * (1 - t)) >= v:
    slip, v, t = slip + (fingers - v) * 1e-5, v + (2 * 1.0 / MASS - G) * 1e-5, t + 1e-5
near(slip * 1000, D["ideal"]["slip"], 0.01, "slip by Coulomb's law alone")

# ---------------- a box on a plane: the pull at which it begins to gain speed, by direction; and the slope, by turning gravity
PLANE = """<mujoco><option timestep="0.002" {option}/><worldbody><geom type="plane" size="9 9 .1" friction="{mu} .005 .0001"/>
<body name="box" pos="0 0 0.02"><freejoint/><geom type="box" size=".1 .1 .02" mass="1" friction="{mu} .005 .0001"/></body></worldbody></mujoco>"""


def gains(option: str, mu: float, pull=(0.0, 0.0), gravity=(0.0, 0.0, -G)) -> bool:
    """Is the box still gaining speed after half a second? The pull acts at the height of the plane, so that it does not tip the box."""
    m = mujoco.MjModel.from_xml_string(PLANE.format(option=option, mu=mu))
    d, speed, pull = mujoco.MjData(m), [], np.array([*pull, 0.0])
    for _ in range(150):
        mujoco.mj_step(m, d)
    m.opt.gravity[:] = gravity
    for k in range(500):
        d.xfrc_applied[1, :3] = pull
        d.xfrc_applied[1, 3:] = np.cross([0, 0, -d.xipos[1][2]], pull)
        mujoco.mj_step(m, d)
        if k in (249, 499):
            speed.append(math.hypot(*d.qvel[:2]))
    return speed[1] - speed[0] > 2e-3


def edge(test, lo: float, hi: float) -> float:
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if test(mid) else (mid, hi)
    return (lo + hi) / 2


for option, want in (("", D["limit"]["inscribed"]), ('cone="elliptic"', [1.0] * 13)):
    got = []
    for deg in D["limit"]["deg"]:
        way = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]) * G
        got.append(edge(lambda share, way=way, option=option: gains(option, 1.0, pull=share * way), 0.5, 1.3))
    near(got, want, 2e-3, f"friction limit by direction, {option or 'pyramidal'}")
for mu in (0.1, 0.3, 0.5, 0.8, 1.0, 1.2):
    got = edge(lambda a, mu=mu: gains(OPTION["ell10"], mu, gravity=[G * math.sin(math.radians(a)), 0, -G * math.cos(math.radians(a))]), 2, 60)
    near(got, math.degrees(math.atan(mu)), 0.06, f"angle at which the box starts to slide, mu {mu}")
near(D["derived"]["side_pyramid"], 1.6 * min(D["limit"]["inscribed"]), 1e-12, "limit of the pyramid for the sideways pull")

print(f"OK: {count} comparisons with data.json, MuJoCo {mujoco.__version__}, own scene, own decoding of the forces")
