"""Builds drills.json for the self-study guide.

Every answer in the output is computed by running Python:
- placement: the correct option is the captured stdout of the snippet.
- parsons: every ordering the groups allow is executed against the tests,
  and other orderings (all permutations for short snippets, every single-line
  move and every swap for longer ones) must fail the same tests.
- breakit: every candidate call runs in a separate process (timeout guard)
  next to a reference function; exactly one candidate may fail.

Run: python gen_drills.py   (writes drills.json next to this file)
"""
import contextlib
import io
import itertools
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "drills.json")
SEED = "sesac-self-study-2026"
BOOK = "https://pilab-textbook.fly.dev/#/python/"
TOOL_NAMES = ["딕셔너리", "집합", "정렬", "스택", "큐", "힙", "BFS", "완전탐색", "DP", "투 포인터"]

# ---------------------------------------------------------------- helpers


def shuffled(item_id, options):
    rng = random.Random("%s-%s" % (SEED, item_id))
    options = list(options)
    rng.shuffle(options)
    return options


def build_options(item_id, correct, wrongs):
    texts = [correct] + [t for t, _ in wrongs]
    if len(set(texts)) != len(texts):
        raise SystemExit("%s: option texts are not unique: %r" % (item_id, texts))
    opts = [{"t": correct, "ok": True}] + [{"t": t, "why": why} for t, why in wrongs]
    return shuffled(item_id, opts)


def capture(code):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<placement>", "exec"), {})
    return buf.getvalue().rstrip("\n")


class StepLimit(Exception):
    pass


def run_guarded(src, tests, limit=200000):
    """Runs src then each test in one namespace; returns True when all pass."""
    try:
        code = compile(src, "<drill>", "exec")
        test_codes = [compile(t, "<test>", "exec") for t in tests]
    except SyntaxError:
        return False
    steps = [0]

    def tracer(frame, event, arg):
        if event == "line":
            steps[0] += 1
            if steps[0] > limit:
                raise StepLimit()
        return tracer

    ns = {}
    sys.settrace(tracer)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, ns)
            for tc in test_codes:
                exec(tc, ns)
        return True
    except BaseException:
        return False
    finally:
        sys.settrace(None)


def allowed_orders(groups):
    for parts in itertools.product(*[itertools.permutations(g) for g in groups]):
        yield tuple(i for part in parts for i in part)


def other_orders(lines):
    """Every ordering whose indentation could compile.

    The learner sees each line with its indentation, so an ordering can only run
    when a line ending in ":" is followed by a deeper line and every
    other line is followed by a line at the same or a shallower level. All such
    orderings are generated (an exhaustive search pruned by that rule).
    """
    n = len(lines)
    ind = [len(l) - len(l.lstrip(" ")) for l in lines]
    opens = [l.rstrip().endswith(":") for l in lines]

    def fits(prev, nxt):
        if opens[prev]:
            return ind[nxt] > ind[prev]
        return ind[nxt] <= ind[prev]

    order, used = [], [False] * n

    def dfs():
        if len(order) == n:
            if not opens[order[-1]]:
                yield tuple(order)
            return
        for i in range(n):
            if used[i]:
                continue
            if not order and ind[i] != 0:
                continue
            if order and not fits(order[-1], i):
                continue
            used[i] = True
            order.append(i)
            yield from dfs()
            order.pop()
            used[i] = False

    yield from dfs()


RUNNER = r'''
import json, sys
data = json.loads(sys.stdin.read())
def run(code, call):
    ns = {}
    try:
        exec(code, ns)
        value = eval(call, ns)
        return {"kind": "value", "repr": repr(value)}
    except BaseException as e:
        return {"kind": "error", "name": type(e).__name__}
print(json.dumps({"got": run(data["code"], data["call"]), "want": run(data["reference"], data["call"])}))
'''


def run_call(code, reference, call, timeout=20):
    payload = json.dumps({"code": code, "reference": reference, "call": call})
    proc = subprocess.run([sys.executable, "-I", "-c", RUNNER], input=payload, capture_output=True,
                          text=True, encoding="utf-8", timeout=timeout)
    if proc.returncode != 0:
        raise SystemExit("runner failed for %s: %s" % (call, proc.stderr[-300:]))
    return json.loads(proc.stdout)


DIGIT_JOSA = {"0": "을", "1": "을", "2": "를", "3": "을", "4": "를", "5": "를", "6": "을",
              "7": "을", "8": "을", "9": "를"}


def obj_josa(text):
    if text in ("True", "False"):
        return "를"
    if text == "None":
        return "을"
    core = text.rstrip("])")
    if core and core[-1] in DIGIT_JOSA:
        return DIGIT_JOSA[core[-1]]
    return "을(를)"


