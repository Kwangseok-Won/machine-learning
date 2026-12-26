// Python slide exercises were excerpted from notebooks. Each run gets its own
// namespace. Supply only the definitions needed by that slide and example.
// Page and example numbers below match the printed exercise headings.
const ages = "ages = {'cm': 34, 'hj': 31, 'aa': 22}"
const people = "a = {'alice': [1, 2, 3], 'bob': 20, 'tony': 15}"
const numpy = "import numpy as np"
const pyplot = "import matplotlib.pyplot as plt"
const pandas = "import pandas as pd"

function expected(expectedError, note, prefix) {
  return { expectedError, note, prefix }
}

function basics(page, index, code) {
  switch (page) {
    case 20:
      if (index === 1)
        return expected(
          "TypeError",
          "문자열을 print에 할당한 뒤 함수처럼 호출할 때의 오류를 확인합니다."
        )
      return { prefix: 'print = "my name"' }
    case 22:
      if (index === 3) return { stdin: "hello!\n" }
      break
    case 23:
      if (index === 3) return { prefix: "x = 1" }
      break
    case 33:
      if (index > 1) return { prefix: "a = [1, 2, 3]\nb = a\nc = [1, 2, 3]" }
      break
    case 39:
      if (index === 2) return { prefix: "x = 0.1 * 0.1\ny = 0.01" }
      break
    case 40:
      if (code.includes("torch.isclose"))
        return {
          alternative: `${numpy}
a = np.array([float("inf"), 4])
b = np.array([float("inf"), 6])
print(np.isclose(a, b, rtol=0.5, atol=1e-8))`,
          note: "원문은 PyTorch가 필요합니다. 브라우저에서는 같은 값과 허용 오차로 NumPy의 isclose를 실습합니다.",
        }
      break
    case 45:
      if (index === 2) return { stdin: "cm\n" }
      break
    case 49:
      if (index === 6) return { prefix: "a = 1" }
      break
    case 59:
      return {
        code: code.replace("printt(", "print("),
        note: "교안의 printt 오타를 print로 고쳤습니다.",
      }
    case 60:
      if (index === 6) return { prefix: "a = 'abbbcc'" }
      if (index === 8 || index === 9) return { prefix: 'a = "abcDEf"' }
      if (index === 11) return { prefix: 'a = "Jimin is cute."' }
      break
    case 70:
      if (index === 1)
        return expected(
          "TypeError",
          "문자열의 한 글자를 직접 바꿀 때의 오류를 확인합니다."
        )
      break
    case 79:
      if (index === 4) return { prefix: "t = (1, 2, 3)" }
      break
    case 81:
      if (index === 2) return tupleAssignment("t = ('a', 'b', 'c', 'd', 'e')")
  }
}

function tupleAssignment(prefix) {
  return expected(
    "TypeError",
    "튜플의 원소에 새 값을 할당할 때의 오류를 확인합니다.",
    prefix
  )
}

