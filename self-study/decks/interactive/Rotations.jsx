import React from "react"
import { Euler, Matrix4, Quaternion, Vector3 } from "three"
import {
  Arrow,
  Axes,
  Box,
  Grid,
  Label,
  Line,
  Ring,
  Rod,
  amber,
  blue,
  green,
  ink,
  red,
  teal,
} from "./Geometry.jsx"

const rad = Math.PI / 180
const xAxis = new Vector3(1, 0, 0)
const zAxis = new Vector3(0, 0, 1)

function components(vector, digits = 3) {
  return (
    "(" +
    vector
      .toArray()
      .map((n) => (Math.abs(n) < 0.5 * 10 ** -digits ? "0" : n.toFixed(digits)))
      .join(", ") +
    ")"
  )
}

function frames({ yaw, tilt }) {
  // b20_frames_plot.py: camera optical x right, y down, z forward.
  const body = new Quaternion().setFromEuler(new Euler(0, 0, yaw * rad))
  const optical = new Quaternion().setFromRotationMatrix(
    new Matrix4().set(0, 0, 1, 0, -1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 1)
  )
  const camera = new Quaternion()
    .setFromEuler(new Euler(0, tilt * rad, yaw * rad, "ZYX"))
    .multiply(optical)
  const base = new Vector3(1.5, 0, 0)
  const sensor = new Vector3(0.1, 0, 0.5).applyQuaternion(body).add(base)
  const cup = new Vector3(2, 1, 0)
  const inCamera = cup
    .clone()
    .sub(sensor)
    .applyQuaternion(camera.clone().invert())
  const inBody = cup.clone().sub(base).applyQuaternion(body.clone().invert())
  return {
    text:
      "컵 위치 · 로봇 " +
      components(inBody) +
      " m · 카메라 " +
      components(inCamera) +
      " m",
    model: (
      <group scale={1.45} position={[-1.45, -0.66, -0.35]}>
        <group position={[1, 0.5, 0]}>
          <Grid size={3} divisions={12} />
        </group>
        <Axes length={0.57} labels labelHeight={0.46} />
        <Label position={[-0.1, -0.12, -0.1]} text="방" height={0.24} />
        <group position={base} quaternion={body}>
          <Rod to={[0, 0, 0.49]} radius={0.032} color={ink} />
          <Rod
            from={[0, 0, -0.03]}
            to={[0, 0, 0.03]}
            radius={0.16}
            color={teal}
          />
          <Axes length={0.44} />
          <Label position={[0, 0, -0.26]} text="로봇" height={0.24} />
        </group>
        <group position={sensor} quaternion={camera}>
          <Box position={[0, 0, -0.07]} size={[0.22, 0.14, 0.12]} color={ink} />
          <Axes length={0.37} />
        </group>
        <Label
          position={[sensor.x, sensor.y, sensor.z + 0.29]}
          text="카메라"
          height={0.24}
        />
        <Line points={[sensor.toArray(), cup.toArray()]} color={ink} />
        <group position={cup}>
          <Rod to={[0, 0, 0.18]} radius={0.075} color={amber} />
          <Ring
            position={[0, 0, 0.18]}
            radius={0.074}
            tube={0.012}
            color={ink}
          />
          <Label position={[0, 0, 0.39]} text="컵" height={0.24} />
        </group>
      </group>
    ),
  }
}

function Orientation({ pose }) {
  return (
    <>
      <Axes length={1.32} faint />
      <group quaternion={pose}>
        <Box position={[0, 0, 0]} size={[0.94, 0.58, 0.25]} color="#9dcbd5" />
        <Box position={[0.45, 0, 0]} size={[0.08, 0.58, 0.27]} color={ink} />
        <Axes length={1.25} labels />
      </group>
    </>
  )
}

