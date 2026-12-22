"""solutions.py - answer key for the 51 ladder problems.

One function s<lesson id>(...) per problem. Arguments follow the column order
of the sample table on the saved lesson page. verify.py runs every sample row
against these functions, and crosscheck.py compares them with slow brute-force
versions on random small inputs.

This file keeps the hints honest. The learner made it public on 2026-12-22.
"""
from collections import deque
from functools import cmp_to_key
from itertools import permutations, product
import heapq

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- stage 0
def s120812(array):
    """최빈값 구하기"""
    counts = {}
    for x in array:
        counts[x] = counts.get(x, 0) + 1
    best = max(counts.values())
    winners = [x for x, c in counts.items() if c == best]
    return winners[0] if len(winners) == 1 else -1


def s120853(s):
    """컨트롤 제트"""
    added = []  # numbers added so far; "Z" takes back the last one
    for token in s.split():
        if token == "Z":
            added.pop()
        else:
            added.append(int(token))
    return sum(added)


def s120861(keyinput, board):
    """캐릭터의 좌표"""
    moves = {"left": (-1, 0), "right": (1, 0), "up": (0, 1), "down": (0, -1)}
    max_x, max_y = board[0] // 2, board[1] // 2
    x = y = 0
    for key in keyinput:
        dx, dy = moves[key]
        nx, ny = x + dx, y + dy
        if -max_x <= nx <= max_x and -max_y <= ny <= max_y:
            x, y = nx, ny
    return [x, y]


def s120866(board):
    """안전지대"""
    n = len(board)
    danger = set()
    for r in range(n):
        for c in range(n):
            if board[r][c] == 1:
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < n and 0 <= nc < n:
                            danger.add((nr, nc))
    return n * n - len(danger)


# ---------------------------------------------------------------- stage 1
def s12906(arr):
    """같은 숫자는 싫어"""
    out = []
    for x in arr:
        if not out or out[-1] != x:
            out.append(x)
    return out