function collections(page, index, code, original) {
  switch (page) {
    case 9:
      if (index === 1)
        return expected(
          "TypeError",
          "정수를 list에 전달할 때의 오류를 확인합니다."
        )
      if (index === 4)
        return { prefix: 'x = "hello world"\ny = list(x)\nz = str(y)' }
      break
    case 10:
      if (index === 3)
        return expected(
          "NameError",
          "del로 삭제한 이름 x를 다시 참조할 때의 오류를 확인합니다."
        )
      break
    case 11:
      if (index === 4 || index === 5) return { prefix: "a = [1, 2, 3]" }
      break
    case 12:
      if (index === 3)
        return expected(
          "TypeError",
          "정수와 문자열을 더할 때의 오류를 확인합니다."
        )
      break
    case 13:
      if (index === 3 || index === 4)
        return { prefix: "my_list = ['a', 'b', 'd', 'a', 'c', 'a']" }
      if (index === 7)
        return expected(
          "ValueError",
          "리스트에 없는 값을 index로 찾을 때의 오류를 확인합니다.",
          "a = [1, 2, 3]"
        )
      break
    case 15:
      if (index === 6) return { prefix: "a = [1, 10, 5, 7, 6]" }
      break
    case 17:
      if (index === 4) return { prefix: "my_list = ['AB', 10, False]" }
      if (index === 6) return tupleAssignment("my_tuple = ('AB', 10, False)")
      break
    case 18:
      if (index === 1 || index === 5)
        return expected(
          "AttributeError",
          "튜플에는 remove와 append 메서드가 없습니다.",
          index === 5 ? "a = ([1, 2], [3, 4, 5])" : undefined
        )
      if (index === 2) return { prefix: "a = (38, 21, 53, 62, 19)" }
      if (index === 4) return { prefix: "a = ([1, 2], [3, 4, 5])" }
      break
    case 19:
      if (index === 2) return { prefix: "list2 = [1, 2, 3, 4, 8, 9]" }
      if (index === 4) return { prefix: "list3 = ['a', 'f', 'p', 'x']" }
      if (index === 5)
        return expected(
          "TypeError",
          "정수와 문자열이 섞인 리스트를 정렬할 때의 오류를 확인합니다."
        )
      if (index === 7) return { prefix: "my_list = [1, 2, 'a', 'b', 'c']" }
      if (index === 8)
        return { prefix: "my_list = [1, 2, 'a', 'b', 'c', 3, 4, 5]" }
      if (index > 8)
        return { prefix: "my_list = ['a', 1, 2, 'a', 'b', 'c', 3, 4, 5]" }
      break
    case 26:
    case 41:
      if (code.includes("copy.") && !code.includes("import copy"))
        return { prefix: "import copy" }
      break
    case 27:
      return expected(
        "StopIteration",
        "반복자의 값을 모두 꺼낸 다음 next를 한 번 더 호출합니다."
      )
    case 34:
      if (index === 3) return { prefix: people }
      break
    case 35:
      return expected(
        "TypeError",
        "집합을 딕셔너리의 키로 사용할 때의 오류를 확인합니다."
      )
    case 36:
      if (index === 2) return { prefix: "d = {'abc': 1, 'def': 2}" }
      if (index === 3) return { prefix: "d = {'abc': 5, 'def': 2}" }
      break
    case 37:
      if (index >= 3) return { prefix: people }
      break
    case 38:
      if (index >= 4)
        return { prefix: "d = {1: 'apple', 2: 'banana', 3: 'egg'}" }
      break
    case 39:
      if (index === 2 || index === 3)
        return { prefix: "d = {'c': 2, 'a': 3, 'b': 1}" }
      break
    case 46:
      if (index === 2) return { prefix: original(46, 1, "def count_letters(") }
      if (index === 4) return { prefix: "from collections import defaultdict" }
      break
    case 49:
      return expected(
        "TypeError",
        "리스트, 집합, 딕셔너리를 집합의 원소로 사용할 때의 오류를 확인합니다."
      )
    case 50:
      if (index > 1)
        return { prefix: "s7 = {1, 2, 'e', 'd', 'a', 'g', 't', 5, 9}" }
      break
    case 51:
      if (index > 1)
        return {
          prefix: "s_et = {1, 2, 3, 4, 5, 6}\nse_t = {4, 5, 6, 7, 8, 9}",
        }
      break
    case 53: {
      const prefix = "s = {1, 2, 3, 4, 5, 6, 7}"
      if (index === 7)
        return expected(
          "KeyError",
          "집합에 없는 원소를 remove로 삭제할 때의 오류를 확인합니다.",
          prefix
        )
      if (index === 5) return { prefix: "s = {1, 2, 3, 5, 6, 7}" }
      if (index > 1) return { prefix }
      break
    }
    case 55:
      if (index % 2 === 0)
        return { prefix: "s1 = {1, 2, 3, 4, 5}\ns2 = {4, 5, 6, 7, 8}" }
      break
    case 56:
      if (index === 4) return { prefix: "myset = {1, 3, 5, 7}" }
      if (index === 6) return { prefix: "myset = {3, 5}" }
      if (index >= 8) return { prefix: "a = {1, 3, 5}\nb = {1, 2, 5}" }
      break
    case 58:
      if (index === 1)
        return expected(
          "AttributeError",
          "frozenset에는 add 메서드가 없습니다."
        )
  }
}

function controlFlow(page, index) {
  if (page === 34 && index > 2) return { prefix: ages }
  if (page === 41 && index === 2) {
    return {
      code: `count = 0
while True:
    print('...')
    count += 1
    if count == 5:
        break`,
      note: "교안의 무한 루프는 계속 출력됩니다. 브라우저 실습에서는 다섯 번 출력한 뒤 break로 종료합니다.",
    }
  }
}