function euler({ roll, pitch, yaw }) {
  const pose = new Quaternion().setFromEuler(
    new Euler(roll * rad, pitch * rad, yaw * rad, "ZYX")
  )
  return {
    text:
      "회전한 x축 " +
      components(xAxis.clone().applyQuaternion(pose)) +
      " · z축 " +
      components(zAxis.clone().applyQuaternion(pose)) +
      (Math.abs(pitch) === 90 ? " · 짐벌 락" : ""),
    model: (
      <>
        <Ring radius={1.8} color={blue} tube={0.022} />
        <group rotation-z={yaw * rad}>
          <group rotation-x={Math.PI / 2}>
            <Ring radius={1.62} color={green} tube={0.022} />
          </group>
          <group rotation-y={pitch * rad + Math.PI / 2}>
            <Ring radius={1.44} color={red} tube={0.022} />
          </group>
        </group>
        <Orientation pose={pose} />
      </>
    ),
  }
}

// b12_rodrigues.py and b13_quat_basic.py: the axis (a, a, 1) and the angle give the rotation
// vector (axis times angle in radians) and the unit quaternion in w, x, y, z order.
function axis({ angle, diagonal }) {
  const direction = new Vector3(diagonal, diagonal, 1).normalize()
  const pose = new Quaternion().setFromAxisAngle(direction, angle * rad)
  const vector = direction.clone().multiplyScalar(angle * rad)
  return {
    text:
      "회전 벡터 " +
      components(vector) +
      " rad, 길이 " +
      Math.abs(angle).toFixed(1) +
      "° · x축 → " +
      components(xAxis.clone().applyQuaternion(pose)) +
      " · q(w, x, y, z) = (" +
      [pose.w, pose.x, pose.y, pose.z]
        .map((n) => (Math.abs(n) < 5e-5 ? 0 : n).toFixed(4))
        .join(", ") +
      ")",
    model: (
      <>
        <Arrow
          from={direction.clone().multiplyScalar(-1.7).toArray()}
          to={direction.clone().multiplyScalar(1.88).toArray()}
          color={amber}
          radius={0.031}
        />
        <Orientation pose={pose} />
      </>
    ),
  }
}

// b17_slerp.py: ten steps from no rotation to the Euler angles ZYX (170, 60, -120) degrees,
// once by mixing the three numbers and once by slerp.
const target = new Quaternion().setFromEuler(
  new Euler(-120 * rad, 60 * rad, 170 * rad, "ZYX")
)
const mixed = (t) =>
  new Quaternion().setFromEuler(
    new Euler(-120 * t * rad, 60 * t * rad, 170 * t * rad, "ZYX")
  )
const slerped = (t) => new Quaternion().slerp(target, t)
const turned = (path, step) =>
  path(step / 10).angleTo(path((step - 1) / 10)) / rad
const totals = [mixed, slerped].map((path) => {
  const sums = [0]
  for (let k = 1; k <= 10; k++) sums.push(sums[k - 1] + turned(path, k))
  return sums
})

function slerp({ step }) {
  const poses = [mixed(step / 10), slerped(step / 10)]
  const now = (path) => (step ? turned(path, step).toFixed(1) + "°" : "0°")
  return {
    text:
      "걸음 " +
      step +
      "/10 · 이번 걸음에 돈 각도: 오일러 섞기 " +
      now(mixed) +
      ", slerp " +
      now(slerped) +
      " · 지금까지: " +
      totals[0][step].toFixed(1) +
      "°, " +
      totals[1][step].toFixed(1) +
      "°",
    model: (
      <group rotation-z={Math.PI / 6}>
        {poses.map((pose, i) => (
          <group key={i} position-x={i ? 1.07 : -1.07}>
            <Label
              position={[0, 0, 1.38]}
              text={i ? "slerp" : "오일러 섞기"}
              height={0.32}
            />
            <group scale={0.71} rotation-z={-Math.PI / 6}>
              <Orientation pose={pose} />
              <Line
                color={red}
                points={Array.from({ length: 61 }, (_, j) => {
                  const q = i ? slerped(j / 60) : mixed(j / 60)
                  return xAxis
                    .clone()
                    .multiplyScalar(1.25)
                    .applyQuaternion(q)
                    .toArray()
                })}
              />
            </group>
          </group>
        ))}
      </group>
    ),
  }
}

export const rotations = { frames, euler, axis, slerp }
