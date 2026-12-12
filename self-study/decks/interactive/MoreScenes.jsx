import React from "react";
import { Euler, Vector3 } from "three";
import { Arrow, Axes, Ball, Box, Grid, Label, Line, Ring, Rod, amber, blue, field, green, ink, red, scene, teal } from "./Geometry.jsx";

const rad = Math.PI / 180;
const origin = [0, 0, 0];
const { sin, cos, atan2, hypot, PI } = Math;
const polar = (r, a, z = 0) => [r * cos(a), r * sin(a), z];
const coords = point => "(" + point.map(n => Number(n.toFixed(3))).join(", ") + ")";

// Slides 11 and 38 of basics1. Apply the 0.5 m/s speed limit again after
// adding the obstacle forces. The slip comparison uses constant mean drift.
function drive(mode, slip = 0) {
  let x = 0, y = 0;
  const points = [origin];
  const cycles = mode === "open" ? 45 : 120;
  for (let i = 0; i < cycles; i++) {
    const dx = 2 - x, dy = 1 - y;
    const gain = Math.min(1.5, 0.5 / hypot(dx, dy));
    let vx = dx * gain, vy = dy * gain;
    if (mode === "open") {
      vx = 1 / Math.sqrt(5);
      vy = vx / 2;
    }
    const r = hypot(x - 1, y - 0.5);
    if (mode >= 2 && r < 0.65) {
      const nx = (x - 1) / r, ny = (y - 0.5) / r;
      const repel = (0.65 - r) / 0.4;
      vx += repel * nx;
      vy += repel * ny;
      if (mode === 3) {
        const side = -ny * dx + nx * dy < 0 ? -1 : 1;
        vx -= side * repel * ny;
        vy += side * repel * nx;
      }
    }
    const dt = 0.1 * Math.min(1, 0.5 / hypot(vx, vy));
    x += ((1 - slip / 2) * vx - slip / 2 * vy) * dt;
    y += ((1 - slip / 2) * vy + slip / 2 * vx) * dt;
    points.push([x, y, 0]);
  }
  return points;
}

function Routes({ paths, step, children }) {
  return <group scale={1.65} position={[-1.65, -0.825, -0.2]}>
    <group position={[1, 0.5, -0.04]}><Grid size={2.4} divisions={12} /></group>
    <Ring position={[2, 1, 0]} radius={0.1} tube={0.012} color={green} />
    {paths.map((points, i) => <group key={i}>
      <Line points={points} color={[red, amber, blue][i]} />
      <Ball position={points[Math.min(step, points.length - 1)]} radius={0.055} color={[red, amber, blue][i]} />
    </group>)}
    {children}
  </group>;
}

function feedback({ slip, step }) {
  const paths = ["open", "closed"].map(mode => drive(mode, slip / 100));
  const errors = paths.map(points => {
    const [x, y] = points[Math.min(step, points.length - 1)];
    return hypot(2 - x, 1 - y).toFixed(3);
  });
  return {
    text: `평균 미끄러짐 모델 · 목표까지 개루프(빨강) ${errors[0]} m, 폐루프(주황) ${errors[1]} m`,
    model: <Routes paths={paths} step={step} />,
  };
}

const avoidance = [1, 2, 3].map(n => drive(n));
function avoid({ step }) {
  const [x, y] = avoidance[2][step];
  return {
    text: "파란 경로 · 기둥 표면까지 " + (hypot(x - 1, y - 0.5) - 0.25).toFixed(3) + " m",
    model: <Routes paths={avoidance} step={step}>
      <Ring position={[1, 0.5, 0]} radius={0.65} tube={0.006} color="#93a8b7" />
      <Rod from={[1, 0.5, -0.04]} to={[1, 0.5, 0.48]} radius={0.25} color={ink} />
    </Routes>,
  };
}

