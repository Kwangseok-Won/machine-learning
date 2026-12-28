// Checks the readout of every slide figure against the numbers of the slides and of
// the class runs, as the review of 2026-12-15 (codex/review-figures.md) found them.
// esbuild bundles Scenes.jsx for Node in memory, so nothing is written; the scenes
// only build React elements here, nothing is rendered.
//
//   node test/scenes.test.js      (pnpm test runs it through Turborepo)
//
// It exits with 1 on a failure; the last line of a passing run is "OK: <n> checks".
import { build } from "esbuild"
import { Color } from "three"
import { fileURLToPath } from "node:url"

const bundle = await build({
  stdin: {
    contents:
      'export { scenes } from "./Scenes.jsx"; export * as figure from "./Geometry.jsx"',
    resolveDir: fileURLToPath(new URL("../", import.meta.url)),
  },
  bundle: true,
  format: "esm",
  platform: "node",
  write: false,
  logLevel: "error",
})
const code = bundle.outputFiles[0].text
const { scenes, figure } = await import(
  "data:text/javascript;base64," + Buffer.from(code).toString("base64")
)

// A readout is a string, or React elements whose formulas carry their plain form.
function plain(node) {
  if (node === null || node === undefined || typeof node === "boolean")
    return ""
  if (typeof node === "string" || typeof node === "number") return String(node)
  if (Array.isArray(node)) return node.map(plain).join("")
  if (node.props?.tex !== undefined) return node.props.text
  return plain(node.props?.children)
}

let failures = 0
let checks = 0

