import React from "react";
import { Quaternion, Vector3 } from "three";
import { Axes, Ball, Box, Grid, Line, Ring, Rod, amber, blue, ink, red, teal } from "./Geometry.jsx";

const rad = Math.PI / 180;
const origin = [0, 0, 0];
const xAxis = new Vector3(1, 0, 0);
const yAxis = new Vector3(0, 1, 0);
const zAxis = new Vector3(0, 0, 1);

function formatPosition(point, digits = 3) {
  return "(" + point.map(n => (Math.abs(n) < 0.5 * 10 ** -digits ? 0 : n).toFixed(digits)).join(", ") + ")";
}

function planarPoints(shoulder, elbow, upper = 0.4, fore = 0.3) {
  const joint = [upper * Math.cos(shoulder), upper * Math.sin(shoulder), 0];
  const tip = [joint[0] + fore * Math.cos(shoulder + elbow),
               joint[1] + fore * Math.sin(shoulder + elbow), 0];
  return [origin, joint, tip];
}

function Links({ points, radius, colors = [blue, teal] }) {
  return points.slice(1).map((end, i) => <group key={i}>
    <Rod from={points[i]} to={end} radius={radius} color={colors[i % colors.length]} />
    <Ball position={end} radius={radius * 1.32} color={i === points.length - 2 ? red : ink} />
  </group>);
}

function Workspace() {
  return <>
    <Grid size={1.6} divisions={16} z={-0.05} />
    {[0.1, 0.7].map(r => <Ring key={r} position={[0, 0, -0.045]} radius={r} tube={0.003} color="#709ead" />)}
    <Rod from={[0, 0, -0.05]} to={[0, 0, 0.025]} radius={0.047} color={ink} />
  </>;
}

function twoLink({ q1, q2 }, table) {
  const points = planarPoints(q1 * rad, q2 * rad, table ? 0.3 : 0.4, table ? 0.25 : 0.3);
  return {
    text: "손끝 (x, y) = " + formatPosition(points[2].slice(0, 2)) + " m",
    model: <group scale={table ? 3.65 : 2.8} position={table ? [-0.64, 0, 0.49] : [0, 0, 0]}>
      {table ? <>
        <Grid z={-0.45} size={1.15} />
        <Box position={[0.3, 0, -0.25]} size={[0.8, 0.7, 0.4]} color="#cfb698" />
        <Box position={[0.4, 0.15, -0.02]} size={[0.06, 0.06, 0.06]} color={amber} />
        <Rod from={[0, 0, -0.05]} to={origin} radius={0.04} color={ink} />
      </> : <Workspace />}
      <Links points={points} radius={0.021} />
      {points.map((point, i) => <group key={i} position={point} rotation-z={(i ? q1 + q2 : q1) * rad}>
        <group position-z={0.028}><Axes length={0.14} /></group>
      </group>)}
    </group>,
  };
}

// Same branch convention and link lengths as two_link.py. Do not silently
// project an unreachable IK target onto the boundary of the workspace.
function inverse({ x, y }) {
  const cos = (x * x + y * y - 0.4 ** 2 - 0.3 ** 2) / (2 * 0.4 * 0.3);
  const angle = Math.acos(Math.max(-1, Math.min(1, cos)));
  const branches = [];
  if (Math.abs(cos) <= 1 + 1e-9) {
    if (Math.abs(Math.sin(angle)) > 1e-7) branches.push(-angle);
    branches.push(angle);
  }
  const solutions = branches.map(elbow => {
    const shoulder = Math.atan2(y, x) - Math.atan2(0.3 * Math.sin(elbow), 0.4 + 0.3 * Math.cos(elbow));
    return { shoulder: Math.atan2(Math.sin(shoulder), Math.cos(shoulder)), elbow };
  });
  const degrees = value => (Math.abs(value) < 1e-7 ? 0 : value / rad).toFixed(1) + "°";
  const angles = solutions.map(({ shoulder, elbow }) => "(" + degrees(shoulder) + ", " + degrees(elbow) + ")");
  return {
    text: solutions.length ? "해 " + solutions.length + "개 · (어깨, 팔꿈치) " + angles.join(" / ") :
      "해 0개 · 목표가 작업 공간을 벗어났습니다.",
    model: <group scale={2.45}>
      <Workspace />
      {solutions.map(({ shoulder, elbow }, i) => <Links key={i} points={planarPoints(shoulder, elbow)}
        radius={0.019} colors={[i ? amber : blue]} />)}
      <Line points={[origin, [x, y, 0]]} color={ink} />
      <Ring position={[x, y, 0]} radius={0.05} tube={0.006} color={red} />
      <Ball position={[x, y, 0]} radius={0.023} color={red} />
    </group>,
  };
}

function velocityEllipse({ q1, q2 }) {
  const points = planarPoints(q1 * rad, q2 * rad);
  const [, joint, [x, y]] = points;
  // J maps the unit circle in (q̇1, q̇2) to the tip velocity ellipse.
  const curve = Array.from({ length: 101 }, (_, i) => {
    const a = 2 * Math.PI * i / 100;
    const vx = -y * Math.cos(a) - (y - joint[1]) * Math.sin(a);
    const vy = x * Math.cos(a) + (x - joint[0]) * Math.sin(a);
    return [x + 0.55 * vx, y + 0.55 * vy, 0.01];
  });
  const det = 0.4 * 0.3 * Math.sin(q2 * rad);
  return {
    text: "det J = " + det.toFixed(4) + " m²" + (Math.abs(det) < 1e-8 ? " · 특이점" : ""),
    model: <group scale={2.35}>
      <Workspace />
      <Links points={points} radius={0.022} />
      <Line points={curve} color={red} />
    </group>,
  };
}