function planar({ angle }) {
  const end = polar(1, angle * rad);
  return {
    text: "회전한 단위벡터 " + coords(end.slice(0, 2)),
    model: <group scale={1.5}>
      <Grid size={2.5} z={-0.04} />
      <Axes length={1.25} labels />
      <Ring radius={1} tube={0.01} color={ink} />
      <Arrow to={end} color={amber} radius={0.038} />
    </group>,
  };
}

function order({ roll, pitch, yaw }) {
  const rotations = ["ZYX", "XYZ"].map(sequence => new Euler(roll * rad, pitch * rad, yaw * rad, sequence));
  const axes = rotations.map(rotation => coords(new Vector3(1, 0, 0).applyEuler(rotation).toArray()));
  return {
    text: `회전한 x축 · URDF ${axes[0]} · MJCF ${axes[1]}`,
    model: <group rotation-z={PI / 6}>
      {rotations.map((rotation, i) => <group key={i} position-x={i ? 1.18 : -1.18}>
        <Label position={[0, 0, 1.56]} text={i ? "MJCF · xyz" : "URDF · rpy"} />
        <group rotation-z={-PI / 6}>
          <Axes length={1.1} muted />
          <group rotation={rotation}><Axes length={1.0} labels /></group>
        </group>
      </group>)}
    </group>,
  };
}

function joint({ percent }) {
  const t = percent / 100;
  return {
    text: `회전 ${(90 * t).toFixed(1)}° · 연속 회전 ${(360 * t).toFixed(1)}° · 직동 ${(0.25 * t).toFixed(3)} m`,
    model: <group rotation-z={PI / 6}>
      {["revolute", "continuous", "prismatic", "fixed"].map((type, i) => <group key={type} position={[i * 1.16 - 1.74, 0, 0]}>
        <Label position={[0, 0, 1.31]} text={type} height={0.18} />
        <Rod from={[0, 0, -1]} to={origin} radius={0.085} color={ink} />
        {i < 2 ? <group rotation-y={t * (i ? 2 * PI : PI / 2)}>
          <Box position={[0, 0, 0.245]} size={[0.15, 0.15, 0.49]} color={teal} />
          <Rod from={[0, -0.13, 0]} to={[0, 0.13, 0]} radius={0.1} color={amber} />
        </group> : <>
          <Rod to={[0, 0, 0.7]} radius={0.035} color={ink} />
          <Box position={[0, 0, i === 2 ? 0.5 * t : 0]} size={[0.53, 0.35, 0.34]} color={teal} />
        </>}
      </group>)}
    </group>,
  };
}

// See b25_draw_heart.py and b26_draw_line.py. Solve for the elbow-up pose
// geometrically and clamp the out-of-reach line to the outer boundary.
const heart = Array.from({ length: 400 }, (_, i) => {
  const t = 2 * PI * i / 399;
  return [0.4 + 0.128 * sin(t) ** 3, 0.15 + 0.008 * (13 * cos(t) - 5 * cos(2*t) - 2 * cos(3*t) - cos(4*t)), 0];
});
const straight = Array.from({ length: 500 }, (_, i) => [0.3 + i * 0.001, 0.1, 0]);
function drawing(points, step) {
  const [x, y] = points[step];
  const elbow = -Math.acos(Math.min(1, (x*x + y*y - 0.25) / 0.24));
  const shoulder = atan2(y, x) - atan2(0.3 * sin(elbow), 0.4 + 0.3 * cos(elbow));
  const joint = polar(0.4, shoulder);
  const tip = polar(Math.min(0.7, hypot(x,y)), atan2(y,x));
  const distance = Math.max(0, hypot(x,y) - 0.7);
  return {
    text: `어깨 ${(shoulder / rad).toFixed(1)}° · 팔꿈치 ${(elbow / rad).toFixed(1)}° · 목표까지 ${(distance * 1000).toFixed(1)} mm`,
    model: <group scale={5} position={[-1.7, -0.8, 0]}>
      <group position={[0.35, 0.2, -0.03]}><Grid size={1} /></group>
      <Line points={points} color={red} />
      <Ball position={points[step]} radius={0.018} color={red} />
      <Rod to={joint} radius={0.014} color={teal} />
      <Rod from={joint} to={tip} radius={0.014} color={blue} />
      <Ball position={joint} radius={0.022} color={ink} />
      <Ring position={tip} radius={0.03} tube={0.004} color={amber} />
    </group>,
  };
}

