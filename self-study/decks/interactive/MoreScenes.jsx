import React from "react"
import { Euler, Quaternion, Vector3 } from "three"
import {
  Arrow,
  Axes,
  Ball,
  Box,
  Grid,
  Label,
  Line,
  Ring,
  Rod,
  amber,
  blue,
  choice,
  field,
  green,
  ink,
  red,
  scene,
  teal,
} from "./Geometry.jsx"
import { Formula } from "./Formula.jsx"
import recorded from "./recorded.json"

const rad = Math.PI / 180
const origin = [0, 0, 0]
const { sin, cos, atan2, hypot, PI } = Math
const zAxis = new Vector3(0, 0, 1)
const gold = "#f2c200",
  sky = "#3fb7e0"
const polar = (r, a, z = 0) => [r * cos(a), r * sin(a), z]
const coords = (point) =>
  "(" + point.map((n) => Number(n.toFixed(3))).join(", ") + ")"
const signed = (value) => (value >= 0 ? "+" : "") + value.toFixed(3)

function Routes({ paths, colors, step, children }) {
  return (
    <group scale={2.4} position={[-2.4, -1.2, -0.2]}>
      <group position={[1, 0.5, -0.04]}>
        <Grid size={2.4} divisions={12} />
      </group>
      <Ring position={[2, 1, 0]} radius={0.08} tube={0.012} color={ink} />
      <Ball position={[2, 1, 0]} radius={0.045} color={gold} />
      {paths.map((points, i) => (
        <group key={i}>
          <Line points={points} color={colors[i]} />
          <Ball
            position={points[Math.min(step, points.length - 1)]}
            radius={0.05}
            color={colors[i]}
          />
        </group>
      ))}
      {children}
    </group>
  )
}

// b05_paths_plot.py (seed 1) recorded by tools/record_scenes.py at five slip values. The open loop
// sends the same command 45 times; the closed loop measures its position (noise 0.02 m) and
// corrects it 80 times.
const lifted = (points) => points.map(([x, y]) => [x, y, 0])
const feedbackRuns = recorded.feedback.runs.map((run) => ({
  slip: run.slip,
  open: lifted(run.open),
  closed: lifted(run.closed),
  measured: lifted(run.measured),
}))
function feedback({ slip, step }) {
  const run = feedbackRuns[slip]
  const miss = (path) => {
    const [x, y] = path[Math.min(step, path.length - 1)]
    return hypot(2 - x, 1 - y).toFixed(3)
  }
  const ends =
    step >= 80
      ? " · 끝 위치: 열린 고리 " +
        coords(run.open.at(-1).slice(0, 2)) +
        ", 닫힌 고리 " +
        coords(run.closed.at(-1).slice(0, 2))
      : ""
  return {
    text:
      "미끄러짐 " +
      run.slip +
      " · " +
      step +
      "번째 주기 · 목표까지 열린 고리(빨강) " +
      miss(run.open) +
      " m, 닫힌 고리(파랑) " +
      miss(run.closed) +
      " m" +
      ends,
    model: (
      <Routes paths={[run.open, run.closed]} colors={[red, blue]} step={step}>
        {run.measured.slice(0, step).map((point, i) => (
          <Ball key={i} position={point} radius={0.012} color={sky} />
        ))}
      </Routes>
    ),
  }
}

// avoidance_tools.py (b23_three_tries.py, b24_avoid_plot.py): 150 loops without noise. Try 1 only
// seeks the goal, try 2 is also pushed away within 0.4 m of the pillar surface, try 3 also slides
// around the pillar towards the goal.
function drive(mode, cycles) {
  let x = 0,
    y = 0
  const points = [[0, 0, 0]]
  for (let i = 0; i < cycles; i++) {
    const dx = 2 - x,
      dy = 1 - y
    const gain = Math.min(1.5, 0.5 / hypot(dx, dy))
    let vx = dx * gain,
      vy = dy * gain
    const r = hypot(x - 1, y - 0.5)
    if (mode >= 2 && r - 0.25 <= 0.4) {
      const nx = (x - 1) / r,
        ny = (y - 0.5) / r
      const push = 0.5 * 2 * (1 - (r - 0.25) / 0.4)
      vx += push * nx
      vy += push * ny
      if (mode === 3) {
        const side = -ny * dx + nx * dy < 0 ? -1 : 1
        vx -= side * push * ny
        vy += side * push * nx
      }
    }
    const scale = Math.min(1, 0.5 / hypot(vx, vy))
    x += vx * scale * 0.1
    y += vy * scale * 0.1
    points.push([x, y, 0])
  }
  return points
}

const avoidance = [1, 2, 3].map((mode) => drive(mode, 150))
const surface = ([x, y]) => hypot(x - 1, y - 0.5) - 0.25
function avoid({ step }) {
  const names = ["1 목표만", "2 밀려나기", "3 밀려나며 옆으로"]
  const results = avoidance.map((path, i) => {
    const closest = Math.min(...path.slice(0, step + 1).map(surface))
    const [x, y] = path[step]
    const remaining = hypot(2 - x, 1 - y)
    const state =
      closest < 0
        ? "충돌"
        : remaining < 0.05
          ? "도착"
          : step === 150
            ? "못 감"
            : "가는 중"
    return (
      names[i] +
      " " +
      state +
      ", 표면과 가장 가까울 때 " +
      signed(closest) +
      " m, 목표까지 " +
      remaining.toFixed(3) +
      " m"
    )
  })
  return {
    text: step + "번째 주기 · " + results.join(" · "),
    model: (
      <Routes paths={avoidance} colors={[red, amber, blue]} step={step}>
        <Ring
          position={[1, 0.5, 0]}
          radius={0.65}
          tube={0.005}
          color="#93a8b7"
        />
        <Rod
          from={[1, 0.5, -0.04]}
          to={[1, 0.5, 0.48]}
          radius={0.25}
          color={ink}
        />
      </Routes>
    ),
  }
}

