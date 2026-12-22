import React from "react"
import { Quaternion, Vector3 } from "three"
import {
  Axes,
  Ball,
  Box,
  Grid,
  Line,
  Ring,
  Rod,
  amber,
  blue,
  ink,
  red,
  teal,
} from "./Geometry.jsx"
import { Formula } from "./Formula.jsx"

const rad = Math.PI / 180
const origin = [0, 0, 0]
const xAxis = new Vector3(1, 0, 0)
const yAxis = new Vector3(0, 1, 0)
const zAxis = new Vector3(0, 0, 1)

export function formatPosition(point, digits = 3) {
  return (
    "(" +
    point
      .map((n) => (Math.abs(n) < 0.5 * 10 ** -digits ? 0 : n).toFixed(digits))
      .join(", ") +
    ")"
  )
}

const degrees = (value) => (Math.abs(value) < 0.05 ? 0 : value).toFixed(1) + "°"

function planarPoints(shoulder, elbow, upper = 0.4, fore = 0.3) {
  const joint = [upper * Math.cos(shoulder), upper * Math.sin(shoulder), 0]
  const tip = [
    joint[0] + fore * Math.cos(shoulder + elbow),
    joint[1] + fore * Math.sin(shoulder + elbow),
    0,
  ]
  return [origin, joint, tip]
}

function Links({ points, radius, colors = [blue, teal] }) {
  return points.slice(1).map((end, i) => (
    <group key={i}>
      <Rod
        from={points[i]}
        to={end}
        radius={radius}
        color={colors[i % colors.length]}
      />
      <Ball
        position={end}
        radius={radius * 1.32}
        color={i === points.length - 2 ? red : ink}
      />
    </group>
  ))
}

function Workspace() {
  return (
    <>
      <Grid size={1.6} divisions={16} z={-0.05} />
      {[0.1, 0.7].map((r) => (
        <Ring
          key={r}
          position={[0, 0, -0.045]}
          radius={r}
          tube={0.003}
          color="#709ead"
        />
      ))}
      <Rod from={[0, 0, -0.05]} to={[0, 0, 0.025]} radius={0.047} color={ink} />
    </>
  )
}

// two_link.py and two_link_arm.urdf: upper arm 0.4 m and forearm 0.3 m. The URDF puts the
// shoulder 0.05 m above base_link. The table arm of chapter 4 has links of 0.3 m and 0.25 m,
// with the shoulder 0.45 m above the floor.
function twoLink({ q1, q2 }, kind) {
  const table = kind === "table",
    urdf = kind === "urdf"
  const points = planarPoints(
    q1 * rad,
    q2 * rad,
    table ? 0.3 : 0.4,
    table ? 0.25 : 0.3
  )
  const [x, y] = points[2]
  const frames = points.map((point, i) => (
    <group key={i} position={point} rotation-z={(i ? q1 + q2 : q1) * rad}>
      <group position-z={0.028}>
        <Axes length={0.14} />
      </group>
    </group>
  ))
  if (urdf)
    return {
      text:
        "tip (x, y, z) = " +
        formatPosition([x, y, 0.05]) +
        " m · x축 방향 base_link 0°, upper_arm " +
        degrees(q1) +
        ", forearm과 tip " +
        degrees(q1 + q2),
      model: (
        <group scale={2.8} position-z={-0.12}>
          <Grid size={1.6} divisions={16} />
          {[0.1, 0.7].map((r) => (
            <Ring
              key={r}
              position={[0, 0, 0.003]}
              radius={r}
              tube={0.003}
              color="#709ead"
            />
          ))}
          <Rod to={[0, 0, 0.05]} radius={0.05} color={ink} />
          <Axes length={0.12} />
          <group position-z={0.05}>
            <Links points={points} radius={0.021} />
            {frames}
          </group>
        </group>
      ),
    }
  if (table)
    return {
      text: "손끝 (x, y, z) = " + formatPosition([x, y, 0.45]) + " m",
      model: (
        <group scale={3.65} position={[-0.64, 0, 0.49]}>
          <Grid z={-0.45} size={1.15} />
          <Box
            position={[0.3, 0, -0.25]}
            size={[0.8, 0.7, 0.4]}
            color="#cfb698"
          />
          <Box
            position={[0.4, 0.15, -0.02]}
            size={[0.06, 0.06, 0.06]}
            color={amber}
          />
          <Rod from={[0, 0, -0.05]} to={origin} radius={0.04} color={ink} />
          <Links points={points} radius={0.021} />
          {frames}
        </group>
      ),
    }
  return {
    text: "손끝 (x, y) = " + formatPosition([x, y]) + " m",
    model: (
      <group scale={2.8}>
        <Workspace />
        <Links points={points} radius={0.021} />
        {frames}
      </group>
    ),
  }
}