function shapes({ shape }) {
  const masses = [8, 4.189, 0.662, 0.16, 30];
  const labels = ["상자", "구", "캡슐", "상자", "구"];
  return {
    text: `${shape}번 ${labels[shape - 1]} · 질량 ${masses[shape - 1]} kg`,
    model: <group position-z={-0.85} rotation-z={PI / 6} scale={3.2}>
      <Grid size={1.45} />
      {masses.map((mass, i) => <group key={i} position-x={(i - 2) * 0.29}>
        <Label position={[0, -0.19, 0]} text={String(i+1)} height={0.09} />
        {i + 1 === shape && <Ring position={[0,0,0.005]} radius={0.143} tube={0.008} color={amber} />}
        {(i === 0 || i === 3) && <Box position={[0, 0, 0.1]} size={[0.2, 0.2, 0.2]} color={i ? teal : blue} />}
        {(i === 1 || i === 4) && <Ball position={[0, 0, 0.1]} radius={0.1} color={i === 1 ? red : ink} />}
        {i === 2 && <>
          <Rod from={[0,0,0.02]} to={[0,0,0.52]} radius={0.02} color={amber} />
          {[0.02,0.52].map(z => <Ball key={z} position={[0,0,z]} radius={0.02} color={amber} />)}
        </>}
      </group>)}
    </group>,
  };
}

function camera({ azimuth, elevation }) {
  const target = [0, 0, 0.1];
  // MuJoCo's azimuth is the camera's view direction, measured from +x.
  const eye = polar(-2 * cos(elevation * rad), azimuth * rad, 0.1 - 2 * sin(elevation * rad));
  return {
    text: "카메라 위치 " + coords(eye) + " m · 주시점 (0, 0, 0.1) m",
    model: <group position-z={-0.5}>
      <Grid />
      <Box position={[-0.3, 0, 0.1]} size={[0.2, 0.2, 0.2]} color={blue} />
      <Ball position={[0.3, 0, 0.15]} radius={0.15} color={red} />
      <Ball position={eye} radius={0.13} color={ink} />
      <Arrow from={eye} to={target} color={teal} />
      <Label position={[eye[0], eye[1], eye[2] + 0.28]} text="카메라" />
    </group>,
  };
}

function door({ angle }) {
  const a = angle * rad;
  const knob = [1 + 0.7 * cos(a) + 0.05 * sin(a), 0.7 * sin(a) - 0.05 * cos(a), 1];
  return {
    text: "손잡이 " + coords(knob) + " m",
    model: <group scale={1.68} position={[-1.65, -0.5, -1.45]}>
      <group position-x={1}><Grid size={2.5} /></group>
      <Axes length={0.65} labels />
      <group position-x={1} rotation-z={a}>
        <Box position={[0.4,0,1]} size={[0.8,0.04,2]} color={teal} />
        <Rod to={[0,0,2]} radius={0.025} color={ink} />
        <Ball position={[0.7,-0.05,1]} radius={0.052} color={amber} />
      </group>
      <Line points={[origin, knob]} color={red} />
    </group>,
  };
}

function bounce({ frame, restitution }) {
  function center(t) {
    let speed = 0, z = 1;
    const x = -0.6 + 0.8 * t;
    for (let i = 0; i < 50; i++) {
      const impactSpeed = Math.sqrt(speed ** 2 + 2 * 9.81 * (z - 0.1));
      const flight = (speed + impactSpeed) / 9.81;
      if (t <= flight) return [x, 0, z + speed * t - 4.905 * t * t];
      t -= flight;
      speed = impactSpeed * restitution;
      z = 0.1;
      if (speed < 0.001) break;
    }
    return [x, 0, 0.1];
  }
  const ball = center(frame / 30);
  return {
    text: `시간 ${(frame / 30).toFixed(2)} s · 공 중심 높이 ${ball[2].toFixed(3)} m`,
    model: <group scale={2.3} position-z={-0.96}>
      <Grid size={1.75} />
      <Line points={Array.from({length: 151}, (_, i) => center(i / 100))} color={ink} />
      <Ball position={ball} radius={0.1} color={red} />
    </group>,
  };
}