def show(text):
    return "빈 리스트 []" if text == "[]" else text


def result_text(got, want):
    if got["kind"] == "error":
        return "%s로 멈춥니다." % got["name"]
    if got["repr"] == "[]":
        line = "빈 리스트 []를 돌려줍니다."
    else:
        line = "%s%s 돌려줍니다." % (got["repr"], obj_josa(got["repr"]))
    if want["kind"] == "value" and want["repr"] != got["repr"]:
        line += " 정답은 %s입니다." % show(want["repr"])
    return line


def encode(outcome):
    return outcome["repr"] if outcome["kind"] == "value" else "error:" + outcome["name"]


# ---------------------------------------------------------------- A. placement

PLACEMENT = [
    ("p1", "연산자", "ch02_variables",
     "a = 7\nb = 2\nprint(a // b, a % b)\n",
     [("3.5 1", "//는 소수점 아래를 버리는 몫 연산인데 일반 나눗셈 /처럼 계산했습니다."),
      ("1 3", "//는 몫이고 %는 나머지인데 두 연산자의 역할을 바꿔 읽었습니다."),
      ("4 1", "3.5를 반올림했지만 //는 소수점 아래를 버립니다.")]),
    ("p2", "문자열 자르기", "ch04b_string",
     's = "robot"\nprint(s[1:4])\n',
     [("obot", "끝 번호 4에 있는 글자는 결과에 들어가지 않습니다."),
      ("robo", "인덱스는 0부터 세므로 1번은 두 번째 글자 o입니다."),
      ("ob", "슬라이스 길이는 끝 번호에서 시작 번호를 뺀 3글자인데 한 글자를 덜 셌습니다.")]),
    ("p3", "반복문", "ch07_loop",
     "total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)\n",
     [("15", "range(1, 5)는 끝 값 5를 포함하지 않아 1, 2, 3, 4만 돕니다."),
      ("4", "total += i는 total을 i로 바꾸지 않고 지금 값에 i를 더합니다."),
      ("1\n3\n6\n10", "print는 들여쓰기가 없어서 반복이 모두 끝난 뒤 한 번만 실행됩니다.")]),
    ("p4", "리스트", "ch05_mutable",
     "nums = [4, 8, 15]\nnums.append(16)\nprint(nums[-2])\n",
     [("8", "append가 16을 맨 뒤에 붙인 뒤의 리스트에서 뒤로부터 세야 합니다."),
      ("16", "맨 끝 원소가 -1이고 -2는 그 바로 앞 원소입니다."),
      ("IndexError가 납니다", "음수 인덱스는 리스트 뒤에서부터 세는 정상적인 방법입니다.")]),
    ("p5", "조건문", "ch06_condition",
     'score = 85\nif score >= 90:\n    print("A")\nelif score >= 80:\n    print("B")\n'
     'elif score >= 70:\n    print("C")\nelse:\n    print("F")\n',
     [("B\nC", "elif는 앞의 조건이 참이면 검사하지 않고 건너뜁니다."),
      ("A", "85 >= 90은 거짓이라 첫 번째 블록은 실행되지 않습니다."),
      ("F", "else는 위의 조건이 모두 거짓일 때만 실행됩니다.")]),
    ("p6", "함수와 return", "ch08_function",
     "def f(x):\n    print(x * 2)\n\n\ny = f(3)\nprint(y)\n",
     [("6\n6", "함수 안의 print는 화면에 보여 줄 뿐 값을 돌려주지 않습니다."),
      ("6\n3", "return이 없는 함수는 인자를 돌려주지 않고 None을 돌려줍니다."),
      ("None", "y = f(3)을 실행할 때 함수 안의 print(x * 2)도 함께 실행됩니다.")]),
    ("p7", "딕셔너리", "ch05_mutable",
     'count = {}\nfor ch in "banana":\n    count[ch] = count.get(ch, 0) + 1\nprint(count["a"], len(count))\n',
     [("3 6", "len(count)는 딕셔너리의 키 개수이고 키는 b, a, n 세 개입니다."),
      ("1 3", "count.get(ch, 0) + 1은 이전 개수에 1을 더한 값을 다시 저장합니다."),
      ("2 3", "a가 처음 나올 때도 get이 0을 돌려주고 1을 더하므로 첫 번째도 셉니다.")]),
    ("p8", "중첩 반복", "ch07_loop",
     "n = 0\nfor i in range(3):\n    for j in range(i, 3):\n        n += 1\nprint(n)\n",
     [("9", "안쪽 반복은 range(i, 3)이라 i가 커질수록 3번, 2번, 1번으로 줄어듭니다."),
      ("3", "range(i, 3)은 시작 값 i를 포함합니다."),
      ("10", "range(3)과 range(i, 3) 모두 끝 값 3을 포함하지 않습니다.")]),
    ("p9", "while", "ch07_loop",
     "x = 10\nsteps = 0\nwhile x > 1:\n    x //= 2\n    steps += 1\nprint(steps)\n",
     [("4", "x가 1이 되면 조건 x > 1이 거짓이라 더 돌지 않습니다."),
      ("1", "while은 if와 달리 조건이 참인 동안 몸통을 되풀이합니다."),
      ("끝나지 않습니다", "x //= 2가 x를 매번 줄이므로 언젠가 x > 1이 거짓이 됩니다.")]),
    ("p10", "같은 리스트를 가리키는 두 이름", "ch05_mutable",
     "a = [1, 2]\nb = a\nb.append(3)\nprint(len(a))\n",
     [("2", "b = a는 복사본을 만들지 않고 같은 리스트에 이름을 하나 더 붙입니다."),
      ("[1, 2, 3]", "len()은 리스트에 든 원소의 개수를 숫자로 돌려줍니다."),
      ("None", "None은 append가 돌려주는 값이고 len(a)는 원소 개수를 돌려줍니다.")]),
    ("p11", "2차원 리스트", "ch05_mutable",
     "grid = [[1, 2, 3], [4, 5, 6]]\nprint(grid[1][0], len(grid), len(grid[0]))\n",
     [("2 2 3", "grid[1][0]에서 앞 번호 1이 행이고 뒤 번호 0이 열입니다."),
      ("4 3 2", "len(grid)는 행의 개수이고 len(grid[0])은 한 행의 칸 수입니다."),
      ("1 2 3", "인덱스는 0부터 세므로 grid[1]은 두 번째 행입니다.")]),
    ("p12", "정렬과 key", "ch09_advanced_fn",
     'words = ["bb", "a", "ccc"]\nresult = sorted(words, key=len, reverse=True)\nprint(result[0])\n',
     [("a", "reverse=True는 큰 것부터 늘어놓으므로 가장 긴 단어가 맨 앞에 옵니다."),
      ("bb", "sorted는 정렬된 새 리스트를 돌려주고 result[0]은 그 새 리스트의 첫 원소입니다."),
      ("3", "key=len은 비교 기준만 바꾸고 결과 리스트에는 원래 단어가 들어갑니다.")]),
]