function planar({ angle }) {
  const end = polar(1, angle * rad)
  return {
    text: "회전한 단위벡터 " + coords(end.slice(0, 2)),
    model: (
      <group scale={1.5}>
        <Grid size={2.5} z={-0.04} />
        <Axes length={1.25} labels />
        <Ring radius={1} tube={0.01} color={ink} />
        <Arrow to={end} color={amber} radius={0.038} />
      </group>
    ),
  }
}

// The same three angles turned in two orders: "ZYX" in three.js is Rz·Ry·Rx (URDF rpy, fixed
// axes x, y, z), "XYZ" is Rx·Ry·Rz (MuJoCo euler, moving axes x, new y, new z).
function order({ roll, pitch = 0, yaw }, names) {
  const rotations = ["ZYX", "XYZ"].map(
    (sequence) => new Euler(roll * rad, pitch * rad, yaw * rad, sequence)
  )
  const turned = (rotation, axis) =>
    coords(new Vector3(...axis).applyEuler(rotation).toArray())
  return {
    text: rotations.map((rotation, i) => (
      <React.Fragment key={i}>
        {(i ? " · " : "") + names.short[i] + " ("}
        <Formula tex={names.tex[i]} text={names.product[i]} />
        {"): x축 → " +
          turned(rotation, [1, 0, 0]) +
          ", z축 → " +
          turned(rotation, [0, 0, 1])}
      </React.Fragment>
    )),
    model: (
      <group scale={1.35} rotation-z={PI / 6}>
        {rotations.map((rotation, i) => (
          <group key={i} position-x={i ? 1.18 : -1.18}>
            <Label position={[0, 0, 1.56]} text={names.short[i]} height={0.3} />
            <group rotation-z={-PI / 6}>
              <Axes length={1.1} faint />
              <group rotation={rotation}>
                <Axes length={1.0} labels />
              </group>
            </group>
          </group>
        ))}
      </group>
    ),
  }
}

// b02_joint_types.py: the tip of a 0.3 m link on a revolute joint about z and on a prismatic
// joint along z.
function jointTypes({ angle, distance }) {
  const a = angle * rad
  const tip = [0.3 * cos(a), 0.3 * sin(a), 0]
  return {
    text:
      "회전 관절 " +
      angle +
      "° → 손끝 " +
      coords(tip) +
      ", 관절까지 0.30 m · 직선 관절 " +
      distance.toFixed(2) +
      " m → 손끝 " +
      coords([0.3, 0, distance]),
    model: (
      <group scale={3.4} position-z={-0.25}>
        {[-0.45, 0.45].map((x) => (
          <group key={x} position-x={x}>
            <Grid size={0.8} divisions={8} z={-0.06} />
            <Box
              position={[0, 0, -0.035]}
              size={[0.12, 0.12, 0.05]}
              color="#9aa9b5"
            />
            <Arrow
              from={[0, 0, -0.01]}
              to={[0, 0, 0.32]}
              color={blue}
              radius={0.006}
            />
          </group>
        ))}
        <group position-x={-0.45}>
          <Label position={[0, 0, 0.42]} text="회전 관절" height={0.13} />
          <group rotation-z={a}>
            <Rod to={[0.3, 0, 0]} radius={0.012} color={teal} />
            <Ball position={[0.3, 0, 0]} radius={0.018} color={red} />
          </group>
          <Ring radius={0.3} tube={0.002} color="#86a1bd" />
        </group>
        <group position-x={0.45}>
          <Label position={[0, 0, 0.42]} text="직선 관절" height={0.13} />
          <group position-z={distance}>
            <Box size={[0.05, 0.05, 0.03]} color={ink} />
            <Rod to={[0.3, 0, 0]} radius={0.012} color={teal} />
            <Ball position={[0.3, 0, 0]} radius={0.018} color={red} />
          </group>
        </group>
      </group>
    ),
  }
}

// b04_joint_types.py (and b18_joint_dof.py): door on a hinge about z, drawer on a slide along x,
// eyeball on a ball joint, die on a free joint and a shelf with no joint, 1 m apart. The ball and
// the die turn about z here; the die also rises.
function dof({ angle, shift }) {
  const turn = new Quaternion().setFromAxisAngle(zAxis, angle * rad)
  const quat = [turn.w, turn.x, turn.y, turn.z]
  const show = (values) =>
    "(" +
    values.map((n) => (Math.abs(n) < 5e-4 ? "0" : n.toFixed(3))).join(", ") +
    ")"
  const bodies = [
    ["문", "hinge", 0.62],
    ["서랍", "slide", 0.32],
    ["눈알", "ball", 0.32],
    ["주사위", "free", 0.32],
    ["선반", "관절 없음", 0.2],
  ]
  return {
    text:
      "qpos[0] 문 " +
      (angle * rad).toFixed(3) +
      " rad · qpos[1] 서랍 " +
      shift.toFixed(3) +
      " m · qpos[2:6] 눈알 " +
      show(quat) +
      " · qpos[6:13] 주사위 " +
      show([3, 0, 1 + shift, ...quat]) +
      " · 선반은 칸 없음 · nq 13, nv 11",
    model: (
      <group scale={1.3} position={[-2.6, 0, -1.5]} rotation-z={0}>
        <group position={[2, 0, 0]}>
          <Grid size={5.5} divisions={11} />
        </group>
        {bodies.map(([name, type, height], i) => (
          <group key={i} position={[i, 0, 1 + height]}>
            <Label position={[0, 0, 0.34]} text={name} height={0.3} />
            <Label position={[0, 0, 0.08]} text={type} height={0.25} />
          </group>
        ))}
        <group position={[0, 0, 1]} rotation-z={angle * rad}>
          <Box size={[0.6, 0.04, 1.0]} color={teal} />
          <Rod
            from={[0, 0, -0.55]}
            to={[0, 0, 0.55]}
            radius={0.015}
            color={ink}
          />
        </group>
        <Rod
          from={[0.7, 0, 1]}
          to={[1.3, 0, 1]}
          radius={0.01}
          color="#86a1bd"
        />
        <group position={[1 + shift, 0, 1]}>
          <Box size={[0.4, 0.4, 0.2]} color={amber} />
        </group>
        <group position={[2, 0, 1]} quaternion={turn}>
          <Ball radius={0.1} color="#f4f4f4" />
          <Ball position={[0.085, 0, 0]} radius={0.04} color={blue} />
        </group>
        <group position={[3, 0, 1 + shift]} quaternion={turn}>
          <Box size={[0.1, 0.1, 0.1]} color={red} />
          <Ball position={[0.05, 0, 0]} radius={0.015} color="#f4f4f4" />
        </group>
        <Box position={[4, 0, 1]} size={[0.6, 0.2, 0.04]} color="#9aa9b5" />
      </group>
    ),
  }
}