function twist({ omega, time }) {
  const location = t => omega === 0 ? [0.3 * t, 0, 0] :
    [0.3 * sin(omega * t) / omega, 0.3 * (1 - cos(omega * t)) / omega, 0];
  const point = location(time);
  return {
    text: "위치 " + coords(point.slice(0, 2)) + " m · 방향각 " + (omega * time / rad).toFixed(1) + "°",
    model: <group scale={1.55} position-x={-0.7}>
      <Grid size={3.2} z={-0.06} />
      <Line points={Array.from({length: 61}, (_, i) => location(i / 12))} color={ink} />
      <group position={point} rotation-z={omega * time}>
        <Box position={origin} size={[0.32,0.22,0.12]} color={amber} />
        {[-0.13,0.13].map(y => <Rod key={y} from={[0,y-0.02,0]} to={[0,y+0.02,0]} radius={0.09} color={ink} />)}
        <Axes length={0.49} labels />
      </group>
    </group>,
  };
}

// F16 in robotics/en/06-urdf/revised/make_figures2.py. The pillar projects
// onto the interior of the cylindrical link at every angle in the slider.
function collision({ angle }) {
  const a = angle * rad;
  const gap = Math.abs(0.12 * cos(a) - 0.30 * sin(a)) - 0.03;
  const status = gap <= 0.020 ? "두 모델 모두 접촉" : gap <= 0.025 ? "충돌 모델만 접촉" : "접촉 전";
  return {
    text: status + " · 시각 모델과 기둥 사이 " + (1000 * Math.max(0, gap - 0.02)).toFixed(2) + " mm",
    model: <group scale={9} position={[-1.8,-0.5,0]}>
      <Rod from={[0.3,0.12,-0.1]} to={[0.3,0.12,0.1]} radius={0.03} color={gap <= 0.025 ? red : ink} />
      <group rotation-z={a}>
        <Rod to={[0.4,0,0]} radius={0.02} color={teal} />
        <mesh position-x={0.2} rotation-z={PI/2}>
          <cylinderGeometry args={[0.025,0.025,0.4,40]} />
          <meshStandardMaterial color={amber} transparent opacity={0.4} depthWrite={false} />
        </mesh>
        <Ball position={origin} radius={0.028} color={ink} />
      </group>
    </group>,
  };
}

function inertia({ axis, length, angle }) {
  const rotation = [0,0,0];
  rotation[axis] = angle * rad;
  const direction = [0,0,0];
  direction[axis] = 0.31;
  const moment = axis === 0 ? 0.5 * 0.02**2 / 2 : 0.5 * (3 * 0.02**2 + length**2) / 12;
  return {
    text: "xyz"[axis] + "축 관성 모멘트 " + moment.toFixed(5) + " kg·m²",
    model: <group scale={6.5}>
      <Arrow from={direction.map(v => -v)} to={direction} color={red} radius={0.004} />
      <group rotation={rotation}>
        <Rod from={[-length/2,0,0]} to={[length/2,0,0]} radius={0.02} color={teal} />
        <Ball position={[0.45*length,0,0.02]} radius={0.013} color={amber} />
      </group>
    </group>,
  };
}

function tf({ time }) {
  const t = time - 1;
  const tip = polar(0.5, t * PI / 2);
  const chord = [0.5 * (1 - t), 0.5 * t, 0];
  return {
    text: `회전 보간 ${coords(tip.slice(0,2))} m · 직선 보간 ${coords(chord.slice(0,2))} m`,
    model: <group scale={5} position={[-1.25,-1.25,0]}>
      <group position={[0.25,0.25,-0.05]}><Grid size={0.75} divisions={15} /></group>
      <Line points={Array.from({length: 91}, (_, i) => polar(0.5, i * rad))} color={teal} />
      <Line points={[[0.5,0,0],[0,0.5,0]]} color={red} />
      <Rod to={tip} radius={0.015} color={teal} />
      <Ball position={tip} radius={0.024} color={teal} />
      <Ball position={chord} radius={0.018} color={red} />
    </group>,
  };
}