def build_placement():
    items = []
    for pid, topic, chapter, code, wrongs in PLACEMENT:
        out = capture(code)
        for t, _ in wrongs:
            if t == out:
                raise SystemExit("%s: wrong option equals the real output %r" % (pid, out))
        items.append({"id": pid, "topic": topic, "link": BOOK + chapter, "code": code,
                      "options": build_options(pid, out, wrongs)})
    return items


# ---------------------------------------------------------------- B. tools

TOOLS = [
    ("t1", "가장 최근에 연 괄호부터 짝을 맞춰 닫아야 합니다.", "스택",
     [("큐", "큐는 먼저 넣은 것을 먼저 꺼내므로 가장 최근에 연 괄호를 먼저 볼 수 없습니다."),
      ("힙", "힙은 값의 크기 순서로 꺼내므로 괄호를 연 순서를 따르지 않습니다."),
      ("집합", "집합은 순서를 기억하지 않아 무엇을 마지막에 열었는지 알 수 없습니다.")]),
    ("t2", "격자 미로에서 출발 칸부터 도착 칸까지 지나는 칸 수가 가장 적은 길의 길이를 구합니다.", "BFS",
     [("완전탐색", "가능한 길을 모두 나열하면 길의 수가 너무 많아 시간이 초과됩니다."),
      ("스택", "스택으로 깊이 우선으로 가면 처음 찾은 길이 가장 짧다는 보장이 없습니다."),
      ("DP", "미로에서는 위아래 양옆으로 오갈 수 있어 표를 채울 순서가 정해지지 않습니다.")]),
    ("t3", "가장 작은 값을 꺼내 처리하고 새 값을 넣는 일을 수만 번 되풀이합니다.", "힙",
     [("정렬", "값을 넣을 때마다 리스트 전체를 다시 정렬하면 매번 느려집니다."),
      ("큐", "큐는 넣은 순서대로 꺼낼 뿐 가장 작은 값을 골라 주지 않습니다."),
      ("스택", "스택은 마지막에 넣은 값을 꺼낼 뿐 가장 작은 값을 골라 주지 않습니다.")]),
    ("t4", "카드 8장을 늘어놓는 순서를 모두 세어도 40320가지뿐이라 하나씩 확인할 수 있습니다.", "완전탐색",
     [("DP", "경우가 적어서 겹치는 부분을 표로 정리하는 수고가 필요 없습니다."),
      ("힙", "힙은 가장 작은 값을 빨리 꺼내는 도구라 늘어놓는 순서를 모두 만들어 주지 않습니다."),
      ("투 포인터", "투 포인터는 정렬된 리스트의 양 끝을 좁히는 기법이라 늘어놓는 순서를 만들지 못합니다.")]),
    ("t5", "이름마다 몇 번 나왔는지 세어 두고, 나중에 이름으로 그 개수를 바로 찾아봅니다.", "딕셔너리",
     [("집합", "집합은 있는지 없는지만 기억하고 몇 번 나왔는지는 기억하지 않습니다."),
      ("스택", "스택은 꺼내는 순서만 정해 줄 뿐 이름으로 값을 찾는 기능이 없습니다."),
      ("정렬", "정렬하면 같은 이름이 모이지만 이름으로 개수를 바로 찾으려면 따로 세어야 합니다.")]),
    ("t6", "번호 10만 개 가운데 서로 다른 번호가 몇 종류인지만 알면 됩니다.", "집합",
     [("완전탐색", "모든 쌍을 비교하면 약 50억 번을 비교해야 해서 너무 느립니다."),
      ("큐", "큐는 순서대로 꺼내는 도구라 중복을 걸러 주지 않습니다."),
      ("스택", "스택은 넣고 꺼내는 순서만 다룰 뿐 중복을 걸러 주지 않습니다.")]),
    ("t7", "회의들을 끝나는 시각이 이른 순서로 한 번 늘어놓은 뒤 앞에서부터 차례로 살펴봅니다.", "정렬",
     [("힙", "새 회의가 중간에 들어오지 않으므로 한 번 정렬하는 쪽이 더 간단합니다."),
      ("스택", "스택은 넣은 순서의 반대로 꺼낼 뿐 시각 순서로 늘어놓지 않습니다."),
      ("딕셔너리", "딕셔너리는 키로 값을 찾는 도구라 시각 순서로 늘어놓아 주지 않습니다.")]),
    ("t8", "먼저 온 손님부터 차례로 처리하고, 일이 남은 손님은 줄 맨 뒤로 다시 보냅니다.", "큐",
     [("스택", "스택은 가장 나중에 온 손님을 먼저 꺼내므로 차례가 뒤집힙니다."),
      ("힙", "힙은 값의 크기로 꺼내므로 도착한 순서를 지키지 않습니다."),
      ("집합", "집합은 순서를 기억하지 않아 누가 먼저 왔는지 알 수 없습니다.")]),
    ("t9", "n번째 답이 n-1번째 답과 n-2번째 답의 합으로 정해지고 n이 10만까지 커집니다.", "DP",
     [("완전탐색", "방법을 하나씩 모두 만들면 경우의 수가 기하급수로 늘어 시간이 초과됩니다."),
      ("큐", "큐는 처리 순서를 정할 뿐 앞에서 구한 답을 저장해 다시 쓰게 해 주지 않습니다."),
      ("집합", "집합은 중복을 없앨 뿐 앞에서 구한 답을 쌓아 가지 못합니다.")]),
    ("t10", "이미 정렬된 숫자 10만 개에서 합이 목표값이 되는 두 수가 있는지 리스트를 한 번만 훑어 확인합니다.", "투 포인터",
     [("완전탐색", "모든 쌍을 확인하면 약 50억 쌍이라 시간이 초과됩니다."),
      ("힙", "이미 정렬되어 있어 가장 작은 값을 따로 꺼내 줄 도구가 필요 없습니다."),
      ("스택", "스택은 마지막 값만 볼 수 있어 양쪽 끝을 함께 움직이지 못합니다.")]),
    ("t11", "날짜순 가격을 앞에서부터 보면서 아직 더 높은 가격을 만나지 못한 날을 쌓아 두고, "
            "새 가격이 오면 가장 최근 날부터 정리합니다.", "스택",
     [("큐", "큐는 가장 오래된 날부터 꺼내므로 가장 최근 날부터 정리할 수 없습니다."),
      ("정렬", "가격을 정렬하면 날짜 순서가 사라집니다."),
      ("집합", "집합은 순서를 기억하지 않아 어느 날이 가장 최근인지 알 수 없습니다.")]),
    ("t12", "컴퓨터들이 선으로 이어져 있을 때 한 컴퓨터에서 다른 컴퓨터까지 가장 적게 건너는 횟수를 구합니다.", "BFS",
     [("힙", "선마다 건너는 비용이 모두 1이라 큐로 충분하고 힙은 쓸데없이 복잡합니다."),
      ("DP", "연결이 서로 되돌아가는 모양이라 표를 채울 순서가 정해지지 않습니다."),
      ("투 포인터", "투 포인터는 정렬된 리스트에서 쓰는 기법이라 연결 관계를 따라가지 못합니다.")]),
    ("t13", "작업이 계속 새로 들어오는 동안 남은 작업 가운데 가장 짧은 것을 매번 골라 처리합니다.", "힙",
     [("정렬", "작업이 계속 새로 들어와 한 번 정렬한 순서가 금방 깨집니다."),
      ("큐", "큐는 들어온 순서대로 꺼낼 뿐 가장 짧은 작업을 골라 주지 않습니다."),
      ("딕셔너리", "딕셔너리는 키로 찾는 도구라 가장 짧은 작업을 빠르게 골라 주지 않습니다.")]),
    ("t14", "네 자리 비밀번호를 0000부터 9999까지 모두 넣어 보아도 1만 번이면 끝납니다.", "완전탐색",
     [("DP", "작은 문제의 답을 다시 쓰는 구조가 없어 표를 만들 이유가 없습니다."),
      ("투 포인터", "정렬된 리스트에서 두 위치를 좁혀 가는 구조가 없어 투 포인터를 쓸 곳이 없습니다."),
      ("힙", "가장 작은 값을 거듭 꺼낼 일이 없어 힙이 할 일이 없습니다.")]),
]


