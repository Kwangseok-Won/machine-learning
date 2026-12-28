// The question numbers are stable across the five midterm books. Keep the
// original framework examples available alongside small, editable experiments
// with the same operations. All data is created in the browser.
const numpy = "import numpy as np\n"
const random = numpy + "rng = np.random.default_rng(0)\n"
const softmax = random + "from scipy.special import softmax\n"

const experiments = {
  q131:
    numpy +
    `a = np.ones((32, 784), dtype=np.float32)
b = np.ones((784, 128), dtype=np.float32)
products = a[:, :, None] * b[None, :, :]
print(a.shape, "@", b.shape, "->", (a @ b).shape)
print(products.shape, np.allclose(products.sum(axis=1), a @ b))`,
  q132:
    numpy +
    `column = np.array([[0.], [10.], [20.]])
row = np.arange(1., 5.)
print(np.broadcast_shapes(column.shape, row.shape))
print(column + row)
print((column + np.arange(3)).shape)`,
  q133:
    numpy +
    `a = np.array([1., 2., 3.])
view, copy = a.view(), a.copy()
a[0] = 100
for b in (view, copy):
    print(b, "shared memory:", np.shares_memory(a, b))`,
  q134: `w, grad = 3., 0.
for step in range(3):
    grad += 2 * w  # d(w**2)/dw
    print(step + 1, grad)
grad = 0.
print("after reset:", grad, "w:", w)`,
  q135: `def loss(w):
    return 4 * w

w, lr = 3., 0.1
gradient = 4.
for candidate in [w, w - lr * gradient, w + lr * gradient]:
    print("w:", candidate, "loss:", loss(candidate))`,
  q136: `for lr in (0.01, 0.1, 0.5, 0.9, 1., 1.1):
    w = 5.
    losses = []
    for step in range(20):
        losses.append(round(w**2, 4))
        w -= lr * 2 * w
    print(lr, "factor:", round(1 - 2 * lr, 2), "loss:", losses[:3], losses[-1])`,
  q137:
    numpy +
    `# Compare the derivative of sum(x**2) with central differences.
def loss(x):
    return np.sum(x ** 2)

x = np.array([1., 2., 3.])
h = 1e-5
estimate = [(loss(x + d) - loss(x - d)) / (2 * h) for d in h * np.eye(len(x))]
print("float:", 2*x, np.round(estimate, 6))
print("integer step:", np.array([h], dtype=int))`,
  q138:
    numpy +
    `weight = np.zeros((128, 784))
bias = np.zeros(128)
print("weight:", weight.shape, weight.size)
print("bias:", bias.shape, bias.size)
print("total:", weight.size + bias.size)`,
  q139:
    random +
    `# Gradient tracking and training mode are separate switches.
x = np.arange(1., 9.)
for training, track_grad in [(True, False), (False, True)]:
    for _ in range(2):
        scale = (rng.random(x.size) >= 0.5) * 2 if training else np.ones_like(x)
        print("output:", x * scale, "gradient of sum:", scale if track_grad else None)`,
  q140:
    softmax +
    `logits = np.array([[2., 1., 0.1], [0.5, 0.5, 3.]])
target = [0, 2]
for scores in (logits, softmax(logits, axis=1)):
    probability = softmax(scores, axis=1)
    print(probability, "cross entropy:", -np.log(probability[range(2), target]).mean())`,
  q141:
    softmax +
    `scores = rng.normal(0, 0.1, (64, 10))
targets = rng.integers(10, size=64)
for scale in (0, 1, 100):
    p = softmax(scores * scale, axis=1)
    print(scale, -np.log(p[range(64), targets]).mean(), "baseline:", np.log(10))`,
  q142:
    random +
    `data = [(x, x*x) for x in range(10)]
print(len(data), data[3])
order = rng.permutation(len(data))
for start in range(0, len(order), 4):
    print([data[i] for i in order[start:start+4]])`,
  q143:
    random +
    `six = np.array([list(row) for row in
                [".....", ".###.", ".#...", ".###.", ".#.#.", ".###.", "....."]])
for training in (True, False):
    for _ in range(2):
        image = np.roll(six, rng.integers(-1, 2), axis=1) if training else six
        print("train" if training else "validation")
        print(*map("".join, image), sep="\\n")
print("rotated 180 degrees:", *map("".join, np.rot90(six, 2)), sep="\\n")`,
  q144:
    numpy +
    `samples = ["mlpt", "robot", "python"]
lengths = [len(s) for s in samples]
batch = np.zeros((len(samples), max(lengths)), dtype=int)
for i, text in enumerate(samples):
    batch[i, :len(text)] = [ord(c) - ord("a") + 1 for c in text]
print(batch)
print("lengths:", lengths, "mask:", batch != 0)`,
  q145:
    random +
    `x = np.ones(10000)
p = 0.5
for training in (True, True, False):
    out = x * (rng.random(x.size) >= p) / (1 - p) if training else x
    print("train:", training, out[:10], "mean:", out.mean())`,
  q146:
    numpy +
    `x = np.array([[1., 4.], [3., 8.], [5., 12.]])
mean, var = np.zeros(2), np.ones(2)
print("train:", (x - x.mean(0)) / np.sqrt(x.var(0) + 1e-5))
mean = 0.9 * mean + 0.1 * x.mean(0)
var = 0.9 * var + 0.1 * x.var(0, ddof=1)
print("running:", mean, var)
print("eval:", (x - mean) / np.sqrt(var + 1e-5))`,
  q147:
    random +
    `n = 64
inputs = rng.normal(size=(128, n))
for std in (0.01, 1., np.sqrt(2 / n)):
    x = inputs
    for layer in range(1, 11):
        x = np.maximum(0, x @ rng.normal(0, std, (n, n)))
        if layer in (1, 2, 5, 10):
            print(f"std={std:.3f}, layer={layer}, output std={x.std():.2e}")`,
  q148:
    numpy +
    `for gradient in ([3., 4., 12.], [3., 4.], [0.3, 0.4]):
    norm = np.linalg.norm(gradient)
    clipped = np.array(gradient) * min(1., 1. / norm)
    print(norm, clipped.round(4), np.linalg.norm(clipped))`,
  q149:
    numpy +
    `from numpy.lib.stride_tricks import sliding_window_view
for kernel, padding, stride in [(5, 0, 1), (5, 2, 1), (5, 0, 2)]:
    x = np.pad(np.ones((32, 32)), padding)
    windows = sliding_window_view(x, (kernel, kernel))[::stride, ::stride]
    output = windows.sum(axis=(-2, -1))
    print(output.shape, (32 + 2 * padding - kernel) // stride + 1)`,
  q150:
    numpy +
    `weights = np.zeros((16, 3, 3, 3))
bias = np.zeros(16)
for side in (8, 32, 224):
    print("output:", (16, side - 2, side - 2), "parameters:", weights.size + bias.size)`,
  q151:
    numpy +
    `from numpy.lib.stride_tricks import sliding_window_view
x = np.arange(16 * 28 * 28).reshape(1, 16, 28, 28)
windows = sliding_window_view(x, (2, 2), axis=(2, 3))
for stride in (2, 1):
    y = windows[:, :, ::stride, ::stride].max(axis=(-2, -1))
    print(stride, y.shape, y[0, 0, :2, :2])`,
  q152: `# Scalar chain rule for f(x) = a*x and x + f(x).
for depth in (5, 21, 51):
    a = -0.1
    print(depth, "plain:", abs(a)**depth, "residual:", abs(1 + a)**depth)`,
  q153: `# ResNet-18 excluding the original classification layer.
body = 11_176_512
head = 512 * 10 + 10
for frozen_after_replacement in (False, True):
    trainable = 0 if frozen_after_replacement else head
    print("total:", body + head, "trainable:", trainable, f"{trainable/(body+head):.3%}")`,
  q154:
    numpy +
    `rgb = np.array([0.341, 0.5, 0.7])
for mean, std in [([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]), ([0.5]*3, [0.5]*3)]:
    print((rgb - mean) / std)`,
  q155:
    random +
    `# Freezing weights alone does not freeze BatchNorm's running mean.
batch = rng.normal(2, 3, (8, 4))
for training in (True, False):
    mean = np.zeros(4)
    for _ in range(5):
        if training:
            mean = 0.9 * mean + 0.1 * batch.mean(0)
    print("training:", training, "running mean:", mean)`,
  q156: `# Gradient along a recurrent path with a constant retention factor.
for factor in (0.5, 0.9, 0.99):
    print(factor, [f"{factor**(99-t):.3e}" for t in (99, 95, 90, 80, 50, 0)])`,
  q157: `inputs, hidden = 28, 20
for name, gates in [("RNN", 1), ("GRU", 3), ("LSTM", 4)]:
    params = gates * hidden * (inputs + hidden + 2)
    print(name, params, "bidirectional:", params * 2)`,
  q158:
    numpy +
    `x = np.arange(6.)
changed = x.copy()
changed[4:] += 1
for seq in (x, changed):
    forward = np.cumsum(seq)
    backward = np.cumsum(seq[::-1])[::-1]
    print("one-way:", forward, "two-way:", np.stack([forward, backward], axis=1))`,
}

