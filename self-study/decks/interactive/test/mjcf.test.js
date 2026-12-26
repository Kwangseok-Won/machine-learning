import assert from "node:assert/strict"
import test from "node:test"
import { CompletionContext } from "@codemirror/autocomplete"
import { EditorState } from "@codemirror/state"
import { xmlLanguage } from "@codemirror/lang-xml"
import schemas from "../../../mjcf/schema.json" with { type: "json" }
import { completeModel, diagnoseModel } from "../model_xml.js"

const state = (doc) => EditorState.create({ doc, extensions: [xmlLanguage] })
function options(prefix, schema = schemas.class) {
  const context = new CompletionContext(state(prefix), prefix.length, true)
  return completeModel(schema, context).options.map((o) => o.label)
}
const issues = (doc, schema = schemas.class) =>
  diagnoseModel(schema, state(doc))

test("suggestions keep the parent type for a shared XML name", () => {
  const body = options("<mujoco><worldbody><body><body><joint ")
  const equality = options("<mujoco><equality><joint ")
  assert.ok(body.includes("axis") && !body.includes("joint1"))
  assert.ok(equality.includes("joint1") && !equality.includes("axis"))
  assert.deepEqual(options("<mu"), ["mujoco"])
  assert.ok(options('<mujoco><worldbody><geom type="s').includes('"sphere"'))
  assert.ok(!options("<mujoco><worldbody><").includes("joint"))
})

test("completions and diagnostics follow the runtime's XSD", () => {
  const prefix = "<mujoco><worldbody><geom "
  const doc =
    prefix + 'type="sphere" size=".1" castshadow="false"/></worldbody></mujoco>'
  assert.ok(!options(prefix).includes("castshadow"))
  assert.ok(options(prefix, schemas.team).includes("castshadow"))
  const [issue] = issues(doc)
  assert.equal(doc.slice(issue.from, issue.to), "castshadow")
  assert.deepEqual(issues(doc, schemas.team), [])
})

test("keywords, numbers, field counts, required attributes and XML errors", () => {
  for (const fragment of [
    '<geom type="cube"/>',
    '<geom pos="0 1"/>',
    '<geom pos="1 2 wrong"/>',
    '<geom size=".1 .2 .3 .4"/>',
    '<geom group="0.1"/>',
    '<geom pos="1 2 3" pos="3 2 1"/>',
    "<body></geom>",
    "<body>",
    "<joint/>",
    "<include/>",
    "<constructor/>",
  ]) {
    assert.ok(
      issues("<mujoco><worldbody>" + fragment + "</worldbody></mujoco>").length,
      fragment
    )
  }
  const valid =
    '<mujoco xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="mjcf.xsd"><worldbody><geom pos="0 1E-3 -.1" size=".1"/></worldbody></mujoco>'
  assert.deepEqual(issues(valid), [])
  assert.equal(
    issues("<mujoco><worldbody><unknown/><body/></worldbody></mujoco>").length,
    1
  )
})