def build_tools():
    items = []
    for tid, q, best, wrongs in TOOLS:
        for name in [best] + [w for w, _ in wrongs]:
            if name not in TOOL_NAMES:
                raise SystemExit("%s: unknown tool %s" % (tid, name))
        items.append({"id": tid, "q": q, "options": build_options(tid, best, wrongs)})
    missing = set(TOOL_NAMES) - {t[2] for t in TOOLS}
    if missing:
        raise SystemExit("tools not covered: %s" % sorted(missing))
    return items


# ---------------------------------------------------------------- C. parsons

OUT_TEST = ("import io, contextlib\n_buf = io.StringIO()\n"
            "with contextlib.redirect_stdout(_buf):\n    {call}\n"
            "assert _buf.getvalue().split() == {want!r}\n")

PARSONS = [
    {"id": "s1", "title": "개수 세기",
     "goal": "리스트의 항목을 딕셔너리로 세고 가장 많이 나온 항목을 돌려줍니다.",
     "setup": "",
     "lines": [
         "def most_common(items):",
         "    count = {}",
         "    for item in items:",
         "        count[item] = count.get(item, 0) + 1",
         "    top = max(count.values())",
         "    for key in count:",
         "        if count[key] == top:",
         "            return key",
     ],
     "groups": [[0], [1], [2], [3], [4], [5], [6], [7]],
     "note": "top = max(count.values())는 개수를 세는 for가 다 끝난 뒤에 와야 정확한 최댓값을 얻습니다.",
     "tests": [
         'assert most_common(["a", "b", "a"]) == "a"',
         "assert most_common([3, 1, 3, 2, 1, 3]) == 3",
         'assert most_common(["x"]) == "x"',
         'assert most_common(["p", "q", "q"]) == "q"',
     ]},
    {"id": "s2", "title": "괄호 검사",
     "goal": "둥근 괄호로 된 문자열에서 여는 괄호와 닫는 괄호의 짝이 맞는지 스택으로 확인합니다.",
     "setup": "",
     "lines": [
         "def is_valid(text):",
         "    stack = []",
         "    for ch in text:",
         '        if ch == "(":',
         "            stack.append(ch)",
         "        elif not stack:",
         "            return False",
         "        else:",
         "            stack.pop()",
         "    return not stack",
     ],
     "groups": [[0], [1], [2], [3], [4], [5], [6], [7], [8], [9]],
     "note": "elif not stack: 검사는 stack.pop()보다 먼저 와야 빈 스택에서 꺼내는 일을 막습니다.",
     "tests": [
         'assert is_valid("()") is True',
         'assert is_valid("(())()") is True',
         'assert is_valid("(()") is False',
         'assert is_valid(")(") is False',
         'assert is_valid("())(") is False',
         'assert is_valid("") is True',
     ]},
    {"id": "s3", "title": "큐로 순서대로 처리",
     "goal": "작업을 한 번에 한 단위씩 처리하고, 일이 남은 작업은 큐 뒤로 보내며, 끝난 순서대로 작업 번호를 모읍니다.",
     "setup": "from collections import deque",
     "lines": [
         "def finish_order(works):",
         "    queue = deque(enumerate(works))",
         "    order = []",
         "    while queue:",
         "        name, left = queue.popleft()",
         "        if left > 1:",
         "            queue.append((name, left - 1))",
         "        else:",
         "            order.append(name)",
         "    return order",
     ],
     "groups": [[0], [1, 2], [3], [4], [5], [6], [7], [8], [9]],
     "note": "queue.append((name, left - 1))는 일이 남았을 때만 실행되도록 if left > 1: 바로 아래에 와야 합니다.",
     "tests": [
         "assert finish_order([2, 1, 3]) == [1, 0, 2]",
         "assert finish_order([1, 1]) == [0, 1]",
         "assert finish_order([3, 1]) == [1, 0]",
         "assert finish_order([]) == []",
     ]},
    {"id": "s4", "title": "격자 BFS",
     "goal": "1은 길이고 0은 벽인 격자에서 왼쪽 위부터 오른쪽 아래까지 지나는 칸 수의 최솟값을 구하고, 갈 수 없으면 -1을 돌려줍니다.",
     "setup": "from collections import deque",
     "lines": [
         "def shortest(grid):",
         "    dist = {(0, 0): 1}",
         "    queue = deque([(0, 0)])",
         "    while queue:",
         "        r, c = queue.popleft()",
         "        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):",
         "            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == 1 and (nr, nc) not in dist:",
         "                dist[(nr, nc)] = dist[(r, c)] + 1",
         "                queue.append((nr, nc))",
         "    return dist.get((len(grid) - 1, len(grid[0]) - 1), -1)",
     ],
     "groups": [[0], [1, 2], [3], [4], [5], [6], [7, 8], [9]],
     "note": "r, c = queue.popleft()는 while 바로 아래에 와서 큐 앞에서 칸을 하나씩 꺼내야 합니다.",
     "tests": [
         "assert shortest([[1, 1, 0], [0, 1, 0], [0, 1, 1]]) == 5",
         "assert shortest([[1, 0], [0, 1]]) == -1",
         "assert shortest([[1]]) == 1",
         "assert shortest([[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == 5",
         "assert shortest([[1, 1, 1, 1], [0, 0, 0, 1], [1, 1, 1, 1], [1, 0, 0, 0], [1, 1, 1, 1]]) == 14",
     ]},
    {"id": "s5", "title": "힙으로 가장 작은 것부터",
     "goal": "가장 작은 두 수를 꺼내 더한 값을 다시 넣는 일을 하나가 남을 때까지 되풀이하고, 더할 때마다 생긴 값의 합을 돌려줍니다.",
     "setup": "import heapq",
     "lines": [
         "def total_cost(nums):",
         "    heapq.heapify(nums)",
         "    cost = 0",
         "    while len(nums) > 1:",
         "        a = heapq.heappop(nums)",
         "        b = heapq.heappop(nums)",
         "        cost += a + b",
         "        heapq.heappush(nums, a + b)",
         "    return cost",
     ],
     "groups": [[0], [1, 2], [3], [4, 5], [6, 7], [8]],
     "note": "heapq.heapify(nums)는 while보다 먼저 와야 가장 작은 값이 리스트 맨 앞에 놓입니다.",
     "tests": [
         "assert total_cost([1, 2, 3, 4]) == 19",
         "assert total_cost([4, 3, 2, 1]) == 19",
         "assert total_cost([10, 1, 1]) == 14",
         "assert total_cost([5]) == 0",
         "assert total_cost([8, 4, 6, 12]) == 58",
     ]},
    {"id": "s6", "title": "재귀와 끝 조건",
     "goal": "리스트에서 원소를 골라 합이 target이 되는 부분집합의 개수를 재귀로 셉니다.",
     "setup": "",
     "lines": [
         "def count_subsets(nums, target, i=0):",
         "    if i == len(nums):",
         "        return 1 if target == 0 else 0",
         "    take = count_subsets(nums, target - nums[i], i + 1)",
         "    skip = count_subsets(nums, target, i + 1)",
         "    return take + skip",
     ],
     "groups": [[0], [1], [2], [3, 4], [5]],
     "note": "끝 조건 if i == len(nums):는 재귀 호출보다 먼저 와야 nums[i]에서 IndexError가 나지 않습니다.",
     "tests": [
         "assert count_subsets([1, 2, 3], 3) == 2",
         "assert count_subsets([1, 1, 1], 2) == 3",
         "assert count_subsets([], 0) == 1",
         "assert count_subsets([2, 4], 5) == 0",
         "assert count_subsets([1, 2, 3, 4, 5], 5) == 3",
     ]},
    {"id": "s7", "title": "표 채우기",
     "goal": "한 번에 1칸 또는 2칸을 오를 때 n칸을 오르는 방법의 수를 작은 칸부터 리스트에 채워 구합니다.",
     "setup": "",
     "lines": [
         "def climb(n):",
         "    ways = [0] * (n + 2)",
         "    ways[0] = 1",
         "    ways[1] = 1",
         "    for i in range(2, n + 1):",
         "        ways[i] = ways[i - 1] + ways[i - 2]",
         "    return ways[n]",
     ],
     "groups": [[0], [1], [2, 3], [4], [5], [6]],
     "note": "ways[0] = 1과 ways[1] = 1은 for보다 먼저 와야 앞의 두 칸을 더해 다음 칸을 만들 수 있습니다.",
     "tests": [
         "assert climb(0) == 1",
         "assert climb(1) == 1",
         "assert climb(2) == 2",
         "assert climb(3) == 3",
         "assert climb(4) == 5",
         "assert climb(10) == 89",
     ]},
]