const models = {
  q159:
    softmax +
    `for d in (4, 64, 256):
    q = rng.normal(size=(256, 1, d))
    k = rng.normal(size=(256, 8, d))
    scores = (q * k).sum(-1)
    for scale in (1., np.sqrt(d)):
        p = softmax(scores / scale, axis=-1)
        print(d, scale, "std:", (scores / scale).std(), "peak:", p.max(1).mean())`,
  q160:
    softmax +
    `scores = rng.normal(size=(5, 5))
visible = np.tri(5, dtype=bool)
for p in (softmax(np.where(visible, scores, -np.inf), axis=1),
          softmax(scores, axis=1) * visible):
    print(p.round(3), "row sums:", p.sum(1))`,
  q161:
    softmax +
    `def attention(x):
    return softmax(x @ x.T / np.sqrt(x.shape[1]), axis=1) @ x

tokens = rng.normal(size=(5, 8))
order = [1, 0, 4, 3, 2]
for pos in (np.zeros_like(tokens), rng.normal(size=tokens.shape)):
    print(np.allclose(attention(tokens + pos)[order], attention(tokens[order] + pos)))`,
  q162: `c = 64
attention = [(c, 3*c), (c, c)]
feed_forward = [(c, 4*c), (4*c, c)]
for layers in (attention, feed_forward, attention + feed_forward):
    weights = sum(m * n for m, n in layers)
    print("weights:", weights, "with biases:", weights + sum(n for m, n in layers))`,
  q163: `# Split unknown words into known subwords.
words = {"play", "playing", "replay", "work", "working"}
pieces = {"re", "play", "work", "ing"}
for word in ("playing", "reworking"):
    rest, tokens = word, []
    while rest:
        token = max((p for p in pieces if rest.startswith(p)), key=len, default="")
        if not token:
            tokens.append("[UNK]")
            break
        tokens.append(token)
        rest = rest[len(token):]
    print(list(word), word if word in words else "[UNK]", tokens)`,
  q164:
    softmax +
    `tokens = np.array([2, 11, 12, 3, 0, 0, 0, 0])
embedding = rng.normal(size=(13, 8))
scores = embedding[tokens] @ embedding[tokens[0]]
mask = tokens != 0
alone = softmax(scores[mask]) @ embedding[tokens[mask]]
for logits in (np.where(mask, scores, -np.inf), scores):
    pooled = softmax(logits) @ embedding[tokens]
    print("matches unpadded:", np.allclose(pooled, alone))`,
  q165:
    random +
    `base = rng.normal(size=(6, 6))
target = base + rng.normal(size=(6, 2)) @ rng.normal(size=(2, 6))
a = rng.normal(size=(2, 6))
b = np.zeros((6, 2))
print("same at start:", np.allclose(base + b @ a, base))
for step in range(101):
    delta = base + b @ a - target
    da, db = b.T @ delta, delta @ a.T
    if step in (0, 1, 100):
        print(step, np.mean(delta**2), np.linalg.norm(da), np.linalg.norm(db))
    a -= 0.05 * da
    b -= 0.05 * db`,
  q166: `d = 1000
for rank in (2, 8, 16, 64):
    trainable = d * rank + rank * d
    print("rank:", rank, "parameters:", trainable, "share:", f"{trainable / d**2:.1%}")`,
  q167:
    random +
    `# Same random noise for both sides of the numerical derivative.
mu, sigma = 1., 0.5
noise = rng.normal(size=5)
def draw(mu):
    return mu + sigma * noise

z = draw(mu)
print("sample:", z)
print("d(z**2)/d(mu):", 2*z)
h = 1e-5
print("finite difference:", (draw(mu+h)**2 - draw(mu-h)**2) / (2*h))`,
  q168:
    random +
    `# Forward diffusion and inversion with the original vs. estimated noise.
x0 = np.array([-1., 1.])
noise = rng.normal(size=x0.shape)
alpha_bar = np.cumprod(1 - np.linspace(1e-4, 0.05, 200))
for t in (0, 99, 199):
    a = alpha_bar[t]
    xt = np.sqrt(a)*x0 + np.sqrt(1-a)*noise
    print(t, "noisy:", xt)
    for estimate in (noise, noise + 0.1):
        print("recovered:", (xt - np.sqrt(1-a)*estimate)/np.sqrt(a))`,
  q169:
    numpy +
    `for dtype in (np.float32, np.float16):
    info = np.finfo(dtype)
    print(dtype, info.max, info.tiny, info.eps)
grad = np.array([3e-9, 1e-8, 2e-6, 0.5])
for scale in (1, 65536):
    print(scale, (grad * scale).astype(np.float16).astype(np.float32) / scale)`,
  q170: `import asyncio
from time import perf_counter

async def job():
    await asyncio.sleep(0.05)

start = perf_counter()
task = asyncio.create_task(job())
print("submitted:", perf_counter() - start)
await task
print("finished:", perf_counter() - start)`,
  q171:
    random +
    `x = rng.normal(size=(64, 10))
y = rng.normal(size=64)
w = rng.normal(size=10)
def gradient(ids):
    return 2 * x[ids].T @ (x[ids] @ w - y[ids]) / len(ids)

batch = np.arange(64)
chunks = [gradient(ids) for ids in np.split(batch, 4)]
for total in (np.mean(chunks, axis=0), np.sum(chunks, axis=0)):
    print(np.linalg.norm(total) / np.linalg.norm(gradient(batch)))`,
  q172:
    numpy +
    `n = (1000 + 1) * 1000 + (1000 + 1) * 10
for name, state in [("SGD", 0), ("Momentum", 1), ("Adam", 2)]:
    per_parameter = (2 + state) * np.dtype(np.float32).itemsize
    print(name, per_parameter, "bytes per parameter,", n * per_parameter, "bytes total")`,
  q174: `from random import Random
def train(w, momentum, rng, steps):
    for _ in range(steps):
        momentum = 0.9 * momentum + 2 * (w - rng.random())
        w -= 0.1 * momentum
    return w, momentum

target, _ = train(1., 0., Random(0), 4)
rng = Random(0)
w, momentum = train(1., 0., rng, 2)
for state, random_state in [(0., None), (momentum, None), (momentum, rng.getstate())]:
    resumed = Random(0)
    if random_state:
        resumed.setstate(random_state)
    final, _ = train(w, state, resumed, 2)
    print("difference:", abs(target - final))`,
  q176:
    random +
    `# Compare calibration on training data with dynamic scaling.
def quantized(x, max_abs):
    scale = max_abs / 127
    q = np.clip(np.round(x / scale), -127, 127).astype(np.int8)
    return q, q * scale

train = rng.random((256, 16), dtype=np.float32)
batch = rng.random((8, 16), dtype=np.float32) * 1.5
for calibration in (train, batch):
    q, restored = quantized(batch, np.abs(calibration).max())
    print(batch.nbytes, q.nbytes, "mean error:", np.mean(np.abs(batch - restored)))`,
  q177:
    numpy +
    `from pathlib import Path
np.save("weight.npy", np.array([[1., 2.], [3., 4.]]))
def load():
    global loads
    loads += 1
    return np.load("weight.npy")

for reuse in (False, True):
    loads = 0
    model = load() if reuse else None
    for _ in range(20):
        weight = model if reuse else load()
        label = np.argmax(weight @ [1., 2.])
    print("label:", label, "loads:", loads)`,
  q178: `import asyncio, time

async def predict(blocking):
    if blocking:
        # Model a small amount of synchronous CPU work in the event loop.
        sum(i * i for i in range(10000))
    else:
        await asyncio.sleep(0.05)
    finished.append(1)

async def health(start):
    print("health after", len(finished), "predictions:", round(time.perf_counter() - start, 3))

for blocking in (True, False):
    finished = []
    await asyncio.gather(*(predict(blocking) for _ in range(4)), health(time.perf_counter()))`,
  q180:
    random +
    `# A new item has no history, but its category can still match a user.
categories = np.array([0, 1, 0, 1, 1, 1])
visits = np.array([9, 2, 7, 3, 0, 0])
preferred = 1
relevant = {3, 5}
for scores in (visits, (categories == preferred) + rng.random(len(visits)) * 0.1):
    top = np.argsort(-scores)[:3]
    print(top, "recall@3:", len(relevant.intersection(top)) / len(relevant))`,
}

