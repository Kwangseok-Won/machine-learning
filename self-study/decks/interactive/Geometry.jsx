import React, { useMemo } from "react";
import { DoubleSide, Quaternion, SRGBColorSpace, Vector3 } from "three";

// All scenes use right-handed coordinates, with +z up and distances in metres
// unless the slide specifies otherwise. Scale the outer group to fit the camera.
const origin = [0, 0, 0];
const cylinderAxis = new Vector3(0, 1, 0);
export const red = "#d53a40", green = "#008a56", blue = "#2067d6";
export const teal = "#008994", ink = "#263e58", amber = "#ef8422";

export function field(key, label, min, max, step, initial, unit = "") {
  return { key, label, min, max, step, initial, unit };
}

export function scene(controls, evaluate) {
  return { controls, evaluate };
}

export function Box({ position, size, color }) {
  return <mesh position={position}>
    <boxGeometry args={size} />
    <meshStandardMaterial color={color} />
  </mesh>;
}

export function Ball({ position, radius, color }) {
  return <mesh position={position}>
    <sphereGeometry args={[radius, 28, 18]} />
    <meshStandardMaterial color={color} />
  </mesh>;
}

export function Rod({ from = origin, to, radius, color, cone = false }) {
  const start = new Vector3(...from);
  const delta = new Vector3(...to).sub(start);
  const length = delta.length();
  if (length < 1e-9) return null;
  const center = start.addScaledVector(delta, 0.5);
  const orientation = new Quaternion().setFromUnitVectors(cylinderAxis, delta.normalize());
  return <mesh position={center} quaternion={orientation}>
    <cylinderGeometry args={[cone ? 0 : radius, radius, length, 28]} />
    <meshStandardMaterial color={color} />
  </mesh>;
}

export function Arrow({ from = origin, to, color, radius = 0.02 }) {
  const delta = new Vector3(...to).sub(new Vector3(...from));
  const headLength = Math.min(radius * 7, delta.length() * 0.28);
  const neck = new Vector3(...to).addScaledVector(delta.normalize(), -headLength).toArray();
  return <>
    <Rod from={from} to={neck} radius={radius} color={color} />
    <Rod from={neck} to={to} radius={radius * 2.8} color={color} cone />
  </>;
}

export function Ring({ position, radius, tube = 0.015, color }) {
  return <mesh position={position}>
    <torusGeometry args={[radius, tube, 8, 96]} />
    <meshStandardMaterial color={color} />
  </mesh>;
}

export function Line({ points, color }) {
  const vertices = new Float32Array(points.flat());
  return <line frustumCulled={false}>
    <bufferGeometry>
      <bufferAttribute attach="attributes-position" args={[vertices, 3]} />
    </bufferGeometry>
    <lineBasicMaterial color={color} />
  </line>;
}

export function Grid({ size = 4, divisions = 10, z = 0 }) {
  return <gridHelper rotation-x={Math.PI / 2} position-z={z}
    args={[size, divisions, "#97adbe", "#cedce6"]} />;
}

export function Label({ position, text, color = ink, height = 0.3 }) {
  const canvas = useMemo(() => {
    const sheet = document.createElement("canvas");
    sheet.height = 80;
    sheet.width = Math.max(80, text.length * 60);
    const ctx = sheet.getContext("2d");
    ctx.font = "bold 54px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = 10;
    ctx.strokeStyle = "#f1f6fa";
    ctx.fillStyle = color;
    ctx.strokeText(text, sheet.width / 2, 40);
    ctx.fillText(text, sheet.width / 2, 40);
    return sheet;
  }, [text, color]);
  return <sprite position={position} scale={[height * canvas.width / canvas.height, height, 1]}>
    <spriteMaterial transparent toneMapped={false} depthWrite={false}>
      <canvasTexture attach="map" args={[canvas]} colorSpace={SRGBColorSpace} />
    </spriteMaterial>
  </sprite>;
}

export function Axes({ length = 1, labels = false, muted = false, labelHeight = 0.34 }) {
  return <group scale={length}>
    {[[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((axis, i) => {
      const color = muted ? "#b5c7d5" : [red, green, blue][i];
      return <group key={i}>
        <Arrow to={axis} color={color} radius={muted ? 0.012 : 0.024} />
        {labels && <Label text={"xyz"[i]} color={color} height={labelHeight} position={axis.map(n => n * 1.16)} />}
      </group>;
    })}
  </group>;
}

export function Sector({ radius, start, angle, color }) {
  return <mesh>
    <circleGeometry args={[radius, 64, start, angle]} />
    <meshBasicMaterial color={color} side={DoubleSide} transparent opacity={0.19} depthWrite={false} />
  </mesh>;
}