// make_figures2.py F13: revolute and continuous turn about y, prismatic slides along z, fixed does
// not move. The revolute joint stays within its limits (±50° in the slide's figure).
function joint({ percent }) {
  const t = percent / 100
  const angles = [50 * t, 360 * t]
  return {
    text:
      "revolute " +
      angles[0].toFixed(1) +
      "° (범위 −50°~50°) · continuous " +
      angles[1].toFixed(1) +
      "° (범위 없음) · prismatic " +
      (0.25 * t).toFixed(3) +
      " m · fixed 움직이지 않음",
    model: (
      <group scale={1.15} rotation-z={PI / 6}>
        {["revolute", "continuous", "prismatic", "fixed"].map((type, i) => (
          <group key={type} position={[i * 1.4 - 2.1, 0, 0]}>
            <Label position={[0, 0, 1.31]} text={type} height={0.3} />
            <Rod from={[0, 0, -1]} to={origin} radius={0.085} color={ink} />
            {i === 0 &&
              [-50, 50].map((limit) => (
                <group key={limit} rotation-y={limit * rad}>
                  <Box
                    position={[0, 0, 0.245]}
                    size={[0.15, 0.15, 0.49]}
                    color={teal}
                    opacity={0.25}
                  />
                </group>
              ))}
            {i < 2 ? (
              <group rotation-y={angles[i] * rad}>
                <Box
                  position={[0, 0, 0.245]}
                  size={[0.15, 0.15, 0.49]}
                  color={teal}
                />
                <Rod
                  from={[0, -0.13, 0]}
                  to={[0, 0.13, 0]}
                  radius={0.1}
                  color={amber}
                />
              </group>
            ) : (
              <>
                <Rod to={[0, 0, 0.7]} radius={0.035} color={ink} />
                <Box
                  position={[0, 0, i === 2 ? 0.25 * t : 0]}
                  size={[0.53, 0.35, 0.34]}
                  color={teal}
                />
              </>
            )}
          </group>
        ))}
      </group>
    ),
  }
}

// b25_draw_heart.py: 400 points of the heart, solved with the elbow-up branch. The class code
// refines each point with three DLS steps; that changes the tip by at most 6.5e-11 m.
const heart = Array.from({ length: 400 }, (_, i) => {
  const t = (2 * PI * i) / 399
  return [
    0.4 + 0.128 * sin(t) ** 3,
    0.15 + 0.008 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)),
    0,
  ]
})
const heartAngles = heart.map(([x, y]) => {
  const elbow = -Math.acos((x * x + y * y - 0.25) / 0.24)
  const shoulder = atan2(y, x) - atan2(0.3 * sin(elbow), 0.4 + 0.3 * cos(elbow))
  return [shoulder / rad, elbow / rad]
})
const range = (k) =>
  Math.min(...heartAngles.map((a) => a[k])).toFixed(1) +
  "~" +
  Math.max(...heartAngles.map((a) => a[k])).toFixed(1) +
  "°"

function TwoLinkArm({ shoulder, elbow, colors = [teal, blue], opacity = 1 }) {
  const joint = polar(0.4, shoulder * rad)
  const tip = [
    joint[0] + 0.3 * cos((shoulder + elbow) * rad),
    joint[1] + 0.3 * sin((shoulder + elbow) * rad),
    0,
  ]
  return (
    <>
      <Rod to={joint} radius={0.014} color={colors[0]} opacity={opacity} />
      <Rod
        from={joint}
        to={tip}
        radius={0.014}
        color={colors[1]}
        opacity={opacity}
      />
      <Ball position={joint} radius={0.022} color={ink} opacity={opacity} />
    </>
  )
}

function path({ step }) {
  const [shoulder, elbow] = heartAngles[step]
  return {
    text:
      "점 " +
      (step + 1) +
      "/400 · 어깨 " +
      shoulder.toFixed(1) +
      "° · 팔꿈치 " +
      elbow.toFixed(1) +
      "° · 400점 전체: 어깨 " +
      range(0) +
      ", 팔꿈치 " +
      range(1),
    model: (
      <group scale={5} position={[-1.7, -0.8, 0]}>
        <group position={[0.35, 0.2, -0.03]}>
          <Grid size={1} />
        </group>
        <Line points={heart} color={red} />
        <Ball position={heart[step]} radius={0.018} color={red} />
        <TwoLinkArm shoulder={shoulder} elbow={elbow} />
      </group>
    ),
  }
}

