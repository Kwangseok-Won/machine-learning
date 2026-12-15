"""Check that the arm reaches every point of the target table in docs/mechanism.md.

A draft of 2026-12-02 for team-project day 6 (mechanism design): request 2 of the
agent guide of that day. Edit it together with docs/mechanism.md.

Usage (from the repository root, a second or two):
    uv run python scripts/check_reach.py
    uv run python scripts/check_reach.py --svg docs/img/reach_v1.svg

Targets. Every table row of docs/mechanism.md whose first cell is an id like P-01 or
P0-01 is a target. P- rows belong to layout v1 (the scene file), P0- rows to layout
v0 of 2026-11-30, which stays in the document as the record of the first try. The
cells after the id hold a name, x and y (m, world frame), one or more heights of the
gripper frame above the desk (m, separated by commas) and the margin the target
needs (mm). The other cells are for people.

Reach. A point is reached when jaws_down_ik() of so101_tools.py solves it (the jaws
point straight down, wrist_roll = 0, either elbow branch) and the solved pose keeps
every arm link clear of the desk, the bins and the other links. The blocks are taken
out of the scene first and the gripper stands open, as in scripts/measure_arm.py.

One line per target:
    reached  margin: how far the point can move before no pose is left, away from the
             pan axis (out), toward it (in) or sideways along its arc (side); the
             smallest of the three, searched up to 60 mm
    short    how far the nearest reached point is, moving the same three ways
With several heights the line reports the worst one.

The last lines start with PASS or FAIL. Every P- target must be reached with its
margin. The rows whose first cell starts like a target id (P, digits, a dash) are also
counted apart from the parser, and there must be one result line for each of them: a
row with a mistyped id such as P-1 is then a FAIL, not a target that silently drops
out. P0- targets never fail the run. The exit code is 1 when a line fails.

--svg writes a figure with the standard library only: the region seen from above and
the jaws-down reach seen from the side, with every target.

What was run on 2026-12-02: see docs/mechanism.md.
Units: m in the table and the figure, mm in the margins.
"""

import argparse
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np
from measure_arm import arm_geoms, arm_touches
from so101_tools import (
    GRIPPER_JOINT,
    ROOT,
    ArmGeometry,
    jaws_down_ik,
    load_scene,
    set_arm,
)

DOC = ROOT / "docs" / "mechanism.md"
DESK_TOP_Z = 0.40
DESK_BACK_X = -0.10  # back edge of the desk (desk box centre 0.35, half length 0.45)
OPEN_RAD = 1.0  # gripper opening during the search, as in measure_arm.py
STEP_M = 0.001
MARGIN_LIMIT_M = 0.060
SHORT_LIMIT_M = 0.500
WORK_AREA_M = 0.30  # R-05: the gripper frame stays within this distance of the pan axis
SIDE_HEIGHTS = [round(0.005 * k, 3) for k in range(19)]  # 0 to 0.090 m above the desk
ROW = re.compile(r"^\|\s*(P0?-\d{2})\s*\|")
LOOSE_ROW = re.compile(r"^\|\s*P\d*-")  # counted apart from ROW, to catch mistyped ids


@dataclass(frozen=True)
class Target:
    tid: str
    name: str
    x: float
    y: float
    heights: tuple[float, ...]
    margin_mm: float

    @property
    def current(self) -> bool:
        return not self.tid.startswith("P0-")


def read_targets(doc: Path) -> list[Target]:
    """The target rows of the tables in the document."""
    targets = []
    for line in doc.read_text(encoding="utf-8").splitlines():
        if not ROW.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        tid, name, x, y, heights, margin = cells[:6]
        targets.append(
            Target(
                tid,
                name.strip("`"),
                float(x),
                float(y),
                tuple(float(h) for h in heights.split(",")),
                float(margin),
            )
        )
    return targets


def count_target_rows(doc: Path) -> int:
    """Rows that look like target rows, counted without the parser of read_targets()."""
    lines = doc.read_text(encoding="utf-8").splitlines()
    return sum(1 for line in lines if LOOSE_ROW.match(line))