def build_parsons():
    items, stats = [], []
    for p in PARSONS:
        lines, groups = p["lines"], p["groups"]
        n = len(lines)
        if not 6 <= n <= 10:
            raise SystemExit("%s: %d lines" % (p["id"], n))
        if len(set(lines)) != n or len({l.strip() for l in lines}) != n:
            raise SystemExit("%s: duplicate lines" % p["id"])
        if [i for g in groups for i in g] != list(range(n)):
            raise SystemExit("%s: groups must list 0..n-1 in order" % p["id"])
        prefix = (p["setup"] + "\n") if p["setup"] else ""
        allowed = set(allowed_orders(groups))
        for order in allowed:
            src = prefix + "\n".join(lines[i] for i in order) + "\n"
            if not run_guarded(src, p["tests"]):
                raise SystemExit("%s: allowed order %s fails the tests" % (p["id"], order))
        others = 0
        for order in other_orders(lines):
            if order in allowed:
                continue
            others += 1
            src = prefix + "\n".join(lines[i] for i in order) + "\n"
            if run_guarded(src, p["tests"]):
                raise SystemExit("%s: order %s is not allowed but passes the tests" % (p["id"], order))
        stats.append((p["id"], len(allowed), others))
        items.append(dict(p))
    return items, stats


# ---------------------------------------------------------------- D. breakit

