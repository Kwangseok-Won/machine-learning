/*! Open-source packages in this file (React, React Three Fiber, three.js and their helpers, all under the MIT License): copyright lines and license texts in licenses.txt at the root of the site. */
import React, { useEffect, useRef, useState, useSyncExternalStore } from "react"
import { createRoot } from "react-dom/client"
import { Canvas, useThree } from "@react-three/fiber"
import { OrbitControls } from "three/addons/controls/OrbitControls.js"
import { applyTheme, ground, ink, paper } from "./Geometry.jsx"
import { scenes } from "./Scenes.jsx"

const home = { position: [3.7, -6.2, 4.4], up: [0, 0, 1], fov: 38 }

// The site's own choice (data-theme on the root element) wins; without one the system setting decides.
const darkQuery = matchMedia("(prefers-color-scheme: dark)")
function readTheme() {
  const { theme, palette } = document.documentElement.dataset
  if (theme === "dark")
    return palette === "black" || palette === "catppuccin" ? palette : "dark"
  if (theme === "light") return "light"
  return darkQuery.matches ? "dark" : "light"
}
let theme = readTheme()
applyTheme(theme)
const listeners = new Set()
function updateTheme() {
  const next = readTheme()
  if (next === theme) return
  theme = next
  applyTheme(theme)
  listeners.forEach((listener) => listener())
}
new MutationObserver(updateTheme).observe(document.documentElement, {
  attributes: true,
  attributeFilter: ["data-theme", "data-palette"],
})
darkQuery.addEventListener("change", updateTheme)
function subscribe(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}
const currentTheme = () => theme

function Orbit({ orbit, eye }) {
  const { camera, gl, invalidate } = useThree()
  useEffect(() => {
    const controller = new OrbitControls(camera, gl.domElement)
    controller.enablePan = false
    // Leave the wheel to the document when scrolling through a lecture.
    controller.enableZoom = false
    controller.addEventListener("change", invalidate)
    // Visiting the theme picker can scroll this slide out of view and
    // release its WebGL context. Keep the last angle across that remount.
    if (eye.current) {
      camera.position.fromArray(eye.current)
      controller.update()
    }
    orbit.current = controller
    return () => {
      eye.current = camera.position.toArray()
      controller.removeEventListener("change", invalidate)
      controller.dispose()
      orbit.current = null
    }
  }, [camera, gl, invalidate, orbit, eye])
  return null
}

function Notice({ children }) {
  return (
    <p role="status" style={{ margin: "0 16px", textAlign: "center" }}>
      {children}
    </p>
  )
}
const noWebGL =
  "이 브라우저는 WebGL 2를 쓸 수 없어 3D 그림을 그리지 못합니다. 아래의 값과 설명은 그대로 읽을 수 있습니다."

// three.js needs WebGL 2. Without it every canvas would fail and log errors, so probe once, when
// the first figure comes into view, and show a sentence instead.
let drawable
function canDraw() {
  if (drawable === undefined) {
    try {
      const context = document.createElement("canvas").getContext("webgl2")
      drawable = !!context
      context?.getExtension("WEBGL_lose_context")?.loseContext()
    } catch {
      drawable = false
    }
  }
  return drawable
}

class GraphicsBoundary extends React.Component {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    if (this.state.failed)
      return (
        <Notice>
          3D 화면을 열 수 없습니다. 아래의 값과 설명은 그대로 읽을 수 있습니다.
        </Notice>
      )
    return this.props.children
  }
}

function shown(control, value) {
  return control.options ? control.options[value] : value + (control.unit ?? "")
}