// SO-101 centres of mass and masses from supplement28/make_figures_28.py.
const upperArm = [[0.0898,0.103], [0.2106,0.104], [0.2861,0.079], [0.3338,0.087], [0.362,0.012]];
function loadTorque({ mass, radius }, links) {
  const moment = links.reduce((sum, [r, m]) => sum + r*m, 0);
  const torque = (moment + mass / 1000 * radius) * 9.81;
  return {
    text: "어깨에 작용하는 중력 토크 " + torque.toFixed(3) + " N·m",
    model: <group scale={8} position={[-1.55,0,0.6]}>
      <Rod from={[0,0,-0.19]} to={origin} radius={0.017} color={ink} />
      <Rod to={[radius,0,0]} radius={0.012} color={teal} />
      {links.map(([r,m]) => <group key={r} position-x={r}>
        <Ball position={origin} radius={0.045 * Math.cbrt(m)} color={amber} />
        <Arrow to={[0,0,-m]} color={red} radius={0.0025} />
      </group>)}
      {mass > 0 && <group position-x={radius}>
        <Box position={[0,0,-0.035]} size={[0.05,0.05,0.05]} color={amber} />
        <Arrow from={[0,0,-0.06]} to={[0,0,-0.06-mass/2000]} color={red} radius={0.004} />
      </group>}
    </group>,
  };
}

// Joint targets from robotics/en/07-hardware/trajectory.py. The links
// illustrate the joint axes, without simulating the servo response.
function wave({ time }) {
  const u = Math.max(0, Math.min(1, time / 1.5, (6 - time) / 1.5));
  const blend = (1 - cos(PI * u)) / 2;
  const wrist = u === 1 ? 45 * sin(PI * (time - 1.5)) : 0;
  const angles = [30 * blend, -95 + 75 * blend, 90 - 60 * blend, 70 - 20 * blend, wrist, 40 * blend];
  const [pan, shoulder, elbow, flex, roll, gripper] = angles.map(a => a * rad);
  return {
    text: "목표 관절각 (°) " + angles.map(a => a.toFixed(1)).join(" · "),
    model: <group position={[-0.8,-0.4,-0.7]} rotation-z={pan}>
      <Rod to={[0,0,0.4]} radius={0.23} color={ink} />
      <group position-z={0.4} rotation-y={shoulder}>
        <Rod to={[1,0,0]} radius={0.11} color={teal} />
        <group position-x={1} rotation-y={elbow}>
          <Ball position={origin} radius={0.14} color={ink} />
          <Rod to={[1.1,0,0]} radius={0.1} color={blue} />
          <group position-x={1.1} rotation-y={flex}>
            <Ball position={origin} radius={0.14} color={ink} />
            <group rotation-x={roll}>
              <Box position={[0.2,0,0]} size={[0.4,0.28,0.25]} color={amber} />
              <Rod from={[0.4,0,-0.1]} to={[0.8,0,-0.1]} radius={0.05} color={ink} />
              <Rod from={[0.4,0,0.1]} to={[0.4+0.4*cos(gripper),0,0.1+0.4*sin(gripper)]} radius={0.05} color={ink} />
            </group>
          </group>
        </group>
      </group>
    </group>,
  };
}

