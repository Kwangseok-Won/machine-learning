// Run node app_tools/experiments/generate.mjs from self-study after changing
// one of the lessons. Only the plotted numbers go into the client bundle.
import { readFileSync, writeFileSync } from "node:fs"
import { runInNewContext } from "node:vm"
import tracking from "../../roadmap/widgets/path-tracking/widget.js"

const read = (path) =>
  readFileSync(new URL("../../" + path, import.meta.url), "utf8")

// Like each chapter's test_widgets.js, load just the model without the DOM.
function model(chapter) {
  const window = {}
  runInNewContext(read(`robotics/ch${chapter}/page/widgets.js`), { window })
  return window[`Ch${chapter}Models`]
}

function kalmanSamples() {
  const { qRun } = model(8)
  const z = JSON.parse(read("robotics/lab/data/rng.json")).seeds[0]
  const noise = 0.02
  const run = (q) => qRun(z, q, noise ** 2, noise)
  const { truth, meas } = run(0)
  const runs = [0, 1e-6, 1e-5, 1e-4, 1e-3].map((q) => {
    const { est, catchUp, jitterMm, K } = run(q)
    return { q, est, catchUp, jitterMm, K }
  })
  return { noise, truth, meas, runs }
}

function pidSamples() {
  const { simulate, PLANT } = model(12)
  const { targetDeg, torqueLimit } = PLANT
  const parameters = { ki: 30, kd: 3, duration: 2, period: 0.01 }
  const runs = [30, 60, 100].map((kp) => {
    const { log } = simulate({ ...parameters, kp })
    const angle = log.angle.map((rad) => (rad * 180) / Math.PI)
    return { kp, angle, request: log.request }
  })
  return { ...parameters, targetDeg, torqueLimit, runs }
}

function trackingSamples() {
  const { START, VALUES, run } = tracking
  const distances = VALUES.pursuit
  const speeds = [0.4, 0.8, 1].map((speed) => {
    const runs = distances.map((d) => run("pursuit", d, speed, START.lag))
    return {
      speed,
      reached: runs.map((r) => r.how === "end"),
      most: runs.map((r) => r.most),
      mean: runs.map((r) => r.mean),
    }
  })
  return { lag: START.lag, distances, speeds }
}

function daggerSamples() {
  const lesson = read("roadmap/lessons/ch18-sessions.md")
  const trials = Number(
    lesson.match(/DAgger는 회차마다 지난 정책을 (\d+)번/)[1]
  )
  const table = lesson.slice(lesson.indexOf("| 회차 |")).split(/\r?\n/)
  const numbers = (row) => row.split("|").slice(2, -1).map(Number)
  return {
    trials,
    rounds: numbers(table[0]),
    course: numbers(table[2]),
    replay: numbers(table[3]),
  }
}

export function samples() {
  const data = {
    kalman: kalmanSamples(),
    pid: pidSamples(),
    tracking: trackingSamples(),
    dagger: daggerSamples(),
  }
  const round = (_, value) =>
    typeof value === "number" ? Number(value.toFixed(7)) : value
  // Keep each series on one line for review.
  return JSON.stringify(data, round, 2).replace(/\[[^\[\]{}]+\]/g, (row) =>
    JSON.stringify(JSON.parse(row))
  )
}

if (import.meta.main)
  writeFileSync(new URL("samples.json", import.meta.url), samples() + "\n")