// These saved notebook attempts contain blanks or failed their own grading
// cells. Keep the given inputs and print calls, and leave assertions intact.
const solutions = {
  "p01-1-3": `n = 173
bin_s = bin(n)
oct_s = oct(n)
hex_s = hex(n)
from_bin = int("1011", 2)
print(bin_s, oct_s, hex_s, from_bin)`,
  "p02-2-5": `line = "2026-09-11,서울,28.4,맑음"
parts = line.split(",")
date_text, city, temperature, weather = parts
temp = float(temperature)
year, month, day = map(int, date_text.split("-"))
is_hot = temp >= 28
print(city, temp, year, month, is_hot)`,
  "p02-2-6": `name = "하늘"
score = 92
item = "연필"
price = 500
qty = 3
line1 = f"{name}님의 점수는 {score}점입니다"
line2 = f"{item} {qty}개 = {price * qty}원"
average = 74.83
line3 = f"평균 {average:.1f}점"
print(line1)
print(line2)
print(line3)`,
  "p02-4-4": `a = 0
b = 5
r1 = a or b
r2 = a and b
r3 = not a
r4 = True or False and False
r5 = (True or False) and False
print(r1, r2, r3, r4, r5)`,
  "p02-4-1": `distance_m = 5400
is_night = True
fare = 4800 + max(0, distance_m - 2000) // 100 * 100
if is_night:
    fare = fare * 120 // 100
print(fare)`,
  "p02-4-5": `month = 11
n = -7
if month in (3, 4, 5):
    season = "봄"
elif month in (6, 7, 8):
    season = "여름"
elif month in (9, 10, 11):
    season = "가을"
else:
    season = "겨울"
abs_n = n if n >= 0 else -n
print(season, abs_n)`,
  "p02-5-2": `factorial = 1
powers = []
for i in range(5):
    factorial *= i + 1
    powers.append(2**i)
print(factorial, powers)`,
  "p02-5-4": `even_count = 0
for dan in range(2, 6):
    for i in range(1, 10):
        if (dan * i) % 2 == 0:
            even_count += 1
print(even_count)`,
  "p02-c1": `fib = [1, 1]
while fib[-1] + fib[-2] <= 100:
    fib.append(fib[-1] + fib[-2])
print(fib)`,
  "p02-5-1": `n = 9305
rest = n
digit_sum = 0
digit_count = 0
reversed_n = 0
while rest > 0:
    rest, digit = divmod(rest, 10)
    digit_sum += digit
    digit_count += 1
    reversed_n = 10 * reversed_n + digit
print(digit_sum, digit_count, reversed_n)`,
  "p02-5-3": `products = [("연필", 500), ("공책", 3000), ("가방", 25000), ("지우개", 700)]
found_name = ""
found_index = -1
for i, (name, price) in enumerate(products):
    if price > 10000:
        found_name, found_index = name, i
        break
print(found_name, found_index)`,
  "p02-5-5": `names = ["하늘", "민수", "지연"]
targets = ["민수", "도윤"]
results = []
for target in targets:
    for name in names:
        if name == target:
            results.append("찾음")
            break
    else:
        results.append("없음")
print(results)`,
  "p02-c3": `matrix = [
    [3, 7, 1],
    [9, 2, 8],
    [4, 6, 5],
]
max_value = matrix[0][0]
max_row = max_col = 0
for i, row in enumerate(matrix):
    for j, value in enumerate(row):
        if value > max_value:
            max_value, max_row, max_col = value, i, j
print(max_value, max_row, max_col)`,
  "p02-2-4": `text = "abcdefghij"
every2 = text[::2]
backwards = text[::-1]
middle = text[3:7]
last3 = text[-3:]
trimmed = text[1:-1]
first_half = text[:len(text) // 2]
print(every2, backwards, middle, last3, trimmed, first_half)`,
  "p02-c2": `palindromes = []
for n in range(100, 201):
    if str(n) == str(n)[::-1]:
        palindromes.append(n)
print(palindromes)`,
  "p02-3-4": `config = {
    "db": {"host": "localhost", "port": 5432},
    "debug": True,
}
host = config["db"]["host"]
config["db"]["port"] = 5433
port_after = config["db"]["port"]
keys = list(config)
has_debug = "debug" in config
print(host, port_after, keys, has_debug)`,
  "p02-5-6": `sales = [("과일", 3000), ("채소", 2000), ("과일", 1500), ("음료", 800), ("채소", 1200)]
totals = {}
for category, amount in sales:
    totals[category] = totals.get(category, 0) + amount
best_category = ""
best_amount = 0
for category, amount in totals.items():
    if amount > best_amount:
        best_category, best_amount = category, amount
print(totals, best_category)`,
  "p02-6-1": `records = [("하늘", "출석"), ("민수", "지각"), ("지연", "결석"), ("도윤", "출석"), ("서준", "지각")]
counts = {}
total_score = 0
absent_names = []
for name, status in records:
    counts[status] = counts.get(status, 0) + 1
    total_score += {"출석": 1, "지각": 0.5, "결석": 0}[status]
    if status == "결석":
        absent_names.append(name)
rate = round(total_score / len(records) * 100, 1)
print(counts, total_score, absent_names, rate)`,
  "p02-6-2": `text = "the quick brown fox jumps over the lazy dog the end"
words = text.split()
word_count = len(words)
unique_count = len(set(words))
the_count = words.count("the")
longest = ""
length_sum = 0
for word in words:
    length_sum += len(word)
    if len(word) > len(longest):
        longest = word
avg_len = round(length_sum / word_count, 2)
print(word_count, unique_count, the_count, longest, avg_len)`,
  "p02-3-5": `required = {"python", "git", "linux"}
mine = {"python", "git", "docker"}
missing = required - mine
extra = mine - required
is_ready = not missing
print(missing, extra, is_ready)`,
  "p03-1-3": `def show(value):
    print("값:", value)
returned = show(10)
is_none = returned is None
print(returned, is_none)`,
  "p03-5-5": `def is_prime(n: int):
    if n < 2:
        return False
    for divisor in range(2, int(n**0.5) + 1):
        if n % divisor == 0:
            return False
    return True

def primes_upto(limit: int):
    return [n for n in range(2, limit + 1) if is_prime(n)]
print(is_prime(97), primes_upto(30))`,
  "p03-5-6": `def digit_sum(n: int):
    return sum(int(digit) for digit in str(abs(n)))

def reverse_number(n: int):
    return int(str(abs(n))[::-1])
print(digit_sum(9305), reverse_number(9305))`,
  "p03-6-2": `def line_total(price: int, qty: int):
    return price * qty

def subtotal(cart):
    return sum(line_total(price, qty) for name, price, qty in cart)

def checkout(cart, rate=0.1, threshold=20000):
    amount = subtotal(cart)
    discount = int(amount * rate) if amount >= threshold else 0
    return {"subtotal": amount, "discount": discount, "total": amount - discount}
cart = [("아메리카노", 4500, 2), ("샌드위치", 6800, 1), ("쿠키", 2500, 3)]
print(checkout(cart))`,
  "p03-6-3": `def parse_line(line: str):
    parts = line.split(maxsplit=1)
    return tuple(parts) if len(parts) == 2 else ("UNKNOWN", line)

def count_levels(logs):
    counts = {}
    for level, message in map(parse_line, logs):
        counts[level] = counts.get(level, 0) + 1
    return counts

def errors_only(logs):
    return [message for level, message in map(parse_line, logs) if level == "ERROR"]
logs = ["INFO 서버 시작", "ERROR 디스크 가득참", "WARN 응답 지연", "ERROR 연결 끊김"]
print(count_levels(logs))
print(errors_only(logs))`,
  "p03-6-4": `def truncate(text: str, limit=10, suffix="..."):
    if len(text) <= limit:
        return text
    return text[:max(0, limit - len(suffix))] + suffix[:limit]

def initials(full_name: str):
    return "".join(part[0] + "." for part in full_name.split())

def repeat_join(word: str, times: int, sep="-"):
    return sep.join([word] * times)
print(truncate("가나다라마바사아자차카타"))
print(initials("김 하늘"), repeat_join("가", 3))`,
  "p03-c1": `def calc(a, b, op="+"):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/" and b != 0:
        return a / b
    return None
print(calc(3, 4), calc(10, 3, "/"), calc(1, 0, "/"))`,
  "p03-c2": `def has_digit(text):
    return any(c.isdigit() for c in text)

def has_alpha(text):
    return any(c.isascii() and c.isalpha() for c in text)

def check_password(pw, min_len=8):
    errors = []
    if len(pw) < min_len:
        errors.append("length")
    if not has_digit(pw):
        errors.append("digit")
    if not has_alpha(pw):
        errors.append("alpha")
    return errors
print(check_password("abc12345"), check_password("abc"))`,
  "p03-c3": `def row_sums(matrix):
    return [sum(row) for row in matrix]

def transpose(matrix):
    return [list(column) for column in zip(*matrix)]

def col_max(matrix, col):
    if not matrix or col < 0 or any(col >= len(row) for row in matrix):
        return None
    return max(row[col] for row in matrix)
m = [[1, 2], [3, 4], [5, 6]]
print(row_sums(m), transpose(m), col_max(m, 1))`,
  "p04-2-1": `def split_time(total_seconds: int) -> tuple[int, int]:
    return divmod(total_seconds, 60)
print(split_time(190))
minutes, seconds = split_time(190)
print(minutes, seconds)`,
  "p04-5-5": `def fib_upto(limit):
    a, b = 1, 1
    values = []
    while a <= limit:
        values.append(a)
        a, b = b, a + b
    return values
print(fib_upto(100))`,
  "p04-5-6": `def is_palindrome_number(n: int) -> bool:
    return n >= 0 and str(n) == str(n)[::-1]

def palindrome_numbers(start: int, end: int):
    return [n for n in range(start, end + 1) if is_palindrome_number(n)]
print(is_palindrome_number(121), palindrome_numbers(100, 150))`,
  "p04-c3": `def render_row(cells, widths):
    return " | ".join(str(value).ljust(width) for value, width in zip(cells, widths))

def render_table(rows, widths):
    return [render_row(row, widths) for row in rows]
print(repr(render_row(["a", "bb"], [3, 4])))
for line in render_table([["a", "bb"], ["c", "d"]], [3, 4]):
    print(repr(line))`,
  "p03-4-3": `score = 0

def add_score(n: int):
    global score
    score += n
add_score(10)
add_score(5)
print(score)`,
}

