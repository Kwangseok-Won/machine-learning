// Derived from the MuJoCo XSDs in ../../mjcf (Apache-2.0). The browser
// checks local editing rules. CI also runs the full XSD and native compiler.
import {
  xmlLanguage,
  autoCloseTags,
  completeFromSchema,
} from "@codemirror/lang-xml"
import { ensureSyntaxTree, syntaxTree } from "@codemirror/language"
import { linter } from "@codemirror/lint"
import schemas from "../../mjcf/schema.json" with { type: "json" }

// Decide once from the original, before editing. An incomplete draft should
// still get suggestions. URDF can contain a nested <mujoco> extension.
export function modelSchema(original, page) {
  if (!original.includes("<mujoco") || original.includes("<!DOCTYPE"))
    return null
  const doc = new DOMParser().parseFromString(original, "application/xml")
  if (
    doc.documentElement.tagName !== "mujoco" ||
    doc.querySelector("parsererror") ||
    /\.\.\.|\{[^}]*\}/.test(original.replace(/<!--[\s\S]*?-->/g, ""))
  )
    return null
  return page === "team" ? schemas.team : schemas.class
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

// CodeMirror normally looks up a tag by name alone. Resolve types down the
// current path first, so <equality><joint> never offers <body><joint> fields.
export function completeMJCF(schema, context) {
  const { pos } = context
  let { state } = context
  // A cold parser may still be working at the cursor, especially on mobile.
  // Give the XML completion provider the finished tree in a local snapshot.
  if (syntaxTree(state).length < pos) {
    if (!ensureSyntaxTree(state, pos, 100)) return null
    state = state.update().state
  }
  const path = []
  for (
    let node = syntaxTree(state).resolveInner(pos, -1);
    node;
    node = node.parent
  ) {
    if (node.name === "Element")
      path.push(text(state, node.firstChild?.getChild("TagName")))
  }
  const specs = new Map([["mujoco", { name: "mujoco", top: true }]])
  let children = { mujoco: "mujoco" }
  for (const name of path.reverse()) {
    const entry = schema.elements[field(children, name)]
    if (!entry) break
    children = entry.children
    const attributes = Object.entries(entry.attrs).map(([name, type]) => {
      const rule = ruleFor(schema, type)
      return { name, values: rule.values ?? schema.types[rule.list]?.values }
    })
    specs.set(name, {
      name,
      top: name === "mujoco",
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
  if (rule.base === "xs:string") return null
  const token = value.trim()
  const n = Number(token)
  if (rule.base === "xs:int") {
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

export function diagnoseMJCF(schema, state) {
  const issues = []
  function report(node, message) {
    issues.push({ from: node.from, to: node.to, severity: "error", message })
  }
  const tree =
    ensureSyntaxTree(state, state.doc.length, 100) ??
    xmlLanguage.parser.parse(state.doc.toString())
  const roots = tree.topNode.getChildren("Element")
  if (roots.length !== 1)
    report(roots[1] ?? tree.topNode, "최상위 요소는 <mujoco> 하나여야 합니다.")
  const stack = [{ mujoco: "mujoco" }]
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
      if (ref.name === "Text" && text(state, ref).trim())
        report(ref, "MJCF 요소 안의 텍스트를 확인하세요.")
      if (ref.name !== "Element") return
      const tag = ref.node.firstChild
      const tagName = tag?.getChild("TagName")
      const name = text(state, tagName)
      const entry = schema.elements[field(stack.at(-1), name)]
      if (!entry) {
        report(
          tagName ?? ref,
          "이 위치에 <" + name + "> 요소를 사용할 수 없습니다."
        )
        return false
      }
      stack.push(entry.children)
      const seen = new Set()
      for (const attr of tag.getChildren("Attribute")) {
        const key = attr.getChild("AttributeName")
        const attrName = text(state, key)
        const val = attr.getChild("AttributeValue")
        if (!key || !val) continue
        if (seen.has(attrName)) report(key, "같은 속성이 두 번 입력됐습니다.")
        seen.add(attrName)
        if (
          attrName === "xmlns:xsi" ||
          attrName === "xsi:noNamespaceSchemaLocation"
        )
          continue
        const type = field(entry.attrs, attrName)
        if (!type) {
          report(key, "<" + name + ">에 " + attrName + " 속성이 없습니다.")
          continue
        }
        const value = text(state, val).slice(1, -1)
        const problem = invalidValue(schema, type, value)
        if (problem) report(val, attrName + " · " + problem)
      }
      for (const key of entry.required ?? [])
        if (!seen.has(key)) report(tagName, key + " 속성이 필요합니다.")
    },
    leave(ref) {
      if (ref.name === "Element") stack.pop()
    },
  })
  return issues
}

export function mjcfSupport(schema, status) {
  return [
    xmlLanguage,
    autoCloseTags,
    xmlLanguage.data.of({
      autocomplete: (context) => completeMJCF(schema, context),
    }),
    linter(
      (view) => {
        const issues = diagnoseMJCF(schema, view.state)
        const first = issues[0]
        status.dataset.state = first ? "error" : "valid"
        status.textContent = first
          ? view.state.doc.lineAt(first.from).number + "행 · " + first.message
          : "요소와 속성 검사 통과"
        return issues
      },
      { delay: 250 }
    ),
  ]
}