class Reach:
    """Jaws-down poses on the empty desk, with the contact rule of measure_arm.py."""

    def __init__(self, model: mujoco.MjModel):
        self.model = model
        self.data = mujoco.MjData(model)
        self.arm = ArmGeometry.from_model(model)
        self.geoms = arm_geoms(model)
        self.data.qpos[model.joint(GRIPPER_JOINT).qposadr[0]] = OPEN_RAD

    def polar(self, x: float, y: float) -> tuple[float, float]:
        px, py = self.arm.pan_xy
        return math.hypot(x - px, y - py), math.atan2(y - py, x - px)

    def point(self, r: float, phi: float) -> tuple[float, float]:
        px, py = self.arm.pan_xy
        return px + r * math.cos(phi), py + r * math.sin(phi)

    def reached(self, x: float, y: float, height: float) -> bool:
        for elbow_up in (True, False):
            angles = jaws_down_ik(self.arm, (x, y, DESK_TOP_Z + height), None, elbow_up)
            if angles is None:
                continue
            set_arm(self.model, self.data, angles)
            mujoco.mj_fwdPosition(self.model, self.data)
            if not arm_touches(self.model, self.data, self.geoms):
                return True
        return False

    def moved(self, x: float, y: float, way: str, d: float) -> tuple | None:
        """The point moved by d: out, in, or sideways (left, right) along its arc."""
        r, phi = self.polar(x, y)
        if way in ("out", "in"):
            r2 = r + d if way == "out" else r - d
            return self.point(r2, phi) if r2 > 0 else None
        turn = d / r if r > 0 else math.pi
        if turn > math.pi:
            return None
        return self.point(r, phi + (turn if way == "left" else -turn))

    def first_change(self, x, y, height, way, want, limit) -> float | None:
        """Distance along a way at which reached() first equals want (0.05 mm)."""
        before, d = 0.0, STEP_M
        while d <= limit + 1e-12:
            p = self.moved(x, y, way, d)
            if p is None:
                return d if not want else None
            if self.reached(*p, height) == want:
                low, high = before, d
                for _ in range(5):
                    middle = (low + high) / 2
                    q = self.moved(x, y, way, middle)
                    if q is not None and self.reached(*q, height) == want:
                        high = middle
                    else:
                        low = middle
                return high
            before, d = d, d + STEP_M
        return None

    def judge(self, x: float, y: float, height: float) -> tuple[bool, float, str]:
        """(reached, margin or shortfall in m, the way that sets it)."""
        ways = ("out", "in", "left", "right")
        if self.reached(x, y, height):
            found = []
            for way in ways:
                d = self.first_change(x, y, height, way, False, MARGIN_LIMIT_M)
                found.append((MARGIN_LIMIT_M if d is None else d, way))
            d, way = min(found)
            return True, d, "side" if way in ("left", "right") else way
        found = []
        for way in ways:
            d = self.first_change(x, y, height, way, True, SHORT_LIMIT_M)
            if d is not None:
                found.append((d, way))
        if not found:
            return False, math.inf, "-"
        d, way = min(found)
        return False, d, "side" if way in ("left", "right") else way

    def edges(self, height: float) -> tuple[float, float]:
        """Smallest and largest distance from the pan axis, straight ahead."""
        hits = [
            r
            for r in np.arange(0.03, 0.45, STEP_M)
            if self.reached(*self.point(r, 0.0), height)
        ]
        if not hits:
            return math.nan, math.nan
        near, far = hits[0], hits[-1]
        ahead = self.point(far, 0.0)
        far += self.first_change(*ahead, height, "out", False, 0.002) or 0.0
        behind = self.point(near, 0.0)
        near -= self.first_change(*behind, height, "in", False, 0.002) or 0.0
        return near, far


def region_of(targets: list[Target]) -> tuple[float, float, float] | None:
    """r_min, r_max (m) and half angle (deg) of the random placement region, read from
    the names of its corner targets in layout v1 (region/<r>/<deg>)."""
    corners = [
        t.name.split("/")[1:]
        for t in targets
        if t.current and t.name.startswith("region/")
    ]
    if not corners:
        return None
    radii = [float(r) for r, _deg in corners]
    return min(radii), max(radii), max(abs(float(deg)) for _r, deg in corners)


def check(reach: Reach, targets: list[Target]) -> tuple[list, list]:
    print("REACH  every target of docs/mechanism.md, jaws pointing straight down")
    print(f"  {len(targets)} targets in the table")
    print("  id     name                 r_m    deg   result")
    lines, rows = [], []
    for t in targets:
        r, phi = reach.polar(t.x, t.y)
        worst = None
        for height in t.heights:
            ok, d, way = reach.judge(t.x, t.y, height)
            key = (ok, d if ok else -d)
            if worst is None or key < worst[0]:
                worst = (key, ok, d, way, height)
        _key, ok, d, way, height = worst
        if ok and d >= MARGIN_LIMIT_M:
            text = f"reached, margin over {MARGIN_LIMIT_M * 1000:.0f} mm"
        elif ok:
            text = f"reached, margin {d * 1000:.1f} mm ({way}, at {height:.3f})"
        else:
            text = f"short {d * 1000:.1f} mm ({way}, at {height:.3f})"
        line = f"  {t.tid:6} {t.name:20} {r:.3f} {math.degrees(phi):+6.1f}  {text}"
        print(line)
        lines.append(line)
        rows.append((t, ok, d, r))
    return lines, rows