def s1845(nums):
    """폰켓몬"""
    return min(len(set(nums)), len(nums) // 2)


def s42576(participant, completion):
    """완주하지 못한 선수"""
    counts = {}
    for name in participant:
        counts[name] = counts.get(name, 0) + 1
    for name in completion:
        counts[name] -= 1
    for name, c in counts.items():
        if c > 0:
            return name
    return None


def s42748(array, commands):
    """K번째수"""
    return [sorted(array[i - 1:j])[k - 1] for i, j, k in commands]


def s86491(sizes):
    """최소직사각형"""
    long_side = max(max(w, h) for w, h in sizes)
    short_side = max(min(w, h) for w, h in sizes)
    return long_side * short_side


def s42840(answers):
    """모의고사"""
    patterns = [[1, 2, 3, 4, 5], [2, 1, 2, 3, 2, 4, 2, 5], [3, 3, 1, 1, 2, 2, 4, 4, 5, 5]]
    scores = [0, 0, 0]
    for i, a in enumerate(answers):
        for p, pattern in enumerate(patterns):
            if pattern[i % len(pattern)] == a:
                scores[p] += 1
    top = max(scores)
    return [p + 1 for p in range(3) if scores[p] == top]


def s42862(n, lost, reserve):
    """체육복"""
    need = set(lost) - set(reserve)
    spare = set(reserve) - set(lost)
    for r in sorted(spare):
        if r - 1 in need:
            need.remove(r - 1)
        elif r + 1 in need:
            need.remove(r + 1)
    return n - len(need)


# ---------------------------------------------------------------- stage 2
def s12939(s):
    """최댓값과 최솟값"""
    nums = [int(tok) for tok in s.split()]
    return "%d %d" % (min(nums), max(nums))


def s12951(s):
    """JadenCase 문자열 만들기"""
    out = []
    word_start = True
    for ch in s:
        if ch == " ":
            out.append(ch)
            word_start = True
        elif word_start:
            out.append(ch.upper())
            word_start = False
        else:
            out.append(ch.lower())
    return "".join(out)


def s70129(s):
    """이진 변환 반복하기"""
    rounds = zeros = 0
    while s != "1":
        ones = s.count("1")
        zeros += len(s) - ones
        s = bin(ones)[2:]
        rounds += 1
    return [rounds, zeros]


def s12924(n):
    """숫자의 표현"""
    count = 0
    for start in range(1, n + 1):
        total = 0
        k = start
        while total < n:
            total += k
            k += 1
        if total == n:
            count += 1
    return count


def s12911(n):
    """다음 큰 숫자"""
    ones = bin(n).count("1")
    m = n + 1
    while bin(m).count("1") != ones:
        m += 1
    return m


def s12941(A, B):
    """최솟값 만들기"""
    return sum(a * b for a, b in zip(sorted(A), sorted(B, reverse=True)))


# ---------------------------------------------------------------- stage 3
def s138476(k, tangerine):
    """귤 고르기"""
    counts = {}
    for size in tangerine:
        counts[size] = counts.get(size, 0) + 1
    kinds = 0
    for c in sorted(counts.values(), reverse=True):
        k -= c
        kinds += 1
        if k <= 0:
            break
    return kinds


def s42577(phone_book):
    """전화번호 목록"""
    numbers = set(phone_book)
    for number in phone_book:
        for i in range(1, len(number)):
            if number[:i] in numbers:
                return False
    return True


def s42578(clothes):
    """의상"""
    counts = {}
    for _name, kind in clothes:
        counts[kind] = counts.get(kind, 0) + 1
    answer = 1
    for c in counts.values():
        answer *= c + 1
    return answer - 1


# ---------------------------------------------------------------- stage 4
def s12915(strings, n):
    """문자열 내 마음대로 정렬하기"""
    return sorted(strings, key=lambda s: (s[n], s))


def s42746(numbers):
    """가장 큰 수"""
    def compare(a, b):
        if a + b > b + a:
            return -1
        if a + b < b + a:
            return 1
        return 0

    texts = sorted((str(v) for v in numbers), key=cmp_to_key(compare))
    if texts[0] == "0":
        return "0"
    return "".join(texts)


def s42747(citations):
    """H-Index"""
    h = 0
    for i, c in enumerate(sorted(citations, reverse=True), 1):
        if c >= i:
            h = i
        else:
            break
    return h


# ---------------------------------------------------------------- stage 5
def s12909(s):
    """올바른 괄호"""
    open_count = 0
    for ch in s:
        if ch == "(":
            open_count += 1
        else:
            if open_count == 0:
                return False
            open_count -= 1
    return open_count == 0


def s12973(s):
    """짝지어 제거하기"""
    stack = []
    for ch in s:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)
    return 0 if stack else 1


def s76502(s):
    """괄호 회전하기"""
    opener = {")": "(", "]": "[", "}": "{"}

    def ok(text):
        stack = []
        for ch in text:
            if ch in opener:
                if not stack or stack[-1] != opener[ch]:
                    return False
                stack.pop()
            else:
                stack.append(ch)
        return not stack

    return sum(1 for i in range(len(s)) if ok(s[i:] + s[:i]))


def s154539(numbers):
    """뒤에 있는 큰 수 찾기"""
    answer = [-1] * len(numbers)
    stack = []  # indexes still waiting for a bigger number
    for i, v in enumerate(numbers):
        while stack and numbers[stack[-1]] < v:
            answer[stack.pop()] = v
        stack.append(i)
    return answer


def s42584(prices):
    """주식가격"""
    n = len(prices)
    answer = [0] * n
    stack = []  # indexes whose price has not dropped yet
    for i, p in enumerate(prices):
        while stack and prices[stack[-1]] > p:
            j = stack.pop()
            answer[j] = i - j
        stack.append(i)
    for j in stack:
        answer[j] = n - 1 - j
    return answer


# ---------------------------------------------------------------- stage 6
def s159994(cards1, cards2, goal):
    """카드 뭉치"""
    i = j = 0
    for word in goal:
        if i < len(cards1) and cards1[i] == word:
            i += 1
        elif j < len(cards2) and cards2[j] == word:
            j += 1
        else:
            return "No"
    return "Yes"