function functions(page, index, original) {
  switch (page) {
    case 18:
      if (index === 1)
        return expected(
          "NameError",
          "정의하기 전에 함수를 호출할 때의 오류를 확인합니다."
        )
      break
    case 41:
    case 49:
      if (page === 41 || index === 2)
        return expected(
          "UnboundLocalError",
          "함수 안에서 지역 변수에 값을 할당하기 전에 읽을 때의 오류를 확인합니다."
        )
      break
    case 60:
      if (index === 1)
        return expected(
          "RecursionError",
          "종료 조건이 없는 재귀 호출이 깊이 제한에 도달합니다."
        )
      break
    case 23:
      if (index === 2)
        return { prefix: original(23, 1, "def my_add_with_default(", "print(") }
      break
    case 26:
      if (index !== 2) return { prefix: original(25, 1, "def sum_(", "print(") }
      break
    case 33:
      if (index === 2)
        return { prefix: original(33, 1, "def power_base(", "f = ") }
      if (index === 4) return { prefix: original(33, 3, "def make_coupon(") }
      break
    case 34:
      if (index > 1) {
        const outer = original(34, 1, "def outer(", "f = ")
        return { prefix: index === 3 ? outer : outer + "\nf = outer()" }
      }
      break
    case 38:
    case 43:
    case 48:
      return expected(
        "NameError",
        "함수의 지역 변수를 함수 밖에서 참조할 때의 오류를 확인합니다."
      )
    case 55:
      if (index === 1)
        return { prefix: original(55, 2, "def decorator(", "@decorator") }
      break
    case 56:
      if (index === 2)
        return {
          prefix: `${original(56, 1, "def decorator(", "@decorator")}
import time

def timer(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        print(f"Elapsed time: {time.time() - start:.4f} s")
        return result
    return wrapper`,
        }
      break
    case 59:
      if (index === 3) return { prefix: original(59, 2, "def fibonacci(") }
      break
    case 78:
      if (index === 8)
        return { prefix: original(78, 7, "class User:", "print(") }
      break
    case 85:
      return { prefix: ages }
    case 89:
      if (index === 2) return { prefix: original(89, 1, "def my_filter(") }
      if (index === 3)
        return {
          prefix: "def my_filter(x): return x > 0\nmy_list = [-1, 1, 2, 3, -4]",
        }
      break
    case 92:
      if (index === 2)
        return { prefix: "def gen():\n    yield 1\n    yield 2\n    yield 3" }
      break
    case 95:
      if (index === 2) return { prefix: "add = lambda x, y: x + y" }
  }
}

// Pages 101 and 103 stop part way through the loop. Complete the method
// using the path reconstruction and neighbor updates from pages 101-102.
const aStar = `def a_star_algorithm(self, start_node, stop_node):
    open_list = {start_node}
    closed_list = set()
    g = {start_node: 0}
    parents = {start_node: start_node}
    while open_list:
        n = min(open_list, key=lambda v: g[v] + self.h(v))
        if n == stop_node:
            path = [n]
            while parents[n] != n:
                n = parents[n]
                path.append(n)
            path.reverse()
            print("Path found:", path)
            return path
        for m, weight in self.get_neighbors(n):
            if m not in g or g[m] > g[n] + weight:
                g[m] = g[n] + weight
                parents[m] = n
                closed_list.discard(m)
                open_list.add(m)
        open_list.remove(n)
        closed_list.add(n)
    print("Path does not exist")
    return None`

function algorithms(page, index, code, original) {
  if (page === 47)
    return {
      code:
        code.replace(
          "    word_freq =",
          "    if not all_words:\n        return\n    word_freq ="
        ) +
        `
    for line in summary:
        print("-", line)

summarize_text(input("Sentences: "))`,
      stdin: "Robots move. Red robots turn. Robots move. Arms lift.\n",
      note: "교안 뒷부분의 입력과 출력 코드를 연결했습니다. 표준 입력에 마침표로 구분한 문장을 넣어 보세요.",
    }
  if (page === 53)
    return {
      code:
        code
          .split('print("required')[0]
          .replace("range(1,n+1)", "range(2, n + 1)") +
        `for n in (10, 100, 500, 1000):
    print(f"n={n}: {prime_printer_${index}(n):.8f} seconds")`,
      note: "두 알고리즘 모두 2부터 소수를 검사합니다. 브라우저 실행 시간을 고려해 입력 크기를 1,000까지로 줄였습니다.",
    }
  if (page === 67 && index === 3)
    return {
      prefix: `import random\nimport copy\n${original(67, 2, "def new_sort(")}`,
    }
  if (page === 101 || page === 103)
    return {
      code: aStar,
      note: "101쪽과 102쪽에 나뉜 A* 탐색 함수를 한 번에 정의합니다. 실행 예제는 102쪽에 있습니다.",
    }
  if (page === 102)
    return {
      prefix: `${original(100, 1, "from collections import deque")}\n\n${aStar.replace(/^/gm, "    ")}`,
    }
  if (code.startsWith("def prime_printer(") && code.includes("range(1,n+1)"))
    return {
      code: code.replace("range(1,n+1)", "range(2, n + 1)"),
      note: "1은 소수가 아니므로 2부터 검사합니다.",
    }
}

