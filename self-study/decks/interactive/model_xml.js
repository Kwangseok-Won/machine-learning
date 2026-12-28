// Shared CodeMirror completion and linting for MJCF and URDF. CI also
// validates the complete models against the XSD and native parser.
import {
  xmlLanguage,
  autoCloseTags,
  completeFromSchema,
} from "@codemirror/lang-xml"
import { ensureSyntaxTree, syntaxTree } from "@codemirror/language"
import { linter } from "@codemirror/lint"
import schemas from "../../mjcf/schema.json" with { type: "json" }
import { urdfSchema, checkUrdfElement, checkUrdfTree } from "./urdf.js"

// Decide once from the original, before editing. An incomplete draft should
// still get suggestions. URDF can contain a nested <mujoco> extension.
export function modelSchema(original, page) {
  if (!/<(mujoco|robot)\b/.test(original) || original.includes("<!DOCTYPE"))
    return null
  const doc = new DOMParser().parseFromString(original, "application/xml")
  if (
    doc.querySelector("parsererror") ||
    /\.\.\.|\{[^}]*\}/.test(original.replace(/<!--[\s\S]*?-->/g, ""))
  )
    return null
  const root = doc.documentElement
  if (root.tagName === "mujoco")
    return page === "team" ? schemas.team : schemas.class
  // Only standalone robot descriptions. Xacro expressions and fragments
  // keep the regular XML editor. CI expands complete macro files separately.
  if (
    root.tagName === "robot" &&
    !root.namespaceURI &&
    !root.hasAttribute("xmlns:xacro") &&
    !original.includes("xacro:") &&
    !original.includes("$(arg ") &&
    root.querySelector(":scope > link")
  )
    return urdfSchema(root.getAttribute("version"))
  return null
}

function text(state, node) {
  return node ? state.sliceDoc(node.from, node.to) : ""
}

function field(map, key) {
  return Object.hasOwn(map, key) ? map[key] : undefined
}

function ruleFor(schema, type) {
  return typeof type === "string"
    ? (schema.types[type] ?? { base: type })
    : type
}

function attribute(state, element, name) {
  for (const attr of element?.firstChild?.getChildren("Attribute") ?? []) {
    if (text(state, attr.getChild("AttributeName")) === name)
      return text(state, attr.getChild("AttributeValue")).slice(1, -1)
  }
}

function linkNames(state, robot) {
  return robot
    ?.getChildren("Element")
    .filter((el) => text(state, el.firstChild?.getChild("TagName")) === "link")
    .map((el) => attribute(state, el, "name"))
    .filter(Boolean)
}

// CodeMirror normally looks up a tag by name alone. Resolve types down the
// current path first, so <equality><joint> never offers <body><joint> fields.
export function completeModel(schema, context) {
  const { pos } = context
  let { state } = context
  // A cold parser may still be working at the cursor, especially on mobile.
  // Give the XML completion provider the finished tree in a local snapshot.
  if (syntaxTree(state).length < pos) {
    if (!ensureSyntaxTree(state, pos, 100)) return null
    state = state.update().state
  }
  const root = schema.root ?? "mujoco"
  const model = syntaxTree(state).topNode.getChild("Element")
  if (root === "robot") schema = urdfSchema(attribute(state, model, "version"))
  const path = []
  for (
    let node = syntaxTree(state).resolveInner(pos, -1);
    node;
    node = node.parent
  ) {
    if (node.name === "Element")
      path.push(text(state, node.firstChild?.getChild("TagName")))
  }
  const specs = new Map([[root, { name: root, top: true }]])
  let children = { [root]: root }
  for (const name of path.reverse()) {
    const entry = schema.elements[field(children, name)]
    if (!entry) break
    children = entry.children
    const attributes = Object.entries(entry.attrs).map(([name, type]) => {
      if (root === "robot" && name === "link")
        return { name, values: linkNames(state, model) }
      const rule = ruleFor(schema, type)
      return { name, values: rule.values ?? schema.types[rule.list]?.values }
    })
    specs.set(name, {
      name,
      top: name === root,
      attributes,
      children: Object.keys(children),
    })
    for (const tag of Object.keys(children))
      if (!specs.has(tag)) specs.set(tag, { name: tag })
  }
  return completeFromSchema(
    [...specs.values()],
    []
  )({ state, pos, explicit: context.explicit })
}