// Compose transforms in local coordinates, using the chapter 3 example
// (metres) and the manufacturer's standard DH table (millimetres).
function chain(rows) {
  const points = [origin];
  const pose = new Quaternion();
  const position = new Vector3();
  for (const [d, a, axis, angle, twist] of rows) {
    position.add(new Vector3(0, 0, d).applyQuaternion(pose));
    pose.multiply(new Quaternion().setFromAxisAngle(axis, angle * rad));
    position.add(new Vector3(a, 0, 0).applyQuaternion(pose));
    pose.multiply(new Quaternion().setFromAxisAngle(xAxis, twist * rad));
    points.push(position.toArray());
  }
  return { points, pose };
}

function spatial({ q1, q2, q3, q4, q5, q6 }) {
  const { points, pose } = chain([
    [0.1, 0, zAxis, q1, 0], [0.1, 0, yAxis, q2, 0], [0.3, 0, yAxis, q3, 0],
    [0.25, 0, zAxis, q4, 0], [0.05, 0, yAxis, q5, 0], [0.05, 0, zAxis, q6, 0],
    [0.05, 0, zAxis, 0, 0],
  ]);
  return {
    text: "손끝 " + formatPosition(points.at(-1)) + " m · 도구 z축 " +
      formatPosition(zAxis.clone().applyQuaternion(pose).toArray()),
    model: <group scale={3.1} position={[0, 0, -0.9]}>
      <Grid size={1.1} />
      <Rod to={[0, 0, 0.067]} radius={0.09} color={ink} />
      <Links points={points} radius={0.026} colors={[ink, teal, blue, teal, amber, ink, amber]} />
      <group position={points.at(-1)} quaternion={pose}><Axes length={0.17} /></group>
    </group>,
  };
}

function dh({ row, shoulder }) {
  const { points, pose } = chain([
    [131.22, 0, zAxis, 0, 90], [0, -110.4, zAxis, shoulder - 90, 0],
    [0, -96, zAxis, 0, 0], [63.4, 0, zAxis, -90, 90],
    [75.05, 0, zAxis, 90, -90], [45.6, 0, zAxis, 0, 0],
  ].slice(0, row));
  return {
    text: row + "행 원점 " + formatPosition(points.at(-1), 2) + " mm",
    model: <group scale={0.0075} position={[-0.25, 0, -1.3]}>
      <Grid size={400} divisions={8} />
      <Rod to={[0, 0, 20]} radius={42} color={ink} />
      <Links points={points} radius={13} />
      <group position={points.at(-1)} quaternion={pose}><Axes length={75} labels labelHeight={0.6} /></group>
    </group>,
  };
}

function trace({ step, radius }) {
  const phase = step * Math.PI / 36;
  const x = 0.22 + radius * Math.cos(phase);
  const y = radius * Math.sin(phase);
  const horizontal = Math.hypot(x, y);
  const pan = Math.atan2(y, x);
  const cosine = (horizontal ** 2 + 0.05 ** 2 - 0.2 ** 2 - 0.18 ** 2) / (2 * 0.2 * 0.18);
  const elbow = Math.acos(Math.min(1, cosine));
  const lift = Math.atan2(horizontal, -0.05) - Math.atan2(0.18 * Math.sin(elbow), 0.2 + 0.18 * Math.cos(elbow));
  const { points } = chain([
    [0.05, 0, zAxis, pan / rad, 0], [0.05, 0, yAxis, lift / rad, 0],
    [0.2, 0, yAxis, elbow / rad, 0], [0.18, 0, zAxis, 0, 0],
  ]);
  const error = new Vector3(x, y, 0.05).distanceTo(new Vector3(...points.at(-1)));
  return {
    text: "허리·어깨·팔꿈치 " + [pan, lift, elbow].map(a => (a / rad).toFixed(1) + "°").join(" / ") +
      " · 오차 " + (error * 1000).toFixed(1) + " mm",
    model: <group scale={8.8} position={[-1.55, 0, -0.84]}>
      <group position-x={0.18}><Grid size={0.48} divisions={12} /></group>
      <Rod to={[0, 0, 0.05]} radius={0.031} color={ink} />
      <Links points={points} radius={0.011} colors={[ink, ink, blue, teal]} />
      <Ring position={[0.22, 0, 0.05]} radius={radius} tube={0.002} color={amber} />
      <Ball position={[x, y, 0.05]} radius={0.009} color={amber} />
      <Line points={[[0, 0, 0.1], [x, y, 0.05]]} color={ink} />
    </group>,
  };
}

export const arms = {
  arm: values => twoLink(values, false),
  table: values => twoLink(values, true),
  ik: inverse,
  ellipse: velocityEllipse,
  arm6: spatial,
  dh,
  trace,
};