// Project day 4: a schematic layout using the object counts and dimensions
// specified in D07. These are independent geometric checks of the scene.
function shelf({ count }) {
  const base = [-0.12,0,0];
  const elbow = [-0.12,0,0.6];
  const wrist = [0.13,-0.21,0.42];
  return {
    text: `입고 상자 ${10-count}개 · 선반 ${count}개 · 선반 위 질량 ${(count*0.3).toFixed(1)} kg`,
    model: <group scale={3.5} position-z={-1.0}>
      <Box position={[0,0,-0.03]} size={[1.2,1.1,0.06]} color="#becfda" />
      <Box position={[0.13,-0.3,0.012]} size={[0.56,0.31,0.024]} color={ink} />
      {[0,1,2].map(i => <Box key={i} position={[(i-1)*0.32,0.34,0.012]} size={[0.32,0.23,0.024]} color={teal} />)}
      {[-0.48,-0.16,0.16,0.48].map(x => <Box key={x} position={[x,0.34,0.16]} size={[0.015,0.23,0.32]} color={ink} />)}
      {Array.from({length:10}, (_,i) => {
        const bin = i%3;
        const location = i<count ? [(bin-1)*0.32 + (Math.floor(i/3)-1.5)*0.073,0.34,0.024]
          : [0.13+(i%5-2)*0.1,-0.36+Math.floor(i/5)*0.12,0.024];
        return <group position={location} key={i}>
          <Rod to={[0,0,0.2]} radius={0.03} color={[red,blue,green][bin]} />
          <Ring position={[0,0,0.18]} radius={0.03} tube={0.003} color="#fafafa" />
        </group>;
      })}
      <Rod from={base} to={elbow} radius={0.055} color={amber} />
      <Ball position={elbow} radius={0.075} color={ink} />
      <Rod from={elbow} to={wrist} radius={0.045} color={amber} />
      <Box position={wrist} size={[0.13,0.04,0.05]} color={ink} />
      {[-1,1].map(sign => <Box key={sign} position={[0.13+sign*0.05,-0.21,0.36]} size={[0.018,0.04,0.12]} color={ink} />)}
    </group>,
  };
}

function warehouse({ height }) {
  const h = height / 100;
  const hit = h <= 0.20;
  return {
    text: hit ? "레이저가 높이 20 cm인 상자에 닿습니다." : "레이저가 상자 위로 지나갑니다.",
    model: <group rotation-z={PI/6} position-z={-0.45}>
      <Grid size={4} divisions={20} />
      {[-1.3,0,1.3].map(y => <group key={y} position-y={y}>
        {[0.05,0.4,0.75].map(z => <Box key={z} position={[0,0,z]} size={[2.4,0.35,0.06]} color="#93aebf" />)}
        {[-1.1,0,1.1].map(x => <Rod key={x} from={[x,0,0]} to={[x,0,0.75]} radius={0.05} color={ink} />)}
      </group>)}
      {[[-1,-0.65], [1,-0.65], [1.6,0], [1,0.65], [-1,0.65]].map(([x,y]) =>
        <Ring key={x+","+y} position={[x,y,0.01]} radius={0.18} tube={0.025} color={amber} />)}
      {[-0.65,0.65].map(y => <Box key={y} position={[0.45,y,0.1]} size={[0.3,0.3,0.2]} color="#a66838" />)}
      <group position={[-1,-0.65,0]}>
        <Rod to={[0,0,0.09]} radius={0.16} color={teal} />
        <Rod to={[0,0,h]} radius={0.035} color={ink} />
        <Ball position={[0,0,h]} radius={0.055} color={red} />
        <Rod from={[0,0,h]} to={[hit ? 1.3 : 2.65,0,h]} radius={0.014} color={red} />
      </group>
    </group>,
  };
}

