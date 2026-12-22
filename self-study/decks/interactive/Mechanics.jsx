import React from "react"
import { Euler, Quaternion } from "three"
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
  Sector,
  amber,
  blue,
  green,
  ink,
  red,
  teal,
} from "./Geometry.jsx"
import { Formula } from "./Formula.jsx"
import recorded from "./recorded.json"

const rad = Math.PI / 180

// MuJoCo runs recorded by tools/record_scenes.py: the box of box_scene.py and b16_falling_box.py
// and the ball of b02_first_scene.py, both dropped from 1 m and sampled every 0.01 s.
function drop({ time }, sphere) {
  const samples = recorded.fall[sphere ? "ball" : "box"]
  const index = Math.round(time * 100)
  const [height, velocity] = samples[index]
  const formula = Math.max(1 - (9.81 * time ** 2) / 2, 0.1)
  const touched = index >= samples.findIndex(([z]) => z <= 0.1)
  const state = !touched
    ? "떨어지는 중"
    : height < 0.098
      ? "바닥에 닿음, 부드러운 접촉이라 잠깐 0.1 m 아래로 눌립니다"
      : "바닥에 닿음"
  const center = [0, 0, height]
  return {
    text: (
      <>
        {"시뮬레이션: 중심 높이 " +
          height.toFixed(3) +
          " m, 속도 " +
          velocity.toFixed(2) +
          " m/s · 공식 "}
        <Formula
          tex={"\\max\\left(1 - \\tfrac{1}{2} g t^{2},\\ 0.1\\right)"}
          text="max(1 − ½gt², 0.1)"
        />
        {" = " + formula.toFixed(3) + " m · " + state}
      </>
    ),
    model: (
      <group scale={2.8} position-z={-1.3}>
        <Grid size={1.4} divisions={14} />
        <Arrow
          from={[-0.32, 0, 0]}
          to={[-0.32, 0, 1.1]}
          color={blue}
          radius={0.006}
        />
        <Label
          position={[-0.32, 0, 1.18]}
          text="z"
          color={blue}
          height={0.12}
        />
        <Line points={[[-0.32, 0, height], center]} color={ink} />
        <Ring radius={0.1} tube={0.004} color={teal} />
        {sphere ? (
          <Ball position={center} radius={0.1} color={red} />
        ) : (
          <Box position={center} size={[0.2, 0.2, 0.2]} color={amber} />
        )}
      </group>
    ),
  }
}

function pendulum({ angle }) {
  const x = -0.5 * Math.sin(angle * rad)
  const z = 1 - 0.5 * Math.cos(angle * rad)
  return {
    text:
      "추의 중심 (x, y, z) = (" + x.toFixed(3) + ", 0, " + z.toFixed(3) + ") m",
    model: (
      <group scale={3.25} position-z={0.44}>
        <Grid size={1} z={-0.56} />
        <group rotation-x={Math.PI / 2}>
          <Ring radius={0.5} tube={0.003} color="#aac6d8" />
        </group>
        <Arrow
          from={[0, -0.26, 0]}
          to={[0, 0.35, 0]}
          radius={0.014}
          color={green}
        />
        <Label position={[0, 0.42, 0]} text="y" height={0.12} color={green} />
        <Ball radius={0.032} color={red} />
        <Rod to={[x, 0, z - 1]} radius={0.009} color={ink} />
        <Ball position={[x, 0, z - 1]} radius={0.05} color={amber} />
      </group>
    ),
  }
}

// v04_joint_vs_actuator.py recorded by tools/record_scenes.py: the same two-link arm with joints
// only and with position actuators (kp 60 and 30) that hold 0°, every 0.02 s for 1 s. The hinge
// axis is (0, -1, 0), so a negative angle lowers the arm.
function SagArm({ angles, offset, label }) {
  const [shoulder, elbow] = angles.map((angle) => angle * rad)
  return (
    <group position-x={offset}>
      <Box position={[0, 0, 0.4]} size={[0.08, 0.08, 0.8]} color={ink} />
      <Label position={[0.27, 0, 1.1]} text={label} height={0.18} />
      <group position-z={0.85} rotation-y={-shoulder}>
        <Rod to={[0.3, 0, 0]} radius={0.025} color={teal} />
        <Ball radius={0.032} color={ink} />
        <group position-x={0.3} rotation-y={-elbow}>
          <Rod to={[0.25, 0, 0]} radius={0.022} color={teal} />
          <Ball radius={0.028} color={ink} />
          <Ball position={[0.25, 0, 0]} radius={0.035} color={amber} />
        </group>
      </group>
    </group>
  )
}

