"""crosscheck.py - compares solutions.py with slow brute-force versions.

Each brute force below is written a different way from the answer key (it tries
every choice, uses a closed formula, or simulates step by step). Both run on the
same random small inputs that respect the problem's constraints.

    python -I -B -X utf8 crosscheck.py          # 300 random inputs per problem
    python -I -B -X utf8 crosscheck.py 1000     # more rounds
"""
import copy
import functools
import importlib.util
import itertools
import os
import random
import sys
from collections import Counter
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("solutions", os.path.join(HERE, "solutions.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
R = random.Random(20261113)


def reduce_pairs(s, pairs):
    """Deletes the given adjacent pairs until nothing changes."""
    prev = None
    while prev != s:
        prev = s
        for p in pairs:
            s = s.replace(p, "")
    return s


def is_prime(v):
    return v > 1 and all(v % d for d in range(2, int(v ** 0.5) + 1))


def word(alphabet, lo, hi):
    return "".join(R.choice(alphabet) for _ in range(R.randint(lo, hi)))


# ------------------------------------------------------------ brute forces
def b120812(a):
    top = Counter(a).most_common()
    return -1 if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]


def b120853(s):
    total = last = 0
    for t in s.split():
        if t == "Z":
            total -= last
        else:
            last = int(t)
            total += last
    return total


def b120866(b):
    n = len(b)
    return sum(1 for r in range(n) for c in range(n)
               if not any(b[i][j] for i in range(max(0, r - 1), min(n, r + 2))
                          for j in range(max(0, c - 1), min(n, c + 2))))


def b1845(nums):
    return max(len(set(c)) for c in itertools.combinations(nums, len(nums) // 2))


def b42862(n, lost, reserve):
    have = {s: (s not in lost) + (s in reserve) for s in range(1, n + 1)}
    givers = [s for s in have if have[s] == 2]
    best = 0
    for moves in itertools.product((-1, 0, 1), repeat=len(givers)):
        h = dict(have)
        for g, d in zip(givers, moves):
            if d and h.get(g + d) == 0:
                h[g + d] = 1
        best = max(best, sum(1 for v in h.values() if v))
    return best


def b86491(sizes):
    return min(max(s[f] for s, f in zip(sizes, fl)) * max(s[1 - f] for s, f in zip(sizes, fl))
               for fl in itertools.product((0, 1), repeat=len(sizes)))


def b12924(n):
    return sum(1 for a in range(1, n + 1) for b in range(a, n + 1) if (a + b) * (b - a + 1) == 2 * n)


def b12941(a, b):
    return min(sum(x * y for x, y in zip(a, p)) for p in itertools.permutations(b))


def b138476(k, t):
    cnt = list(Counter(t).values())
    return next(r for r in range(1, len(cnt) + 1)
                if any(sum(c) >= k for c in itertools.combinations(cnt, r)))


def b42577(pb):
    return not any(a != b and b.startswith(a) for a in pb for b in pb)


def b42746(nums):
    return str(int(max("".join(p) for p in itertools.permutations(map(str, nums)))))


def b42747(c):
    return max(h for h in range(len(c) + 1) if sum(x >= h for x in c) >= h)


def b12909(s):
    return reduce_pairs(s, ("()",)) == ""


def b12973(s):
    return 1 if reduce_pairs(s, [ch * 2 for ch in "abc"]) == "" else 0


def b76502(s):
    return sum(reduce_pairs(s[i:] + s[:i], ("()", "[]", "{}")) == "" for i in range(len(s)))


def b154539(a):
    return [next((w for w in a[i + 1:] if w > v), -1) for i, v in enumerate(a)]


def b42584(p):
    n = len(p)
    out = []
    for i in range(n):
        drop = next((j for j in range(i + 1, n) if p[j] < p[i]), None)
        out.append(drop - i if drop is not None else n - 1 - i)
    return out


def b159994(c1, c2, goal):
    @functools.lru_cache(None)
    def go(i, j):
        g = i + j
        if g == len(goal):
            return True
        return bool((i < len(c1) and c1[i] == goal[g] and go(i + 1, j))
                    or (j < len(c2) and c2[j] == goal[g] and go(i, j + 1)))
    return "Yes" if go(0, 0) else "No"


def b42586(prog, speeds):
    prog, out, i = list(prog), [], 0
    while i < len(prog):
        prog = [p + s for p, s in zip(prog, speeds)]  # one more day of work
        done = 0
        while i < len(prog) and prog[i] >= 100:
            i += 1
            done += 1
        if done:
            out.append(done)
    return out


def b42587(pri, loc):
    q = list(enumerate(pri))
    order = 0
    while True:
        i, p = q.pop(0)
        if any(p < x for _, x in q):
            q.append((i, p))
        else:
            order += 1
            if i == loc:
                return order


def b42583(length, limit, trucks):
    waiting, on, t = list(trucks), [], 0
    while waiting or on:
        t += 1
        on = [(w, s) for w, s in on if t - s < length]  # a truck stays `length` seconds
        if waiting and sum(w for w, _ in on) + waiting[0] <= limit:
            on.append((waiting.pop(0), t))
    return t


def b154538(x, y, n):
    best = {x: 0}
    for v in range(x, y + 1):  # every operation makes the number bigger
        if v in best:
            for w in (v + n, v * 2, v * 3):
                if w <= y and best.get(w, 10 ** 9) > best[v] + 1:
                    best[w] = best[v] + 1
    return best.get(y, -1)


def b43165(nums, target):
    return sum(1 for signs in itertools.product((1, -1), repeat=len(nums))
               if sum(s * x for s, x in zip(signs, nums)) == target)


def b42842(brown, yellow):
    return next([w, h] for h in range(3, 60) for w in range(h, 60)
                if 2 * (w + h) - 4 == brown and (w - 2) * (h - 2) == yellow)


def b42839(numbers):
    have = Counter(numbers)
    return sum(1 for v in range(2, 10 ** len(numbers)) if not (Counter(str(v)) - have) and is_prime(v))


def b84512(word_):
    weight = (781, 156, 31, 6, 1)
    return sum(weight[i] * "AEIOU".index(c) + 1 for i, c in enumerate(word_))


def b86971(n, wires):
    best = n
    for skip in range(len(wires)):
        root = list(range(n + 1))

        def find(a):
            while root[a] != a:
                a = root[a]
            return a

        for i, (a, b) in enumerate(wires):
            if i != skip:
                root[find(a)] = find(b)
        size = sum(find(v) == find(1) for v in range(1, n + 1))
        best = min(best, abs(n - 2 * size))
    return best


def b42626(sc, k):
    a, count = sorted(sc), 0
    while a[0] < k:
        if len(a) < 2:
            return -1
        a = sorted(a[2:] + [a[0] + 2 * a[1]])
        count += 1
    return count


def b42885(people, limit):
    @functools.lru_cache(None)
    def best(rest):
        if not rest:
            return 0
        first, others = rest[0], rest[1:]
        out = 1 + best(others)
        for i, w in enumerate(others):
            if first + w <= limit:
                out = min(out, 1 + best(others[:i] + others[i + 1:]))
        return out
    return best(tuple(people))


def b42883(number, k):
    return max("".join(c) for c in itertools.combinations(number, len(number) - k))


def b42860(name):
    """Shortest walk of the cursor (BFS over position and cells still to change)."""
    n = len(name)
    updown = sum(min(ord(c) - 65, 91 - ord(c)) for c in name)
    start = (0, frozenset(i for i, c in enumerate(name) if c != "A" and i))
    dist, queue = {start: 0}, [start]
    for pos, left in queue:
        if not left:
            return updown + dist[(pos, left)]
        for step in (1, -1):
            cell = (pos + step) % n
            nxt = (cell, left - {cell})
            if nxt not in dist:
                dist[nxt] = dist[(pos, left)] + 1
                queue.append(nxt)
    return None


def b12913(land):
    return max(sum(row[c] for row, c in zip(land, cols))
               for cols in itertools.product(range(4), repeat=len(land))
               if all(a != b for a, b in zip(cols, cols[1:])))


def b_ones_twos(n, mod):
    """Ways to write n as an ordered sum of 1s and 2s, by counting the 2s."""
    return sum(comb(n - k, k) for k in range(n // 2 + 1)) % mod


def b12945(n):
    fib = [0, 1]
    for _ in range(n):
        fib.append(fib[-1] + fib[-2])
    return fib[n] % 1234567


# ------------------------------------------------------------ input makers
def g120853():
    tokens = [str(R.randint(-5, 9))]
    for _ in range(R.randint(0, 6)):
        if tokens[-1] != "Z" and R.random() < 0.4:
            tokens.append("Z")
        else:
            tokens.append(str(R.randint(-5, 9)))
    return (" ".join(tokens),)


def g42862():
    n = R.randint(2, 7)
    return (n, R.sample(range(1, n + 1), R.randint(1, n)), R.sample(range(1, n + 1), R.randint(1, n)))


def g138476():
    t = [R.randint(1, 4) for _ in range(R.randint(1, 8))]
    return (R.randint(1, len(t)), t)


def g159994():
    letters = R.sample("abcdefgh", R.randint(2, 8))
    cut = R.randint(1, len(letters) - 1)
    c1, c2 = letters[:cut], letters[cut:]
    if R.random() < 0.5:  # a valid interleaving, maybe cut short
        i = j = 0
        goal = []
        while i < len(c1) or j < len(c2):
            if j >= len(c2) or (i < len(c1) and R.random() < 0.5):
                goal.append(c1[i])
                i += 1
            else:
                goal.append(c2[j])
                j += 1
        goal = goal[:R.randint(2, len(goal))]
    else:
        goal = R.sample(letters, R.randint(2, len(letters)))
    return (c1, c2, goal)


def g42583():
    limit = R.randint(1, 10)
    return (R.randint(1, 4), limit, [R.randint(1, limit) for _ in range(R.randint(1, 5))])


def g154538():
    y = R.randint(2, 60)
    return (R.randint(1, y), y, R.randint(1, y - 1))


def g42842():
    h = R.randint(3, 20)
    w = R.randint(h, 25)
    return (2 * (w + h) - 4, (w - 2) * (h - 2))


def g86971():
    n = R.randint(2, 9)
    wires = [[R.randint(1, v - 1), v] for v in range(2, n + 1)]
    R.shuffle(wires)
    return (n, wires)


def g42885():
    people = [R.randint(40, 130) for _ in range(R.randint(1, 7))]
    return (people, R.randint(max(people) + 1, 240))


def g42883():
    length = R.randint(2, 8)
    number = str(R.randint(1, 9)) + word("0123456789", length - 1, length - 1)
    return (number, R.randint(1, length - 1))


POOL_42746 = [0, 0, 1, 2, 3, 5, 9, 10, 12, 20, 21, 30, 34, 90, 98, 100, 121, 212, 909, 999, 1000]


def pair_lists(lo, hi, vmax):
    k = R.randint(lo, hi)
    return ([R.randint(1, vmax) for _ in range(k)], [R.randint(1, vmax) for _ in range(k)])


CASES = {
    120812: (b120812, lambda: ([R.randint(0, 4) for _ in range(R.randint(1, 8))],)),
    120853: (b120853, g120853),
    120866: (b120866, lambda: (lambda n: ([[int(R.random() < 0.2) for _ in range(n)] for _ in range(n)],))(R.randint(1, 6))),
    1845: (b1845, lambda: ([R.randint(1, 4) for _ in range(2 * R.randint(1, 4))],)),
    42862: (b42862, g42862),
    86491: (b86491, lambda: ([[R.randint(1, 9), R.randint(1, 9)] for _ in range(R.randint(1, 6))],)),
    12924: (b12924, lambda: (R.randint(1, 300),)),
    12941: (b12941, lambda: pair_lists(1, 6, 9)),
    138476: (b138476, g138476),
    42577: (b42577, lambda: (list({word("12", 1, 4) for _ in range(R.randint(1, 6))}),)),
    42746: (b42746, lambda: ([R.choice(POOL_42746 + [R.randint(0, 1000)]) for _ in range(R.randint(1, 5))],)),
    42747: (b42747, lambda: ([R.randint(0, 8) for _ in range(R.randint(1, 7))],)),
    12909: (b12909, lambda: (word("()", 1, 10),)),
    12973: (b12973, lambda: (word("ab", 1, 12),)),
    76502: (b76502, lambda: (word("()[]{}", 1, 8),)),
    154539: (b154539, lambda: ([R.randint(1, 5) for _ in range(R.randint(4, 9))],)),
    42584: (b42584, lambda: ([R.randint(1, 5) for _ in range(R.randint(2, 9))],)),
    159994: (b159994, g159994),
    42586: (b42586, lambda: (lambda k: ([R.randint(1, 99) for _ in range(k)], [R.randint(1, 100) for _ in range(k)]))(R.randint(1, 6))),
    42587: (b42587, lambda: (lambda p: (p, R.randrange(len(p))))([R.randint(1, 4) for _ in range(R.randint(1, 7))])),
    42583: (b42583, g42583),
    154538: (b154538, g154538),
    43165: (b43165, lambda: ([R.randint(1, 5) for _ in range(R.randint(2, 8))], R.randint(1, 15))),
    42842: (b42842, g42842),
    42839: (b42839, lambda: (word("0123456789", 1, 4),)),
    84512: (b84512, lambda: (word("AEIOU", 1, 5),)),
    86971: (b86971, g86971),
    42626: (b42626, lambda: ([R.randint(0, 6) for _ in range(R.randint(2, 7))], R.randint(0, 30))),
    42885: (b42885, g42885),
    42883: (b42883, g42883),
    42860: (b42860, lambda: ("".join(R.choice("AAAAABCNYZ") for _ in range(R.randint(1, 9))),)),
    12913: (b12913, lambda: ([[R.randint(1, 9) for _ in range(4)] for _ in range(R.randint(1, 5))],)),
    12914: (lambda n: b_ones_twos(n, 1234567), lambda: (R.randint(1, 60),)),
    12900: (lambda n: b_ones_twos(n, 1000000007), lambda: (R.randint(1, 60),)),
    12945: (b12945, lambda: (R.randint(2, 200),)),
}


def main(argv):
    rounds = int(argv[0]) if argv else 300
    bad = []
    for lesson_id, (brute, make) in CASES.items():
        func = getattr(S, "s%d" % lesson_id)
        fails = 0
        for _ in range(rounds):
            args = make()
            got = func(*copy.deepcopy(args))
            want = brute(*copy.deepcopy(args))
            if got != want:
                fails += 1
                if fails <= 2:
                    print("MISMATCH %d args=%r got=%r want=%r" % (lesson_id, args, got, want))
        if fails:
            bad.append(lesson_id)
    print("crosscheck: %d problems x %d random inputs; problems with mismatches: %s"
          % (len(CASES), rounds, bad if bad else "none"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