function office({ height }) {
  const h = height / 100;
  return {
    text: `그리퍼 높이 ${height} cm · 컵 3개와 상자 2개, 총 0.7 kg`,
    model: <group scale={0.91} position-z={-0.5}>
      <Grid size={4} divisions={16} />
      {[-1,1].map(x => <group key={x} position={[x,1.3,0]}>
        <Box position={[0,0,0.75]} size={[1.4,0.7,0.07]} color="#c69f74" />
        {[-0.6,0.6].map(dx => <Box key={dx} position={[dx,0,0.37]} size={[0.08,0.6,0.74]} color={ink} />)}
        <Box position={[0,-0.7,0.23]} size={[0.42,0.42,0.46]} color={teal} />
        <Box position={[0,-0.9,0.65]} size={[0.42,0.06,0.42]} color={teal} />
      </group>)}
      <Box position={[0,-0.7,0.13]} size={[0.46,0.52,0.26]} color={ink} />
      <Rod from={[0,-0.7,0]} to={[0,-0.7,1.5]} radius={0.075} color={ink} />
      <Rod from={[0,-0.7,h]} to={[0.62,-0.7,h]} radius={0.045} color={ink} />
      {[-0.07,0.07].map(dy => <Box key={dy} position={[0.65,dy-0.7,h]} size={[0.14,0.025,0.07]} color={teal} />)}
      {[-1,-0.45,0.65].map(x => <Rod key={x} from={[x,-0.7,0]} to={[x,-0.7,0.12]} radius={0.04} color="#eaeef3" />)}
      {[-1,0.45].map(x => <Box key={x} position={[x,-1,0.05]} size={[0.1,0.1,0.1]} color={amber} />)}
      <Rod from={[1.46,-0.4,0]} to={[1.46,-0.4,0.48]} radius={0.26} color={green} />
    </group>,
  };
}

const steps = field("step", "제어 주기", 0, 120, 1, 45, "회");
const angle = (key, label, initial) => field(key, label, -180, 180, 1, initial, "°");
const load = field("mass", "물체 질량", 0, 400, 10, 250, " g");

export const moreScenes = {
  feedback: scene([field("slip", "미끄러짐", 0, 40, 1, 20, "%"), steps], feedback),
  avoid: scene([steps], avoid),
  planar: scene([angle("angle", "회전각", 30)], planar),
  order: scene([angle("roll", "롤", 90), angle("pitch", "피치", 0), angle("yaw", "요", 90)], order),
  joint: scene([field("percent", "관절 변위", -100, 100, 1, 40, "%")], joint),
  path: scene([field("step", "경로점", 0, 399, 1, 80)], ({step}) => drawing(heart, step)),
  reach: scene([field("step", "경로점", 0, 499, 1, 399)], ({step}) => drawing(straight, step)),
  shapes: scene([field("shape", "형상", 1, 5, 1, 1, "번")], shapes),
  camera: scene([angle("azimuth", "방위각", 45), field("elevation", "고도각", -90, 0, 1, -35, "°")], camera),
  door: scene([field("angle", "문 각도", 0, 120, 1, 30, "°")], door),
  bounce: scene([field("frame", "프레임", 0, 45, 1, 18), field("restitution", "반발계수", 0, 1, 0.05, 0.8)], bounce),
  twist: scene([field("omega", "각속도", -1, 1, 0.05, 0.5, " rad/s"), field("time", "시간", 0, 5, 0.1, 3, " s")], twist),
  collision: scene([field("angle", "어깨 각도", 0, 14, 0.1, 12.1, "°")], collision),
  inertia: scene([
    field("axis", "축 x·y·z", 0, 2, 1, 1),
    field("length", "길이", 0.1, 0.6, 0.01, 0.4, " m"),
    angle("angle", "회전각", 30),
  ], inertia),
  tf: scene([field("time", "시각", 1, 2, 0.01, 1.5, " s")], tf),
  payload: scene([load, field("radius", "수평 거리", 0.1, 0.35, 0.01, 0.28, " m")], values => loadTorque(values, [])),
  holding: scene([{...load, initial: 0}], ({mass}) => loadTorque({mass, radius: 0.4067}, upperArm)),
  wave: scene([field("time", "시간", 0, 6.5, 0.02, 2, " s")], wave),
  shelf: scene([field("count", "진열한 병", 0, 10, 1, 0, "개")], shelf),
  warehouse: scene([field("height", "라이다 높이", 15, 45, 1, 17, " cm")], warehouse),
  office: scene([field("height", "높이", 5, 130, 1, 60, " cm")], office),
};
