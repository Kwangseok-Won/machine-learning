"""Re-verifies drills.json from the JSON alone (does not import gen_drills.py).

Checks
- placement: re-runs every snippet and compares stdout with the ok option.
- tools: shape, one ok option of four, every tool covered.
- parsons: runs every ordering the groups allow against the stored tests, and
  runs every other ordering whose indentation could compile; those must fail.
- breakit: re-runs every candidate call (separate process, timeout) against the
  stored code and reference; outcomes must match "got", "want", "breaks", and
  the "result" text; exactly one candidate breaks.
- copy rules on learner-facing Korean text: no em or en dash, no "!", no emoji,
  no "가 아니라"/"이 아니라".

Run: python check_drills.py   (exit code 1 on any failure)
"""
import contextlib
import io
import itertools
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_NAMES = {"딕셔너리", "집합", "정렬", "스택", "큐", "힙", "BFS", "완전탐색", "DP", "투 포인터"}
FAILS = []
COUNTS = {}


def fail(msg):
    FAILS.append(msg)


def bump(key, k=1):
    COUNTS[key] = COUNTS.get(key, 0) + k


def check_options(item_id, options, n=None):
    oks = [o for o in options if o.get("ok") is True]
    if len(oks) != 1:
        fail("%s: %d ok options" % (item_id, len(oks)))
    texts = [o["t"] for o in options]
    if len(set(texts)) != len(texts):
        fail("%s: duplicate option texts" % item_id)
    if n is not None and len(options) != n:
        fail("%s: %d options, expected %d" % (item_id, len(options), n))
    for o in options:
        if o.get("ok") is not True:
            why = o.get("why", "")
            if not why.endswith("다.") or why.count(". ") > 0:
                fail("%s: why is not one sentence: %r" % (item_id, why))
    return oks[0]["t"] if len(oks) == 1 else None


def is_shuffled(item_lists):
    """True when the ok option is not always in the same slot."""
    slots = {next(i for i, o in enumerate(opts) if o.get("ok")) for opts in item_lists}
    return len(slots) > 1


# ------------------------------------------------------------ running code

def capture(code):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<placement>", "exec"), {})
    return buf.getvalue().rstrip("\n")


class StepLimit(Exception):
    pass


def passes(src, tests, limit=200000):
    try:
        code = compile(src, "<drill>", "exec")
        tcs = [compile(t, "<test>", "exec") for t in tests]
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
            for tc in tcs:
                exec(tc, ns)
        return True
    except BaseException:
        return False
    finally:
        sys.settrace(None)


def indentation_orders(lines):
    n = len(lines)
    ind = [len(l) - len(l.lstrip(" ")) for l in lines]
    colon = [l.rstrip().endswith(":") for l in lines]
    out = []

    def walk(order, rest):
        if not rest:
            if not colon[order[-1]]:
                out.append(tuple(order))
            return
        for i in sorted(rest):
            if not order:
                ok = ind[i] == 0
            elif colon[order[-1]]:
                ok = ind[i] > ind[order[-1]]
            else:
                ok = ind[i] <= ind[order[-1]]
            if ok:
                walk(order + [i], rest - {i})

    walk([], set(range(n)))
    return out


RUNNER = r'''
import json, sys
d = json.loads(sys.stdin.read())
def go(code, call):
    ns = {}
    try:
        exec(code, ns)
        return repr(eval(call, ns))
    except BaseException as e:
        return "error:" + type(e).__name__
print(json.dumps([go(d["code"], d["call"]), go(d["reference"], d["call"])]))
'''


def run_call(code, reference, call):
    proc = subprocess.run([sys.executable, "-I", "-c", RUNNER],
                          input=json.dumps({"code": code, "reference": reference, "call": call}),
                          capture_output=True, text=True, encoding="utf-8", timeout=20)
    return json.loads(proc.stdout)


# ------------------------------------------------------------ copy rules

BAD_TEXT = [("—", "em dash"), ("–", "en dash"), ("!", "exclamation"),
            ("가 아니라", "A가 아니라 B"), ("이 아니라", "A가 아니라 B")]
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿]")


def copy_check(where, text):
    bump("text fields scanned")
    for s, name in BAD_TEXT:
        if s in text:
            fail("%s: %s in %r" % (where, name, text))
    if EMOJI.search(text):
        fail("%s: emoji in %r" % (where, text))


# ------------------------------------------------------------ main