function Figure({ scene, title }) {
  const { controls: fields, evaluate } = scenes[scene]
  const defaults = () =>
    Object.fromEntries(fields.map((control) => [control.key, control.initial]))
  const [values, setValues] = useState(defaults)
  const themeName = useSyncExternalStore(subscribe, currentTheme)
  const { text, model } = evaluate(values)
  const [visible, setVisible] = useState(false)
  const orbit = useRef(null)
  const eye = useRef(null)
  const viewport = useRef(null)

  // Keep the values and view angle but release the WebGL context when a slide leaves view.
  useEffect(() => {
    // One call can carry several entries, oldest first: the last one says how things stand now.
    const observer = new IntersectionObserver(
      (entries) => setVisible(entries[entries.length - 1].isIntersecting),
      {
        rootMargin: "100px 0px",
      }
    )
    observer.observe(viewport.current)
    return () => observer.disconnect()
  }, [])

  // Turn the camera about the target like a drag does: left and right about the vertical
  // z axis, up and down towards the poles. three 0.182 keeps rotateLeft() private.
  function rotate(event) {
    const step = Math.PI / 18
    const turn = {
      ArrowLeft: [step, 0],
      ArrowRight: [-step, 0],
      ArrowUp: [0, -step],
      ArrowDown: [0, step],
    }
    const controller = orbit.current
    if (!controller || !turn[event.key]) return
    event.preventDefault()
    const [azimuth, polar] = turn[event.key]
    const { object: camera, target } = controller
    const offset = camera.position.clone().sub(target)
    const radius = offset.length()
    const theta = Math.atan2(offset.y, offset.x) + azimuth
    const phi = Math.min(
      Math.PI - 0.05,
      Math.max(0.05, Math.acos(offset.z / radius) + polar)
    )
    camera.position.set(
      target.x + radius * Math.sin(phi) * Math.cos(theta),
      target.y + radius * Math.sin(phi) * Math.sin(theta),
      target.z + radius * Math.cos(phi)
    )
    controller.update()
  }

  return (
    <>
      <div
        className="fig-stage"
        ref={viewport}
        tabIndex={0}
        role="group"
        style={{ background: paper, color: ink }}
        aria-label={title + ". 드래그하거나 방향키를 눌러 회전합니다."}
        onKeyDown={rotate}
      >
        <GraphicsBoundary>
          {visible && !canDraw() && <Notice>{noWebGL}</Notice>}
          {visible && canDraw() && (
            <Canvas
              camera={home}
              dpr={[1.5, 2]}
              frameloop="demand"
              fallback={<Notice>{noWebGL}</Notice>}
            >
              <color key={themeName} attach="background" args={[paper]} />
              <hemisphereLight
                intensity={1.65}
                color="#fff"
                groundColor={ground}
              />
              <directionalLight position={[4, -3, 7]} intensity={2.1} />
              <directionalLight position={[-3, 1, 2]} intensity={0.85} />
              <Orbit orbit={orbit} eye={eye} />
              {model}
            </Canvas>
          )}
        </GraphicsBoundary>
      </div>
      <div className="fig-actions">
        <span>드래그 · 방향키로 회전</span>
        <button
          type="button"
          onClick={() => {
            setValues(defaults())
            eye.current = null
            orbit.current?.reset()
          }}
        >
          초기화
        </button>
      </div>
      {fields.map((control) => (
        <label key={control.key} className="fig-field">
          <span>{control.label}</span>
          <input
            type="range"
            min={control.min}
            max={control.max}
            step={control.step}
            value={values[control.key]}
            aria-label={control.label}
            aria-valuetext={shown(control, values[control.key])}
            onChange={(event) =>
              setValues({
                ...values,
                [control.key]: event.target.valueAsNumber,
              })
            }
          />
          <output>{shown(control, values[control.key])}</output>
        </label>
      ))}
      <p className="fig-readout">{text}</p>
    </>
  )
}

for (const container of document.querySelectorAll(".fig-interactive")) {
  const { scene } = container.dataset
  const title =
    container.closest("figure")?.querySelector("h3")?.textContent ?? "3D 그림"
  if (!scenes[scene]) {
    container.textContent = "이 3D 그림을 찾을 수 없습니다."
    continue
  }
  createRoot(container).render(<Figure scene={scene} title={title} />)
}
