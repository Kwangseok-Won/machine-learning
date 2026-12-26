import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import test from "node:test"
import { CompletionContext } from "@codemirror/autocomplete"
import { EditorState } from "@codemirror/state"
import { xmlLanguage } from "@codemirror/lang-xml"
import { completeModel, diagnoseModel } from "../model_xml.js"
import { urdfSchema } from "../urdf.js"

const initial = urdfSchema()
const state = (doc) => EditorState.create({ doc, extensions: [xmlLanguage] })
function options(prefix) {
  const context = new CompletionContext(state(prefix), prefix.length, true)
  return completeModel(initial, context).options.map((o) => o.label)
}
const issues = (doc) => diagnoseModel(initial, state(doc))
const robot = (xml, version) =>
  '<robot name="arm"' +
  (version ? ' version="' + version + '"' : "") +
  ">" +
  xml +
  "</robot>"
const link = (name) => '<link name="' + name + '"/>'
const pair = link("a") + link("b")
const joint = (a, b, options = "", type = "fixed") =>
  '<joint name="' +
  a +
  b +
  '" type="' +
  type +
  '"><parent link="' +
  a +
  '"/><child link="' +
  b +
  '"/>' +
  options +
  "</joint>"
const shape = (body) =>
  '<link name="a"><visual><geometry>' + body + "</geometry></visual></link>"

test("URDF completions follow the current root version and link names", () => {
  const start = '<robot name="arm">'
  const v11 = '<robot name="arm" version="1.1">'
  const v12 = '<robot name="arm" version="1.2">'
  assert.deepEqual(options("<ro"), ["robot"])
  assert.deepEqual(options('<robot version="1'), ['"1.0"', '"1.1"', '"1.2"'])
  assert.ok(options(start + '<joint type="r').includes('"revolute"'))
  assert.ok(options(start + pair + '<joint><parent link="a').includes('"a"'))
  assert.ok(!options(start + "<transmission><joint ").includes("type"))
  const shapePrefix = "<link><visual><geometry><"
  assert.ok(!options(start + shapePrefix).includes("capsule"))
  assert.ok(options(v11 + shapePrefix).includes("capsule"))
  assert.ok(!options(start + "<joint><origin ").includes("quat_xyzw"))
  assert.ok(options(v11 + "<joint><origin ").includes("quat_xyzw"))
  for (const attr of ["acceleration", "deceleration", "jerk"]) {
    assert.ok(options(v12 + "<joint><limit ").includes(attr))
    assert.ok(!options(v11 + "<joint><limit ").includes(attr))
  }
})

test("URDF format gates and element counts do not depend on the last draft", () => {
  const capsule = shape('<capsule length="1" radius="0.1"/>')
  assert.deepEqual(issues(robot(capsule, "1.1")), [])
  assert.ok(issues(robot(capsule))[0].message.includes("1.1"))
  assert.ok(issues(robot(pair + joint("a", "b"), "1.3")).length)
  const limit = '<limit lower="-1" upper="1" acceleration="1"/>'
  const hinge = (opt, version) =>
    robot(pair + joint("a", "b", opt, "revolute"), version)
  assert.deepEqual(issues(hinge(limit, "1.2")), [])
  assert.ok(issues(hinge(limit, "1.1"))[0].message.includes("1.2"))
  assert.ok(issues(hinge('<limit lower="2" upper="1"/>', "1.2")).length)
  assert.deepEqual(issues(hinge('<limit lower="1" upper="1"/>', "1.2")), [])
  assert.ok(issues(hinge('<limit lower="0"/>', "1.2")).length)
  assert.ok(
    issues(hinge('<limit effort="-1" lower="0" upper="1"/>', "1.2")).length
  )
  assert.deepEqual(issues(hinge('<limit effort="1" velocity="1"/>')), [])
  for (const xml of [
    shape(""),
    shape("<box/>"),
    shape('<box size="1 2 0"/>'),
    shape('<sphere radius="NaN"/>'),
    shape('<capsule length="-1" radius=".1"/>'),
    '<link name="a"><inertial/></link>',
    '<link name="a"><inertial><mass/><inertia/></inertial></link>',
    shape('<sphere radius="0.2"/><box size="1 1 1"/>'),
    shape('<box size="1 two 3"/>'),
    shape("<sphere/>"),
    pair + joint("a", "b", '<parent link="a"/>'),
    pair + joint("a", "b", '<origin rpy="0 1 2" quat_xyzw="0 0 0 1"/>'),
    pair + joint("a", "b", '<axis xyz="1 2"/>'),
    pair + joint("a", "b", "", "hinge"),
    pair + '<joint name="q" type="fixed"><child link="b"/></joint>',
    link("a") + '<joint name="q" type="fixed"/>',
  ])
    assert.ok(issues(robot(xml, "1.2")).length, xml)
})

test("chapter 6 tree checks include each of the deliberate b04 mistakes", () => {
  const source = readFileSync(
    new URL("../../../robotics/en/06-urdf/two_link_arm.urdf", import.meta.url),
    "utf8"
  )
  assert.deepEqual(issues(source), [])
  assert.deepEqual(issues(robot(joint("a", "b") + pair)), [])
  assert.deepEqual(
    issues(
      robot(
        link("a") +
          '<transmission name="t" type="Simple"><joint name="j"/></transmission>'
      )
    ),
    []
  )
  for (const xml of [
    pair + joint("a", "b", "", "revolute"),
    pair + joint("a", "bb"),
    pair + link("c") + joint("a", "b"),
    pair + joint("a", "b") + joint("b", "a"),
    pair + link("c") + joint("a", "b") + joint("b", "a"),
    pair + link("c") + joint("a", "b") + joint("c", "b"),
    pair + joint("a", "b") + link("a"),
    pair + joint("a", "b") + joint("a", "b"),
  ])
    assert.ok(issues(robot(xml)).length, xml)
})

test("incomplete edits produce diagnostics without throwing", () => {
  const doc = robot(pair + joint("a", "b"))
  for (let i = 0; i < doc.length; i++)
    assert.ok(issues(doc.slice(0, i)).length, doc.slice(0, i))
})
