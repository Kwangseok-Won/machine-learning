import assert from "node:assert/strict"
import { test } from "node:test"
import { examContext } from "../../decks/interactive/exam_context.js"

function example(id, code, kind = ".sol-body > pre") {
  return {
    textContent: code,
    closest: () => ({ id }),
    matches: (selector) => selector.split(", ").includes(kind),
  }
}

test("exercise input comes from its own recorded stdin, including multiple lines", () => {
  const source = example("s-guess", "guess = int(input())")
  source.nextElementSibling = {
    textContent: "표준 입력으로 준 값",
    nextElementSibling: { textContent: "5\n9\n7" },
  }
  assert.equal(examContext(source).stdin, "5\n9\n7\n")
  source.nextElementSibling.textContent = "출력"
  assert.deepEqual(examContext(source), {})
})

test("completed attempts never replace the grading cell or the recorded source", () => {
  const source = example("p03-4-3", "score + n")
  source.previousElementSibling = { textContent: "내 풀이 노트북 셀 1" }
  assert.match(examContext(source).code, /score \+= n/)
  assert.equal(source.textContent, "score + n")
  source.previousElementSibling.textContent = "채점 셀 노트북 셀 2"
  source.textContent = "assert score == 15"
  assert.deepEqual(examContext(source), {})
})

test("the exception belongs to the question, not its corrected walkthrough", () => {
  assert.equal(
    examContext(example("q30", "count += 1", ".qcode.pdf > pre")).expectedError,
    "UnboundLocalError"
  )
  assert.deepEqual(examContext(example("q30", "print(1)", "pre.cb")), {})
  assert.equal(
    examContext(example("t-assert-fail", "assert score >= 90")).expectedError,
    "AssertionError"
  )
})

test("only framework-specific examples get the matching browser experiment", () => {
  const source = example("q131", "import torch", "pre.cb")
  const context = examContext(source)
  assert.match(context.note, /PyTorch/)
  assert.match(context.alternative, /a @ b/)
  assert.equal(source.textContent, "import torch")
  assert.deepEqual(examContext(example("q131", "print(1)", "pre.cb")), {})
})

test("fixture tests retain their assertions and actually call the test functions", () => {
  const source = example(
    "t-test-py-lab06-condition",
    'def test_delivery(run_solution):\n    assert run_solution(50000, False)["shipping"] == 0'
  )
  const { code } = examContext(source)
  assert.ok(code.includes(source.textContent))
  assert.ok(code.includes("def run_solution("))
  assert.ok(
    code.includes('\ntest_delivery(run_solution)\nprint("PASS test_delivery")')
  )
})

test("a revealed answer runs a public edge case and checks its return value", () => {
  const source = example(
    "code-120812",
    "def s120812(array):\n    return -1",
    ".prob pre.code"
  )
  const { code } = examContext(source)
  assert.ok(code.startsWith(source.textContent))
  assert.ok(
    code.endsWith(
      "result = s120812([1, 1, 2, 2])\nprint(result)\nassert result == -1"
    )
  )
  assert.deepEqual(
    examContext(example("code-unknown", "pass", ".prob pre.code")),
    {}
  )
})
