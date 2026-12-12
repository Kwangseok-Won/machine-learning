import { field, scene } from "./Geometry.jsx";
import { arms } from "./Kinematics.jsx";
import { mechanics } from "./Mechanics.jsx";
import { moreScenes } from "./MoreScenes.jsx";
import { rotations } from "./Rotations.jsx";

function angle(key, label, initial) {
  return field(key, label, -180, 180, 1, initial, "°");
}

const joints = [angle("q1", "어깨", 30), angle("q2", "팔꿈치", 45)];
const elapsed = [field("time", "경과 시간", 0, 0.6, 0.01, 0.3, " s")];

export const scenes = {
  arm: scene(joints, arms.arm),
  ellipse: scene(joints, arms.ellipse),
  table: scene([angle("q1", "어깨", 30), angle("q2", "팔꿈치", 60)], arms.table),
  arm6: scene([
    angle("q1", "허리", 30), angle("q2", "어깨", 45), angle("q3", "팔꿈치", 60),
    angle("q4", "손목 1", 0), angle("q5", "손목 2", 45), angle("q6", "손목 3", 0),
  ], arms.arm6),
  ik: scene([
    field("x", "목표 x", -0.8, 0.8, 0.01, 0.5, " m"),
    field("y", "목표 y", -0.8, 0.8, 0.01, 0.3, " m"),
  ], arms.ik),
  dh: scene([
    field("row", "DH 표", 1, 6, 1, 6, "행"),
    field("shoulder", "어깨", -90, 90, 1, 0, "°"),
  ], arms.dh),
  trace: scene([
    field("step", "궤적의 점", 0, 72, 1, 0, "번"),
    field("radius", "반지름", 0.05, 0.18, 0.01, 0.08, " m"),
  ], arms.trace),
  frames: scene([
    angle("yaw", "로봇 방향", 90),
    field("tilt", "카메라 피치", -90, 90, 1, 30, "°"),
  ], rotations.frames),
  euler: scene([angle("roll", "롤", 10), angle("pitch", "피치", 20), angle("yaw", "요", 30)], rotations.euler),
  axis: scene([field("diagonal", "축 (a, a, 1)의 a", 0, 1, 0.1, 1), angle("angle", "회전각", 120)], rotations.axis),
  slerp: scene([field("percent", "보간 비율", 0, 100, 1, 50, "%")], rotations.slerp),
  fall: scene(elapsed, mechanics.fall),
  ball: scene(elapsed, mechanics.ball),
  pendulum: scene([field("angle", "진자 각도", -90, 90, 0.5, 67.5, "°")], mechanics.pendulum),
  servo: scene([
    field("ticks", "엔코더 카운트", 0, 4095, 1, 2388),
    field("bias", "영점 오차", -250, 250, 1, 50),
  ], mechanics.servo),
  tilt: scene([field("pitch", "피치", -60, 60, 1, 17, "°")], mechanics.tilt),
  wheel: scene([
    angle("yaw", "로봇 방향", 0),
    field("x", "위치 x", -1.5, 1.5, 0.1, 0, " m"),
    field("y", "위치 y", -1.5, 1.5, 0.1, 0, " m"),
  ], mechanics.wheel),
  ...moreScenes,
};