function arrays(page, index) {
  switch (page) {
    case 32:
    case 33:
      return {
        code: `${numpy}\nnp.random.rand(3, 2)`,
        note: "문서의 매개변수 표기 d0, d1, ..., dn에 예시 배열의 크기 3, 2를 넣었습니다.",
      }
    case 35:
      if (index === 1)
        return expected(
          "AttributeError",
          "NumPy 배열의 shape 속성을 리스트에서 조회할 때의 오류를 확인합니다."
        )
      return { prefix: numpy }
    case 36:
      return {
        prefix:
          index === 1 ? numpy : `${numpy}\na = np.arange(1, 10).reshape(3, 3)`,
      }
    case 37:
    case 38:
    case 39:
      return { prefix: numpy }
    case 44:
      if (index === 2) return { prefix: pyplot }
      if (index === 3) return { prefix: `${numpy}\n${pyplot}` }
  }
}

// The tables on pages 23-32 are drawn in the slides, not code cells.
// Join uses names as an index. Merge uses those same names as a column.
const favorites = `${pandas}
df1 = pd.DataFrame({
    "Name": ["Alfred", "Bob", "Cris", "Daniel", "Edward", "Fitz", "Ivan"],
    "Favorite Food": ["Alfredo Pasta", "Bobba", "Croissants", "Danish Rolls", "Edamame", "Fish", "Ice Cream"],
})
df2 = pd.DataFrame({
    "Name": ["Alfred", "Cris", "Daniel", "Fitz", "Gerald", "Hayden"],
    "Favorite Country": ["Albania", "Croatia", "Denmark", "Fiji", "Germany", "Haiti"],
})`
const indexed = `${favorites}
df1 = df1.set_index("Name")
df2 = df2.set_index("Name")`
const courses = `${favorites}
df3 = pd.DataFrame({
    "Favorite Course": ["Criminomogy", "Design", "Fitness"],
    "Favorite Country": ["Croatia", "Denmark", "Fiji"],
})`

