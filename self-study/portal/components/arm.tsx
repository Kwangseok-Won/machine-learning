"use client"

import { Canvas, extend, useThree } from "@react-three/fiber"
import {
  Component,
  memo,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react"
import { CatmullRomCurve3, MathUtils, Vector2, Vector3 } from "three"
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js"

const BoxGeometry = extend(RoundedBoxGeometry)
const white = "#f5f7ff"
const steel = "#9ca9c7"
const dark = "#212941"
const rubber = "#11172b"
const violet = "#624cff"

type Point = [number, number, number]

function Finish({ color }: { color: string }) {
  return (
    <meshStandardMaterial
      color={color}
      roughness={0.32}
      metalness={color === steel ? 0.56 : 0.14}
    />
  )
}

function Box({
  size,
  at = [0, 0, 0],
  color = white,
  radius = 0.04,
}: {
  size: Point
  at?: Point
  color?: string
  radius?: number
}) {
  return (
    <mesh position={at} castShadow receiveShadow>
      <BoxGeometry args={[...size, radius >= 0.1 ? 3 : 1, radius]} />
      <Finish color={color} />
    </mesh>
  )
}

// Turn a bevelled cross-section around the local Y axis.
function Flange({
  y,
  radius,
  height,
  color,
  top = radius,
}: {
  y: number
  radius: number
  height: number
  color: string
  top?: number
}) {
  const h = height / 2
  const b = Math.min(0.035, height / 4, radius / 3)
  const profile = [
    [0, -h],
    [radius - b, -h],
    [radius - b * 0.3, -h + b * 0.3],
    [radius, -h + b],
    [top, h - b],
    [top - b * 0.3, h - b * 0.3],
    [top - b, h],
    [0, h],
  ].map(([x, y]) => new Vector2(x, y))
  return (
    <mesh position-y={y} castShadow receiveShadow>
      <latheGeometry args={[profile, radius < 0.1 ? 12 : 48]} />
      <Finish color={color} />
    </mesh>
  )
}

function Joint({ scale = 1 }: { scale?: number }) {
  return (
    <group rotation-x={Math.PI / 2} scale={scale}>
      <Flange y={0} radius={0.52} height={0.8} color={white} />
      <Flange y={0.413} radius={0.45} height={0.08} color={rubber} />
      <Flange y={0.46} radius={0.4} height={0.07} color={dark} />
      <Flange y={0.5} radius={0.265} height={0.04} color={violet} />
      <Flange y={0.528} radius={0.203} height={0.04} color={white} />
      <Flange y={-0.42} radius={0.42} height={0.12} color={dark} />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <group key={i} rotation-y={(i * Math.PI) / 3}>
          <group position-x={0.335}>
            <Flange y={0.495} radius={0.027} height={0.025} color={steel} />
          </group>
        </group>
      ))}
    </group>
  )
}

const shoulder: Point = [0, 0, 0]
const elbow: Point = [1.05, 1.885, 0]
const wrist: Point = [-2.2, 1.455, 0]
const palm: Point = [-2.84, 0.925, 0]
const cable = new CatmullRomCurve3([
  new Vector3(0, 0, -0.38),
  new Vector3(-0.18, 0.43, -0.56),
  new Vector3(0.3, 1.675, -0.52),
  new Vector3(-0.2, 2.175, -0.46),
  new Vector3(-1.65, 2.025, -0.45),
  new Vector3(-2.16, 1.435, -0.3),
])

function Link({
  start,
  end,
  width,
}: {
  start: Point
  end: Point
  width: number
}) {
  const x = end[0] - start[0]
  const y = end[1] - start[1]
  const length = Math.hypot(x, y)
  return (
    <group position={start} rotation-z={Math.atan2(-x, y)}>
      <group position-y={length / 2}>
        <Box size={[width, length, width]} radius={width / 3} />
        <Box
          size={[width * 0.32, length - 1.08, 0.07]}
          at={[0, 0, -width / 2]}
          color={dark}
        />
        <Box
          size={[width * 0.64, length - 0.68, 0.04]}
          at={[0, 0, width / 2]}
          color={steel}
        />
        <Box
          size={[width * 0.61, length - 0.69, 0.05]}
          at={[0, 0, width / 2]}
        />
        {[0, 1, 2].map((i) => (
          <Box
            key={i}
            size={[width * 0.27, 0.038, 0.02]}
            at={[0, length / 2 - 0.63 - i * 0.075, width / 2 + 0.025]}
            color={dark}
          />
        ))}
        <Box
          size={[width * 0.25, length * 0.25, 0.022]}
          at={[0, -length / 2 + 0.58 + length * 0.125, width / 2 + 0.024]}
          color={violet}
        />
      </group>
    </group>
  )
}

function Gripper() {
  return (
    <group position={palm}>
      <Flange y={0.06} radius={0.28} height={0.31} color={dark} />
      <Flange y={0.01} radius={0.285} height={0.07} color={violet} />
      <Flange y={-0.13} radius={0.23} height={0.12} color={steel} />
      <Box at={[0, -0.28, 0]} size={[1.04, 0.24, 0.41]} color={dark} />
      <Box at={[0, -0.25, 0]} size={[1.12, 0.17, 0.44]} />
      {[-1, 1].map((side) => (
        <group key={side} position-x={side * 0.43}>
          <Box at={[0, -0.62, 0]} size={[0.14, 0.59, 0.32]} color={dark} />
          <Box
            at={[-side * 0.064, -0.77, 0]}
            size={[0.085, 0.34, 0.35]}
            color={rubber}
          />
          <Box at={[0, -0.45, 0]} size={[0.17, 0.14, 0.36]} color={steel} />
        </group>
      ))}
      <Box
        at={[0, -0.85, 0]}
        size={[0.65, 0.65, 0.65]}
        color={violet}
        radius={0.05}
      />
    </group>
  )
}