// b26_draw_line.py: the target moves from (0.3, 0.1) at 0.1 m/s along x and leaves the reach
// (0.7 m) near the end. Every 0.01 s, v = 0.1 m/s + 5 × error and
// qdot = J^T (J J^T + λ² I)^-1 v (λ = 0 is the pseudo-inverse). Past the reach the pseudo-inverse
// spikes, and the height of the spike depends on rounding (a browser computed 314.1 rad/s where
// NumPy and the slide give 202.7), so the scene replays the class run that tools/record_scenes.py
// recorded: joint angles and the fastest joint speed of every step.
const forwardTip = ([a, b]) => [
  0.4 * cos(a) + 0.3 * cos(a + b),
  0.4 * sin(a) + 0.3 * sin(a + b),
  0,
]
const tracks = recorded.reach.runs.map((run) =>
  run.q.map((q, i) => ({ q, tip: forwardTip(q), speed: run.speed[i] }))
)

function reach({ time }) {
  const step = Math.round(time * 100)
  const sofar = tracks.map((states) => states.slice(0, step + 1))
  const fastest = sofar.map((states) =>
    Math.max(...states.map((state) => state.speed)).toFixed(1)
  )
  const farthest = sofar.map((states) =>
    (
      Math.max(...states.map((state) => Math.abs(state.tip[1] - 0.1))) * 1000
    ).toFixed(1)
  )
  const target = [0.3 + 0.1 * step * 0.01, 0.1, 0]
  return {
    text:
      time.toFixed(2) +
      " s까지 · 가장 빠른 관절 속도: 의사역행렬 " +
      fastest[0] +
      " rad/s, DLS λ = 0.05 " +
      fastest[1] +
      " rad/s · 선에서 가장 먼 거리: " +
      farthest[0] +
      " mm, " +
      farthest[1] +
      " mm",
    model: (
      <group scale={4.4} position={[-1.6, -0.3, 0]}>
        <group position={[0.35, 0.05, -0.03]}>
          <Grid size={1.2} divisions={12} />
        </group>
        <Ring
          position={[0, 0, -0.02]}
          radius={0.7}
          tube={0.003}
          color="#709ead"
        />
        <Line
          points={[
            [0.3, 0.1, 0],
            [0.8, 0.1, 0],
          ]}
          color={ink}
        />
        <Ball position={target} radius={0.012} color={gold} />
        {tracks.map((states, i) => (
          <group key={i}>
            <Line
              points={sofar[i].map((state) => state.tip)}
              color={i ? blue : red}
            />
            <TwoLinkArm
              shoulder={states[step].q[0] / rad}
              elbow={states[step].q[1] / rad}
              colors={i ? [teal, blue] : [amber, red]}
              opacity={i ? 1 : 0.55}
            />
          </group>
        ))}
      </group>
    ),
  }
}

// b05_geom_mass.py: masses MuJoCo computes from the size (water density) or takes from density
// and mass.
const shapeNotes = [
  ["상자", "한 변 0.2 m · 0.008 m³ × 1000 = 8 kg"],
  ["공", "반지름 0.1 m · 4/3·π·0.1³ × 1000 = 4.189 kg"],
  ["막대", "capsule 길이 0.5 m와 양 끝 반구, 반지름 0.02 m → 0.662 kg"],
  ["스티로폼", "1번과 같은 상자, density 20 → 0.008 × 20 = 0.16 kg"],
  ["쇠공", "2번과 같은 공, mass 30 → 30 kg"],
]
function shapes({ shape }) {
  const [name, note] = shapeNotes[shape - 1]
  return {
    text: shape + "번 " + name + " · " + note,
    model: (
      <group position-z={-0.85} rotation-z={PI / 6} scale={3.2}>
        <Grid size={1.45} />
        {shapeNotes.map((_, i) => (
          <group key={i} position-x={(i - 2) * 0.29}>
            <Label
              position={[0, -0.19, 0]}
              text={String(i + 1)}
              height={0.14}
            />
            {i + 1 === shape && (
              <Ring
                position={[0, 0, 0.005]}
                radius={0.143}
                tube={0.008}
                color={amber}
              />
            )}
            {(i === 0 || i === 3) && (
              <Box
                position={[0, 0, 0.1]}
                size={[0.2, 0.2, 0.2]}
                color={i ? "#e9edf0" : blue}
              />
            )}
            {(i === 1 || i === 4) && (
              <Ball
                position={[0, 0, 0.1]}
                radius={0.1}
                color={i === 1 ? red : "#6b7883"}
              />
            )}
            {i === 2 && (
              <>
                <Rod
                  from={[0, 0, 0.02]}
                  to={[0, 0, 0.52]}
                  radius={0.02}
                  color={amber}
                />
                {[0.02, 0.52].map((z) => (
                  <Ball
                    key={z}
                    position={[0, 0, z]}
                    radius={0.02}
                    color={amber}
                  />
                ))}
              </>
            )}
          </group>
        ))}
      </group>
    ),
  }
}

function camera({ azimuth, elevation }) {
  const target = [0, 0, 0.1]
  // MuJoCo's azimuth is the camera's view direction, measured from +x.
  const eye = polar(
    -2 * cos(elevation * rad),
    azimuth * rad,
    0.1 - 2 * sin(elevation * rad)
  )
  return {
    text: "카메라 위치 " + coords(eye) + " m · 주시점 (0, 0, 0.1) m",
    model: (
      <group position-z={-0.5}>
        <Grid />
        <Box position={[-0.3, 0, 0.1]} size={[0.2, 0.2, 0.2]} color={blue} />
        <Ball position={[0.3, 0, 0.15]} radius={0.15} color={red} />
        <Ball position={eye} radius={0.13} color={ink} />
        <Arrow from={eye} to={target} color={teal} />
        <Label position={[eye[0], eye[1], eye[2] + 0.28]} text="카메라" />
      </group>
    ),
  }
}