function tables(page, index, code, original) {
  const libraries = `${pandas}\n${numpy}`
  const seed = `${libraries}\nnp.random.seed(123456)`
  const dates = `${seed}\ndates = pd.date_range("20130101", periods=6)`
  const frame = `${dates}\ndf = pd.DataFrame(np.random.randn(6, 4), index=dates, columns=list("ABCD"))`
  switch (page) {
    case 6:
    case 7:
    case 9:
      return { prefix: pandas }
    case 8: {
      const series = `${pandas}\ns = pd.Series([1, 2, 3, 4, 5])`
      if (index === 1) return { prefix: pandas }
      if (index === 2) return { prefix: series }
      return {
        prefix: `${series}\ns.index = list("abcde")`,
        code: "print(s.iloc[0], s.iloc[1], s['b'], s['d'])",
        note: "정수 위치로 값을 읽을 때는 pandas의 iloc을 사용합니다.",
      }
    }
    case 10:
      if (index === 1) return { prefix: pandas }
      return {
        prefix: `${pandas}\n${original(10, 1, "df = pd.DataFrame(", "df")}`,
      }
    case 13:
      return { prefix: seed, code: code + "\ndf" }
    case 14:
    case 15:
      if (index === 1) return { prefix: dates, code: code + "\ndf" }
      return { prefix: frame }
    case 16:
      if (index === 1) return { prefix: frame, code: code + "\ndf1" }
      return { prefix: `${frame}\n${original(16, 1, "df1 = df.reindex(")}` }
    case 17:
      return { prefix: dates, code: code + "\ndf['A']" }
    case 18:
      return {
        prefix: dates,
        code: code + "\nprint(df[0:3])\nprint(df['2013-01-02':'2013-01-04'])",
      }
    case 19:
      return {
        prefix: dates,
        code: code + "\nprint(df.loc[dates[0]])\nprint(df.loc[:, ['A', 'B']])",
      }
    case 20:
      return {
        prefix: dates,
        code:
          code +
          `
print(df.loc['20130102':'20130104', ['A', 'B']])
print(df.loc[dates[0], 'A'])
print(df.at[dates[0], 'A'])
print(df.loc[dates[0], ['A', 'B']])`,
      }
    case 22:
      if (index === 2) return { prefix: frame, code: code + "\ndf" }
      return { prefix: frame }
    case 23:
      return {
        prefix: indexed,
        code: "pd.concat([df1, df2], sort=False)",
        note: "pandas 2.0에서 제거된 DataFrame.append 대신 24쪽의 pd.concat을 사용합니다.",
      }
    case 24:
    case 25:
    case 27:
    case 28:
    case 29:
    case 30:
      return { prefix: indexed }
    case 26:
      if (index > 1)
        return { prefix: original(26, 1, "import pandas as pd", "print(") }
      break
    case 31:
      if (index === 1 || index === 3) return { prefix: indexed }
      return { prefix: index === 5 ? courses : favorites }
    case 32:
      return { prefix: `${courses}\ndf4 = df1.merge(df2).merge(df3)` }
    case 35:
    case 36:
    case 37:
    case 38:
    case 39:
      return plots(page, index, code, original, libraries)
    case 56:
      return {
        alternative: `weather = {
    "detailed_status": "clouds",
    "wind": {"speed": 4.6, "deg": 330},
    "humidity": 87,
    "temperature": {"temp_max": 10.5, "temp": 9.7, "temp_min": 9.0},
    "rain": {},
    "heat_index": None,
    "clouds": 75,
}
for field, value in weather.items():
    print(field, value)
temps = weather["temperature"]
print("Temperature range (C):", temps["temp_max"] - temps["temp_min"])`,
        note: "실시간 조회에는 PyOWM과 API 키가 필요합니다. 브라우저에서는 교안의 런던 날씨 예시로 기상 정보와 기온 차를 확인합니다. API 키는 입력하지 마세요.",
      }
  }
}

function plots(page, index, code, original, libraries) {
  if (page === 35 && index === 1) return
  // Pandas loads Matplotlib dynamically. Make the dependency explicit even
  // when the excerpt only contains df.plot(). Avoid an extra empty figure.
  const imports = `${libraries}\n${pyplot}`
  const series = `${imports}\nts = pd.Series(np.random.randn(1000), index=pd.date_range("2000-01-01", periods=1000)).cumsum()`
  let prefix = imports
  // Pandas scatter_matrix uses SciPy for the diagonal KDE.
  if (page === 39 && index === 2) prefix += "\nimport scipy.stats"
  if (page === 35 && index === 3) prefix = series
  if (page === 36 && index === 1)
    prefix = `${series}\ndf = pd.DataFrame(np.random.randn(1000, 4), index=ts.index, columns=list("ABCD")).cumsum()`
  if (page === 36 && (index === 2 || index === 4))
    prefix = `${imports}\n${original(36, 3, "df2 = pd.DataFrame(", "df2.plot")}`
  if ((page === 37 || page === 38) && index === 1)
    prefix = `${imports}\n${original(37, 2, "df4 = pd.DataFrame(", "plt.figure")}`
  if (page === 38 && (index === 3 || index === 5))
    prefix = `${imports}\ndf = pd.DataFrame(np.random.randn(1000, 4), columns=list("ABCD")).cumsum()`
  return { prefix, code: code.replace("plt.figure();\n", "") }
}

const dog = `class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def id_print(self):
        print("Address of self:", id(self))

    def using_classname():
        print("Called through the class name")`
const magician = `class Magician:
    def __init__(self):
        self.class_name = "Magician"
        self.main_ability = "int"

    def energy_ball(self):
        print("Energy ball")`
const flameWizard = `${magician}

class FlameWizard(Magician):
    def fire_ball(self):
        print("Fireball")`