// Same branch convention and link lengths as two_link.py. Do not silently
// project an unreachable IK target onto the boundary of the workspace.
function inverse({ x, y }) {
  const cos = (x * x + y * y - 0.4 ** 2 - 0.3 ** 2) / (2 * 0.4 * 0.3)
  const angle = Math.acos(Math.max(-1, Math.min(1, cos)))
  const branches = []
  if (Math.abs(cos) <= 1 + 1e-9) {
    if (Math.abs(Math.sin(angle)) > 1e-7) branches.push(-angle)
    branches.push(angle)
  }
  const solutions = branches.map((elbow) => {
    const shoulder =
      Math.atan2(y, x) -
      Math.atan2(0.3 * Math.sin(elbow), 0.4 + 0.3 * Math.cos(elbow))
    return {
      shoulder: Math.atan2(Math.sin(shoulder), Math.cos(shoulder)),
      elbow,
    }
  })
  const angles = solutions.map(
    ({ shoulder, elbow }) =>
      "(" + degrees(shoulder / rad) + ", " + degrees(elbow / rad) + ")"
  )
  return {
    text: solutions.length
      ? "해 " + solutions.length + "개 · (어깨, 팔꿈치) " + angles.join(" / ")
      : "해 0개 · 목표가 작업 공간을 벗어났습니다.",
    model: (
      <group scale={2.45}>
        <Workspace />
        {solutions.map(({ shoulder, elbow }, i) => (
          <Links
            key={i}
            points={planarPoints(shoulder, elbow)}
            radius={0.019}
            colors={[i ? amber : blue]}
          />
        ))}
        <Line points={[origin, [x, y, 0]]} color={ink} />
        <Ring position={[x, y, 0]} radius={0.05} tube={0.006} color={red} />
        <Ball position={[x, y, 0]} radius={0.023} color={red} />
      </group>
    ),
  }
}

// b17_singular2.py and b19_ellipse.py: the Jacobian of two_link.py maps the unit circle of
// joint velocities onto an ellipse whose semi-axes are the singular values. Like the book's
// figure, the ellipse is drawn at 0.25 times its size.
function velocityEllipse({ q1, q2 }) {
  const a = q1 * rad,
    b = q2 * rad
  const points = planarPoints(a, b)
  const [x, y] = points[2]
  const J = [
    [-0.4 * Math.sin(a) - 0.3 * Math.sin(a + b), -0.3 * Math.sin(a + b)],
    [0.4 * Math.cos(a) + 0.3 * Math.cos(a + b), 0.3 * Math.cos(a + b)],
  ]
  const curve = Array.from({ length: 121 }, (_, i) => {
    const t = (2 * Math.PI * i) / 120
    return [
      x + 0.25 * (J[0][0] * Math.cos(t) + J[0][1] * Math.sin(t)),
      y + 0.25 * (J[1][0] * Math.cos(t) + J[1][1] * Math.sin(t)),
      0.01,
    ]
  })
  // Singular values are the square roots of the eigenvalues of J J^T.
  const m00 = J[0][0] ** 2 + J[0][1] ** 2,
    m11 = J[1][0] ** 2 + J[1][1] ** 2
  const m01 = J[0][0] * J[1][0] + J[0][1] * J[1][1]
  const mean = (m00 + m11) / 2,
    spread = Math.hypot((m00 - m11) / 2, m01)
  const large = Math.sqrt(mean + spread)
  const small = mean - spread < 1e-18 ? 0 : Math.sqrt(mean - spread)
  const direction = 0.5 * Math.atan2(2 * m01, m00 - m11)
  const axis = (length, turn) => [
    x + 0.25 * length * Math.cos(direction + turn),
    y + 0.25 * length * Math.sin(direction + turn),
    0.012,
  ]
  const det = 0.4 * 0.3 * Math.sin(b)
  return {
    text:
      "행렬식 " +
      (Math.abs(det) < 5e-6 ? 0 : det).toFixed(5) +
      " · 특이값 " +
      large.toFixed(5) +
      ", " +
      small.toFixed(5) +
      " · 조건수 " +
      (small < 1e-9 ? "∞ · 특이점" : (large / small).toFixed(1)),
    model: (
      <group scale={2.35}>
        <Workspace />
        <Links points={points} radius={0.022} />
        <Line points={curve} color={red} />
        <Rod
          from={axis(large, Math.PI)}
          to={axis(large, 0)}
          radius={0.004}
          color={amber}
        />
        {small > 1e-9 && (
          <Rod
            from={axis(small, -Math.PI / 2)}
            to={axis(small, Math.PI / 2)}
            radius={0.004}
            color={teal}
          />
        )}
      </group>
    ),
  }
}