def s42586(progresses, speeds):
    """기능개발"""
    answer = []
    release_day = 0
    for p, sp in zip(progresses, speeds):
        day = -((p - 100) // sp)  # ceil((100 - p) / sp)
        if day > release_day:
            answer.append(1)
            release_day = day
        else:
            answer[-1] += 1
    return answer


def s42587(priorities, location):
    """프로세스"""
    queue = deque((p, i) for i, p in enumerate(priorities))
    order = 0
    while queue:
        p, i = queue.popleft()
        if any(p < q for q, _ in queue):
            queue.append((p, i))
        else:
            order += 1
            if i == location:
                return order
    return None


def s42583(bridge_length, weight, truck_weights):
    """다리를 지나는 트럭"""
    bridge = deque([0] * bridge_length)  # one slot per unit of bridge
    waiting = deque(truck_weights)
    on_bridge = 0
    time = 0
    while waiting:
        time += 1
        on_bridge -= bridge.popleft()
        if on_bridge + waiting[0] <= weight:
            truck = waiting.popleft()
            bridge.append(truck)
            on_bridge += truck
        else:
            bridge.append(0)
    return time + bridge_length


# ---------------------------------------------------------------- stage 7
def s1844(maps):
    """게임 맵 최단거리"""
    n, m = len(maps), len(maps[0])
    dist = [[0] * m for _ in range(n)]
    dist[0][0] = 1
    queue = deque([(0, 0)])
    while queue:
        r, c = queue.popleft()
        if (r, c) == (n - 1, m - 1):
            return dist[r][c]
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and maps[nr][nc] == 1 and dist[nr][nc] == 0:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return -1


def s154540(maps):
    """무인도 여행"""
    n, m = len(maps), len(maps[0])
    seen = [[False] * m for _ in range(n)]
    totals = []
    for sr in range(n):
        for sc in range(m):
            if maps[sr][sc] == "X" or seen[sr][sc]:
                continue
            seen[sr][sc] = True
            queue = deque([(sr, sc)])
            total = 0
            while queue:
                r, c = queue.popleft()
                total += int(maps[r][c])
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < m and maps[nr][nc] != "X" and not seen[nr][nc]:
                        seen[nr][nc] = True
                        queue.append((nr, nc))
            totals.append(total)
    return sorted(totals) if totals else [-1]


def _steps(maps, start, goal):
    """Fewest moves between two cells of a grid of strings where "X" is a wall."""
    n, m = len(maps), len(maps[0])
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return dist[(r, c)]
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and maps[nr][nc] != "X" and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


def s159993(maps):
    """미로 탈출"""
    where = {}
    for r, row in enumerate(maps):
        for c, ch in enumerate(row):
            if ch in "SLE":
                where[ch] = (r, c)
    to_lever = _steps(maps, where["S"], where["L"])
    if to_lever == -1:
        return -1
    to_exit = _steps(maps, where["L"], where["E"])
    if to_exit == -1:
        return -1
    return to_lever + to_exit


def s154538(x, y, n):
    """숫자 변환하기"""
    dist = {x: 0}
    queue = deque([x])
    while queue:
        v = queue.popleft()
        if v == y:
            return dist[v]
        for nv in (v + n, v * 2, v * 3):
            if nv <= y and nv not in dist:
                dist[nv] = dist[v] + 1
                queue.append(nv)
    return -1


def s169199(board):
    """리코쳇 로봇"""
    n, m = len(board), len(board[0])
    start = goal = None
    for r in range(n):
        for c in range(m):
            if board[r][c] == "R":
                start = (r, c)
            elif board[r][c] == "G":
                goal = (r, c)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return dist[(r, c)]
        for dr, dc in DIRS:
            nr, nc = r, c
            while 0 <= nr + dr < n and 0 <= nc + dc < m and board[nr + dr][nc + dc] != "D":
                nr += dr
                nc += dc
            if (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


def s43165(numbers, target):
    """타겟 넘버"""
    def dfs(i, total):
        if i == len(numbers):
            return 1 if total == target else 0
        return dfs(i + 1, total + numbers[i]) + dfs(i + 1, total - numbers[i])

    return dfs(0, 0)


# ---------------------------------------------------------------- stage 8
def s42842(brown, yellow):
    """카펫"""
    total = brown + yellow
    for h in range(3, int(total ** 0.5) + 1):
        if total % h == 0:
            w = total // h
            if (w - 2) * (h - 2) == yellow:
                return [w, h]
    return None


def _is_prime(v):
    if v < 2:
        return False
    d = 2
    while d * d <= v:
        if v % d == 0:
            return False
        d += 1
    return True


def s42839(numbers):
    """소수 찾기"""
    made = set()
    for length in range(1, len(numbers) + 1):
        for p in permutations(numbers, length):
            made.add(int("".join(p)))
    return sum(1 for v in made if _is_prime(v))


def s87946(k, dungeons):
    """피로도"""
    best = 0
    for order in permutations(dungeons):
        left = k
        count = 0
        for need, cost in order:
            if left >= need:
                left -= cost
                count += 1
        best = max(best, count)
    return best


def s84512(word):
    """모음사전"""
    words = []
    for length in range(1, 6):
        for p in product("AEIOU", repeat=length):
            words.append("".join(p))
    words.sort()
    return words.index(word) + 1


def s86971(n, wires):
    """전력망을 둘로 나누기"""
    best = n
    for skip in range(len(wires)):
        graph = {v: [] for v in range(1, n + 1)}
        for idx, (a, b) in enumerate(wires):
            if idx != skip:
                graph[a].append(b)
                graph[b].append(a)
        seen = {1}
        queue = deque([1])
        while queue:
            v = queue.popleft()
            for w in graph[v]:
                if w not in seen:
                    seen.add(w)
                    queue.append(w)
        best = min(best, abs(n - 2 * len(seen)))
    return best


# ---------------------------------------------------------------- stage 9
def s42626(scoville, K):
    """더 맵게"""
    heap = list(scoville)
    heapq.heapify(heap)
    count = 0
    while heap[0] < K:
        if len(heap) < 2:
            return -1
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        heapq.heappush(heap, a + 2 * b)
        count += 1
    return count


def s42885(people, limit):
    """구명보트"""
    people = sorted(people)
    i, j = 0, len(people) - 1
    boats = 0
    while i <= j:
        if people[i] + people[j] <= limit:
            i += 1
        j -= 1
        boats += 1
    return boats


def s42883(number, k):
    """큰 수 만들기"""
    stack = []
    for digit in number:
        while k > 0 and stack and stack[-1] < digit:
            stack.pop()
            k -= 1
        stack.append(digit)
    if k > 0:
        stack = stack[:-k]
    return "".join(stack)


def s42860(name):
    """조이스틱"""
    n = len(name)
    updown = sum(min(ord(ch) - ord("A"), ord("Z") - ord(ch) + 1) for ch in name)
    move = n - 1
    for i in range(n):
        j = i + 1
        while j < n and name[j] == "A":
            j += 1
        # go right to i then back left to j, or go left to j first then right to i
        move = min(move, 2 * i + (n - j), i + 2 * (n - j))
    return updown + move


# ---------------------------------------------------------------- stage 10
def s12945(n):
    """피보나치 수"""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, (a + b) % 1234567
    return a


def s12914(n):
    """멀리 뛰기"""
    if n == 1:
        return 1
    a, b = 1, 2  # ways to reach step 1 and step 2
    for _ in range(n - 2):
        a, b = b, (a + b) % 1234567
    return b


def s12900(n):
    """2 x n 타일링"""
    if n == 1:
        return 1
    a, b = 1, 2  # ways to fill width 1 and width 2
    for _ in range(n - 2):
        a, b = b, (a + b) % 1000000007
    return b


def s12913(land):
    """땅따먹기"""
    prev = list(land[0])
    for row in land[1:]:
        cur = []
        for c in range(4):
            cur.append(row[c] + max(prev[j] for j in range(4) if j != c))
        prev = cur
    return max(prev)
