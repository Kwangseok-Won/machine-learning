import React, { useMemo } from "react"
import { DoubleSide, Quaternion, SRGBColorSpace, Vector3 } from "three"

// All scenes use right-handed coordinates, with +z up and distances in metres
// unless the slide specifies otherwise. Scale the outer group to fit the camera.
const origin = [0, 0, 0]
const cylinderAxis = new Vector3(0, 1, 0)

// The slide figures use the same background and text for canvas labels and
// scene geometry. Keep the x, y and z conventions in every palette.
const palettes = {
  light: {
    paper: "#f1f6fa",
    ink: "#263e58",
    gridMajor: "#71899d",
    gridMinor: "#b6c9d7",
    muted: "#748897",
    ground: "#b4c6d8",
    red: "#c93042",
    green: "#008050",
    blue: "#2067d6",
    teal: "#007e88",
    amber: "#bf5800",
  },
  dark: {
    paper: "#11181e",
    ink: "#d5e1ea",
    gridMajor: "#607b8d",
    gridMinor: "#394955",
    muted: "#6f8698",
    ground: "#3a4650",
    red: "#ff7880",
    green: "#57d690",
    blue: "#70adff",
    teal: "#43cfdf",
    amber: "#ffad58",
  },
  black: {
    paper: "#000000",
    ink: "#f5f5f5",
    gridMajor: "#737d87",
    gridMinor: "#353a40",
    muted: "#87929e",
    ground: "#393939",
    red: "#ff6b70",
    green: "#50e690",
    blue: "#70bbff",
    teal: "#45e3ed",
    amber: "#ffb152",
  },
  catppuccin: {
    paper: "#1e1e2e",
    ink: "#cdd6f4",
    gridMajor: "#7f849c",
    gridMinor: "#45475a",
    muted: "#9399b2",
    ground: "#45475a",
    red: "#f38ba8",
    green: "#a6e3a1",
    blue: "#89b4fa",
    teal: "#94e2d5",
    amber: "#fab387",
  },
}
export let {
  paper,
  ink,
  gridMajor,
  gridMinor,
  muted,
  ground,
  red,
  green,
  blue,
  teal,
  amber,
} = palettes.light
export function applyTheme(name) {
  ;({
    paper,
    ink,
    gridMajor,
    gridMinor,
    muted,
    ground,
    red,
    green,
    blue,
    teal,
    amber,
  } = palettes[name] ?? palettes.light)
}

export function field(key, label, min, max, step, initial, unit = "") {
  return { key, label, min, max, step, initial, unit }
}

// A slider over named options: the value is the index, the output shows the name.
export function choice(key, label, options, initial = 0) {
  return {
    key,
    label,
    min: 0,
    max: options.length - 1,
    step: 1,
    initial,
    unit: "",
    options,
  }
}

export function scene(controls, evaluate) {
  return { controls, evaluate }
}

export function Box({ position, size, color, opacity = 1 }) {
  return (
    <mesh position={position}>
      <boxGeometry args={size} />
      <meshStandardMaterial
        color={color}
        transparent={opacity < 1}
        opacity={opacity}
        depthWrite={opacity === 1}
      />
    </mesh>
  )
}

export function Ball({ position, radius, color, opacity = 1 }) {
  return (
    <mesh position={position}>
      <sphereGeometry args={[radius, 28, 18]} />
      <meshStandardMaterial
        color={color}
        transparent={opacity < 1}
        opacity={opacity}
        depthWrite={opacity === 1}
      />
    </mesh>
  )
}

export function Rod({
  from = origin,
  to,
  radius,
  color,
  cone = false,
  guide = false,
  opacity = 1,
}) {
  const start = new Vector3(...from)
  const delta = new Vector3(...to).sub(start)
  const length = delta.length()
  if (length < 1e-9) return null
  const center = start.addScaledVector(delta, 0.5)
  const orientation = new Quaternion().setFromUnitVectors(
    cylinderAxis,
    delta.normalize()
  )
  return (
    <mesh position={center} quaternion={orientation}>
      <cylinderGeometry args={[cone ? 0 : radius, radius, length, 28]} />
      {guide ? (
        <meshBasicMaterial color={color} toneMapped={false} />
      ) : (
        <meshStandardMaterial
          color={color}
          transparent={opacity < 1}
          opacity={opacity}
          depthWrite={opacity === 1}
        />
      )}
    </mesh>
  )
}