function door({ angle }) {
  const a = angle * rad
  const knob = [
    1 + 0.7 * cos(a) + 0.05 * sin(a),
    0.7 * sin(a) - 0.05 * cos(a),
    1,
  ]
  return {
    text: "손잡이 " + coords(knob) + " m",
    model: (
      <group scale={1.68} position={[-1.65, -0.5, -1.45]}>
        <group position-x={1}>
          <Grid size={2.5} />
        </group>
        <Axes length={0.65} labels />
        <group position-x={1} rotation-z={a}>
          <Box position={[0.4, 0, 1]} size={[0.8, 0.04, 2]} color={teal} />
          <Rod to={[0, 0, 2]} radius={0.025} color={ink} />
          <Ball position={[0.7, -0.05, 1]} radius={0.052} color={amber} />
        </group>
        <Line points={[origin, knob]} color={red} />
      </group>
    ),
  }
}

// b12_frames.py recorded by tools/record_scenes.py: a frame whenever the count falls behind
// 30 × time, for 1.5 s, gives 46 frames. The book's figure shows frames 0, 9, 13, 18, 25 and 44.
const bounceRecord = recorded.bounce
const bouncePath = bounceRecord.path.map(([x, z]) => [x, 0, z])
function bounce({ frame }) {
  const [time, x, z] = bounceRecord.frames[frame]
  const picked = bounceRecord.picked.includes(frame)
  return {
    text:
      "프레임 " +
      frame +
      "/45 · " +
      time.toFixed(3) +
      " s · 공 중심 (x, z) = (" +
      x.toFixed(3) +
      ", " +
      z.toFixed(3) +
      ") m" +
      (picked ? " · 책 그림의 여섯 장 가운데 하나" : ""),
    model: (
      <group scale={2.3} position-z={-0.96}>
        <Grid size={1.75} />
        <Line points={bouncePath} color={ink} />
        {bounceRecord.picked.map((index) => {
          const [, px, pz] = bounceRecord.frames[index]
          return (
            <Ball
              key={index}
              position={[px, 0, pz]}
              radius={0.1}
              color={red}
              opacity={0.22}
            />
          )
        })}
        <Ball position={[x, 0, z]} radius={0.1} color={red} />
      </group>
    ),
  }
}

function twist({ omega, time }) {
  const location = (t) =>
    omega === 0
      ? [0.3 * t, 0, 0]
      : [
          (0.3 * sin(omega * t)) / omega,
          (0.3 * (1 - cos(omega * t))) / omega,
          0,
        ]
  const point = location(time)
  return {
    text:
      "위치 " +
      coords(point.slice(0, 2)) +
      " m · 방향각 " +
      ((omega * time) / rad).toFixed(1) +
      "°",
    model: (
      <group scale={2.5} position-x={-1.4}>
        <Grid size={3.2} z={-0.06} />
        <Line
          points={Array.from({ length: 61 }, (_, i) => location(i / 12))}
          color={ink}
        />
        <group position={point} rotation-z={omega * time}>
          <Box position={origin} size={[0.32, 0.22, 0.12]} color={amber} />
          {[-0.13, 0.13].map((y) => (
            <Rod
              key={y}
              from={[0, y - 0.02, 0]}
              to={[0, y + 0.02, 0]}
              radius={0.09}
              color={ink}
            />
          ))}
          <Axes length={0.49} labels />
        </group>
      </group>
    ),
  }
}

// F16 in robotics/en/06-urdf/revised/make_figures2.py: a pillar of radius 0.03 m at (0.3, 0.12)
// beside the upper arm (visual radius 0.02 m, collision radius 0.025 m). The pillar projects onto
// the inside of the 0.4 m link at every angle of the slider.
function collision({ angle }) {
  const a = angle * rad
  const gap = Math.abs(0.12 * cos(a) - 0.3 * sin(a)) - 0.03
  const status =
    gap <= 0.02
      ? "두 모델 모두 닿음"
      : gap <= 0.025
        ? "충돌 모델만 닿음"
        : "닿기 전"
  return {
    text:
      status +
      " · 시각 모델과 기둥 사이 " +
      (1000 * Math.max(0, gap - 0.02)).toFixed(2) +
      " mm · 충돌 모델과 기둥 사이 " +
      (1000 * Math.max(0, gap - 0.025)).toFixed(2) +
      " mm",
    model: (
      <group scale={9} position={[-1.8, -0.5, 0]}>
        <Rod
          from={[0.3, 0.12, -0.1]}
          to={[0.3, 0.12, 0.1]}
          radius={0.03}
          color={gap <= 0.025 ? red : ink}
        />
        <group rotation-z={a}>
          <Rod to={[0.4, 0, 0]} radius={0.02} color={teal} />
          <mesh position-x={0.2} rotation-z={PI / 2}>
            <cylinderGeometry args={[0.025, 0.025, 0.4, 40]} />
            <meshStandardMaterial
              color={amber}
              transparent
              opacity={0.4}
              depthWrite={false}
            />
          </mesh>
          <Ball position={origin} radius={0.028} color={ink} />
        </group>
      </group>
    ),
  }
}