def main():
    with open(os.path.join(HERE, "drills.json"), encoding="utf-8") as f:
        data = json.load(f)

    # A. placement
    P = data["placement"]
    if len(P) != 12:
        fail("placement has %d items" % len(P))
    for it in P:
        ok_t = check_options(it["id"], it["options"], 4)
        out = capture(it["code"])
        if out == ok_t:
            bump("placement snippets match stdout")
        else:
            fail("%s: stdout %r != ok option %r" % (it["id"], out, ok_t))
        if not it["link"].startswith("https://pilab-textbook.fly.dev/#/python/ch"):
            fail("%s: link %s" % (it["id"], it["link"]))
        copy_check(it["id"] + ".topic", it["topic"])
        for o in it["options"]:
            if "why" in o:
                copy_check(it["id"] + ".why", o["why"])
    if not is_shuffled([it["options"] for it in P]):
        fail("placement: ok option always in the same slot")

    # B. tools
    T = data["tools"]
    if len(T) != 14:
        fail("tools has %d items" % len(T))
    covered = set()
    for it in T:
        ok_t = check_options(it["id"], it["options"], 4)
        covered.add(ok_t)
        for o in it["options"]:
            if o["t"] not in TOOL_NAMES:
                fail("%s: unknown tool %s" % (it["id"], o["t"]))
            if "why" in o:
                copy_check(it["id"] + ".why", o["why"])
        copy_check(it["id"] + ".q", it["q"])
        bump("tool items checked")
    if covered != TOOL_NAMES:
        fail("tools not covered: %s" % sorted(TOOL_NAMES - covered))
    if not is_shuffled([it["options"] for it in T]):
        fail("tools: ok option always in the same slot")

    # C. parsons
    S = data["parsons"]
    if len(S) != 7:
        fail("parsons has %d items" % len(S))
    for it in S:
        lines, groups = it["lines"], it["groups"]
        n = len(lines)
        if not 6 <= n <= 10:
            fail("%s: %d lines" % (it["id"], n))
        if len(set(lines)) != n:
            fail("%s: identical lines" % it["id"])
        if [i for g in groups for i in g] != list(range(n)):
            fail("%s: groups do not list 0..n-1 in order" % it["id"])
        prefix = it["setup"] + "\n" if it.get("setup") else ""
        allowed = set()
        for parts in itertools.product(*[itertools.permutations(g) for g in groups]):
            allowed.add(tuple(i for p in parts for i in p))
        for order in allowed:
            if passes(prefix + "\n".join(lines[i] for i in order) + "\n", it["tests"]):
                bump("parsons allowed orders pass")
            else:
                fail("%s: allowed order %s fails" % (it["id"], order))
        for order in indentation_orders(lines):
            if order in allowed:
                continue
            if passes(prefix + "\n".join(lines[i] for i in order) + "\n", it["tests"]):
                fail("%s: order %s passes but is not allowed" % (it["id"], order))
            else:
                bump("parsons other orders fail")
        for key in ("title", "goal", "note"):
            copy_check(it["id"] + "." + key, it[key])

    # D. breakit
    B = data["breakit"]
    if len(B) != 7:
        fail("breakit has %d items" % len(B))
    for it in B:
        cands = it["candidates"]
        if len(cands) != 4 or len({c["t"] for c in cands}) != 4:
            fail("%s: candidates must be 4 unique calls" % it["id"])
        if sum(1 for c in cands if c["breaks"]) != 1:
            fail("%s: breaking candidates != 1" % it["id"])
        for c in cands:
            got, want = run_call(it["code"], it["reference"], c["t"])
            breaks = got.startswith("error:") or got != want
            if (got, want, breaks) != (c["got"], c["want"], c["breaks"]):
                fail("%s %s: ran %r, stored %r" % (it["id"], c["t"], (got, want, breaks),
                                                   (c["got"], c["want"], c["breaks"])))
                continue
            if got.startswith("error:"):
                good_text = c["result"] == got[6:] + "로 멈춥니다."
            else:
                shown = "빈 리스트 []" if got == "[]" else got
                good_text = c["result"].startswith(shown) and ("정답은" in c["result"]) == breaks
                if breaks:
                    want_shown = "빈 리스트 []" if want == "[]" else want
                    good_text = good_text and c["result"].endswith("정답은 %s입니다." % want_shown)
            if good_text:
                bump("breakit candidates match")
            else:
                fail("%s %s: result text %r does not match %r" % (it["id"], c["t"], c["result"], got))
            copy_check(it["id"] + ".result", c["result"])
        for key in ("title", "ask", "lesson"):
            copy_check(it["id"] + "." + key, it[key])

    for k in sorted(COUNTS):
        print("%-36s %d" % (k, COUNTS[k]))
    if FAILS:
        print("FAILURES (%d):" % len(FAILS))
        for m in FAILS[:40]:
            print("  " + m)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