function midterm(id, source) {
  const code = source.textContent
  if (source.matches(".qcode.pdf > pre")) {
    if (id === "q30")
      return {
        expectedError: "UnboundLocalError",
        note: "함수 안에서 지역 변수 count에 값을 대입하기 전에 읽으면 발생하는 예외를 확인합니다.",
      }
    if (id === "q47")
      return {
        expectedError: "TypeError",
        note: "추상 메서드 area를 구현하지 않은 클래스의 인스턴스를 만들 때 발생하는 예외를 확인합니다.",
      }
  }
  if (code.includes("asyncio.run(main())") && ["q53", "q105"].includes(id))
    return {
      code: code.replace("asyncio.run(main())", "await main()"),
      note: "브라우저에서 실행 중인 이벤트 루프에 맞춰 await main()을 사용합니다.",
    }

  const alternative = experiments[id] ?? models[id]
  if (alternative && /^(?:from|import) (?:torch|onnx|tokenizers)/m.test(code)) {
    const required =
      {
        q163: "tokenizers",
        q170: "CUDA",
        q176: "ONNX Runtime",
        q177: "FastAPI와 PyTorch",
        q178: "FastAPI와 PyTorch",
      }[id] ?? "PyTorch"
    return {
      alternative,
      note: `원문은 ${required} 환경에서 실행합니다. 브라우저에서는 ${
        {
          q137: "중심 차분과 해석적 미분으로 기울기를 비교합니다.",
          q152: "스칼라 함수의 연쇄 법칙으로 잔차 연결의 효과를 비교합니다.",
          q156: "매 단계의 기울기 비율을 고정해 기울기 소실을 관찰합니다.",
          q158: "정방향과 역방향의 누적합으로 미래 입력의 영향을 확인합니다.",
          q163: "미리 정한 어휘로 문자, 단어, 서브워드 분할 결과를 비교합니다.",
          q168: "확산 과정에서 잡음을 더하고 추정 오차에 따른 복원 결과를 비교합니다.",
          q170: "비동기 작업의 제출 시간과 완료 시간을 비교합니다.",
          q176: "NumPy로 고정 스케일과 동적 스케일의 양자화 오차를 비교합니다.",
          q177: "작은 가중치 파일을 읽는 횟수로 모델 재사용의 효과를 확인합니다.",
          q178: "대기 방식이 이벤트 루프의 응답 시간에 미치는 영향을 비교합니다.",
          q180: "조회 이력이 없는 새 상품을 포함해 인기순 추천과 범주 기반 추천을 비교합니다.",
        }[id] ?? "같은 개념을 작은 계산 예제로 실습합니다."
      }`,
    }
  }

  switch (id) {
    case "q74":
      return {
        code: code.replace("n = 10**6", "n = 10**4"),
        note: "브라우저에서는 1만 개의 항목으로 리스트와 제너레이터의 메모리 사용량을 비교합니다.",
      }
    case "q100":
      return {
        note: "브라우저에서는 자식 프로세스 대신 runpy로 스크립트를 실행해 __name__을 확인합니다.",
        alternative:
          code
            .replace("import subprocess", "import runpy")
            .split("    for script in")[0] +
          `    sys.path.insert(0, folder)
    for script in ("cafe_utils.py", "main.py"):
        print("run:", script)
        runpy.run_path(str(Path(folder, script)), run_name="__main__")
    sys.modules.pop("cafe_utils", None)`,
      }
    case "q101":
      return {
        note: "브라우저에서는 runpy로 파일을 실행할 때와 모듈로 실행할 때의 상대 경로 import를 비교합니다.",
        alternative: code.replace("import subprocess", "import runpy").replace(
          /    done = subprocess\.run[^]*?\n\n\nwith /,
          `    sys.path.insert(0, str(root))
    try:
        if args[0] == "-m":
            runpy.run_module(args[1], run_name="__main__")
        else:
            runpy.run_path(str(root / args[0]), run_name="__main__")
    except ImportError as error:
        print(type(error).__name__, error)
    finally:
        sys.path.pop(0)
        for name in list(sys.modules):
            if name == "pkg" or name.startswith("pkg."):
                del sys.modules[name]


with `
        ),
      }
    case "q104":
      return {
        note: "브라우저에서는 time.sleep도 제어권을 넘길 수 있습니다. 동기 계산과 비동기 대기의 시작·종료 순서와 소요 시간을 비교합니다.",
        code: `import asyncio, time

async def job(i, yielding):
    print("start", i)
    if yielding:
        await asyncio.sleep(0.1)
    else:
        # Keep the loop busy for a short, bounded interval.
        stop = time.perf_counter() + 0.1
        while time.perf_counter() < stop:
            sum(range(100))
    print("end", i)

for yielding in (False, True):
    start = time.perf_counter()
    await asyncio.gather(*(job(i, yielding) for i in range(3)))
    print("elapsed:", round(time.perf_counter() - start, 3))`,
      }
    case "q109":
      return {
        note: "브라우저에서는 스레드나 프로세스를 만들 수 없어 코루틴의 동시 실행 수를 바꿉니다. 최대 동시 실행 수와 소요 시간을 비교하세요.",
        alternative: `import asyncio, time

async def compare(limit):
    slots = asyncio.Semaphore(limit)
    active = peak = 0
    async def fetch():
        nonlocal active, peak
        async with slots:
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.1)
            active -= 1
    start = time.perf_counter()
    await asyncio.gather(*(fetch() for _ in range(5)))
    print("peak:", peak, "elapsed:", round(time.perf_counter() - start, 2))

await compare(1)
await compare(3)`,
      }
    case "q115":
      return {
        note: "브라우저에서는 FastAPI 서버 없이 urllib.parse로 경로와 쿼리 매개변수를 구분합니다.",
        alternative: `from urllib.parse import parse_qs, urlsplit

def detail(restaurant_id: int, region: str | None = None):
    return {"restaurant_id": restaurant_id, "region": region}

for url in ("/restaurants/3?region=Seoul", "/restaurants/3"):
    parts = urlsplit(url)
    key = int(parts.path.split("/")[-1])
    query = parse_qs(parts.query)
    print(detail(key, query.get("region", [None])[0]))`,
      }
    case "q116":
      return {
        note: "브라우저에서는 FastAPI 서버 없이 입력값을 정수로 변환한 뒤 요청 처리 함수의 호출 횟수를 셉니다.",
        alternative: `calls = []

def create_review(rating):
    calls.append(rating)
    return {"rating": rating}

for data in ({"rating": "5"}, {"rating": "five"}):
    try:
        rating = int(data["rating"])
    except ValueError as error:
        print(422, "body.rating", error)
    else:
        print(201, create_review(rating))
print("path function ran", len(calls), "time(s)")`,
      }
  }
  return {}
}

