import { choice, field, scene } from "./Geometry.jsx"
import { arms } from "./Kinematics.jsx"
import { encoderBits, mechanics } from "./Mechanics.jsx"
import { moreScenes } from "./MoreScenes.jsx"
import { rotations } from "./Rotations.jsx"

function angle(key, label, initial, limit = 180) {
  return field(key, label, -limit, limit, 1, initial, "°")
}

const joints = [angle("q1", "어깨", 30), angle("q2", "팔꿈치", 45)]
const elapsed = [field("time", "경과 시간", 0, 0.6, 0.01, 0.3, " s")]
const dhStep = (initial) =>
  scene([field("step", "단계", 0, 12, 1, initial)], arms.dhSteps)

export const scenes = {
  arm: scene(joints, arms.arm),
  // two_link_arm.urdf: shoulder ±3.1416 rad, elbow ±2.618 rad (150°).
  armUrdf: scene(
    [angle("q1", "어깨(shoulder)", 30), angle("q2", "팔꿈치(elbow)", 45, 150)],
    arms.armUrdf
  ),
  ellipse: scene(
    [angle("q1", "어깨", 25), angle("q2", "팔꿈치", 60)],
    arms.ellipse
  ),
  table: scene(
    [angle("q1", "어깨", 30), angle("q2", "팔꿈치", 60)],
    arms.table
  ),
  arm6: scene(
    [
      angle("q1", "허리", 30),
      angle("q2", "어깨", 45),
      angle("q3", "팔꿈치", 60),
      angle("q4", "손목 1", 0),
      angle("q5", "손목 2", 45),
      angle("q6", "손목 3", 0),
    ],
    arms.arm6
  ),
  ik: scene(
    [
      field("x", "목표 x", -0.8, 0.8, 0.01, 0.5, " m"),
      field("y", "목표 y", -0.8, 0.8, 0.01, 0.3, " m"),
    ],
    arms.ik
  ),
  dh: scene(
    [
      field("row", "지난 줄", 0, 6, 1, 6, "줄"),
      angle("shoulder", "2번 관절(어깨)", 0, 90),
    ],
    arms.dh
  ),
  dhSteps3: dhStep(3),
  dhSteps6: dhStep(6),
  dhSteps9: dhStep(9),
  dhSteps12: dhStep(12),
  dhConvention: scene(
    [choice("convention", "약속", ["표준 DH", "수정 DH"], 0)],
    arms.dhConvention
  ),
  trace: scene(
    [
      field("step", "원 위의 점", 0, 72, 1, 0, "번"),
      field("radius", "반지름", 0.05, 0.18, 0.01, 0.08, " m"),
    ],
    arms.trace
  ),
  frames: scene(
    [
      angle("yaw", "로봇 방향", 90),
      field("tilt", "카메라 숙임", -90, 90, 1, 30, "°"),
    ],
    rotations.frames
  ),
  euler: scene(
    [
      angle("roll", "롤", 10),
      angle("pitch", "피치", 20),
      angle("yaw", "요", 30),
    ],
    rotations.euler
  ),
  axis: scene(
    [
      field("diagonal", "축 (a, a, 1)의 a", 0, 1, 0.1, 1),
      angle("angle", "회전각", 120),
    ],
    rotations.axis
  ),
  quat: scene(
    [
      field("diagonal", "축 (a, a, 1)의 a", 0, 1, 0.1, 0),
      angle("angle", "회전각", 90),
    ],
    rotations.axis
  ),
  slerp: scene([field("step", "걸음", 0, 10, 1, 5)], rotations.slerp),
  fall: scene(elapsed, mechanics.fall),
  ball: scene(elapsed, mechanics.ball),
  pendulum: scene(
    [field("angle", "진자 각도", -90, 90, 0.5, 67.5, "°")],
    mechanics.pendulum
  ),
  sag: scene([field("time", "시간", 0, 1, 0.02, 1, " s")], mechanics.sag),
  servo: scene(
    [
      field("ticks", "눈금", 0, 4095, 1, 2388),
      field("bias", "영점 어긋남(눈금)", -250, 250, 1, 50),
    ],
    mechanics.servo
  ),
  encoder: scene(
    [
      choice(
        "bits",
        "엔코더",
        encoderBits.map((bits) => bits + "비트"),
        0
      ),
      field("ticks", "어긋난 칸 수", 0, 100, 1, 1, "칸"),
    ],
    mechanics.encoder
  ),
  tilt: scene([field("pitch", "피치", -60, 60, 1, 17, "°")], mechanics.tilt),
  imu: scene(
    [angle("roll", "롤", 20, 60), angle("pitch", "피치", -10, 60)],
    mechanics.imu
  ),
  drift: scene(
    [
      field("bias", "자이로 치우침", 0, 0.05, 0.005, 0.01, " °/s"),
      field("minutes", "지난 시간", 0, 60, 1, 60, "분"),
    ],
    mechanics.drift
  ),
  wheel: scene(
    [
      angle("yaw", "로봇 방향", 0),
      field("x", "위치 x", -1.5, 1.5, 0.1, 0, " m"),
      field("y", "위치 y", -1.5, 1.5, 0.1, 0, " m"),
    ],
    mechanics.wheel
  ),
  ...moreScenes,
}
