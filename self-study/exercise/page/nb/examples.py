"""Optional examples for the existing cells, keyed by notebook and zero-based cell index.
The page builder reads each # %% block as source. Each runs in its own notebook, never as this file.
The practice data matches the instructor's unchanged grading cells.
"""

# %% 2026-09-09 1
a = (1, 2, 3)
try:
    a[0] = 4
except TypeError as error:
    print(error)

a = list(a)
a[0] = 4
print(a, len(a))

# %% 2026-09-22 1
from time import perf_counter


def prime_printer_1(n):
    start = perf_counter()
    primes = []
    for candidate in range(2, n + 1):
        divisors = 0
        for prime in primes:
            if candidate % prime == 0:
                divisors += 1
        if divisors == 0:
            primes.append(candidate)
    return perf_counter() - start


for n in (100, 500, 1_000):
    print(f"{n}: {prime_printer_1(n):.6f} seconds")

# %% 2026-09-22 2
from time import perf_counter


def prime_printer_2(n):
    start = perf_counter()
    primes = []
    for candidate in range(2, n + 1):
        divisors = 0
        for divisor in range(2, candidate):
            if candidate % divisor == 0:
                divisors += 1
        if divisors == 0:
            primes.append(candidate)
    return perf_counter() - start


for n in (100, 500, 1_000):
    print(f"{n}: {prime_printer_2(n):.6f} seconds")

# %% 2026-09-23 11
import argparse

parser = argparse.ArgumentParser(prog="top", description="Show top lines from each file")
parser.add_argument("filenames", nargs="+")
parser.add_argument("-l", "--lines", type=int, default=10)
args = parser.parse_args(["-l", "5", "example.txt"])
print(args)

# %% 2026-09-23 16
import json

# Offline JSON examples based on the three saved timestamps, not a live clock.
responses = [
    '{"utc_iso": "2026-09-23T07:01:32Z"}',
    '{"datetime": "2026-09-23T16:01:33.770460+09:00"}',
    '{"datetime": "2026-09-23T16:01:34.050128+09:00"}',
]
print(json.loads(responses[0])["utc_iso"])
for response in responses[1:]:
    print("-" * 40)
    print(json.loads(response)["datetime"])

# %% 2026-09-23 19
from timeit import Timer

setup = "first = 1; second = 2"
print(Timer("temp = first; first = second; second = temp", setup).timeit())
print(Timer("first, second = second, first", setup).timeit())

# %% 2026-09-29 13
a_list = [1, "1"]
a_list += [2, "2"]
print(a_list)
help(list.__iadd__)

# %% 2026-09-29 23
class S:
    def __init__(self, value: int):
        self.__value = value

    def add(self, value: int) -> int:
        self.__value += value
        return self.__value


s = S(1)
print(s.add(2))
print(s.add(int("2")))

# %% 2026-09-29 25
from abc import ABC, abstractmethod


class Character(ABC):
    def __init__(self):
        self.hp = 100
        self.attack_power = 20

    def attack(self, other, attack_kind):
        other.get_damage(self.attack_power, attack_kind)

    @abstractmethod
    def get_damage(self, attack_power, attack_kind):
        pass


class Player(Character):
    def get_damage(self, attack_power, attack_kind):
        self.hp -= attack_power


class Player2(Character):
    def get_damage(self, attack_power, attack_kind):
        self.hp -= attack_power // 2


char1 = Player()
char2 = Player2()
char1.attack(char2, "normal")
print(char2.hp)

# %% 2026-10-06 17
import numpy as np


def vector_mean(vectors):
    return [sum(column) / len(vectors) for column in zip(*vectors, strict=True)]


vectors = [[1, 2], [3, 4], [5, 6]]
assert vector_mean(vectors) == [3, 4]
print(np.mean(vectors, axis=0))

# %% 2026-10-16 0
def solution(arr, query):
    for index, position in enumerate(query):
        if index % 2 == 0:
            arr = arr[:position + 1]
        else:
            arr = arr[position:]
    return arr


print(solution([0, 1, 2, 3, 4, 5], [4, 1, 2]))