// b06_inertia.py and the upper_arm of two_link_arm.urdf: a cylinder of 0.5 kg with radius 0.02 m
// along x. ixx = m·r²/2 about the long axis, iyy = izz = m·(3r² + L²)/12 across it.
function inertia({ axis, length, angle }) {
  const rotation = [0, 0, 0]
  rotation[axis] = angle * rad
  const direction = [0, 0, 0]
  direction[axis] = 0.31
  const ixx = (0.5 * 0.02 ** 2) / 2,
    iyy = (0.5 * (3 * 0.02 ** 2 + length ** 2)) / 12
  return {
    text: (
      <>
        <Formula
          tex={"\\texttt{ixx} = \\tfrac{1}{2} m r^{2}"}
          text="ixx = m·r²/2"
        />
        {" = " + ixx.toFixed(5) + " · "}
        <Formula
          tex={
            "\\texttt{iyy} = \\texttt{izz} = \\tfrac{1}{12} m \\left(3 r^{2} + L^{2}\\right)"
          }
          text="iyy = izz = m·(3r² + L²)/12"
        />
        {" = " +
          iyy.toFixed(5) +
          " kg·m² · 휘두르기가 비비기의 " +
          (iyy / ixx).toFixed(0) +
          "배 · 지금 돌리는 축 " +
          "xyz"[axis]}
      </>
    ),
    model: (
      <group scale={6.5}>
        <Arrow
          from={direction.map((v) => -v)}
          to={direction}
          color={[red, green, blue][axis]}
          radius={0.004}
        />
        <group rotation={rotation}>
          <Rod
            from={[-length / 2, 0, 0]}
            to={[length / 2, 0, 0]}
            radius={0.02}
            color={teal}
          />
          <Ball
            position={[0.45 * length, 0, 0.02]}
            radius={0.013}
            color={amber}
          />
        </group>
      </group>
    ),
  }
}

// urdf slides 75 and 76: the buffer holds the waist at 0° (1 s) and 90° (2 s). tf2 joins the
// rotations by slerp in between and refuses a time outside the record (extrapolation error).
function tf({ time }) {
  const s = time - 1
  const inside = s >= -1e-9 && s <= 1 + 1e-9
  const tip = polar(0.5, (s * PI) / 2)
  const chord = [0.5 * (1 - s), 0.5 * s, 0]
  return {
    text:
      time.toFixed(2) +
      " s · s = " +
      s.toFixed(2) +
      " · " +
      (inside
        ? "각도 " +
          (90 * s).toFixed(1) +
          "° · 회전 보간 " +
          coords(tip.slice(0, 2)) +
          " m · 직선으로 이으면 " +
          coords(chord.slice(0, 2)) +
          " m"
        : "기록 밖이라 외삽 오류, tf2가 답하지 않습니다"),
    model: (
      <group scale={5} position={[-1.25, -1.25, 0]}>
        <group position={[0.25, 0.25, -0.05]}>
          <Grid size={0.75} divisions={15} />
        </group>
        <Line
          points={Array.from({ length: 91 }, (_, i) => polar(0.5, i * rad))}
          color={teal}
        />
        <Line
          points={[
            [0.5, 0, 0],
            [0, 0.5, 0],
          ]}
          color={red}
        />
        {[
          [0.5, 0, 0],
          [0, 0.5, 0],
        ].map((point, i) => (
          <Box key={i} position={point} size={[0.03, 0.03, 0.03]} color={ink} />
        ))}
        {inside && (
          <>
            <Rod to={tip} radius={0.015} color={teal} />
            <Ball position={tip} radius={0.024} color={teal} />
            <Ball position={chord} radius={0.018} color={red} />
          </>
        )}
      </group>
    ),
  }
}

// SO-101 centres of mass and masses from supplement28/make_figures_28.py.
const upperArm = [
  [0.0898, 0.103],
  [0.2106, 0.104],
  [0.2861, 0.079],
  [0.3338, 0.087],
  [0.362, 0.012],
]
function loadTorque({ mass, radius }, links) {
  const moment = links.reduce((sum, [r, m]) => sum + r * m, 0)
  const torque = (moment + (mass / 1000) * radius) * 9.81
  return {
    text: "어깨에 작용하는 중력 토크 " + torque.toFixed(3) + " N·m",
    model: (
      <group scale={8} position={[-1.55, 0, 0.6]}>
        <Rod from={[0, 0, -0.19]} to={origin} radius={0.017} color={ink} />
        <Rod to={[radius, 0, 0]} radius={0.012} color={teal} />
        {links.map(([r, m]) => (
          <group key={r} position-x={r}>
            <Ball
              position={origin}
              radius={0.045 * Math.cbrt(m)}
              color={amber}
            />
            <Arrow to={[0, 0, -m]} color={red} radius={0.0025} />
          </group>
        ))}
        {mass > 0 && (
          <group position-x={radius}>
            <Box
              position={[0, 0, -0.035]}
              size={[0.05, 0.05, 0.05]}
              color={amber}
            />
            <Arrow
              from={[0, 0, -0.06]}
              to={[0, 0, -0.06 - mass / 2000]}
              color={red}
              radius={0.004}
            />
          </group>
        )}
      </group>
    ),
  }
}

// Joint targets from robotics/en/07-hardware/trajectory.py. The links
// illustrate the joint axes, without simulating the servo response.
function wave({ time }) {
  const u = Math.max(0, Math.min(1, time / 1.5, (6 - time) / 1.5))
  const blend = (1 - cos(PI * u)) / 2
  const wrist = u === 1 ? 45 * sin(PI * (time - 1.5)) : 0
  const angles = [
    30 * blend,
    -95 + 75 * blend,
    90 - 60 * blend,
    70 - 20 * blend,
    wrist,
    40 * blend,
  ]
  const [pan, shoulder, elbow, flex, roll, gripper] = angles.map((a) => a * rad)
  return {
    text: "목표 관절각 (°) " + angles.map((a) => a.toFixed(1)).join(" · "),
    model: (
      <group scale={1.25} position={[-1.0, -0.5, -0.9]} rotation-z={pan}>
        <Rod to={[0, 0, 0.4]} radius={0.23} color={ink} />
        <group position-z={0.4} rotation-y={shoulder}>
          <Rod to={[1, 0, 0]} radius={0.11} color={teal} />
          <group position-x={1} rotation-y={elbow}>
            <Ball position={origin} radius={0.14} color={ink} />
            <Rod to={[1.1, 0, 0]} radius={0.1} color={blue} />
            <group position-x={1.1} rotation-y={flex}>
              <Ball position={origin} radius={0.14} color={ink} />
              <group rotation-x={roll}>
                <Box
                  position={[0.2, 0, 0]}
                  size={[0.4, 0.28, 0.25]}
                  color={amber}
                />
                <Rod
                  from={[0.4, 0, -0.1]}
                  to={[0.8, 0, -0.1]}
                  radius={0.05}
                  color={ink}
                />
                <Rod
                  from={[0.4, 0, 0.1]}
                  to={[0.4 + 0.4 * cos(gripper), 0, 0.1 + 0.4 * sin(gripper)]}
                  radius={0.05}
                  color={ink}
                />
              </group>
            </group>
          </group>
        </group>
      </group>
    ),
  }
}