BREAKIT = [
    {"id": "b1", "title": "재귀 이분 탐색",
     "code": ("def search(nums, target, left=0, right=None):\n"
              "    if right is None:\n"
              "        right = len(nums) - 1\n"
              "    mid = (left + right) // 2\n"
              "    if nums[mid] == target:\n"
              "        return mid\n"
              "    if nums[mid] < target:\n"
              "        return search(nums, target, mid + 1, right)\n"
              "    return search(nums, target, left, mid - 1)\n"),
     "reference": ("def search(nums, target, left=0, right=None):\n"
                   "    return nums.index(target) if target in nums else -1\n"),
     "calls": ["search([1, 3, 5, 7, 9], 3)", "search([1, 3, 5, 7, 9], 9)",
               "search([1, 3, 5, 7, 9], 1)", "search([1, 3, 5, 7, 9], 4)"],
     "lesson": "재귀 함수를 쓸 때는 범위가 비는 경우(left > right)에 멈추는 끝 조건부터 먼저 적습니다."},
    {"id": "b2", "title": "퀵 정렬",
     "code": ("def quick_sort(nums):\n"
              "    if len(nums) <= 1:\n"
              "        return nums\n"
              "    pivot = nums[0]\n"
              "    front = [x for x in nums if x < pivot]\n"
              "    same = [x for x in nums if x == pivot]\n"
              "    back = [x for x in nums if x > pivot]\n"
              "    return quick_sort(front) + quick_sort(same) + quick_sort(back)\n"),
     "reference": "def quick_sort(nums):\n    return sorted(nums)\n",
     "calls": ["quick_sort([3, 1, 2])", "quick_sort([])", "quick_sort([5])", "quick_sort([2, 2])"],
     "lesson": "재귀 호출에 넘기는 리스트가 반드시 더 작아지는지 확인하고, 같은 값만 모인 입력으로 시험합니다."},
    {"id": "b3", "title": "하노이 이동 횟수",
     "code": ("def moves(n):\n"
              "    if n == 1:\n"
              "        return 1\n"
              "    return 2 * moves(n - 1) + 1\n"),
     "reference": "def moves(n):\n    return 2 ** n - 1\n",
     "calls": ["moves(1)", "moves(3)", "moves(10)", "moves(0)"],
     "lesson": "끝 조건을 정할 때 0처럼 가장 작은 입력도 끝 조건에 닿는지 확인합니다."},
    {"id": "b4", "title": "괄호 검사",
     "code": ("def is_valid(text):\n"
              "    stack = []\n"
              "    for ch in text:\n"
              '        if ch == "(":\n'
              "            stack.append(ch)\n"
              "        else:\n"
              "            stack.pop()\n"
              "    return len(stack) == 0\n"),
     "reference": ("def is_valid(text):\n"
                   "    depth = 0\n"
                   "    for ch in text:\n"
                   '        depth += 1 if ch == "(" else -1\n'
                   "        if depth < 0:\n"
                   "            return False\n"
                   "    return depth == 0\n"),
     "calls": ['is_valid("()")', 'is_valid("(())")', 'is_valid("(()")', 'is_valid(")(")'],
     "lesson": "pop 하기 전에 스택이 비었는지 확인하고, 닫는 괄호로 시작하는 입력으로 시험합니다."},
    {"id": "b5", "title": "평균",
     "code": ("def average(nums):\n"
              "    return sum(nums) / len(nums)\n"),
     "reference": ("def average(nums):\n"
                   "    return sum(nums) / len(nums) if nums else 0\n"),
     "calls": ["average([1, 2, 3])", "average([0])", "average([-1, 1])", "average([])"],
     "lesson": "나눗셈을 보면 나누는 수가 0이 되는 입력, 특히 빈 리스트를 먼저 떠올립니다."},
    {"id": "b6", "title": "가장 큰 값",
     "code": ("def biggest(nums):\n"
              "    best = 0\n"
              "    for x in nums:\n"
              "        if x > best:\n"
              "            best = x\n"
              "    return best\n"),
     "reference": "def biggest(nums):\n    return max(nums)\n",
     "calls": ["biggest([1, 5, 3])", "biggest([7])", "biggest([0, 2])", "biggest([-3, -1])"],
     "lesson": "가장 큰 값을 찾을 때는 첫 원소를 시작값으로 두고, 음수만 든 입력으로 시험합니다."},
    {"id": "b7", "title": "마지막 k개",
     "code": ("def last_k(nums, k):\n"
              "    return nums[-k:]\n"),
     "reference": "def last_k(nums, k):\n    return nums[len(nums) - k:]\n",
     "calls": ["last_k([1, 2, 3], 1)", "last_k([1, 2, 3], 3)", "last_k([1], 1)", "last_k([1, 2, 3], 0)"],
     "lesson": "k가 0이면 -0도 0이라 nums[-k:]가 리스트 전체가 되므로, k = 0을 따로 시험하거나 nums[len(nums) - k:]로 씁니다."},
]

