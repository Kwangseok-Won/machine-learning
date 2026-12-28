// The urdfdom 6.0 XSD combines several file formats. The parser selects
// features from <robot version="..."> and defaults to URDF 1.0.
import source from "../../urdf/schema.json" with { type: "json" }

const versions = ["1.0", "1.1", "1.2"]
const formats = new Map()
const bounded = new Set(["revolute", "prismatic"])
const extendedLimits = ["acceleration", "deceleration", "jerk"]

export function urdfSchema(version = "1.0") {
  if (!versions.includes(version)) version = "1.0"
  if (formats.has(version)) return formats.get(version)
  const schema = structuredClone(source)
  schema.version = version
  schema.root = "robot"
  const rules = schema.elements
  rules.robot.attrs.version = { values: versions }
  // urdfdom requires these even where the XSD supplies defaults.
  rules.inertial.requiredChildren = ["mass", "inertia"]
  rules.mass.required = ["value"]
  rules.inertia.required = Object.keys(rules.inertia.attrs)
  rules.box.required = ["size"]
  rules.material.required = ["name"]
  // These vectors are plain strings in the XSD.
  for (const rule of Object.values(rules)) {
    for (const key of ["xyz", "rpy", "size", "scale", "rgba", "quat_xyzw"]) {
      if (rule.attrs[key] === "xs:string") {
        const length = key === "rgba" || key === "quat_xyzw" ? 4 : 3
        rule.attrs[key] = { list: "xs:double", length }
      }
    }
  }
  if (version === "1.0") {
    rules.pose.since = { quat_xyzw: "1.1" }
    rules.geometry.since = { capsule: "1.1" }
    delete rules.pose.attrs.quat_xyzw
    delete rules.geometry.children.capsule
    rules.geometry.requiredChoice = Object.keys(rules.geometry.children)
  }
  if (version !== "1.2") {
    rules.limit.since = Object.fromEntries(
      extendedLimits.map((key) => [key, "1.2"])
    )
    for (const key of extendedLimits) delete rules.limit.attrs[key]
    rules.limit.required = ["effort", "velocity"]
  }
  formats.set(version, schema)
  return schema
}

export function checkUrdfElement(element, version, report) {
  const { entry, name, tag, attrs, children } = element
  const names = new Set()
  for (const child of children) {
    if (names.has(child.name) && entry.singleChildren?.includes(child.name))
      report(
        child.tag,
        "<" + child.name + "> 요소는 한 번만 사용할 수 있습니다."
      )
    names.add(child.name)
  }
  for (const key of entry.requiredChildren ?? [])
    if (!names.has(key)) report(tag, "<" + key + "> 요소가 필요합니다.")
  const choice = entry.requiredChoice ?? entry.optionalChoice
  if (choice) {
    const options = children.filter((child) => choice.includes(child.name))
    if (!options.length && entry.requiredChoice)
      report(tag, "다음 중 하나를 선택하세요. " + choice.join(", "))
    if (options.length > 1)
      report(options[1].tag, "다음 중 하나만 선택하세요. " + choice.join(", "))
  }
  if (attrs.rpy && attrs.quat_xyzw)
    report(attrs.quat_xyzw.node, "rpy와 quat_xyzw 중 하나만 사용하세요.")
  if (name === "joint" && bounded.has(attrs.type?.value)) {
    const limit = children.find((child) => child.name === "limit")
    if (!limit)
      report(tag, attrs.type.value + " 관절에는 <limit> 요소가 필요합니다.")
    else if (version === "1.2" && !(limit.attrs.lower && limit.attrs.upper))
      report(limit.tag, "URDF 1.2에서는 lower와 upper가 모두 필요합니다.")
  }
  if (
    version === "1.2" &&
    ["box", "sphere", "cylinder", "capsule"].includes(name)
  ) {
    for (const key of ["size", "radius", "length"]) {
      const attr = attrs[key]
      if (
        attr &&
        !attr.value
          .trim()
          .split(/\s+/)
          .every((x) => Number.isFinite(Number(x)) && Number(x) > 0)
      )
        report(attr.node, key + " 값은 0보다 큰 유한한 수여야 합니다.")
    }
  }
  if (name === "limit" && version === "1.2") {
    if (Number(attrs.upper?.value) < Number(attrs.lower?.value))
      report(attrs.upper.node, "upper는 lower 이상이어야 합니다.")
    for (const key of ["effort", "velocity", ...extendedLimits])
      if (Number(attrs[key]?.value) < 0)
        report(attrs[key].node, key + " 값은 0 이상이어야 합니다.")
  }
}

// Check references only after reading every link. A joint can precede either
// of its links. Nested <transmission><joint> elements are not tree edges.
export function checkUrdfTree(robot, report) {
  const links = new Map()
  const joints = new Map()
  for (const child of robot.children) {
    const { name, attrs } = child
    if (name !== "link" && name !== "joint") continue
    const index = name === "link" ? links : joints
    const id = attrs.name.value
    if (index.has(id))
      report(attrs.name.node, "<" + name + "> 이름이 중복됩니다. " + id)
    else index.set(id, child)
  }
  if (!links.size) return report(robot.tag, "<link> 요소가 필요합니다.")

  const parents = new Map()
  for (const joint of joints.values()) {
    const parent = joint.children.find((c) => c.name === "parent").attrs.link
    const child = joint.children.find((c) => c.name === "child").attrs.link
    for (const ref of [parent, child]) {
      if (!links.has(ref.value))
        return report(ref.node, "정의되지 않은 링크입니다. " + ref.value)
    }
    if (parents.has(child.value))
      return report(
        child.node,
        "한 링크에 부모 관절을 두 개 지정할 수 없습니다."
      )
    parents.set(child.value, parent.value)
  }
  const roots = [...links.keys()].filter((key) => !parents.has(key))
  if (roots.length > 1)
    return report(
      links.get(roots[1]).attrs.name.node,
      "루트 링크는 하나여야 합니다. 연결을 확인하세요. " + roots.join(", ")
    )

  // A disconnected cycle can exist even with a single root. Visit each
  // parent chain once, without recursing on user-supplied XML.
  const done = new Set(roots)
  for (let key of links.keys()) {
    const path = new Set()
    while (!done.has(key)) {
      if (path.has(key))
        return report(
          links.get(key).attrs.name.node,
          "링크 연결에 순환이 있습니다. " + key
        )
      path.add(key)
      key = parents.get(key)
    }
    for (const id of path) done.add(id)
  }
}