def el(tag: str, text: str = "", **attrs) -> str:
    """One SVG element. Attribute names use _ for -."""
    pairs = " ".join(
        f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items()
    )
    return f"<{tag} {pairs}>{text}</{tag}>" if text else f"<{tag} {pairs}/>"


def svg_figure(reach: Reach, rows: list, side: dict, out: Path) -> None:
    """Top view and side view in one SVG, standard library only.

    The labels are ids, numbers and a few English words; docs/mechanism.md explains
    the figure. The background is opaque, so the figure reads on light and dark pages.
    """
    ink, soft, faint = "#1f2933", "#52606d", "#9aa5b1"
    teal, teal_fill, sand = "#0f766e", "#cdeae6", "#f3e3c3"
    hues = {"red": "#c2410c", "green": "#15803d", "blue": "#1d4ed8"}
    grey, alarm = "#6b7280", "#b91c1c"
    px, py = reach.arm.pan_xy
    scale, left, top_edge = 580.0, 248.0, 44.0
    x_far = 0.56

    def top(x: float, y: float) -> tuple[float, float]:
        return left - y * scale, top_edge + (x_far - x) * scale  # x up, y to the left

    def sector(r1: float, r2: float, half_deg: float, **style) -> str:
        a1, a2 = math.radians(-half_deg), math.radians(half_deg)
        p1, p2 = top(*reach.point(r2, a1)), top(*reach.point(r2, a2))
        p3, p4 = top(*reach.point(r1, a2)), top(*reach.point(r1, a1))
        big = 1 if 2 * half_deg > 180 else 0
        d = (
            f"M{p1[0]:.1f},{p1[1]:.1f} A{r2 * scale:.1f},{r2 * scale:.1f} 0 {big} 0 "
            f"{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} "
            f"A{r1 * scale:.1f},{r1 * scale:.1f} 0 {big} 1 {p4[0]:.1f},{p4[1]:.1f} Z"
        )
        return el("path", d=d, **style)

    def hue_of(name: str) -> str:
        return next((c for k, c in hues.items() if k in name), ink)

    grasp, carry = side[0.02], side[0.065]
    pan = math.degrees(reach.arm.ranges["shoulder_pan"][1])
    region = region_of([row[0] for row in rows])
    w, h = 1000, 580
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
        f'height="{h}" font-family="Segoe UI, Helvetica, Arial, sans-serif" '
        f'font-size="12" fill="{ink}">'
    )
    clip = '<clipPath id="topclip"><rect x="16" y="40" width="464" height="406"/>'
    parts = [
        head,
        el(
            "rect",
            x=0.5,
            y=0.5,
            width=w - 1,
            height=h - 1,
            rx=10,
            fill="#ffffff",
            stroke=faint,
        ),
        clip + "</clipPath>",
        el(
            "text",
            "Top view (m): x forward, y to the left",
            x=20,
            y=26,
            font_size=14,
            font_weight=600,
        ),
        '<g clip-path="url(#topclip)">',
        sector(grasp[0], grasp[1], pan, fill=teal_fill),
        sector(carry[0], carry[1], pan, fill="none", stroke=teal, stroke_width=1.5),
        (
            sector(
                *region,
                fill="none",
                stroke=soft,
                stroke_width=1.2,
                stroke_dasharray="2 3",
            )
            if region
            else ""
        ),
    ]
    cx, cy = top(px, py)
    parts += [
        el(
            "circle",
            cx=f"{cx:.1f}",
            cy=f"{cy:.1f}",
            r=f"{WORK_AREA_M * scale:.1f}",
            fill="none",
            stroke=alarm,
            stroke_width=1.2,
            stroke_dasharray="6 4",
        ),
        el(
            "circle",
            cx=f"{cx:.1f}",
            cy=f"{cy:.1f}",
            r=f"{0.0744 * scale:.1f}",
            fill=sand,
            stroke=soft,
        ),
        el("circle", cx=f"{cx:.1f}", cy=f"{cy:.1f}", r=3, fill=ink),
    ]
    a, b = top(DESK_BACK_X, 0.40), top(DESK_BACK_X, -0.40)
    parts.append(
        el(
            "line",
            x1=f"{a[0]:.1f}",
            y1=f"{a[1]:.1f}",
            x2=f"{b[0]:.1f}",
            y2=f"{b[1]:.1f}",
            stroke=soft,
            stroke_width=2,
        )
    )
    parts.append(
        el(
            "text",
            "desk back edge, x = -0.10",
            x=f"{a[0] + 6:.1f}",
            y=f"{a[1] - 6:.1f}",
            fill=soft,
        )
    )
    for t, ok, d, _r in rows:
        x, y = top(t.x, t.y)
        if not t.current:
            parts.append(
                el(
                    "path",
                    d=f"M{x - 5:.1f},{y - 5:.1f} l10,10 m0,-10 l-10,10",
                    stroke=grey,
                    stroke_width=2,
                )
            )
            label = t.tid if ok else f"{t.tid}  {d * 1000:.0f} mm"
            right = x > 380  # near the right edge the label goes up and to the left
            parts.append(
                el(
                    "text",
                    label,
                    x=f"{x - 6 if right else x + 8:.1f}",
                    y=f"{y - 10 if right else y + 4:.1f}",
                    fill=grey,
                    text_anchor="end" if right else "start",
                )
            )
            continue
        corner = "/" in t.name
        if t.name.startswith("bin_") and not corner:
            side_px = 0.11 * scale
            parts.append(
                el(
                    "rect",
                    x=f"{x - side_px / 2:.1f}",
                    y=f"{y - side_px / 2:.1f}",
                    width=f"{side_px:.1f}",
                    height=f"{side_px:.1f}",
                    fill="none",
                    stroke=hue_of(t.name),
                    stroke_width=1.5,
                )
            )
        parts.append(
            el(
                "circle",
                cx=f"{x:.1f}",
                cy=f"{y:.1f}",
                r=2.5 if corner else 4.5,
                fill=hue_of(t.name),
            )
        )
        if not corner:
            parts.append(el("text", t.tid, x=f"{x + 7:.1f}", y=f"{y - 6:.1f}"))
    parts.append("</g>")
    # axes of the top view
    parts += [
        el("path", d="M440,436 v-34 m-4,8 l4,-8 l4,8", stroke=ink, fill="none"),
        el("text", "x", x=448, y=408),
        el("path", d="M440,436 h-34 m8,-4 l-8,4 l8,4", stroke=ink, fill="none"),
        el("text", "y", x=400, y=452),
    ]
    grasp_text = (
        f"jaws down at grasp height 0.020 m: r {grasp[0]:.3f} to "
        f"{grasp[1]:.3f} m, pan +-{pan:.0f} deg"
    )
    legend = [
        ("fill", teal_fill, grasp_text),
        (
            "line",
            teal,
            f"jaws down at carry height 0.065 m: r {carry[0]:.3f} to {carry[1]:.3f} m",
        ),
        ("dash", alarm, f"work area of R-05: r = {WORK_AREA_M:.2f} m"),
        ("x", grey, "layout v0 of 2026-11-30: the distance it is short by"),
    ]
    if region:
        text = "random placement region: r {} to {} m, +-{:.0f} deg".format(*region)
        legend.insert(2, ("dots", soft, text))
    for k, (kind, hue, text) in enumerate(legend):
        y = 476 + 19 * k
        if kind == "fill":
            parts.append(el("rect", x=20, y=y - 9, width=22, height=12, fill=hue))
        elif kind == "x":
            parts.append(
                el(
                    "path",
                    d=f"M26,{y - 8} l10,10 m0,-10 l-10,10",
                    stroke=hue,
                    stroke_width=2,
                )
            )
        else:
            dash = {"line": "none", "dots": "2 3", "dash": "6 4"}[kind]
            parts.append(
                el(
                    "line",
                    x1=20,
                    y1=y - 3,
                    x2=42,
                    y2=y - 3,
                    stroke=hue,
                    stroke_width=1.5,
                    stroke_dasharray=dash,
                )
            )
        parts.append(el("text", text, x=50, y=y + 1))
    # side view
    ox, oy, sw, sh = 560.0, 360.0, 400.0, 290.0
    r_axis, z_axis = 0.50, 0.10

    def sv(r: float, z: float) -> tuple[float, float]:
        return ox + r / r_axis * sw, oy - z / z_axis * sh

    parts.append(
        el(
            "text",
            "Side view (m): distance from the pan axis, height above the desk",
            x=520,
            y=26,
            font_size=14,
            font_weight=600,
        )
    )
    near = [(side[z][0], z) for z in SIDE_HEIGHTS if not math.isnan(side[z][0])]
    far = [(side[z][1], z) for z in SIDE_HEIGHTS if not math.isnan(side[z][1])]
    outline = [sv(r, z) for r, z in far] + [sv(r, z) for r, z in reversed(near)]
    points = " ".join(f"{a:.1f},{b:.1f}" for a, b in outline)
    parts.append(
        el("polygon", points=points, fill=teal_fill, stroke=teal, stroke_width=1.5)
    )
    for k in range(6):
        a, b = sv(k * 0.1, 0)
        parts.append(
            el(
                "line",
                x1=f"{a:.1f}",
                y1=f"{b:.1f}",
                x2=f"{a:.1f}",
                y2=f"{b + 5:.1f}",
                stroke=soft,
            )
        )
        parts.append(
            el(
                "text",
                f"{k * 0.1:.1f}",
                x=f"{a:.1f}",
                y=f"{b + 18:.1f}",
                text_anchor="middle",
                fill=soft,
            )
        )
    marks = [
        (0.0, "desk top"),
        (0.03, "bin wall"),
        (0.065, "carry"),
        (0.09, "highest with jaws down"),
    ]
    for z, text in marks:
        a, b = sv(0, z)
        c, _ = sv(r_axis, z)
        parts.append(
            el(
                "line",
                x1=f"{a:.1f}",
                y1=f"{b:.1f}",
                x2=f"{c:.1f}",
                y2=f"{b:.1f}",
                stroke=faint,
                stroke_dasharray="3 3",
            )
        )
        parts.append(
            el(
                "text",
                f"{z:.3f}",
                x=f"{a - 6:.1f}",
                y=f"{b + 4:.1f}",
                text_anchor="end",
                fill=soft,
            )
        )
        parts.append(el("text", text, x=f"{a + 4:.1f}", y=f"{b - 4:.1f}", fill=soft))
    a, b = sv(WORK_AREA_M, 0)
    c, e = sv(WORK_AREA_M, z_axis)
    parts.append(
        el(
            "line",
            x1=f"{a:.1f}",
            y1=f"{b:.1f}",
            x2=f"{c:.1f}",
            y2=f"{e:.1f}",
            stroke=alarm,
            stroke_width=1.2,
            stroke_dasharray="6 4",
        )
    )
    for t, _ok, _d, r in rows:
        for height in t.heights:
            x, y = sv(min(r, r_axis), height)
            if t.current:
                parts.append(
                    el("circle", cx=f"{x:.1f}", cy=f"{y:.1f}", r=3, fill=hue_of(t.name))
                )
            else:
                parts.append(
                    el(
                        "path",
                        d=f"M{x - 4:.1f},{y - 4:.1f} l8,8 m0,-8 l-8,8",
                        stroke=grey,
                        stroke_width=1.5,
                    )
                )
    notes = [
        "Dots: the targets of layout v1 at each height the table gives",
        "(blocks at grasp and carry height, bins and their corners at carry height,",
        "corners of the random region). Crosses: layout v0.",
        "The shaded shape is the jaws-down reach straight ahead (pan 0); the pan",
        f"joint turns it +-{pan:.0f} deg. Gripper open, arm clear of desk and bins.",
    ]
    for k, text in enumerate(notes):
        parts.append(el("text", text, x=520, y=416 + 19 * k, fill=soft))
    parts.append("</svg>")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--doc", type=Path, default=DOC)
    parser.add_argument("--svg", type=Path, help="write the figure to this file")
    args = parser.parse_args()
    targets = read_targets(args.doc)
    reach = Reach(load_scene(blocks=False))
    lines, rows = check(reach, targets)
    side = {z: reach.edges(z) for z in SIDE_HEIGHTS}
    print("SIDE  jaws-down reach straight ahead, distance from the pan axis")
    for z in (0.015, 0.02, 0.025, 0.065, 0.085):
        near, far = side[z] if z in side else reach.edges(z)
        side[z] = (near, far)
        print(f"  height {z:.3f}  r {near:.3f} to {far:.3f}")
    results = []
    current = [row for row in rows if row[0].current]
    for t, ok, d, _r in current:
        enough = ok and d * 1000 >= t.margin_mm - 0.05
        need = f"needs {t.margin_mm:.0f} mm"
        results.append((enough, f"{t.tid} {t.name}: {need}"))
    rows_in_doc = count_target_rows(args.doc)
    results.append(
        (
            len(lines) == rows_in_doc > 0,
            f"{rows_in_doc} targets in the table, {len(lines)} result lines",
        )
    )
    if args.svg:
        svg_figure(reach, rows, side, args.svg)
        print(f"wrote {args.svg.as_posix()}")
    for passed, text in results:
        print(("PASS " if passed else "FAIL ") + text)
    print(f"MuJoCo {mujoco.__version__}, targets from {args.doc.name}")
    return 0 if all(passed for passed, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