ASK = "어떤 입력에서 이 코드가 깨질까요?"


def build_breakit():
    items = []
    for b in BREAKIT:
        cands = []
        for call in b["calls"]:
            res = run_call(b["code"], b["reference"], call)
            got, want = res["got"], res["want"]
            if want["kind"] != "value":
                raise SystemExit("%s: reference fails on %s" % (b["id"], call))
            breaks = got["kind"] == "error" or got["repr"] != want["repr"]
            cands.append({"t": call, "breaks": breaks, "result": result_text(got, want),
                          "got": encode(got), "want": encode(want)})
        if sum(c["breaks"] for c in cands) != 1:
            raise SystemExit("%s: %d candidates break" % (b["id"], sum(c["breaks"] for c in cands)))
        items.append({"id": b["id"], "title": b["title"], "code": b["code"], "ask": ASK,
                      "candidates": shuffled(b["id"], cands), "lesson": b["lesson"],
                      "reference": b["reference"]})
    return items


def main():
    placement = build_placement()
    tools = build_tools()
    parsons, pstats = build_parsons()
    breakit = build_breakit()
    data = {"placement": placement, "tools": tools, "parsons": parsons, "breakit": breakit}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("placement", len(placement), "tools", len(tools), "parsons", len(parsons), "breakit", len(breakit))
    for pid, n_ok, n_other in pstats:
        print("  %s: %d allowed orders pass, %d other indentation-valid orders fail" % (pid, n_ok, n_other))
    for b in breakit:
        bad = [c for c in b["candidates"] if c["breaks"]][0]
        print("  %s breaks on %s -> %s" % (b["id"], bad["t"], bad["result"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