function invalidValue(schema, type, value) {
  const rule = ruleFor(schema, type)
  if (rule.values)
    return rule.values.includes(value)
      ? null
      : "다음 값 중 하나를 입력하세요. " + rule.values.join(", ")
  if (rule.list) {
    const items = value.trim() ? value.trim().split(/\s+/) : []
    if (rule.length && items.length !== rule.length)
      return "값 " + rule.length + "개가 필요합니다."
    if (items.length < rule.minLength || items.length > rule.maxLength)
      return (
        "값을 " +
        rule.minLength +
        "개부터 " +
        rule.maxLength +
        "개까지 입력하세요."
      )
    for (const item of items) {
      const issue = invalidValue(schema, rule.list, item)
      if (issue) return issue
    }
    return null
  }
  if (rule.pattern && !new RegExp("^" + rule.pattern + "$").test(value))
    return "x, y, z 또는 X, Y, Z를 세 글자로 입력하세요."
  if (rule.base === "xs:string" || rule.base === "xs:anyURI") return null
  const token = value.trim()
  const n = Number(token)
  if (rule.base === "xs:unsignedInt") {
    if (!/^\+?\d+$/.test(token) || n > 4294967295)
      return "0 이상의 32비트 정수를 입력하세요."
  } else if (rule.base === "xs:int") {
    if (!/^[+-]?\d+$/.test(token) || n < -2147483648 || n > 2147483647)
      return "32비트 정수를 입력하세요."
  } else if (
    !/^(?:[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?|-?INF|NaN)$/.test(token)
  )
    return "숫자를 입력하세요."
  if (n < rule.minInclusive)
    return rule.minInclusive + " 이상의 값을 입력하세요."
  if (n > rule.maxInclusive)
    return rule.maxInclusive + " 이하의 값을 입력하세요."
  if (n <= rule.minExclusive)
    return rule.minExclusive + "보다 큰 값을 입력하세요."
  return null
}

export function diagnoseModel(schema, state, showVersion) {
  const issues = []
  function report(node, message) {
    issues.push({ from: node.from, to: node.to, severity: "error", message })
  }
  function unknown(node, entry, key, message) {
    const version = entry.since && field(entry.since, key)
    report(
      node,
      version
        ? key + " 항목은 URDF " + version + "부터 사용할 수 있습니다."
        : message
    )
  }
  const tree =
    ensureSyntaxTree(state, state.doc.length, 100) ??
    xmlLanguage.parser.parse(state.doc.toString())
  const roots = tree.topNode.getChildren("Element")
  const root = schema.root ?? "mujoco"
  const urdf = root === "robot"
  if (urdf) {
    const version = attribute(state, roots[0], "version") ?? "1.0"
    schema = urdfSchema(version)
    showVersion?.(version === schema.version ? version : "?")
  }
  if (roots.length !== 1)
    report(
      roots[1] ?? tree.topNode,
      "최상위 요소는 <" + root + "> 하나여야 합니다."
    )
  const document = { entry: { children: { [root]: root } }, children: [] }
  const stack = [document]
  tree.iterate({
    enter(ref) {
      if (
        ref.type.isError ||
        ref.name === "MissingCloseTag" ||
        ref.name === "MismatchedCloseTag"
      ) {
        report(ref, "XML 태그와 따옴표가 올바르게 닫혔는지 확인하세요.")
        return false
      }
      const parent = stack.at(-1)
      if (ref.name === "Text" && text(state, ref).trim()) {
        const problem = parent.entry.text
          ? invalidValue(schema, parent.entry.text, text(state, ref))
          : "요소 안의 텍스트를 확인하세요."
        if (problem) report(ref, problem)
      }
      if (ref.name !== "Element") return
      const tag = ref.node.firstChild
      const tagName = tag?.getChild("TagName")
      const name = text(state, tagName)
      if (parent.entry.anyChildren) return false
      const entry = schema.elements[field(parent.entry.children, name)]
      if (!entry) {
        unknown(
          tagName ?? ref,
          parent.entry,
          name,
          "이 위치에 <" + name + "> 요소를 사용할 수 없습니다."
        )
        return false
      }
      const attrs = Object.create(null)
      const element = { name, tag: tagName, entry, attrs, children: [] }
      if (urdf) parent.children.push(element)
      stack.push(element)
      for (const attr of tag.getChildren("Attribute")) {
        const key = attr.getChild("AttributeName")
        const attrName = text(state, key)
        const val = attr.getChild("AttributeValue")
        if (!key || !val) continue
        if (attrs[attrName]) report(key, "같은 속성이 두 번 입력됐습니다.")
        const value = text(state, val).slice(1, -1)
        attrs[attrName] = { node: val, value }
        if (
          attrName === "xmlns:xsi" ||
          attrName === "xsi:noNamespaceSchemaLocation"
        )
          continue
        const type = field(entry.attrs, attrName)
        if (!type) {
          unknown(
            key,
            entry,
            attrName,
            "<" + name + ">에 " + attrName + " 속성이 없습니다."
          )
          continue
        }
        const problem = invalidValue(schema, type, value)
        if (problem) report(val, attrName + " · " + problem)
      }
      for (const key of entry.required ?? [])
        if (!attrs[key]) report(tagName, key + " 속성이 필요합니다.")
    },
    leave(ref) {
      if (ref.name === "Element") {
        const element = stack.pop()
        if (urdf) checkUrdfElement(element, schema.version, report)
      }
    },
  })
  if (urdf && !issues.length && document.children.length === 1)
    checkUrdfTree(document.children[0], report)
  return issues
}

export function modelSupport(schema, status, showVersion) {
  return [
    xmlLanguage,
    autoCloseTags,
    xmlLanguage.data.of({
      autocomplete: (context) => completeModel(schema, context),
    }),
    linter(
      (view) => {
        const issues = diagnoseModel(schema, view.state, showVersion)
        const first = issues[0]
        status.dataset.state = first ? "error" : "valid"
        status.textContent = first
          ? view.state.doc.lineAt(first.from).number + "행 · " + first.message
          : schema.root === "robot"
            ? "요소, 속성, 링크 연결 검사 통과"
            : "요소와 속성 검사 통과"
        return issues
      },
      { delay: 250 }
    ),
  ]
}