// three converts these sRGB values to linear components for the renderer.
// Check what the unlit overlays and the outlines of label sprites will show.
function luminance(color) {
  const { r, g, b } = new Color(color)
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
for (const theme of ["dark", "black", "catppuccin", "light"]) {
  figure.applyTheme(theme)
  const check = (part, color, minimum) => {
    const a = luminance(figure.paper)
    const b = luminance(color)
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
    checks++
    if (!(ratio >= minimum)) {
      failures++
      console.log("FAIL contrast", theme, part, color, ratio)
    }
  }
  check("text", figure.ink, 4.5)
  check("grid major", figure.gridMajor, 3)
  check("grid minor", figure.gridMinor, 1.5)
  for (const name of ["red", "green", "blue", "teal", "amber", "muted"]) {
    check(name, figure[name], 3)
    check(name + " label", figure.readable(figure[name]), 4.5)
  }
}

function text(name, values = {}) {
  const scene = scenes[name]
  if (!scene) throw new Error("no scene " + name)
  const defaults = Object.fromEntries(
    scene.controls.map((control) => [control.key, control.initial])
  )
  const result = scene.evaluate({ ...defaults, ...values })
  if (!result.model) throw new Error("no model for " + name)
  return plain(result.text)
}

function expect(name, values, ...parts) {
  const readout = text(name, values)
  for (const part of parts) {
    checks++
    if (!readout.includes(part)) {
      failures++
      console.log(
        "FAIL",
        name,
        JSON.stringify(values),
        "missing",
        JSON.stringify(part),
        "\n   in:",
        readout
      )
    }
  }
}

expect("arm", {}, "(0.424, 0.490)")
expect(
  "armUrdf",
  {},
  "(0.424, 0.490, 0.050)",
  "upper_arm 30.0°",
  "forearm과 tip 75.0°"
)
expect("table", {}, "(0.260, 0.400, 0.450)")
expect("table", { q1: 0, q2: 0 }, "(0.550, 0.000, 0.450)")
expect(
  "ellipse",
  { q1: 0, q2: 90 },
  "행렬식 0.12000",
  "특이값 0.53890, 0.22267",
  "조건수 2.4"
)
expect(
  "ellipse",
  { q1: 0, q2: 45 },
  "0.08485",
  "0.70368, 0.12058",
  "조건수 5.8"
)
expect(
  "ellipse",
  { q1: 0, q2: 10 },
  "0.02084",
  "0.75868, 0.02747",
  "조건수 27.6"
)
expect(
  "ellipse",
  { q1: 0, q2: 1 },
  "0.00209",
  "0.76155, 0.00275",
  "조건수 276.9"
)
expect("ellipse", { q1: 0, q2: 0 }, "0.00000", "0.76158, 0.00000", "∞")
expect("ellipse", { q1: 60, q2: 100 }, "특이값")
expect(
  "arm6",
  {},
  "손끝 (0.478, 0.276, 0.248)",
  "(link3 원점) (0.184, 0.106, 0.412)",
  "(0.433, 0.250, -0.866)"
)
expect(
  "arm6",
  { q1: -20, q2: 30, q3: 70, q4: 0, q5: 60, q6: 0 },
  "손끝 (0.451, -0.164, 0.314)"
)
expect(
  "arm6",
  { q1: 0, q2: 0, q3: 0, q4: 0, q5: 0, q6: 0 },
  "손끝 (0.000, 0.000, 0.900)"
)
const rows = [
  "(0.00, 0.00, 0.00)",
  "(0.00, 0.00, 131.22)",
  "(0.00, 0.00, 241.62)",
  "(0.00, 0.00, 337.62)",
  "(0.00, -63.40, 337.62)",
  "(0.00, -63.40, 412.67)",
  "(45.60, -63.40, 412.67)",
]
rows.forEach((row, i) => expect("dh", { row: i }, row))
expect("dh", { row: 6, shoulder: -90 }, "281.45")
expect("dhConvention", { convention: 0 }, "(45.60, -63.40, 412.67)")
expect(
  "dhConvention",
  { convention: 1 },
  "(-173.80, -131.22, -24.65)",
  "받침보다 아래"
)
expect(
  "trace",
  { step: 0, radius: 0.08 },
  "어깨 64.8°",
  "팔꿈치 73.8°",
  "팔꿈치 최대 134.3°",
  "닿지 않는 점 0개"
)
expect("trace", { step: 36, radius: 0.08 }, "팔꿈치 134.3°")
expect("trace", { radius: 0.15 }, "팔꿈치 최대 154.5°", "닿지 않는 점 0개")
expect("trace", { step: 36, radius: 0.15 }, "(한계 149° 넘음)")
expect(
  "trace",
  { radius: 0.18 },
  "어깨 최대 97.5°",
  "팔꿈치 최대 161.6°",
  "닿지 않는 점 16개 (최대 23.1 mm)"
)
expect("trace", { step: 0, radius: 0.18 }, "닿지 않음")
expect("frames", {}, "로봇 (1.000, -0.500, 0)", "카메라 (0.500, -0.017, 1.029)")
expect(
  "axis",
  {},
  "회전 벡터 (1.209, 1.209, 1.209) rad, 길이 120.0°",
  "x축 → (0, 1.000, 0)",
  "(0.5000, 0.5000, 0.5000, 0.5000)"
)
expect("quat", {}, "x축 → (0, 1.000, 0)", "(0.7071, 0.0000, 0.0000, 0.7071)")
expect("slerp", { step: 10 }, "지금까지: 256.6°, 133.6°")
const eulerSteps = []
const slerpSteps = []
for (let step = 1; step <= 10; step++) {
  const found = text("slerp", { step }).match(
    /오일러 섞기 ([\d.]+)°, slerp ([\d.]+)°/
  )
  eulerSteps.push(Number(found[1]))
  slerpSteps.push(Number(found[2]))
}
checks++
if (Math.min(...eulerSteps) !== 22.1 || Math.max(...eulerSteps) !== 28.5) {
  failures++
  console.log("FAIL euler step range", eulerSteps.join(" "))
}
checks++
if (slerpSteps.some((value) => value !== 13.4)) {
  failures++
  console.log("FAIL slerp steps", slerpSteps.join(" "))
}
expect("fall", { time: 0.2 }, "중심 높이 0.802 m", "= 0.804 m")
expect("fall", { time: 0.6 }, "중심 높이 0.100 m", "바닥에 닿음")
expect("ball", { time: 0.3 }, "중심 높이 0.556 m")
expect(
  "sag",
  {},
  "관절만: 어깨 -28.65°, 팔꿈치 -35.41°",
  "관절과 액추에이터: 어깨 -2.92°, 팔꿈치 -1.63°"
)
expect("servo", {}, "눈금 2388 → 29.971°", "4.39°", "19.2 mm")
expect("servo", { bias: 1 }, "0.09°", "0.4 mm")
expect("servo", { bias: 10 }, "0.88°", "3.8 mm")
expect("servo", { ticks: 1023 }, "-90.000°")
expect("servo", { ticks: 3071 }, "90.000°")
expect("encoder", {}, "한 바퀴 4,096칸, 한 칸 0.088°", "한 칸 0.77 mm")
expect("encoder", { bits: 1 }, "16,384칸", "0.022°")
expect("encoder", { bits: 2 }, "131,072칸", "9.9″")
expect(
  "imu",
  {},
  "받은 바이트 0b 1d 15 8f 3b 3a",
  "(0.1736, 0.3369, 0.9254)",
  "롤 20.00°, 피치 -10.00°"
)
expect("tilt", { pitch: 17 }, "x -2.87", "z 9.38")
expect("drift", {}, "0.010 °/s × 3600 s = 36.0° 틀어짐")
expect("feedback", {}, "열린 고리 (1.716, 1.084)", "닫힌 고리 (2, 0.997)")
expect("feedback", { slip: 0, step: 45 }, "미끄러짐 0 ")
expect(
  "avoid",
  {},
  "1 목표만 충돌, 표면과 가장 가까울 때 -0.232 m, 목표까지 0.000 m",
  "2 밀려나기 못 감, 표면과 가장 가까울 때 +0.200 m, 목표까지 1.568 m",
  "3 밀려나며 옆으로 도착, 표면과 가장 가까울 때 +0.229 m, 목표까지 0.000 m"
)
expect(
  "order",
  {},
  "URDF rpy (Rz·Ry·Rx): x축 → (0, 1, 0), z축 → (1, 0, 0)",
  "MuJoCo euler (Rx·Ry·Rz): x축 → (0, 0, 1), z축 → (0, -1, 0)"
)
expect(
  "orderFirst",
  {},
  "x 먼저, z 나중 (Rz·Rx): x축 → (0, 1, 0)",
  "z 먼저, x 나중 (Rx·Rz): x축 → (0, 0, 1)"
)
expect("jointTypes", { angle: 0, distance: 0 }, "손끝 (0.3, 0, 0)")
expect(
  "jointTypes",
  { angle: 45, distance: 0.1 },
  "손끝 (0.212, 0.212, 0)",
  "손끝 (0.3, 0, 0.1)"
)
expect(
  "jointTypes",
  { angle: 90, distance: 0.2 },
  "손끝 (0, 0.3, 0)",
  "손끝 (0.3, 0, 0.2)"
)
expect(
  "dof",
  {},
  "qpos[0] 문 0.524 rad",
  "(0.966, 0, 0, 0.259)",
  "nq 13, nv 11"
)
expect("path", {}, "어깨 46.0~83.7°", "팔꿈치 -128.4~-74.0°")
expect(
  "reach",
  {},
  "의사역행렬 202.7 rad/s",
  "DLS λ = 0.05 1.3 rad/s",
  "76.1 mm, 13.4 mm"
)
expect("shapes", { shape: 3 }, "0.662 kg")
expect("bounce", { frame: 18 }, "0.600 s", "여섯 장")
expect("collision", { angle: 12.1 }, "충돌 모델만 닿음", "4.45 mm")
expect("collision", { angle: 12.9 }, "두 모델 모두 닿음")
expect("collision", { angle: 11.9 }, "닿기 전")
expect("inertia", {}, "0.00010", "0.00672", "67배")
expect("inertia", { length: 0.8 }, "0.02672")
expect("tf", { time: 1.25 }, "(0.462, 0.191)")
expect("tf", { time: 1.5 }, "(0.354, 0.354)", "(0.25, 0.25)")
expect("tf", { time: 1.75 }, "(0.191, 0.462)")
expect("tf", { time: 2.5 }, "외삽 오류")
expect("tf", { time: 0.5 }, "외삽 오류")
expect("payload", {}, "0.687")
expect("holding", {}, "0.855")
expect("wheel", {}, "보이는 표지 2개")
expect("camera", {}, "(-1.158, -1.158, 1.247)")
expect("door", {}, "(1.631, 0.307, 1)")

// The formulas of the readouts go to MathJax as TeX (Formula.jsx); their plain
// form is what the checks above read.
function formulas(node, found = []) {
  if (Array.isArray(node)) node.forEach((child) => formulas(child, found))
  else if (node?.props?.tex !== undefined) found.push(node.props)
  else if (node?.props) formulas(node.props.children, found)
  return found
}
const typeset = [
  ["fall", {}, ["\\max\\left(1 - \\tfrac{1}{2} g t^{2},\\ 0.1\\right)"]],
  ["ball", {}, ["\\max\\left(1 - \\tfrac{1}{2} g t^{2},\\ 0.1\\right)"]],
  [
    "inertia",
    {},
    [
      "\\texttt{ixx} = \\tfrac{1}{2} m r^{2}",
      "\\texttt{iyy} = \\texttt{izz} = \\tfrac{1}{12} m \\left(3 r^{2} + L^{2}\\right)",
    ],
  ],
  [
    "dhConvention",
    { convention: 0 },
    ["R_z(\\theta) \\cdot T_z(d) \\cdot T_x(a) \\cdot R_x(\\alpha)"],
  ],
  [
    "dhConvention",
    { convention: 1 },
    ["R_x(\\alpha) \\cdot T_x(a) \\cdot R_z(\\theta) \\cdot T_z(d)"],
  ],
  ["order", {}, ["R_z \\cdot R_y \\cdot R_x", "R_x \\cdot R_y \\cdot R_z"]],
  ["orderFirst", {}, ["R_z \\cdot R_x", "R_x \\cdot R_z"]],
]
for (const [name, values, expected] of typeset) {
  checks++
  const scene = scenes[name]
  const defaults = Object.fromEntries(
    scene.controls.map((control) => [control.key, control.initial])
  )
  const found = formulas(scene.evaluate({ ...defaults, ...values }).text)
  const tex = found.map((props) => props.tex)
  if (
    JSON.stringify(tex) !== JSON.stringify(expected) ||
    found.some((props) => !props.text)
  ) {
    failures++
    console.log("FAIL formulas", name, JSON.stringify(tex))
  }
}

// Every scene evaluates at its initial values and prints no broken number.
for (const name of Object.keys(scenes)) {
  checks++
  const readout = text(name)
  if (/NaN|undefined|Infinity/.test(readout)) {
    failures++
    console.log("FAIL bad number", name, readout)
  }
}

console.log("scenes:", Object.keys(scenes).length)
console.log(
  failures ? `FAILED ${failures} of ${checks}` : `OK: ${checks} checks`
)
process.exit(failures ? 1 : 0)