// Measurements must keep their contrast even when the camera faces away from a light.
export function Arrow({ from = origin, to, color, radius = 0.02 }) {
  const delta = new Vector3(...to).sub(new Vector3(...from))
  const headLength = Math.min(radius * 7, delta.length() * 0.28)
  const neck = new Vector3(...to)
    .addScaledVector(delta.normalize(), -headLength)
    .toArray()
  return (
    <>
      <Rod guide from={from} to={neck} radius={radius} color={color} />
      <Rod guide from={neck} to={to} radius={radius * 2.8} color={color} cone />
    </>
  )
}

export function Ring({ position, radius, tube = 0.015, color = gridMajor }) {
  return (
    <mesh position={position}>
      <torusGeometry args={[radius, tube, 8, 96]} />
      <meshBasicMaterial color={color} toneMapped={false} />
    </mesh>
  )
}

export function Line({ points, color }) {
  const vertices = new Float32Array(points.flat())
  return (
    <line frustumCulled={false}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[vertices, 3]} />
      </bufferGeometry>
      <lineBasicMaterial color={color} toneMapped={false} />
    </line>
  )
}

export function Grid({ size = 4, divisions = 10, z = 0 }) {
  // The key rebuilds the helper when the theme changes its colours.
  return (
    <gridHelper
      material-toneMapped={false}
      key={gridMajor}
      rotation-x={Math.PI / 2}
      position-z={z}
      args={[size, divisions, gridMajor, gridMinor]}
    />
  )
}

const channels = (hex) => {
  const digits =
    hex.length === 4
      ? hex
          .slice(1)
          .split("")
          .map((d) => d + d)
          .join("")
      : hex.slice(1, 7)
  return [0, 2, 4].map((i) => parseInt(digits.slice(i, i + 2), 16))
}
const luminance = (rgb) =>
  rgb
    .map((v) => {
      const c = v / 255
      return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
    })
    .reduce((sum, c, i) => sum + c * [0.2126, 0.7152, 0.0722][i], 0)
const contrast = (a, b) => {
  const [x, y] = [luminance(a), luminance(b)]
  return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)
}

// Label text keeps a 4.5:1 contrast with the paper: a colour that is too light on the light paper
// (amber) or too dark on the dark one (blue) is blended towards the ink until it reads.
export function readable(color) {
  const base = channels(color),
    back = channels(paper),
    toward = channels(ink)
  for (let step = 0; step <= 10; step++) {
    const mixed = base.map((v, i) =>
      Math.round(v + ((toward[i] - v) * step) / 10)
    )
    if (contrast(mixed, back) >= 4.5)
      return "#" + mixed.map((v) => v.toString(16).padStart(2, "0")).join("")
  }
  return ink
}

export function Label({ position, text, color = ink, height = 0.3 }) {
  const outline = paper
  const fill = readable(color)
  const canvas = useMemo(() => {
    const sheet = document.createElement("canvas")
    sheet.height = 80
    sheet.width = Math.max(80, text.length * 60)
    const ctx = sheet.getContext("2d")
    ctx.font = "bold 54px sans-serif"
    ctx.textAlign = "center"
    ctx.textBaseline = "middle"
    ctx.lineWidth = 10
    ctx.strokeStyle = outline
    ctx.fillStyle = fill
    ctx.strokeText(text, sheet.width / 2, 40)
    ctx.fillText(text, sheet.width / 2, 40)
    return sheet
  }, [text, fill, outline])
  return (
    <sprite
      position={position}
      scale={[(height * canvas.width) / canvas.height, height, 1]}
    >
      <spriteMaterial transparent toneMapped={false} depthWrite={false}>
        <canvasTexture
          key={text + fill + outline}
          attach="map"
          args={[canvas]}
          colorSpace={SRGBColorSpace}
        />
      </spriteMaterial>
    </sprite>
  )
}

export function Axes({
  length = 1,
  labels = false,
  faint = false,
  labelHeight = 0.34,
}) {
  return (
    <group scale={length}>
      {[
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, 1],
      ].map((axis, i) => {
        const color = faint ? muted : [red, green, blue][i]
        return (
          <group key={i}>
            <Arrow to={axis} color={color} radius={faint ? 0.012 : 0.024} />
            {labels && (
              <Label
                text={"xyz"[i]}
                color={color}
                height={labelHeight}
                position={axis.map((n) => n * 1.16)}
              />
            )}
          </group>
        )
      })}
    </group>
  )
}

export function Sector({ radius, start, angle, color }) {
  return (
    <mesh>
      <circleGeometry args={[radius, 64, start, angle]} />
      <meshBasicMaterial
        color={color}
        side={DoubleSide}
        transparent
        opacity={0.19}
        depthWrite={false}
      />
    </mesh>
  )
}