// Compose transforms in local coordinates, as in the chapter 3 example (metres). Each row is
// [d along z, a along x, joint axis, joint angle, twist about x]. The poses are the link frames.
function chain(rows) {
  const points = [origin]
  const poses = [new Quaternion()]
  const pose = new Quaternion()
  const position = new Vector3()
  for (const [d, a, axis, angle, twist] of rows) {
    position.add(new Vector3(0, 0, d).applyQuaternion(pose))
    pose.multiply(new Quaternion().setFromAxisAngle(axis, angle * rad))
    position.add(new Vector3(a, 0, 0).applyQuaternion(pose))
    pose.multiply(new Quaternion().setFromAxisAngle(xAxis, twist * rad))
    points.push(position.toArray())
    poses.push(pose.clone())
  }
  return { points, poses, pose }
}

// b07_fk6.py: waist 0.1 m, shoulder 0.1 m, upper arm 0.3 m, forearm 0.25 m, wrist 0.05 m
// three times and the tip 0.05 m beyond. Small axes mark base_link, link1 to link6 and tip.
function spatial({ q1, q2, q3, q4, q5, q6 }) {
  const { points, poses, pose } = chain([
    [0.1, 0, zAxis, q1, 0],
    [0.1, 0, yAxis, q2, 0],
    [0.3, 0, yAxis, q3, 0],
    [0.25, 0, zAxis, q4, 0],
    [0.05, 0, yAxis, q5, 0],
    [0.05, 0, zAxis, q6, 0],
    [0.05, 0, zAxis, 0, 0],
  ])
  return {
    text:
      "손끝 " +
      formatPosition(points.at(-1)) +
      " m · 팔꿈치(link3 원점) " +
      formatPosition(points[3]) +
      " m · 손끝 z축(도구 방향) " +
      formatPosition(zAxis.clone().applyQuaternion(pose).toArray()),
    model: (
      <group scale={3.1} position={[0, 0, -0.9]}>
        <Grid size={1.1} />
        <Rod to={[0, 0, 0.067]} radius={0.09} color={ink} />
        <Links
          points={points}
          radius={0.026}
          colors={[ink, teal, blue, teal, amber, ink, amber]}
        />
        {points.slice(0, -1).map((point, i) => (
          <group key={i} position={point} quaternion={poses[i]}>
            <Axes length={0.075} />
          </group>
        ))}
        <group position={points.at(-1)} quaternion={pose}>
          <Axes length={0.17} />
        </group>
      </group>
    ),
  }
}

// The manufacturer's table of myCobot 280 (마이코봇URDF.py lines 11 to 18): d and a in mm,
// alpha and the offset in degrees.
const myCobot = [
  [131.22, 0, 90, 0],
  [0, -110.4, 0, -90],
  [0, -96, 0, 0],
  [63.4, 0, 90, -90],
  [75.05, 0, -90, 90],
  [45.6, 0, 0, 0],
]

// A row is Rz(theta) Tz(d) Tx(a) Rx(alpha) in the standard convention and
// Rx(alpha) Tx(a) Rz(theta) Tz(d) in the modified one, each step about the axes it inherits.
function dhOperations(rows, angles, modified) {
  const operations = []
  rows.forEach(([d, a, alpha, offset], i) => {
    const row = [
      ["rz", offset + (angles[i] ?? 0)],
      ["tz", d],
      ["tx", a],
      ["rx", alpha],
    ]
    for (const [kind, value] of modified
      ? [row[3], row[2], row[0], row[1]]
      : row) {
      operations.push({ row: i + 1, kind, value })
    }
  })
  return operations
}

function applyOperation(state, { kind, value }) {
  if (kind === "tz")
    state.position.add(new Vector3(0, 0, value).applyQuaternion(state.pose))
  else if (kind === "tx")
    state.position.add(new Vector3(value, 0, 0).applyQuaternion(state.pose))
  else
    state.pose.multiply(
      new Quaternion().setFromAxisAngle(
        kind === "rz" ? zAxis : xAxis,
        value * rad
      )
    )
}