// Project day 4: a schematic layout using the object counts and dimensions
// specified in D07. These are independent geometric checks of the scene.
function shelf({ count }) {
  const base = [-0.12, 0, 0]
  const elbow = [-0.12, 0, 0.6]
  const wrist = [0.13, -0.21, 0.42]
  return {
    text: `입고 상자 ${10 - count}개 · 선반 ${count}개 · 선반 위 질량 ${(count * 0.3).toFixed(1)} kg`,
    model: (
      <group scale={3.5} position-z={-1.0}>
        <Box position={[0, 0, -0.03]} size={[1.2, 1.1, 0.06]} color="#becfda" />
        <Box
          position={[0.13, -0.3, 0.012]}
          size={[0.56, 0.31, 0.024]}
          color={ink}
        />
        {[0, 1, 2].map((i) => (
          <Box
            key={i}
            position={[(i - 1) * 0.32, 0.34, 0.012]}
            size={[0.32, 0.23, 0.024]}
            color={teal}
          />
        ))}
        {[-0.48, -0.16, 0.16, 0.48].map((x) => (
          <Box
            key={x}
            position={[x, 0.34, 0.16]}
            size={[0.015, 0.23, 0.32]}
            color={ink}
          />
        ))}
        {Array.from({ length: 10 }, (_, i) => {
          const bin = i % 3
          const location =
            i < count
              ? [
                  (bin - 1) * 0.32 + (Math.floor(i / 3) - 1.5) * 0.073,
                  0.34,
                  0.024,
                ]
              : [
                  0.13 + ((i % 5) - 2) * 0.1,
                  -0.36 + Math.floor(i / 5) * 0.12,
                  0.024,
                ]
          return (
            <group position={location} key={i}>
              <Rod
                to={[0, 0, 0.2]}
                radius={0.03}
                color={[red, blue, green][bin]}
              />
              <Ring
                position={[0, 0, 0.18]}
                radius={0.03}
                tube={0.003}
                color="#fafafa"
              />
            </group>
          )
        })}
        <Rod from={base} to={elbow} radius={0.055} color={amber} />
        <Ball position={elbow} radius={0.075} color={ink} />
        <Rod from={elbow} to={wrist} radius={0.045} color={amber} />
        <Box position={wrist} size={[0.13, 0.04, 0.05]} color={ink} />
        {[-1, 1].map((sign) => (
          <Box
            key={sign}
            position={[0.13 + sign * 0.05, -0.21, 0.36]}
            size={[0.018, 0.04, 0.12]}
            color={ink}
          />
        ))}
      </group>
    ),
  }
}

function warehouse({ height }) {
  const h = height / 100
  const hit = h <= 0.2
  return {
    text: hit
      ? "레이저가 높이 20 cm인 상자의 옆면에 닿습니다."
      : "레이저가 상자 위로 지나갑니다.",
    model: (
      <group rotation-z={PI / 6} position-z={-0.45}>
        <Grid size={4} divisions={20} />
        {[-1.3, 0, 1.3].map((y) => (
          <group key={y} position-y={y}>
            {[0.05, 0.4, 0.75].map((z) => (
              <Box
                key={z}
                position={[0, 0, z]}
                size={[2.4, 0.35, 0.06]}
                color="#93aebf"
              />
            ))}
            {[-1.1, 0, 1.1].map((x) => (
              <Rod
                key={x}
                from={[x, 0, 0]}
                to={[x, 0, 0.75]}
                radius={0.05}
                color={ink}
              />
            ))}
          </group>
        ))}
        {[
          [-1, -0.65],
          [1, -0.65],
          [1.6, 0],
          [1, 0.65],
          [-1, 0.65],
        ].map(([x, y]) => (
          <Ring
            key={x + "," + y}
            position={[x, y, 0.01]}
            radius={0.18}
            tube={0.025}
            color={amber}
          />
        ))}
        {[-0.65, 0.65].map((y) => (
          <Box
            key={y}
            position={[0.45, y, 0.1]}
            size={[0.3, 0.3, 0.2]}
            color="#a66838"
          />
        ))}
        <group position={[-1, -0.65, 0]}>
          <Rod to={[0, 0, 0.09]} radius={0.16} color={teal} />
          <Rod to={[0, 0, h]} radius={0.035} color={ink} />
          <Ball position={[0, 0, h]} radius={0.055} color={red} />
          <Rod
            from={[0, 0, h]}
            to={[hit ? 1.3 : 2.65, 0, h]}
            radius={0.014}
            color={red}
          />
        </group>
      </group>
    ),
  }
}