function classes(page, index, code, original) {
  switch (page) {
    case 9:
      if (index === 2)
        return {
          prefix: original(9, 1, "class Human:"),
          code: code.replace("        Human.population += 1\n", ""),
          note: "super().__init__에서 이미 인구를 늘리므로 NPC 한 명을 두 번 세지 않도록 고쳤습니다.",
        }
      break
    case 22:
    case 23:
      if (code === "Dog.id_print()")
        return expected(
          "TypeError",
          "인스턴스 메서드의 첫 인자 self를 생략할 때의 오류를 확인합니다.",
          dog
        )
      return { prefix: dog }
    case 28:
      if (index === 2) return { prefix: original(28, 1, "class User2:") }
      break
    case 31:
      if (index > 1) return { prefix: original(31, 1, "class StringUtils:") }
      break
    case 33:
      return expected(
        "AttributeError",
        "초기화하지 않은 인스턴스 속성을 읽을 때의 오류를 확인합니다.",
        `class MyStrAdd:
    def add_(self):
        return self.str1 + self.str2`
      )
    case 35:
      return {
        prefix: `class Doggy:
    family = 'Canidae'
    def __init__(self, name, age):
        self.name = name
        self.age = age`,
      }
    case 39:
      if (index === 1) return { prefix: flameWizard }
      return {
        prefix: `${magician}

class ThunderWizard(Magician):
    def thunder_bolt(self):
        print("Thunderbolt")`,
      }
    case 40:
      return {
        prefix: `${flameWizard}

    def energy_ball(self):
        print("Enhanced energy ball")`,
      }
    case 41:
      return {
        prefix: `class Magician:
    num_magicians = 0

    def __init__(self):
        self.class_name = "Magician"
        self.main_ability = "int"
        Magician.num_magicians += 1

    def __del__(self):
        Magician.num_magicians -= 1`,
      }
    case 43:
      if (index <= 2) return { prefix: original(43, 3, "class MyStr:") }
      break
    case 47: {
      const prefix = original(46, 1, "from abc import *")
      if (index === 2)
        return expected(
          "TypeError",
          "추상 메서드 get_damage를 구현하지 않은 클래스의 인스턴스를 만들 때의 오류를 확인합니다.",
          prefix
        )
      return { prefix }
    }
  }
}

function blanks(page, index, code) {
  const answers = {
    21: {
      1: ["a[2][1]"],
      2: ["a.sort()"],
      4: ["my_str.split('-')"],
      6: ["my_str.split()", "my_str_list[-1]"],
    },
    57: { 3: ["set1 & set2 & set3"], 4: ["setB - setA"] },
  }[page]?.[index]
  if (answers && code.includes("____")) {
    let position = 0
    return {
      alternative: code.replace(/_{4,}/g, () => answers[position++]),
      note: "빈칸을 직접 채워 실행할 수 있습니다. 예시 풀이와 결과를 비교해 보세요.",
    }
  }
}

export function slideContext(source) {
  const slide = source.closest(".dk-slide")
  if (!slide || !source.matches(".dk-code > pre[data-lang=python]")) return {}
  const doc = source.ownerDocument
  const deck = doc.getElementById("site-nav")?.dataset.siteHere
  const page = Number(slide.id.slice(1))
  const selector = ".dk-code > pre[data-lang=python]"
  const index = Array.from(slide.querySelectorAll(selector)).indexOf(source) + 1
  const code = source.textContent

  // Only named declarations from the cited page and example. The editor
  // keeps its draft in CodeMirror, leaving the printed <pre> unchanged.
  function original(pageNumber, example, start, stop) {
    const block = doc
      .getElementById("p" + pageNumber)
      ?.querySelectorAll(selector)[example - 1]
    const text = block?.textContent
    if (!text?.startsWith(start)) return ""
    const end = stop && text.indexOf("\n" + stop)
    if (end === -1) return ""
    return text
      .slice(0, end)
      .trimEnd()
      .replace(/\n{3,}/g, "\n\n")
  }
  switch (deck) {
    case "decks/py3":
      return basics(page, index, code) ?? {}
    case "decks/py4":
      return (
        blanks(page, index, code) ??
        collections(page, index, code, original) ??
        {}
      )
    case "decks/py5":
      return controlFlow(page, index) ?? {}
    case "decks/py6":
      return functions(page, index, original) ?? {}
    case "decks/py7":
      return algorithms(page, index, code, original) ?? {}
    case "decks/py8a":
      return arrays(page, index) ?? {}
    case "decks/py8b":
      return tables(page, index, code, original) ?? {}
    case "decks/py9":
      return classes(page, index, code, original) ?? {}
    default:
      return {}
  }
}