const Base = memo(function Base() {
  return (
    <group>
      <Flange y={0.06} radius={0.88} height={0.12} color={dark} />
      <Flange y={0.25} radius={0.84} top={0.73} height={0.3} color={white} />
      <Flange y={0.42} radius={0.68} height={0.08} color={dark} />
      <Flange y={0.49} radius={0.68} height={0.08} color={violet} />
      <Flange y={0.57} radius={0.65} height={0.11} color={dark} />
    </group>
  )
})

function Contact({
  width,
  at,
  strength,
}: {
  width: number
  at: Point
  strength: number
}) {
  return (
    <mesh rotation-x={-Math.PI / 2} position={at}>
      <planeGeometry args={[width, width]} />
      <shaderMaterial
        transparent
        depthWrite={false}
        uniforms={{ strength: { value: strength } }}
        vertexShader={`
        varying vec2 offset;
        void main() {
          offset = 2.0 * uv - 1.0;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }`}
        fragmentShader={`
        varying vec2 offset;
        uniform float strength;
        void main() {
          float opacity = 1.0 - smoothstep(0.0, 1.0, length(offset));
          gl_FragColor = vec4(0.15, 0.14, 0.36, strength * opacity);
        }`}
      />
    </mesh>
  )
}

const Manipulator = memo(function Manipulator() {
  return (
    <>
      <Flange y={0.742} radius={0.625} top={0.49} height={0.26} color={white} />
      <group position-y={1.145}>
        <mesh castShadow>
          <tubeGeometry args={[cable, 48, 0.055, 10, false]} />
          <Finish color={dark} />
        </mesh>
        <Link start={shoulder} end={elbow} width={0.77} />
        <Link start={elbow} end={wrist} width={0.62} />
        <Joint />
        <group position={elbow}>
          <Joint scale={0.94} />
        </group>
        <group position={wrist}>
          <group rotation-z={Math.atan2(0.64, -0.53)}>
            <Box at={[0, 0.34, 0]} size={[0.46, 0.96, 0.46]} radius={0.19} />
          </group>
          <Joint scale={0.69} />
        </group>
        <Gripper />
      </group>
      <Contact
        width={1.76}
        at={[palm[0] + 0.15, -0.015, -0.45]}
        strength={0.17}
      />
    </>
  )
})

function Robot({ angle }: { angle: number }) {
  const { width, height } = useThree((state) => state.size)
  const scale = Math.min(width / 5.7, height / 4.45) / 64
  return (
    <group scale={scale}>
      <group position={[0.98, -1.87, 0]}>
        <Base />
        <Contact width={3.3} at={[0.12, -0.015, -0.12]} strength={0.36} />
        <Contact width={2.6} at={[0, -0.015, 0]} strength={0.82} />
        <group rotation-y={MathUtils.degToRad(angle)}>
          <Manipulator />
        </group>
      </group>
    </group>
  )
}

type Props = {
  angle: number
  onAngle?: (angle: number) => void
  onReady?: (active: boolean) => void
}

class WebGLBoundary extends Component<{
  children: ReactNode
  onFailure: () => void
}> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  componentDidCatch() {
    this.props.onFailure()
  }
  render() {
    return this.state.failed ? null : this.props.children
  }
}

export default function Arm({ angle, onAngle, onReady }: Props) {
  const drag = useRef<{ x: number; angle: number } | null>(null)
  const [ready, setReady] = useState(false)
  useEffect(() => {
    onReady?.(ready)
  }, [ready, onReady])
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        touchAction: "pan-y",
        cursor: ready && onAngle ? "grab" : "auto",
        background: ready ? "none" : "center / contain no-repeat url(/arm.png)",
      }}
      onPointerDown={(event) => {
        if (!ready || !onAngle || !event.isPrimary || event.button !== 0) return
        event.currentTarget.setPointerCapture(event.pointerId)
        drag.current = { x: event.clientX, angle }
      }}
      onPointerMove={(event) => {
        if (!drag.current || !event.isPrimary) return
        const { x, angle } = drag.current
        onAngle?.(
          MathUtils.clamp(
            Math.round(
              angle +
                (180 * (event.clientX - x)) / event.currentTarget.clientWidth
            ),
            -60,
            60
          )
        )
      }}
      onLostPointerCapture={() => {
        drag.current = null
      }}
    >
      <WebGLBoundary onFailure={() => setReady(false)}>
        <Canvas
          orthographic
          flat
          shadows
          frameloop="demand"
          dpr={[1, 2]}
          gl={{ antialias: true, alpha: true }}
          camera={{ position: [-3.9, 4.8, 12], zoom: 64 }}
          onCreated={() => requestAnimationFrame(() => setReady(true))}
        >
          <hemisphereLight args={["#f6faff", "#6876a7", 1.58]} />
          <directionalLight
            position={[-5, 5, 2]}
            intensity={2.3}
            castShadow
            shadow-mapSize={[768, 768]}
            shadow-bias={-0.0003}
            shadow-normalBias={0.015}
            shadow-radius={3}
          />
          <directionalLight
            position={[4, 3, -5]}
            intensity={1.68}
            color="#bec9ff"
          />
          <directionalLight
            position={[2, 1, 5]}
            intensity={1.15}
            color="#c7cdff"
          />
          <Robot angle={angle} />
        </Canvas>
      </WebGLBoundary>
    </div>
  )
}