const backup = `from pathlib import Path

def run(*args):
    if not args:
        return 2, "사용법: backup.sh <폴더>"
    folder = Path(args[0])
    if not folder.is_dir():
        return 1, "없는 폴더입니다"
    count = sum(path.is_file() for path in folder.glob("*.txt"))
    return 0, f"txt 파일 {count}개"`

function textProcessing(code) {
  return (
    code.split("def grep(")[0] +
    `def grep(text, word):
    return [line for line in text.splitlines() if word in line]

def count(text, word):
    return len(grep(text, word))

def field(line, n):
    return line.split()[n]

def levels(text):
    result = {}
    for line in text.splitlines():
        level = field(line, 2)
        result[level] = result.get(level, 0) + 1
    return result

def hosts_with_error(text):
    hosts = []
    for line in grep(text, "ERROR"):
        for token in line.split():
            if token.startswith("host="):
                host = token.removeprefix("host=")
                if host not in hosts:
                    hosts.append(host)
    return hosts`
  )
}

function tuples(code) {
  return code.replace(
    /def try_change\([^]*?(?=def test_)/,
    `def try_change(items: tuple[int, ...]):
    try:
        items[0] = 0
    except TypeError:
        return "바꿀 수 없음"


`
  )
}

// Call the published test functions explicitly so a failed assertion still
// stops the run. The two fixtures are supplied by the corresponding example.
function tests(code, implementation = "") {
  const calls = Array.from(
    code.matchAll(/^def (test_[^(]+)\((run_solution|tmp_path)?\):/gm),
    ([, name, fixture]) => `${name}(${fixture || ""})\nprint("PASS ${name}")`
  )
  const body = code.replace(/^from .* import .*$/gm, "").trim()
  return [implementation, body, ...calls].join("\n\n")
}

function exercise(id, source) {
  const code = source.textContent
  const label = source.previousElementSibling?.textContent ?? ""
  if (label.startsWith("채점 셀")) return {}
  if (label.startsWith("내 풀이") && Object.hasOwn(solutions, id))
    return {
      code: solutions[id],
      note: "기록된 풀이를 보완한 예시입니다. 채점 셀은 이 예시나 직접 편집한 코드를 검사합니다.",
    }

  // Only pair a test with the named example on its own page.
  function paired(example) {
    return source.ownerDocument
      .getElementById(example)
      ?.querySelector(".sol-body > pre:not(.out)")?.textContent
  }
  const testNote =
    "같은 페이지의 풀이와 테스트를 한 파일에서 실행합니다. 각 검사를 통과하면 PASS를 출력합니다."
  const inputLabel = source.nextElementSibling
  const stdin =
    inputLabel?.textContent.trim() === "표준 입력으로 준 값"
      ? inputLabel.nextElementSibling.textContent + "\n"
      : undefined
  switch (id) {
    case "s-search":
      return {
        stdin,
        code: code.replace(
          /if s\.find\(ch\).*\n +print\(s\.index\(.*\n/,
          'if s.find(ch) != -1:\n    print(f"{ch}의 위치: {s.index(ch)}")\n'
        ),
        note: "find의 반환값이 -1인지 확인한 뒤 찾은 문자열의 첫 위치를 출력합니다.",
      }
    case "s-try-except":
      return {
        stdin,
        code: code
          .slice(code.indexOf("try:\n"))
          .replace("except:", "except ValueError:")
          .replace("    raise\n", ""),
        note: "숫자가 아닌 값을 입력하면 ValueError만 처리한 뒤 프로그램을 계속합니다.",
      }
    case "s-py-mini04-roster":
      return {
        code: code.replace("from solution import sorted_scores", "").trim(),
        note: "풀이에서 쓰지 않는 외부 모듈 import를 제외했습니다.",
      }
    case "s-py-lab04c-tuple":
      return {
        code: tuples(code),
        note: "튜플을 바꿀 때 발생하는 TypeError를 처리한 뒤 문제에서 요청한 문자열을 반환합니다.",
      }
    case "s-fileio":
      return {
        files: { "test.txt": "abc\n123\n456\n" },
        note: "실행할 때마다 예시 파일 test.txt를 준비합니다. 처음 열 글자를 읽어 보세요.",
      }
    case "t-assert-fail":
      return {
        expectedError: "AssertionError",
        note: "점수가 90점에 못 미칠 때 assert가 실행을 멈추는 과정을 확인합니다.",
      }
    case "s-lx-lab04-textproc":
      return {
        code:
          textProcessing(code) +
          "\n\nprint(levels(LOG), hosts_with_error(LOG))",
        note: "로그에서 단계별 줄 수와 오류가 난 호스트를 구하는 예시입니다.",
      }
    case "s-lx-lab07-script":
    case "t-test-lx-lab07-script":
      return {
        alternative:
          id === "s-lx-lab07-script"
            ? backup +
              '\n\nPath("memo.txt").write_text("test")\nprint(run("."))'
            : tests(
                code,
                backup + '\n\ntmp_path = Path("sample")\ntmp_path.mkdir()'
              ),
        note: "브라우저에서는 Bash를 실행할 수 없어 pathlib으로 파일을 세고 종료 코드와 메시지를 확인합니다.",
      }
    case "t-test-py-lab04c-tuple": {
      const implementation = paired("s-py-lab04c-tuple")
      if (implementation)
        return {
          code: tests(code, tuples(implementation).split("def test_")[0]),
          note: testNote,
        }
      break
    }
    case "t-test-py-lab11-inherit": {
      const implementation = paired("s-py-lab11-inherit")
      if (implementation)
        return {
          code: tests(code, implementation.split("whitey =")[0]),
          note: testNote,
        }
      break
    }
    case "t-test-lx-lab04-textproc": {
      const implementation = paired("s-lx-lab04-textproc")
      if (implementation)
        return {
          code: tests(code, textProcessing(implementation)),
          note: testNote,
        }
      break
    }
    case "t-test-py-lab06-condition":
      return {
        code: tests(
          code,
          `def run_solution(cart_total, is_member):
    if cart_total >= 50000:
        shipping = 0
    else:
        shipping = 2500 if is_member else 3500
    return {"shipping": shipping}`
        ),
        note: "배송비를 계산하는 run_solution을 함께 정의하고 다섯 가지 조건을 검사합니다.",
      }
    case "t-test-py-lab15-testing":
      return {
        alternative: tests(
          code
            .replace("import pytest", "")
            .replace(
              "with pytest.raises(ValueError):\n            grade(value)",
              "try:\n            grade(value)\n        except ValueError:\n            continue\n        raise AssertionError(value)"
            ),
          `def grade(score):
    if not 0 <= score <= 100:
        raise ValueError(score)
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    return "F"

def cases():
    return [(90, "A"), (89, "B"), (70, "C"), (79, "C"), (95, "A")]

def invalid_inputs():
    return [-1, 101]`
        ),
        note: "연습문제 1의 등급 계산 풀이를 함께 실행합니다. pytest의 예외 검사를 try와 except로 확인합니다.",
      }
    case "t-test-math":
      return {
        code: tests(code),
        note: "세 테스트 함수를 직접 호출해 덧셈 결과를 확인합니다.",
      }
  }
  return stdin ? { stdin } : {}
}

// Each answer-key function needs a call to exercise its body. Use the second
// edge case in guide/make_ladder.py EDGES, also shown in the public hints.
// Inputs and independently checked expected values are Python literals.
const sampleCalls = {
  120812: ["[1, 1, 2, 2]", "-1"],
  120853: ["'-3 5 Z'", "-3"],
  120861: ["['right', 'right'], [3, 5]", "[1, 0]"],
  120866: ["[[1]]", "0"],
  12906: ["[4, 4, 4]", "[4]"],
  1845: ["[5, 5, 5, 5]", "1"],
  42576: ["['a', 'b', 'a'], ['a', 'b']", "'a'"],
  42748: ["[3, 1, 2], [[1, 3, 3], [2, 2, 1]]", "[3, 1]"],
  86491: ["[[1, 10], [10, 1]]", "10"],
  42840: ["[2]", "[2]"],
  42862: ["4, [2, 3], [3, 4]", "3"],
  12939: ["'10 9'", "'9 10'"],
  12951: ["'3PEOPLE'", "'3people'"],
  70129: ["'10'", "[1, 1]"],
  12924: ["2", "1"],
  12911: ["2", "4"],
  12941: ["[1, 2], [3, 4]", "10"],
  138476: ["3, [1, 1, 2, 2, 3, 3]", "2"],
  42577: ["['123', '12']", "False"],
  42578: ["[['a', 'hat'], ['b', 'top']]", "3"],
  12915: ["['b', 'a'], 0", "['a', 'b']"],
  42746: ["[3, 30, 34]", "'34330'"],
  42747: ["[10]", "1"],
  12909: ["'('", "False"],
  12973: ["'abba'", "1"],
  76502: ["'()'", "1"],
  154539: ["[3, 1, 1, 2]", "[-1, 2, 2, -1]"],
  42584: ["[3, 2, 1]", "[1, 1, 0]"],
  159994: ["['a', 'b'], ['c'], ['b', 'a']", "'No'"],
  42586: ["[99, 1], [1, 1]", "[1, 1]"],
  42587: ["[2, 1, 2], 1", "3"],
  42583: ["2, 1, [1, 1]", "5"],
  1844: ["[[1, 0], [0, 1]]", "-1"],
  154540: ["['1X1', 'X1X', '1X1']", "[1, 1, 1, 1, 1]"],
  159993: ["['SOOOO', 'OOXOO', 'OXLXO', 'OOXOO', 'OOOOE']", "-1"],
  154538: ["1, 4, 3", "1"],
  169199: ["['RG.', '...', '...']", "-1"],
  43165: ["[1, 1], 1", "0"],
  42842: ["12, 4", "[4, 4]"],
  42839: ["'11'", "1"],
  87946: ["50, [[50, 40], [20, 10], [20, 10]]", "2"],
  84512: ["'E'", "782"],
  86971: ["3, [[1, 2], [2, 3]]", "1"],
  42626: ["[0, 0], 1", "-1"],
  42885: ["[40, 40, 60, 60], 100", "2"],
  42883: ["'1111', 2", "'11'"],
  42860: ["'BAAAB'", "3"],
  12945: ["3", "2"],
  12914: ["2", "2"],
  12900: ["3", "3"],
  12913: ["[[1, 1, 1, 9], [1, 1, 1, 9]]", "10"],
}

function answer(id, code) {
  const number = id.slice("code-".length)
  if (!Object.hasOwn(sampleCalls, number)) return {}
  const [args, expected] = sampleCalls[number]
  return {
    code: `${code}

result = s${number}(${args})
print(result)
assert result == ${expected}`,
    note: "사다리 힌트의 입력으로 함수를 호출해 결과를 확인합니다. 입력을 바꾸면 assert의 기대값도 함께 바꾸세요.",
  }
}

export function examContext(source) {
  const id = source.closest("[id]")?.id ?? ""
  if (source.matches(".prob pre.code")) return answer(id, source.textContent)
  if (source.matches(".sol-body > pre")) return exercise(id, source)
  if (source.matches(".qcode.pdf > pre, pre.cb") && /^q\d+$/.test(id))
    return midterm(id, source)
  return {}
}