# %% 2026-10-29 3
def solution(s):
    balance = 0
    for char in s:
        balance += 1 if char == "(" else -1
        if balance < 0:
            return False
    return balance == 0


for text in ["((()", "()()(", "()())", "()()", "(())()", ")()(", "(()("]:
    print(solution(text))

# %% 2026-11-04 10
def dfs(graph, start):
    visited = set()
    order = []
    stack = [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        stack.extend(reversed(graph[node]))
    return order


graph = {0: [1, 2], 1: [0, 3], 2: [0], 3: [1]}
print(dfs(graph, 0))

# %% 2026-11-04 11
rows, cols = 3, 4
r, c = 0, 1
dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
for dr, dc in dirs:
    nr, nc = r + dr, c + dc
    if 0 <= nr < rows and 0 <= nc < cols:
        print(nr, nc)

# %% 2026-11-04 13
from collections import deque


def solution(friends, start, end):
    graph = {}
    for a, b in friends:
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)

    dist = {start: 0}
    queue = deque([start])
    while queue:
        now = queue.popleft()
        if now == end:
            return dist[now]
        for nxt in graph.get(now, []):
            if nxt not in dist:
                dist[nxt] = dist[now] + 1
                queue.append(nxt)
    return -1


print(solution([(1, 2), (2, 3)], 1, 3))

# %% 4-mutables 8
x = [0, 1, 2, 3, 4, 5]
del x[2]
print(x)
del x
try:
    print(x)
except NameError as error:
    print(error)

# %% py-practice-01-datatypes-control 11
n = 173
bin_s = bin(n)
oct_s = oct(n)
hex_s = hex(n)
from_bin = int("1011", 2)
print(bin_s, oct_s, hex_s, from_bin)