function dhChain(rows, angles, modified = false) {
  const state = { position: new Vector3(), pose: new Quaternion() }
  const points = [origin],
    poses = [new Quaternion()]
  dhOperations(rows, angles, modified).forEach((operation, i, all) => {
    applyOperation(state, operation)
    if (i === all.length - 1 || all[i + 1].row !== operation.row) {
      points.push(state.position.toArray())
      poses.push(state.pose.clone())
    }
  })
  return { points, poses }
}

function Cobot({ children }) {
  return (
    <group scale={0.0075} position={[-0.25, 0, -1.3]}>
      <Grid size={400} divisions={8} />
      <Rod to={[0, 0, 20]} radius={42} color={ink} />
      {children}
    </group>
  )
}

function dh({ row, shoulder }) {
  const { points, poses } = dhChain(myCobot, [0, shoulder])
  return {
    text:
      (row ? row + "줄" : "받침") +
      " 원점 " +
      formatPosition(points[row], 2) +
      " mm",
    model: (
      <Cobot>
        <Links points={points.slice(0, row + 1)} radius={13} />
        <group position={points[row]} quaternion={poses[row]}>
          <Axes length={105} labels labelHeight={0.55} />
        </group>
      </Cobot>
    ),
  }
}

// The twelve steps of urdf28 slides 23 to 26: the operations of the zero pose whose value is not 0.
const stepWords = [
  "받침 좌표계에서 시작합니다",
  "1줄 d: 위로 131.22",
  "1줄 α 90°: z가 옆(−y)으로 눕습니다",
  "2줄 오프셋 −90°: x가 아래를 봅니다",
  "2줄 a: x(아래)로 −110.4, 곧 위로 110.4",
  "3줄 a: x(아래)로 −96, 곧 위로 96",
  "4줄 오프셋 −90°: x가 뒤를 봅니다",
  "4줄 d: z가 아직 옆이라 옆으로 63.4",
  "4줄 α 90°: z가 다시 위를 봅니다",
  "5줄 오프셋 +90°: x가 옆을 봅니다",
  "5줄 d: z(위)로 75.05, 높이 412.67",
  "5줄 α −90°: z가 앞을 봅니다",
  "6줄 d: z(앞)로 45.6, 손끝에 닿습니다",
]
const zeroPoseSteps = dhOperations(myCobot, [], false).filter(
  (operation) => operation.value !== 0
)

function dhSteps({ step }) {
  const state = { position: new Vector3(), pose: new Quaternion() }
  const path = [origin]
  let before = { position: origin, pose: new Quaternion() }
  zeroPoseSteps.slice(0, step).forEach((operation) => {
    before = { position: state.position.toArray(), pose: state.pose.clone() }
    applyOperation(state, operation)
    if (operation.kind[0] === "t") path.push(state.position.toArray())
  })
  const here = state.position.toArray()
  const moved = step > 0 && zeroPoseSteps[step - 1].kind[0] === "t"
  const direction = (axis) =>
    formatPosition(axis.clone().applyQuaternion(state.pose).toArray(), 0)
  return {
    text:
      "[" +
      step +
      "] " +
      stepWords[step] +
      " · 원점 " +
      formatPosition(here, 2) +
      " mm · x축 " +
      direction(xAxis) +
      " · z축 " +
      direction(zAxis),
    model: (
      <Cobot>
        {path.length > 1 && <Line points={path} color={ink} />}
        {step > 0 && (
          <group position={before.position} quaternion={before.pose}>
            <Axes length={105} faint />
          </group>
        )}
        {moved && (
          <Rod from={before.position} to={here} radius={6} color={red} />
        )}
        <group position={here} quaternion={state.pose}>
          <Axes length={105} labels labelHeight={0.55} />
        </group>
      </Cobot>
    ),
  }
}

function dhConvention({ convention }) {
  const modified = convention === 1
  const { points, poses } = dhChain(myCobot, [], modified)
  const tip = points.at(-1)
  return {
    text: (
      <>
        {modified ? "수정 DH: " : "표준 DH: "}
        {modified ? (
          <Formula
            tex={"R_x(\\alpha) \\cdot T_x(a) \\cdot R_z(\\theta) \\cdot T_z(d)"}
            text="Rx(α)·Tx(a)·Rz(θ)·Tz(d)"
          />
        ) : (
          <Formula
            tex={"R_z(\\theta) \\cdot T_z(d) \\cdot T_x(a) \\cdot R_x(\\alpha)"}
            text="Rz(θ)·Tz(d)·Tx(a)·Rx(α)"
          />
        )}
        {" · 손끝 " +
          formatPosition(tip, 2) +
          " mm" +
          (tip[2] < 0 ? " · 받침보다 아래" : "")}
      </>
    ),
    model: (
      <Cobot>
        <Links
          points={points}
          radius={13}
          colors={modified ? [amber, ink] : [blue, teal]}
        />
        <group position={tip} quaternion={poses.at(-1)}>
          <Axes length={105} labels labelHeight={0.55} />
        </group>
      </Cobot>
    ),
  }
}