function sag({ time }) {
  const index = Math.round(time / 0.02)
  const joints = recorded.sag.joints[index],
    motors = recorded.sag.actuators[index]
  const pair = ([shoulder, elbow]) =>
    "어깨 " + shoulder.toFixed(2) + "°, 팔꿈치 " + elbow.toFixed(2) + "°"
  return {
    text:
      time.toFixed(2) +
      " s · 관절만: " +
      pair(joints) +
      " · 관절과 액추에이터: " +
      pair(motors),
    model: (
      <group scale={2.4} position={[0.15, 0, -1.45]}>
        <group position-x={-0.07}>
          <Grid size={2} />
        </group>
        <SagArm angles={joints} offset={-0.85} label="관절만" />
        <SagArm angles={motors} offset={0.2} label="관절과 액추에이터" />
      </group>
    ),
  }
}

// b13_units.py and b15_bias_effect.py: 4096 ticks per turn, tick 2047 is the middle of the joint.
function servo({ ticks, bias }) {
  const theta = ((ticks - 2047) * 2 * Math.PI) / 4096
  const error = (bias * 2 * Math.PI) / 4096
  const distance = 2 * 250 * Math.abs(Math.sin(error / 2))
  return {
    text:
      "눈금 " +
      ticks +
      " → " +
      (theta / rad).toFixed(3) +
      "°(파랑) · 영점이 " +
      bias +
      "눈금 어긋나면 " +
      (error / rad).toFixed(2) +
      "°(주황) · 0.25 m 팔의 손끝이 " +
      distance.toFixed(1) +
      " mm 빗나감",
    model: (
      <group scale={7.2}>
        <Grid size={0.52} z={-0.054} />
        <Box position={[0, 0, -0.031]} size={[0.1, 0.076, 0.046]} color={ink} />
        <Rod
          from={[0, 0, -0.01]}
          to={[0, 0, 0.017]}
          radius={0.03}
          color={teal}
        />
        <Ring radius={0.25} tube={0.001} color="#86a1bd" />
        <group rotation-z={theta}>
          <Rod to={[0.25, 0, 0]} radius={0.004} color={blue} />
          <Ball position={[0.25, 0, 0]} radius={0.007} color={blue} />
          <group rotation-z={error}>
            <Rod to={[0.25, 0, 0]} radius={0.005} color={amber} />
            <Ball position={[0.25, 0, 0]} radius={0.007} color={amber} />
          </group>
        </group>
      </group>
    ),
  }
}

// makeup slide 20: one tick is 360° / 2^n, and the tip of a 0.5 m arm moves about length × angle.
export const encoderBits = [12, 14, 17]
function encoder({ bits, ticks }) {
  const n = encoderBits[bits]
  const tick = (2 * Math.PI) / 2 ** n
  const size =
    n === 17
      ? ((360 * 3600) / 2 ** n).toFixed(1) + "″"
      : (360 / 2 ** n).toFixed(3) + "°"
  const angle = tick * ticks
  return {
    text:
      n +
      "비트: 한 바퀴 " +
      (2 ** n).toLocaleString("en-US") +
      "칸, 한 칸 " +
      size +
      " · 0.5 m 팔 끝에서 한 칸 " +
      (500 * tick).toFixed(n === 12 ? 2 : 3) +
      " mm · " +
      ticks +
      "칸 어긋나면 " +
      (500 * angle).toFixed(2) +
      " mm",
    model: (
      <group scale={4.6}>
        <Grid size={1.2} z={-0.06} />
        <Box position={[0, 0, -0.035]} size={[0.12, 0.09, 0.05]} color={ink} />
        <Ring radius={0.5} tube={0.0025} color="#86a1bd" />
        <Rod to={[0.5, 0, 0]} radius={0.008} color={blue} opacity={0.45} />
        <group rotation-z={angle}>
          <Rod to={[0.5, 0, 0]} radius={0.01} color={amber} />
          <Ball position={[0.5, 0, 0]} radius={0.016} color={amber} />
        </group>
      </group>
    ),
  }
}