function office({ height }) {
  const h = height / 100
  return {
    text: `그리퍼 높이 ${height} cm · 컵 3개와 상자 2개, 총 0.7 kg`,
    model: (
      <group scale={0.91} position-z={-0.5}>
        <Grid size={4} divisions={16} />
        {[-1, 1].map((x) => (
          <group key={x} position={[x, 1.3, 0]}>
            <Box
              position={[0, 0, 0.75]}
              size={[1.4, 0.7, 0.07]}
              color="#c69f74"
            />
            {[-0.6, 0.6].map((dx) => (
              <Box
                key={dx}
                position={[dx, 0, 0.37]}
                size={[0.08, 0.6, 0.74]}
                color={ink}
              />
            ))}
            <Box
              position={[0, -0.7, 0.23]}
              size={[0.42, 0.42, 0.46]}
              color={teal}
            />
            <Box
              position={[0, -0.9, 0.65]}
              size={[0.42, 0.06, 0.42]}
              color={teal}
            />
          </group>
        ))}
        <Box position={[0, -0.7, 0.13]} size={[0.46, 0.52, 0.26]} color={ink} />
        <Rod
          from={[0, -0.7, 0]}
          to={[0, -0.7, 1.5]}
          radius={0.075}
          color={ink}
        />
        <Rod
          from={[0, -0.7, h]}
          to={[0.62, -0.7, h]}
          radius={0.045}
          color={ink}
        />
        {[-0.07, 0.07].map((dy) => (
          <Box
            key={dy}
            position={[0.65, dy - 0.7, h]}
            size={[0.14, 0.025, 0.07]}
            color={teal}
          />
        ))}
        {[-1, -0.45, 0.65].map((x) => (
          <Rod
            key={x}
            from={[x, -0.7, 0]}
            to={[x, -0.7, 0.12]}
            radius={0.04}
            color="#eaeef3"
          />
        ))}
        {[-1, 0.45].map((x) => (
          <Box
            key={x}
            position={[x, -1, 0.05]}
            size={[0.1, 0.1, 0.1]}
            color={amber}
          />
        ))}
        <Rod
          from={[1.46, -0.4, 0]}
          to={[1.46, -0.4, 0.48]}
          radius={0.26}
          color={green}
        />
      </group>
    ),
  }
}

const angle = (key, label, initial) =>
  field(key, label, -180, 180, 1, initial, "°")
const load = field("mass", "물체 질량", 0, 400, 10, 250, " g")
const urdfOrder = {
  short: ["URDF rpy", "MuJoCo euler"],
  product: ["Rz·Ry·Rx", "Rx·Ry·Rz"],
  tex: ["R_z \\cdot R_y \\cdot R_x", "R_x \\cdot R_y \\cdot R_z"],
}
const firstOrder = {
  short: ["x 먼저, z 나중", "z 먼저, x 나중"],
  product: ["Rz·Rx", "Rx·Rz"],
  tex: ["R_z \\cdot R_x", "R_x \\cdot R_z"],
}

export const moreScenes = {
  feedback: scene(
    [
      choice(
        "slip",
        "미끄러짐",
        feedbackRuns.map((run) => String(run.slip)),
        2
      ),
      field("step", "제어 주기", 0, 80, 1, 80, "회"),
    ],
    feedback
  ),
  avoid: scene([field("step", "제어 주기", 0, 150, 1, 150, "회")], avoid),
  planar: scene([angle("angle", "회전각", 30)], planar),
  order: scene(
    [
      angle("roll", "롤", 90),
      angle("pitch", "피치", 0),
      angle("yaw", "요", 90),
    ],
    (values) => order(values, urdfOrder)
  ),
  orderFirst: scene(
    [angle("roll", "x축 회전", 90), angle("yaw", "z축 회전", 90)],
    (values) => order(values, firstOrder)
  ),
  jointTypes: scene(
    [
      field("angle", "회전 관절", 0, 90, 1, 45, "°"),
      field("distance", "직선 관절", 0, 0.2, 0.01, 0.1, " m"),
    ],
    jointTypes
  ),
  dof: scene(
    [
      field("angle", "회전각", -90, 90, 1, 30, "°"),
      field("shift", "이동", -0.2, 0.2, 0.01, 0.1, " m"),
    ],
    dof
  ),
  joint: scene([field("percent", "관절 값", -100, 100, 1, 30, "%")], joint),
  path: scene([field("step", "경로 점", 0, 399, 1, 80)], path),
  reach: scene([field("time", "시간", 0, 4.99, 0.01, 4.99, " s")], reach),
  shapes: scene([field("shape", "형상", 1, 5, 1, 1, "번")], shapes),
  camera: scene(
    [
      angle("azimuth", "방위각", 45),
      field("elevation", "고도각", -90, 0, 1, -35, "°"),
    ],
    camera
  ),
  door: scene([field("angle", "문 각도", 0, 120, 1, 30, "°")], door),
  bounce: scene([field("frame", "프레임", 0, 45, 1, 18)], bounce),
  twist: scene(
    [
      field("omega", "각속도", -1, 1, 0.05, 0.5, " rad/s"),
      field("time", "시간", 0, 5, 0.1, 3, " s"),
    ],
    twist
  ),
  collision: scene(
    [field("angle", "어깨 각도", 0, 14, 0.1, 12.1, "°")],
    collision
  ),
  inertia: scene(
    [
      choice("axis", "돌리는 축", ["x", "y", "z"], 1),
      field("length", "길이", 0.1, 0.8, 0.01, 0.4, " m"),
      angle("angle", "회전각", 30),
    ],
    inertia
  ),
  tf: scene([field("time", "물은 시각", 0.5, 2.5, 0.05, 1.5, " s")], tf),
  payload: scene(
    [load, field("radius", "수평 거리", 0.1, 0.35, 0.01, 0.28, " m")],
    (values) => loadTorque(values, [])
  ),
  holding: scene([{ ...load, initial: 0 }], ({ mass }) =>
    loadTorque({ mass, radius: 0.4067 }, upperArm)
  ),
  wave: scene([field("time", "시간", 0, 6.5, 0.02, 2, " s")], wave),
  shelf: scene([field("count", "진열한 병", 0, 10, 1, 0, "개")], shelf),
  warehouse: scene(
    [field("height", "라이다 높이", 15, 45, 1, 17, " cm")],
    warehouse
  ),
  office: scene([field("height", "높이", 5, 130, 1, 60, " cm")], office),
}
