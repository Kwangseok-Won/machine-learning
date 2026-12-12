import React from "react";
import { Arrow, Axes, Ball, Box, Grid, Label, Line, Ring, Rod, Sector, amber, blue, green, ink, red, teal } from "./Geometry.jsx";

const rad = Math.PI / 180;

function drop({ time }, sphere) {
  const height = Math.max(0.1, 1 - 9.81 * time ** 2 / 2);
  const center = [0, 0, height];
  return {
    text: "중심 높이 " + height.toFixed(3) + " m · " + (height === 0.1 ? "바닥과 접촉" : "자유 낙하"),
    model: <group scale={2.8} position-z={-1.3}>
      <Grid size={1.4} divisions={14} />
      <Arrow from={[-0.32, 0, 0]} to={[-0.32, 0, 1.1]} color={blue} radius={0.006} />
      <Label position={[-0.32, 0, 1.18]} text="z" color={blue} height={0.12} />
      <Line points={[[-0.32, 0, height], center]} color={ink} />
      <Ring radius={0.1} tube={0.004} color={teal} />
      {sphere ? <Ball position={center} radius={0.1} color={red} />
        : <Box position={center} size={[0.2, 0.2, 0.2]} color={amber} />}
    </group>,
  };
}

function pendulum({ angle }) {
  const x = -0.5 * Math.sin(angle * rad);
  const z = 1 - 0.5 * Math.cos(angle * rad);
  return {
    text: "추의 중심 (x, y, z) = (" + x.toFixed(3) + ", 0, " + z.toFixed(3) + ") m",
    model: <group scale={3.25} position-z={0.44}>
      <Grid size={1} z={-0.56} />
      <group rotation-x={Math.PI / 2}><Ring radius={0.5} tube={0.003} color="#aac6d8" /></group>
      <Arrow from={[0, -0.26, 0]} to={[0, 0.35, 0]} radius={0.014} color={blue} />
      <Label position={[0, 0.42, 0]} text="y" height={0.1} color={blue} />
      <Ball radius={0.032} color={red} />
      <Rod to={[x, 0, z - 1]} radius={0.009} color={ink} />
      <Ball position={[x, 0, z - 1]} radius={0.05} color={amber} />
    </group>,
  };
}

function servo({ ticks, bias }) {
  const theta = (ticks - 2047) * 2 * Math.PI / 4096;
  const error = bias * 2 * Math.PI / 4096;
  const distance = 2 * 250 * Math.abs(Math.sin(error / 2));
  return {
    text: "설정각(파랑) " + (theta / rad).toFixed(3) + "° · 영점 오차를 더한 각도(주황) " + ((theta + error) / rad).toFixed(3) +
      "° · 손끝 오차 " + distance.toFixed(1) + " mm",
    model: <group scale={7.2}>
      <Grid size={0.52} z={-0.054} />
      <Box position={[0, 0, -0.031]} size={[0.1, 0.076, 0.046]} color={ink} />
      <Rod from={[0, 0, -0.01]} to={[0, 0, 0.017]} radius={0.03} color={teal} />
      <Ring radius={0.25} tube={0.001} color="#86a1bd" />
      <group rotation-z={theta}>
        <Rod to={[0.25, 0, 0]} radius={0.004} color={blue} />
        <Ball position={[0.25, 0, 0]} radius={0.007} color={blue} />
        <group rotation-z={error}>
          <Rod to={[0.25, 0, 0]} radius={0.005} color={amber} />
          <Ball position={[0.25, 0, 0]} radius={0.007} color={amber} />
        </group>
      </group>
    </group>,
  };
}

function tilt({ pitch }) {
  const angle = pitch * rad;
  const sensor = [0.3 * Math.sin(angle), 0, 0.3 * Math.cos(angle)];
  return {
    text: "정지 시 가속도계 · x " + (-9.81 * Math.sin(angle)).toFixed(2) +
      " m/s² · z " + (9.81 * Math.cos(angle)).toFixed(2) + " m/s²",
    model: <group scale={5.7} position-z={-0.9}>
      <Grid size={0.68} z={-0.16} />
      {[-0.205, 0.205].map(y => <Box key={y} position={[0, y, -0.08]} size={[0.055, 0.025, 0.16]} color={ink} />)}
      <Rod from={[0, -0.23, 0]} to={[0, 0.23, 0]} radius={0.017} color={ink} />
      <group rotation-y={angle}>
        <Box size={[0.3, 0.2, 0.04]} color={teal} />
        <Rod to={[0, 0, 0.3]} radius={0.015} color={ink} />
        <group position-z={0.3}>
          <Box size={[0.08, 0.058, 0.023]} color={amber} />
          <Axes length={0.15} labels />
        </group>
      </group>
      <Arrow from={sensor} to={[sensor[0], 0, sensor[2] + 0.235]} radius={0.005} color={amber} />
    </group>,
  };
}

// Locations and dimensions from the recorded MuJoCo b18_scene_render model.
const landmarks = [[-2.2, 2.6], [2.2, 2.6], [-2.2, -2.6], [2.2, -2.6]];
function wheel({ yaw, x, y }) {
  const heading = yaw * rad;
  const visible = landmarks.map(([px, py]) => {
    const range = Math.hypot(px - x, py - y);
    const bearing = Math.atan2(py - y, px - x) - heading;
    return range <= 4 && Math.cos(bearing) >= 0.5;
  });
  return {
    text: "거리 4 m 이내, 좌우 60° · 관측 가능한 랜드마크 " + visible.filter(Boolean).length + "개",
    model: <group scale={0.52}>
      <Grid size={8} divisions={16} />
      <Box position={[1.2, 1.2, 0.001]} size={[0.7, 1.2, 0.002]} color="#64baff" />
      <group position={[x, y, 0]} rotation-z={heading}>
        <group position-z={0.006}><Sector radius={4} start={-Math.PI / 3} angle={2 * Math.PI / 3} color={amber} /></group>
        <Box position={[0, 0, 0.07]} size={[0.24, 0.2, 0.06]} color={amber} />
        {[-0.13, 0.13].map(py => <Rod key={py} from={[0, py - 0.01, 0.05]}
          to={[0, py + 0.01, 0.05]} radius={0.05} color={ink} />)}
        <Arrow from={[0, 0, 0.14]} to={[0.68, 0, 0.14]} radius={0.036} color={red} />
        <Label position={[0, 0, 0.62]} text="로봇" height={0.67} />
      </group>
      {landmarks.map(([px, py], i) => <group key={i}>
        <Rod from={[px, py, 0]} to={[px, py, 0.5]} radius={0.06} color={green} />
        {visible[i] && <>
          <Line points={[[x, y, 0.1], [px, py, 0.25]]} color={teal} />
          <Ring position={[px, py, 0.02]} radius={0.23} tube={0.038} color={green} />
        </>}
      </group>)}
    </group>,
  };
}

export const mechanics = {
  fall: values => drop(values, false),
  ball: values => drop(values, true),
  pendulum, servo, tilt, wheel,
};