// est slide 17: the plate turns about the y axis of a hinge, and the IMU site sits 0.3 m above it.
// At rest the accelerometer measures only the reaction to gravity.
function tilt({ pitch }) {
  const angle = pitch * rad
  const sensor = [0.3 * Math.sin(angle), 0, 0.3 * Math.cos(angle)]
  return {
    text:
      "가만히 있을 때 가속도계 · x " +
      (-9.81 * Math.sin(angle)).toFixed(2) +
      " m/s² · z " +
      (9.81 * Math.cos(angle)).toFixed(2) +
      " m/s²",
    model: (
      <group scale={5.7} position-z={-0.9}>
        <Grid size={0.68} z={-0.16} />
        {[-0.205, 0.205].map((y) => (
          <Box
            key={y}
            position={[0, y, -0.08]}
            size={[0.055, 0.025, 0.16]}
            color={ink}
          />
        ))}
        <Rod
          from={[0, -0.23, 0]}
          to={[0, 0.23, 0]}
          radius={0.017}
          color={ink}
        />
        <group rotation-y={angle}>
          <Box size={[0.3, 0.2, 0.04]} color={teal} />
          <Rod to={[0, 0, 0.3]} radius={0.015} color={ink} />
          <group position-z={0.3}>
            <Box size={[0.08, 0.058, 0.023]} color={amber} />
            <Axes length={0.15} labels labelHeight={0.48} />
          </group>
        </group>
        <Arrow
          from={sensor}
          to={[sensor[0], 0, sensor[2] + 0.235]}
          radius={0.005}
          color={amber}
        />
      </group>
    ),
  }
}

// b18_imu.py: a chip turned by roll about x and then pitch about y measures only gravity at rest
// (in g). The fake chip stores round(a × 16384) for each axis as two big-endian bytes.
function imu({ roll, pitch }) {
  const r = roll * rad,
    p = pitch * rad
  const accel = [
    -Math.sin(p),
    Math.sin(r) * Math.cos(p),
    Math.cos(r) * Math.cos(p),
  ]
  const raw = accel.map((value) => Math.round(value * 16384))
  const bytes = raw
    .map((value) => ((value + 65536) % 65536).toString(16).padStart(4, "0"))
    .map((hex) => hex.slice(0, 2) + " " + hex.slice(2))
    .join(" ")
  const read = raw.map((value) => value / 16384)
  const rollBack = Math.atan2(read[1], read[2]) / rad
  const pitchBack = Math.atan2(-read[0], Math.hypot(read[1], read[2])) / rad
  const pose = new Quaternion().setFromEuler(new Euler(r, p, 0, "ZYX"))
  return {
    text:
      "받은 바이트 " +
      bytes +
      " · 가속도(g) (" +
      read.map((value) => value.toFixed(4)).join(", ") +
      ") · 롤 " +
      rollBack.toFixed(2) +
      "°, 피치 " +
      pitchBack.toFixed(2) +
      "°",
    model: (
      <group scale={2.2}>
        <Grid size={2.2} z={-0.5} />
        <Axes length={0.75} faint />
        <group quaternion={pose}>
          <Box size={[0.7, 0.5, 0.06]} color={teal} />
          <Box position={[0, 0, 0.05]} size={[0.22, 0.22, 0.04]} color={ink} />
          <Axes length={0.62} labels labelHeight={0.3} />
        </group>
        <Arrow to={[0, 0, 0.95]} color={amber} radius={0.014} />
        <Label
          position={[0.2, 0, 1.05]}
          text="1 g"
          color={amber}
          height={0.2}
        />
      </group>
    ),
  }
}

