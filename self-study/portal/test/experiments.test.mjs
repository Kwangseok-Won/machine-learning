import assert from "node:assert/strict"
import { test } from "node:test"
import { readFileSync } from "node:fs"
import { samples } from "../../app_tools/experiments/generate.mjs"
import data from "../../app_tools/experiments/samples.json" with { type: "json" }

test("regenerated chart samples agree with the course sources", () => {
  assert.deepEqual(
    JSON.parse(samples()),
    data,
    "Run node app_tools/experiments/generate.mjs in self-study"
  )
})

test("Kalman estimates follow b09_q_effect with the same 200 measurements", () => {
  const { runs, truth, meas } = data.kalman
  assert.equal(meas.length, 200)
  assert.deepEqual(truth.slice(99, 101), [1, 0.8])
  assert.deepEqual(
    runs.map((r) => [r.q, r.catchUp, r.jitterMm?.toFixed(1), r.K.toFixed(3)]),
    [
      [0, null, undefined, "0.005"],
      [1e-6, 56, "2.4", "0.049"],
      [1e-5, 24, "4.6", "0.146"],
      [1e-4, 6, "8.9", "0.390"],
      [1e-3, 3, "14.5", "0.766"],
    ]
  )
  for (const { est, catchUp } of runs) {
    assert.equal(est.length, truth.length)
    const first = est.slice(100).findIndex((x) => Math.abs(x - 0.8) < 0.01)
    assert.equal(first === -1 ? null : first + 1, catchUp)
  }
})

test("PID response matches the MuJoCo trace before testing larger gains", () => {
  const { period, runs, torqueLimit } = data.pid
  const expected = JSON.parse(
    readFileSync(
      new URL("../../robotics/ch12/page/step_expected.json", import.meta.url),
      "utf8"
    )
  )
  const baseline = expected.named.find((example) =>
    example.name.startsWith("b02 ")
  )
  assert.equal(torqueLimit, expected.plant.torque_limit)
  assert.equal(period, baseline.period)
  assert.equal(runs[0].angle.length, baseline.samples)
  for (const [i, radians] of baseline.angles.entries()) {
    assert.ok(Math.abs(runs[0].angle[i] - (radians * 180) / Math.PI) < 1e-6)
  }
  assert.deepEqual(
    runs.map((r) => [
      r.kp,
      r.request.filter((x) => Math.abs(x) > torqueLimit).length,
    ]),
    [
      [30, 0],
      [60, 3],
      [100, 6],
    ]
  )
})

test("pure pursuit reproduces lab22b_fast_pursuit and marks missed endpoints", () => {
  const { distances, speeds } = data.tracking
  const runs = [0.3, 0.6, 1.2].map((d) => distances.indexOf(d))
  const errors = speeds
    .slice(0, 2)
    .map((s) => runs.map((i) => [s.mean[i].toFixed(3), s.most[i].toFixed(3)]))
  assert.deepEqual(errors, [
    [
      ["0.016", "0.061"],
      ["0.052", "0.155"],
      ["0.137", "0.500"],
    ],
    [
      ["0.028", "0.196"],
      ["0.039", "0.119"],
      ["0.131", "0.458"],
    ],
  ])
  assert.deepEqual(
    speeds.map((s) => s.reached[0]),
    [true, false, false]
  )
})

test("chapter 18 reports the five data collection rounds separately from final evaluation", () => {
  assert.deepEqual(data.dagger, {
    trials: 25,
    rounds: [1, 2, 3, 4, 5],
    course: [0, 25, 17, 25, 25],
    replay: [1, 19, 23, 25, 25],
  })
})