# %% py-practice-02-datatypes-control 40
text = "abcdefghij"
every2 = text[::2]
backwards = text[::-1]
middle = text[3:7]
last3 = text[-3:]
trimmed = text[1:-1]
first_half = text[:len(text) // 2]
print(every2, backwards, middle, last3, trimmed, first_half)

# %% py-practice-02-datatypes-control 44
line = "2026-09-11,서울,28.4,맑음"
parts = line.split(",")
date_text = parts[0]
city = parts[1]
temp = float(parts[2])
year, month, day = map(int, date_text.split("-"))
is_hot = temp >= 28
print(city, temp, year, month, is_hot)

# %% py-practice-02-datatypes-control 48
name = "하늘"
score = 92
item = "연필"
price = 500
qty = 3
average = 74.83
line1 = f"{name}님의 점수는 {score}점입니다"
line2 = f"{item} {qty}개 = {price * qty}원"
line3 = f"평균 {average:.1f}점"
print(line1)
print(line2)
print(line3)

# %% py-practice-02-datatypes-control 65
config = {"db": {"host": "localhost", "port": 5432}, "debug": True}
host = config["db"]["host"]
config["db"]["port"] = 5433
port_after = config["db"]["port"]
keys = list(config)
has_debug = "debug" in config
print(host, port_after, keys, has_debug)

# %% py-practice-02-datatypes-control 69
required = {"python", "git", "linux"}
mine = {"python", "git", "docker"}
missing = required - mine
extra = mine - required
is_ready = not missing
print(missing, extra, is_ready)

# %% py-practice-02-datatypes-control 82
distance_m = 5400
is_night = True
fare = 4800 + max(0, distance_m - 2000) // 100 * 100
if is_night:
    fare = fare * 120 // 100
print(fare)

# %% py-practice-02-datatypes-control 94
a, b = 0, 5
r1 = a or b
r2 = a and b
r3 = not a
r4 = True or False and False
r5 = (True or False) and False
print(r1, r2, r3, r4, r5)

# %% py-practice-02-datatypes-control 98
month = 11
n = -7
if 3 <= month <= 5:
    season = "봄"
elif 6 <= month <= 8:
    season = "여름"
elif 9 <= month <= 11:
    season = "가을"
else:
    season = "겨울"
abs_n = n if n >= 0 else -n
print(season, abs_n)

# %% py-practice-02-datatypes-control 103
n = 9305
rest = n
digit_sum = digit_count = reversed_n = 0
while rest > 0:
    digit = rest % 10
    digit_sum += digit
    digit_count += 1
    reversed_n = reversed_n * 10 + digit
    rest //= 10
print(digit_sum, digit_count, reversed_n)

# %% py-practice-02-datatypes-control 107
factorial = 1
for i in range(1, 6):
    factorial *= i
powers = []
for i in range(5):
    powers.append(2 ** i)
print(factorial, powers)

# %% py-practice-02-datatypes-control 111
products = [("연필", 500), ("공책", 3000), ("가방", 25000), ("지우개", 700)]
found_name, found_index = "", -1
for index, (name, price) in enumerate(products):
    if price > 10000:
        found_name, found_index = name, index
        break
print(found_name, found_index)

# %% py-practice-02-datatypes-control 115
even_count = 0
for factor in range(2, 6):
    for i in range(1, 10):
        if factor * i % 2:
            continue
        even_count += 1
print(even_count)

# %% py-practice-02-datatypes-control 119
names = ["하늘", "민수", "지연"]
targets = ["민수", "도윤"]
results = []
for target in targets:
    for name in names:
        if name == target:
            results.append("찾음")
            break
    else:
        results.append("없음")
print(results)

# %% py-practice-02-datatypes-control 123
sales = [("과일", 3000), ("채소", 2000), ("과일", 1500), ("음료", 800), ("채소", 1200)]
totals = {}
for category, amount in sales:
    totals[category] = totals.get(category, 0) + amount
best_category = max(totals, key=totals.get)
print(totals, best_category)

# %% py-practice-02-datatypes-control 128
records = [("하늘", "출석"), ("민수", "지각"), ("지연", "결석"), ("도윤", "출석"), ("서준", "지각")]
points = {"출석": 1, "지각": 0.5, "결석": 0}
counts = {}
total_score = 0
absent_names = []
for name, status in records:
    counts[status] = counts.get(status, 0) + 1
    total_score += points[status]
    if status == "결석":
        absent_names.append(name)
rate = round(total_score / len(records) * 100, 1)
print(counts, total_score, absent_names, rate)

# %% py-practice-02-datatypes-control 132
text = "the quick brown fox jumps over the lazy dog the end"
words = text.split()
word_count = len(words)
unique_count = len(set(words))
the_count = words.count("the")
longest = ""
length_sum = 0
for word in words:
    if len(word) > len(longest):
        longest = word
    length_sum += len(word)
avg_len = round(length_sum / word_count, 2)
print(word_count, unique_count, the_count, longest, avg_len)

# %% py-practice-02-datatypes-control 137
fib = [1, 1]
while fib[-2] + fib[-1] <= 100:
    fib.append(fib[-2] + fib[-1])
print(fib)

# %% py-practice-02-datatypes-control 141
palindromes = []
for n in range(100, 201):
    if str(n) == str(n)[::-1]:
        palindromes.append(n)
print(palindromes)

# %% py-practice-02-datatypes-control 145
matrix = [[3, 7, 1], [9, 2, 8], [4, 6, 5]]
max_value = matrix[0][0]
max_row = max_col = 0
for row, values in enumerate(matrix):
    for col, value in enumerate(values):
        if value > max_value:
            max_value = value
            max_row, max_col = row, col
print(max_value, max_row, max_col)

# %% py-practice-03-function 11
def show(value):
    print("Value:", value)


returned = show(10)
is_none = returned is None
print(returned, is_none)

# %% py-practice-03-function 86
score = 0


def add_score(n):
    global score
    score += n


add_score(10)
add_score(5)
print(score)

# %% py-practice-03-function 111
from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    for divisor in range(2, isqrt(n) + 1):
        if n % divisor == 0:
            return False
    return True


def primes_upto(limit):
    return [n for n in range(2, limit + 1) if is_prime(n)]


print(is_prime(97), primes_upto(30))

# %% py-practice-03-function 115
def digit_sum(n):
    total = 0
    n = abs(n)
    while n:
        total += n % 10
        n //= 10
    return total


def reverse_number(n):
    result = 0
    n = abs(n)
    while n:
        result = result * 10 + n % 10
        n //= 10
    return result


print(digit_sum(9305), reverse_number(9305))

# %% py-practice-03-function 124
def line_total(price, qty):
    return price * qty


def subtotal(cart):
    return sum(line_total(price, qty) for name, price, qty in cart)


def checkout(cart, rate=0.1, threshold=20000):
    amount = subtotal(cart)
    discount = int(amount * rate) if amount >= threshold else 0
    return {"subtotal": amount, "discount": discount, "total": amount - discount}


cart = [("coffee", 4500, 2), ("sandwich", 6800, 1), ("cookie", 2500, 3)]
print(checkout(cart))

# %% py-practice-03-function 128
def parse_line(line):
    level, space, message = line.partition(" ")
    if not space:
        return "UNKNOWN", line
    return level, message


def count_levels(logs):
    counts = {}
    for log in logs:
        level, message = parse_line(log)
        counts[level] = counts.get(level, 0) + 1
    return counts


def errors_only(logs):
    errors = []
    for log in logs:
        level, message = parse_line(log)
        if level == "ERROR":
            errors.append(message)
    return errors


logs = ["INFO Server started", "ERROR Disk full", "WARN Timeout", "ERROR Disconnected"]
print(count_levels(logs))
print(errors_only(logs))

# %% py-practice-03-function 132
def truncate(text, limit=10, suffix="..."):
    if len(text) <= limit:
        return text
    return text[:max(0, limit - len(suffix))] + suffix[:limit]


def initials(full_name):
    return "".join(part[0] + "." for part in full_name.split())


def repeat_join(word, times, sep="-"):
    return sep.join([word] * times)


print(truncate("abcdefghijkl"))
print(initials("Ada Lovelace"), repeat_join("a", 3))

# %% py-practice-03-function 137
def calc(a, b, op="+"):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/" and b != 0:
        return a / b
    return None


print(calc(3, 4), calc(10, 3, "/"), calc(1, 0, "/"))

# %% py-practice-03-function 141
def has_digit(text):
    return any(ch.isdigit() for ch in text)


def has_alpha(text):
    return any(ch.isascii() and ch.isalpha() for ch in text)


def check_password(pw, min_len=8):
    errors = []
    if len(pw) < min_len:
        errors.append("length")
    if not has_digit(pw):
        errors.append("digit")
    if not has_alpha(pw):
        errors.append("alpha")
    return errors


print(check_password("abc12345"), check_password("abc"))

# %% py-practice-03-function 145
def row_sums(matrix):
    return [sum(row) for row in matrix]


def transpose(matrix):
    return [list(column) for column in zip(*matrix)]


def col_max(matrix, col):
    if not matrix or col < 0 or col >= len(matrix[0]):
        return None
    return max(row[col] for row in matrix)


m = [[1, 2], [3, 4], [5, 6]]
print(row_sums(m), transpose(m), col_max(m, 1))

# %% py-practice-04-function 111
def fib_upto(limit):
    a, b = 1, 1
    result = []
    while a <= limit:
        result.append(a)
        a, b = b, a + b
    return result


print(fib_upto(100))

# %% py-practice-04-function 115
def is_palindrome_number(n):
    return n >= 0 and str(n) == str(n)[::-1]


def palindrome_numbers(start, end):
    return [n for n in range(start, end + 1) if is_palindrome_number(n)]


print(is_palindrome_number(121), palindrome_numbers(100, 150))

# %% py-practice-04-function 145
def render_row(cells, widths):
    return " | ".join(str(cell).ljust(width) for cell, width in zip(cells, widths))


def render_table(rows, widths):
    return [render_row(row, widths) for row in rows]


print(repr(render_row(["a", "bb"], [3, 4])))
for line in render_table([["a", "bb"], ["c", "d"]], [3, 4]):
    print(repr(line))