// The arm of three_joint_arm.urdf.xacro: upper arm 0.2 m, forearm 0.18 m, shoulder 0.1 m above
// the floor, the target circle 0.05 m above the floor. Limits: lift ±90°, elbow ±2.6 rad (149°).
const liftLimit = 90,
  elbowLimit = 2.6 / rad
function solveTrace(step, radius) {
  const phase = (step * Math.PI) / 36
  const x = 0.22 + radius * Math.cos(phase)
  const y = radius * Math.sin(phase)
  const horizontal = Math.hypot(x, y)
  const pan = Math.atan2(y, x)
  const cosine =
    (horizontal ** 2 + 0.05 ** 2 - 0.2 ** 2 - 0.18 ** 2) / (2 * 0.2 * 0.18)
  const elbow = Math.acos(Math.min(1, cosine))
  const lift =
    Math.atan2(horizontal, -0.05) -
    Math.atan2(0.18 * Math.sin(elbow), 0.2 + 0.18 * Math.cos(elbow))
  const { points } = chain([
    [0.05, 0, zAxis, pan / rad, 0],
    [0.05, 0, yAxis, lift / rad, 0],
    [0.2, 0, yAxis, elbow / rad, 0],
    [0.18, 0, zAxis, 0, 0],
  ])
  const error = new Vector3(x, y, 0.05).distanceTo(
    new Vector3(...points.at(-1))
  )
  return {
    x,
    y,
    pan: pan / rad,
    lift: lift / rad,
    elbow: elbow / rad,
    error,
    points,
  }
}

function trace({ step, radius }) {
  const { x, y, pan, lift, elbow, error, points } = solveTrace(step, radius)
  // lab28.py takes 73 points, np.linspace(0, 2π, 73): the last point repeats the first.
  const circle = Array.from({ length: 73 }, (_, i) => solveTrace(i, radius))
  const missed = circle.filter((point) => point.error > 5e-4)
  const over = (value, limit) =>
    value > limit + 1e-9 ? " (한계 " + limit.toFixed(0) + "° 넘음)" : ""
  return {
    text:
      "허리 " +
      degrees(pan) +
      " · 어깨 " +
      degrees(lift) +
      over(lift, liftLimit) +
      " · 팔꿈치 " +
      degrees(elbow) +
      over(elbow, elbowLimit) +
      " · " +
      (error > 5e-4
        ? "닿지 않음, 목표까지 " + (error * 1000).toFixed(1) + " mm"
        : "목표에 닿음") +
      " · 원 위 73점 전체: 어깨 최대 " +
      degrees(Math.max(...circle.map((point) => point.lift))) +
      ", 팔꿈치 최대 " +
      degrees(Math.max(...circle.map((point) => point.elbow))) +
      ", 닿지 않는 점 " +
      missed.length +
      "개" +
      (missed.length
        ? " (최대 " +
          (Math.max(...missed.map((point) => point.error)) * 1000).toFixed(1) +
          " mm)"
        : ""),
    model: (
      <group scale={8.8} position={[-1.55, 0, -0.84]}>
        <group position-x={0.18}>
          <Grid size={0.48} divisions={12} />
        </group>
        <Rod to={[0, 0, 0.05]} radius={0.031} color={ink} />
        <Links points={points} radius={0.011} colors={[ink, ink, blue, teal]} />
        <Ring
          position={[0.22, 0, 0.05]}
          radius={radius}
          tube={0.002}
          color={amber}
        />
        <Ball
          position={[x, y, 0.05]}
          radius={0.009}
          color={error > 5e-4 ? red : amber}
        />
        <Line
          points={[
            [0, 0, 0.1],
            [x, y, 0.05],
          ]}
          color={ink}
        />
      </group>
    ),
  }
}

export const arms = {
  arm: (values) => twoLink(values, "plain"),
  armUrdf: (values) => twoLink(values, "urdf"),
  table: (values) => twoLink(values, "table"),
  ik: inverse,
  ellipse: velocityEllipse,
  arm6: spatial,
  dh,
  dhSteps,
  dhConvention,
  trace,
}