// makeup slide 23: integrating a gyro whose bias is 0.01 °/s turns the heading 36° in an hour.
function drift({ bias, minutes }) {
  const angle = bias * minutes * 60
  return {
    text:
      "치우침 " +
      bias.toFixed(3) +
      " °/s × " +
      minutes * 60 +
      " s = " +
      angle.toFixed(1) +
      "° 틀어짐",
    model: (
      <group scale={1.7}>
        <Grid size={2.6} z={-0.06} />
        <Rod from={[0, 0, -0.05]} to={[0, 0, 0.02]} radius={0.22} color={ink} />
        <Arrow to={[1.1, 0, 0.05]} color={blue} radius={0.022} />
        <Label
          position={[1.3, -0.24, 0.15]}
          text="실제 방향"
          color={blue}
          height={0.22}
        />
        <group rotation-z={angle * rad}>
          <Arrow to={[1.1, 0, 0.07]} color={amber} radius={0.022} />
          <Label
            position={[1.3, 0.26, 0.2]}
            text="적분한 방향"
            color={amber}
            height={0.22}
          />
        </group>
        <group position-z={0.03}>
          <Sector radius={0.9} start={0} angle={angle * rad} color={amber} />
        </group>
      </group>
    ),
  }
}

// Locations and dimensions from the recorded MuJoCo b18_scene_render model: four posts and the
// ice patch; the robot sees a post within 4 m and 60° to either side.
const posts = [
  [-2.2, 2.6],
  [2.2, 2.6],
  [-2.2, -2.6],
  [2.2, -2.6],
]
function wheel({ yaw, x, y }) {
  const heading = yaw * rad
  const visible = posts.map(([px, py]) => {
    const range = Math.hypot(px - x, py - y)
    const bearing = Math.atan2(py - y, px - x) - heading
    return range <= 4 && Math.cos(bearing) >= 0.5
  })
  return {
    text:
      "거리 4 m 안, 앞쪽 ±60° · 보이는 표지 " +
      visible.filter(Boolean).length +
      "개",
    model: (
      <group scale={0.52}>
        <Grid size={8} divisions={16} />
        <Box
          position={[1.2, 1.2, 0.001]}
          size={[0.7, 1.2, 0.002]}
          color="#64baff"
        />
        <group position={[x, y, 0]} rotation-z={heading}>
          <group position-z={0.006}>
            <Sector
              radius={4}
              start={-Math.PI / 3}
              angle={(2 * Math.PI) / 3}
              color={amber}
            />
          </group>
          <Box position={[0, 0, 0.07]} size={[0.24, 0.2, 0.06]} color={amber} />
          {[-0.13, 0.13].map((py) => (
            <Rod
              key={py}
              from={[0, py - 0.01, 0.05]}
              to={[0, py + 0.01, 0.05]}
              radius={0.05}
              color={ink}
            />
          ))}
          <Arrow
            from={[0, 0, 0.14]}
            to={[0.68, 0, 0.14]}
            radius={0.036}
            color={red}
          />
          <Label position={[0, 0, 0.62]} text="로봇" height={0.67} />
        </group>
        {posts.map(([px, py], i) => (
          <group key={i}>
            <Rod
              from={[px, py, 0]}
              to={[px, py, 0.5]}
              radius={0.06}
              color={green}
            />
            {visible[i] && (
              <>
                <Line
                  points={[
                    [x, y, 0.1],
                    [px, py, 0.25],
                  ]}
                  color={teal}
                />
                <Ring
                  position={[px, py, 0.02]}
                  radius={0.23}
                  tube={0.038}
                  color={green}
                />
              </>
            )}
          </group>
        ))}
      </group>
    ),
  }
}

export const mechanics = {
  fall: (values) => drop(values, false),
  ball: (values) => drop(values, true),
  pendulum,
  sag,
  servo,
  encoder,
  tilt,
  imu,
  drift,
  wheel,
}
