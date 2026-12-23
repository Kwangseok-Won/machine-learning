"""Build inventory.json and map.json of the exercise set.

Usage (from anywhere):
  python build_map.py <EX> <SP> <decks dir> <EXD>
EX    the learner's exercise repository (read only)
SP    self-study/ (reads midterm/data/questions.json, midterm/data/sources.json,
      guide/ladder.json and the titles of guide/lessons/*.html)
decks dir  output of pdf_text.py (one <id>.json per PDF; see README.md)
EXD   self-study/exercise (reads runs/status.json and runs/practice.json)

Nothing in EX is opened except to list files, read notebooks and scripts and
call git status / ls-files with explicit paths. src/.env is never read.
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

EX, SP, DECKS, EXD = (Path(a) for a in sys.argv[1:5])

# ---------------------------------------------------------------- decks
DECK_FILES = {
    "pyenv": "docs/1차-개발환경세팅.pdf",
    "py3": "docs/3.불변객체.pptx.pdf",
    "py4": "docs/4.가변객체.pptx.pdf",
    "py5": "docs/5.제어문.pptx.pdf",
    "py6": "docs/6.함수.pptx.pdf",
    "py7": "docs/7.알고리즘.pptx.pdf",
    "py8a": "docs/8.라이브러리1.pptx.pdf",
    "py8b": "docs/8.라이브러리2.pptx.pdf",
    "py9": "docs/9.클래스.pptx.pdf",
    "git": "docs/Git_사용법.pdf",
}
# Pages that carry a person's name (an author line, a byline footer or a name
# used in an example). Their text is not copied into map.json.
NAME_PAGES = {"py4": [30], "py5": [3], "py7": [3], "git": list(range(1, 31))}

# ---------------------------------------------------------------- concepts
# key: (label, chapter, questions, deck pages {deck: [first, last] or [p, ...]})
# chapter: "1.N" = vol. 1 chapter N, "2.N" = vol. 2, "3.N" = vol. 3, None = outside the books.
C = {
    "c01_env": ("파이썬 소개와 개발 환경", "1.1", [61, 62, 63], {"pyenv": [1, 108], "py3": [6, 16]}),
    "c01_print": ("print와 기본 문법", "1.1", [1, 2], {"py3": [17, 24]}),
    "c02_vars_refs": ("변수는 이름표, 참조 공유", "1.2", [3, 64, 76, 86], {"py3": [18, 21], "py4": [22, 25]}),
    "c02_numbers": ("숫자 자료형 (int, float, None, bool, complex)", "1.2", [5], {"py3": [25, 50]}),
    "c02_float": ("부동소수점 오차와 반올림", "1.2", [4], {"py3": [37, 40]}),
    "c02_base": ("진법 변환", "1.2", [5], {"py3": [30, 30]}),
    "c02_bool_truthy": ("bool과 참·거짓 판정", "1.2", [5, 9], {"py3": [42, 42], "py5": [18, 18]}),
    "c02_strings": ("문자열과 메서드, f-string", "1.2", [2], {"py3": [52, 76]}),
    "c02_typehint": ("타입 힌트", "1.2", [66], {"py6": [22, 22]}),
    "c02_io": ("input과 출력", "1.2", [1], {"py3": [22, 22]}),
    "c03_arith": ("산술 연산자 (//, %, **)", "1.3", [6, 7, 68], {"py3": [31, 32]}),
    "c03_compare_logic": ("비교·논리 연산자와 단락 평가", "1.3", [9, 67], {"py3": [41, 43], "py5": [15, 16]}),
    "c03_identity": ("is와 ==", "1.3", [65], {"py3": [33, 33]}),
    "c03_member": ("멤버십 연산자 in", "1.3", [], {"py3": [74, 74], "py5": [17, 17]}),
    "c03_walrus": ("바다코끼리 연산자 :=", "1.3", [8, 69], {}),
    "c04_if": ("if, elif, else와 조건 순서", "1.4", [11, 70], {"py5": [4, 25]}),
    "c04_ternary": ("조건부 표현식 (삼항)", "1.4", [], {"py5": [19, 19]}),
    "c04_match": ("match-case", "1.4", [10, 12, 70, 71], {}),
    "c05_for_range": ("for와 range, 중첩 반복", "1.5", [16, 75], {"py5": [26, 30]}),
    "c05_enumerate_zip": ("enumerate와 zip", "1.5", [17, 75], {"py5": [31, 32], "py6": [85, 86]}),
    "c05_while_break": ("while, break, continue, for-else", "1.5", [14, 15, 73, 75], {"py5": [40, 48]}),
    "c05_comprehension": ("컴프리헨션", "1.5", [8, 16, 74], {"py5": [33, 33], "py4": [20, 20]}),
    "c06_list": ("리스트와 메서드", "1.6", [19, 76], {"py4": [6, 21]}),
    "c06_tuple": ("튜플, 언패킹", "1.6", [20, 77, 78], {"py3": [77, 84]}),
    "c06_slicing": ("인덱싱과 슬라이싱", "1.6", [18], {"py3": [57, 59], "py4": [21, 21]}),
    "c06_sort": ("sort와 sorted", "1.6", [21], {"py4": [15, 15], "py6": [87, 87]}),
    "c06_copy": ("얕은 복사와 깊은 복사", "1.6", [3, 19, 76], {"py4": [26, 26]}),
    "c07_dict": ("딕셔너리와 메서드 (get, setdefault)", "1.7", [22, 23, 25, 79, 81], {"py4": [30, 43]}),
    "c07_set": ("집합과 집합 연산", "1.7", [24, 80], {"py4": [47, 58]}),
    "c08_collections": ("collections (defaultdict, OrderedDict, deque)", "1.8", [28, 29, 84], {"py4": [44, 46]}),
    "c08_dataclass": ("dataclass", "1.8", [26, 82, 83], {}),
    "c09_function_def": ("함수 정의, 인자, 반환값", "1.9", [33], {"py6": [3, 27]}),
    "c09_scope": ("스코프, global, nonlocal, LEGB", "1.9", [30, 31, 85], {"py6": [35, 53]}),
    "c09_recursion": ("재귀", "1.9", [32, 87], {"py6": [57, 61], "py7": [84, 86]}),
    "c09_pass_by": ("인자 전달: 가변 객체와 불변 객체", "1.9", [86], {"py6": [62, 69]}),
    "c10_default_mutable": ("기본값 인자의 함정", "1.10", [34, 88], {"py6": [13, 13]}),
    "c10_lambda_map": ("람다, map, filter, sorted의 key", "1.10", [35, 36], {"py6": [84, 84]}),
    "c10_builtins": ("내장 함수", "1.10", [36], {"py6": [70, 90]}),
    "c10_decorator": ("데코레이터", "1.10", [37, 54, 90], {"py6": [54, 56]}),
    "c10_closure": ("중첩 함수와 클로저", "1.10", [38, 89], {"py6": [28, 35]}),
    "c11_class": ("클래스, 인스턴스, self", "1.11", [39, 91, 92], {"py9": [3, 37]}),
    "c11_classmethod": ("클래스 변수, classmethod, staticmethod", "1.11", [39, 92], {"py9": [24, 37]}),
    "c11_dunder": ("특수 메서드 (__str__, __add__ 등)", "1.11", [40, 41, 93], {"py9": [11, 16]}),
    "c11_encapsulation": ("캡슐화", "1.11", [], {"py9": [7, 7]}),
    "c12_file_io": ("파일 입출력과 with", "1.12", [94], {}),
    "c12_exceptions": ("예외 처리 try, except, else, finally", "1.12", [13, 42, 43, 72, 95, 96], {"py5": [45, 46]}),
    "c12_json_csv": ("CSV와 JSON", "1.12", [44, 45, 110], {}),
    "c13_inheritance": ("상속과 super", "1.13", [46, 97], {"py9": [9, 9]}),
    "c13_abc": ("추상 클래스", "1.13", [47, 98], {"py9": [44, 47]}),
    "c13_polymorphism": ("다형성과 덕 타이핑", "1.13", [48, 99], {"py9": [10, 10]}),
    "c13_testing": ("assert와 테스트", "1.13", [], {}),
    "c14_modules": ("모듈, import, __name__", "1.14", [49, 100, 101], {"py8a": [4, 9]}),
    "c14_uv": ("가상 환경과 uv", "1.14", [61, 102], {"pyenv": [109, 121]}),
    "c15_iterators": ("반복자 프로토콜", "1.15", [52, 105], {"py4": [27, 28]}),
    "c15_generators": ("제너레이터", "1.15", [50, 51, 74, 103], {"py6": [91, 93]}),
    "c16_context": ("컨텍스트 매니저", "1.16", [55, 108], {}),
    "c16_property": ("property와 디스크립터", "1.16", [107], {}),
    "c17_stdlib": ("표준 라이브러리 (os, sys, glob, argparse 등)", "1.17", [109, 111], {"py8a": [8, 21]}),
    "c17_regex": ("정규 표현식 re", "1.17", [], {}),
    "c17_datetime": ("날짜와 시간", "1.17", [57], {}),
    "c17_math_random": ("math와 random", "1.17", [], {}),
    "c20_numpy": ("NumPy 배열", "1.20", [118], {"py8a": [28, 40]}),
    "c20_pandas": ("pandas DataFrame", "1.20", [119, 120], {"py8b": [1, 39]}),
    "c20_matplotlib": ("Matplotlib", "1.20", [], {"py8a": [41, 45]}),
    "alg_bigo": ("시간 복잡도 (Big-O)", "1.7", [80], {"py7": [50, 65]}),
    "alg_sort": ("정렬 알고리즘", None, [], {"py7": [66, 73]}),
    "alg_stack_queue": ("스택과 큐", "1.8", [84], {"py7": [74, 86]}),
    "alg_search": ("그래프 탐색과 A*", "3.13", [], {"py7": [87, 105]}),
    "alg_problems": ("알고리즘 연습 문제 (입력 처리)", None, [], {"py7": [14, 49]}),
    "v2_tensor": ("행렬 곱과 원소별 연산", "2.4", [131, 132], {}),
    "v2_gd": ("퍼셉트론과 경사하강법", "2.5", [135, 136], {}),
    "v2_backprop": ("연쇄 법칙과 역전파", "2.5", [], {}),
    "linux": ("리눅스 셸 실습 (lx 랩)", None, [], {}),
    "git": ("Git 사용법", None, [], {"git": [1, 30]}),
}

# ---------------------------------------------------------------- scripts
SCRIPTS = {
    "260914.py": ["c09_scope"], "a_star.py": ["alg_search"], "account.py": ["c11_class"],
    "align.py": ["c02_strings"], "append_mode.py": ["c12_file_io"], "bool_number.py": ["c02_bool_truthy"],
    "break_continue.py": ["c05_while_break"], "ch08_function.py": ["c02_strings"],
    "compare.py": ["c05_comprehension"], "complex.py": ["c02_numbers"],
    "condition.py": ["c04_if", "c05_for_range"], "copy.py": ["c06_copy", "c02_vars_refs"],
    "datetime_mod.py": ["c17_datetime"], "decorator.py": ["c10_decorator"],
    "default_arg.py": ["c09_function_def"], "dice_game.py": ["c05_while_break", "c12_exceptions", "c17_math_random"],
    "dict_basic.py": ["c07_dict"], "dict_methods.py": ["c07_dict"], "dict_set.py": ["c05_comprehension", "c07_set"],
    "else_finally.py": ["c12_exceptions"], "encapsulation.py": ["c11_encapsulation"],
    "error_types.py": ["c12_exceptions"], "escape.py": ["c02_strings"], "even_odd.py": ["c04_if", "c02_io"],
    "extract.py": ["c17_regex"], "fileio.py": ["c12_file_io"], "first_class.py": ["c11_class"],
    "float_error.py": ["c02_float"], "float_fix.py": ["c02_float"], "for_dict.py": ["c05_enumerate_zip", "c07_dict"],
    "for_else.py": ["c05_while_break"], "generator.py": ["c15_generators"], "grade.py": ["c04_if"],
    "grades.py": ["c10_lambda_map", "c05_comprehension", "c06_sort"], "group_mask.py": ["c17_regex"],
    "guess.py": ["c05_while_break", "c02_io"], "gugudan.py": ["c05_for_range"],
    "if_basic.py": ["c02_bool_truthy", "c04_if"], "if_else.py": ["c04_if"], "import_basic.py": ["c14_modules"],
    "in_logic.py": ["c03_member", "c03_compare_logic"], "indent.py": ["c04_if"], "inherit.py": ["c13_inheritance"],
    "input_loop.py": ["c05_while_break"], "int_base.py": ["c02_base"], "is_methods.py": ["c02_strings"],
    "is_practical.py": ["c02_strings", "c04_if"], "lambda_basic.py": ["c10_lambda_map"],
    "line_by_line.py": ["c12_file_io"], "list_add.py": ["c06_list"], "list_basic.py": ["c06_list"],
    "list_remove.py": ["c06_list"], "list_sort.py": ["c06_sort"], "local_global.py": ["c09_scope"],
    "lx-lab07-script.py": ["linux"], "lx_lab04_textproc.py": ["linux"], "make_tuple.py": ["c06_tuple"],
    "map_filter.py": ["c10_lambda_map"], "math_random.py": ["c17_math_random"], "metachar.py": ["c17_regex"],
    "nested.py": ["c06_tuple"], "nested_if.py": ["c04_if"], "not_found.py": ["c12_exceptions", "c12_file_io"],
    "one_tuple.py": ["c06_tuple"], "params.py": ["c09_function_def"], "pathlib_intro.py": ["c12_file_io"],
    "py-lab04c-tuple.py": ["c06_tuple"], "py-lab06-condition.py": ["c04_if", "c04_ternary"],
    "py-lab07-loop.py": ["c05_for_range"], "py-lab08-function.py": ["c09_function_def", "c04_if"],
    "py-lab09-comprehension.py": ["c05_comprehension"], "py-lab10b-classvar.py": ["c11_classmethod", "c11_class"],
    "py-lab11-inherit.py": ["c13_inheritance", "c13_polymorphism", "c11_dunder"],
    "py-lab13-stdlib.py": ["c12_exceptions"], "py-mini02-receipt.py": ["c02_strings"],
    "py-mini03-email-cleaner.py": ["c02_strings"], "py-mini04-roster.py": ["c07_dict", "c05_comprehension"],
    "py-mini05-gradebook.py": ["c04_if", "c05_for_range"], "py-mini06-log-filter.py": ["c05_comprehension", "c02_strings"],
    "py-mini08-notepad.py": ["c12_file_io"], "py-mini09-log-report.py": ["c17_regex"],
    "py_lab15_testing.py": ["c13_testing", "c04_if"], "pytest_mimic.py": ["c13_testing"], "radix.py": ["c02_base"],
    "range3.py": ["c05_for_range"], "raw.py": ["c02_strings"], "rawstring.py": ["c17_regex"],
    "re_basic.py": ["c17_regex"], "read_ways.py": ["c12_file_io"], "refactor.py": ["c09_function_def"],
    "reference.py": ["c02_vars_refs", "c06_copy"], "return_basic.py": ["c09_function_def"],
    "return_none.py": ["c09_function_def"], "ride.py": ["c04_if", "c03_compare_logic"], "scope.py": ["c09_scope"],
    "search.py": ["c02_strings"], "set_basic.py": ["c07_set"], "set_ops.py": ["c07_set"],
    "shapes.py": ["c13_inheritance", "c13_polymorphism", "c11_dunder"], "slicing2.py": ["c06_slicing"],
    "solution.py": ["c07_dict", "c06_sort"], "sorted_key.py": ["c06_sort", "c10_lambda_map"],
    "split_join.py": ["c02_strings"], "str_ops.py": ["c02_strings"], "sum_even.py": ["c05_for_range"],
    "ternary.py": ["c04_ternary"], "todo_list.py": ["c12_file_io"], "transform.py": ["c02_strings"],
    "try_except.py": ["c12_exceptions"], "tuple_access.py": ["c06_tuple"],
    "tuple_methods.py": ["c06_tuple", "c05_enumerate_zip"], "unpack.py": ["c06_tuple"],
    "variety.py": ["c05_comprehension"], "vote.py": ["c07_dict", "c07_set"], "while_basic.py": ["c05_while_break"],
    "with_if.py": ["c05_comprehension", "c04_ternary"], "with_open.py": ["c12_file_io", "c16_context"],
    "write_read.py": ["c12_file_io"],
}
# Notes on what a run shows (learner's code as it is; facts from runs/).
SCRIPT_NOTES = {
    "a_star.py": "neighbour offsets contain (0, -11) where (0, -1) is meant; the run still finds a path on this grid",
    "search.py": "with input 'a' the last branch calls s.index on an f-string and raises ValueError; find() == 1 is compared where != -1 is meant",
    "py-lab04c-tuple.py": "its own last test fails: try_change prints the error and returns None where the test expects '바꿀 수 없음'",
    "py-mini05-gradebook.py": "separate if statements overwrite the grade (only the last if/else decides)",
    "lx_lab04_textproc.py": "unfinished lab: grep() compares the word with whole lines, the other functions are stubs",
    "lx-lab07-script.py": "the lab's grader helper; it calls bash on backup.sh, which is empty in the repository",
    "datetime_mod.py": "prints the current date and time; output differs on every run",
    "dice_game.py": "random dice; output differs on every run",
    "math_random.py": "random values; output differs on every run",
}

# ---------------------------------------------------------------- tests
TESTS = {
    "assert_basic.py": ["c13_testing"], "assert_fail.py": ["c13_testing"], "test_add.py": ["c13_testing"],
    "test_edge.py": ["c13_testing", "c04_if"], "test_math.py": ["c13_testing"],
    "test_lx-lab04-textproc.py": ["linux"], "test_lx_lab07_script.py": ["linux"],
    "test_py-lab04c-tuple.py": ["c06_tuple", "c13_testing"], "test_py-lab06-condition.py": ["c04_if", "c13_testing"],
    "test_py-lab11-inherit.py": ["c13_inheritance", "c13_testing"], "test_py-lab15-testing.py": ["c13_testing"],
}
TEST_NOTES = {
    "assert_fail.py": "fails on purpose (the assert stops the script)",
    "test_lx-lab04-textproc.py": "fails because the lab module is unfinished",
    "test_lx_lab07_script.py": "cannot be imported: 'from .test_lx_lab07_script import run' imports itself relatively; pytest would fail the same way",
    "test_py-lab04c-tuple.py": "line 1 'from ..src/py-lab04c-tuple import ...' is not valid Python",
    "test_py-lab11-inherit.py": "line 1 'from ..src.py-lab11-inherit import ...' is not valid Python (a hyphen in a module name)",
    "test_py-lab06-condition.py": "needs a fixture run_solution that no conftest.py in the repository defines",
    "test_py-lab15-testing.py": "passes 8 of 8 (pytest.raises supplied by a stand-in, since PY has no pytest)",
}

# ---------------------------------------------------------------- notebooks
NOTEBOOKS = {
    "2026-09-07": ("class", ["c01_print"], "첫 셀 hello world"),
    "2026-09-08": ("class", ["c01_env", "c02_numbers", "c02_float", "c02_bool_truthy", "c03_identity", "c02_strings", "c06_tuple"], "불변 객체: type, dir, id, 숫자, 정밀도, bool, 형 변환, 문자열, 튜플"),
    "2026-09-09": ("class", ["c06_list", "c06_copy", "c07_dict", "c07_set", "c02_vars_refs"], "가변 객체: list, copy와 deepcopy, dict, setdefault, set, hash"),
    "2026-09-10": ("class", ["c02_float", "c06_tuple", "c06_list", "c07_dict", "c07_set", "c05_while_break"], "복습: 작명, 정밀도, 튜플, list, dict, set, 보조 제어문"),
    "2026-09-11": ("class", ["c06_list"], "2차원 리스트 한 셀"),
    "2026-09-14": ("class", ["c09_function_def", "c09_scope", "c10_closure", "c10_decorator", "c09_recursion", "c02_typehint"], "함수: 기본값, 가변 인자, 타입 힌트, 네임스페이스, 클로저, 데코레이터, 하노이 탑"),
    "2026-09-15": ("class", ["c10_builtins", "c10_lambda_map", "c15_generators", "c05_comprehension", "c15_iterators"], "내장 함수, 제너레이터, 람다"),
    "2026-09-16": ("programmers", [], "프로그래머스 풀이"),
    "2026-09-17": ("class", ["c05_enumerate_zip", "c05_while_break", "c10_closure", "c02_float", "c11_class", "c13_inheritance"], "for와 zip, while, 클로저, round, 클래스"),
    "2026-09-18": ("programmers", [], "프로그래머스 풀이"),
    "2026-09-21": ("class", ["c06_slicing", "c10_decorator", "alg_problems", "c07_dict"], "슬라이싱, 타이머 데코레이터, 에라토스테네스의 체, 7.알고리즘 교안 문제, 일정 관리 CRUD"),
    "2026-09-22": ("class", ["alg_bigo", "alg_sort", "c09_recursion"], "시간 복잡도 측정, 이진 탐색, 정렬 알고리즘"),
    "2026-09-23": ("class", ["alg_stack_queue", "c17_stdlib", "c17_regex", "c17_datetime", "c17_math_random", "c20_numpy", "c20_matplotlib", "c14_modules"], "스택, 표준 라이브러리, NumPy"),
    "2026-09-29": ("class", ["alg_problems", "alg_stack_queue", "c09_recursion", "c08_dataclass", "c11_class", "c11_classmethod", "c16_property", "c13_abc"], "문제 풀이, 재귀, dataclass, classmethod, staticmethod, 합성, property, 추상 클래스"),
    "2026-09-30": ("class", ["c20_pandas"], "pandas DataFrame, concat"),
    "2026-10-01": ("class", ["c20_pandas", "c11_class"], "pandas merge, stack, unstack, 클래스 연습"),
    "2026-10-06": ("class", ["c12_file_io", "c08_collections", "c20_numpy", "c20_matplotlib"], "파일 입출력, deque, 벡터 연산 (리스트와 NumPy)"),
    "2026-10-07": ("class", ["v2_tensor", "c20_numpy", "c20_matplotlib"], "연립방정식, 전치, 원소별 곱과 행렬 곱"),
    "2026-10-08": ("class", ["c02_numbers", "c02_float", "c02_strings", "c06_tuple", "c06_list", "c03_walrus", "c04_if", "c05_for_range"], "자료형과 제어문 복습"),
    "4-mutables": ("class", ["c06_list", "c06_tuple", "c05_comprehension", "c09_pass_by", "c07_dict"], "가변 객체 실습 (list와 tuple, 빈칸 채우기)"),
    "2026-10-20": ("mixed", ["v2_gd"], "프로그래머스 풀이와 퍼셉트론, 시그모이드 학습"),
    "2026-10-21-ml": ("class", ["v2_gd", "v2_backprop"], "은닉 노드 둘인 작은 신경망을 시그모이드와 역전파로 손으로 학습 (저장된 출력 없음)"),
}
NOTEBOOK_DIFF_NOTE = (
    "Differences between saved and new outputs come from: cells edited or run out of order after their "
    "output was saved; id(), hash() and set order (hash randomisation); random values; the clock; the sample "
    "input of this run; paths of the scratch copy; Jupyter's pretty printer versus repr(); the display of "
    "pandas and Matplotlib figures; help() text of Python 3.14.10; IPython-only values (sys.argv, argparse)."
)

# ---------------------------------------------------------------- practice problems
PRACTICE_PART_DEFAULT = {
    ("01", "1"): ["c03_arith", "c02_numbers"], ("01", "2"): ["c02_strings"], ("01", "3"): ["c06_list"],
    ("01", "4"): ["c04_if"], ("01", "5"): ["c05_for_range"], ("01", "6"): ["c07_dict", "c05_for_range"],
    ("01", "c"): ["c05_for_range"],
}
for nb in ("02",):
    for part in ("1", "2", "3", "4", "5", "6", "c"):
        PRACTICE_PART_DEFAULT[(nb, part)] = PRACTICE_PART_DEFAULT[("01", part)]
for nb in ("03", "04"):
    for part in ("1", "2", "3", "5", "6", "c"):
        PRACTICE_PART_DEFAULT[(nb, part)] = ["c09_function_def"]
    PRACTICE_PART_DEFAULT[(nb, "4")] = ["c09_scope"]
PRACTICE = {
    "p01-1-2": ["c02_float"], "p01-1-3": ["c02_base"], "p01-1-5": ["c02_bool_truthy"], "p01-1-6": ["c02_float"],
    "p01-2-2": ["c02_strings", "c06_slicing"], "p01-3-1": ["c06_tuple"], "p01-3-3": ["c06_sort"],
    "p01-3-4": ["c07_dict"], "p01-3-5": ["c07_set"], "p01-3-6": ["c06_copy", "c02_vars_refs"], "p01-3-7": ["c07_dict", "c06_list"],
    "p01-4-4": ["c04_ternary"], "p01-5-2": ["c05_while_break"], "p01-5-5": ["c05_while_break"],
    "p01-5-6": ["c07_dict", "c05_for_range"], "p01-c2": ["c06_list", "c07_set"], "p01-c3": ["c06_list"],
    "p02-1-2": ["c03_arith"], "p02-1-3": ["c02_base"], "p02-1-6": ["c02_bool_truthy"],
    "p02-2-4": ["c06_slicing"], "p02-3-1": ["c06_tuple"], "p02-3-3": ["c06_sort", "c06_list"],
    "p02-3-4": ["c07_dict"], "p02-3-5": ["c07_set"], "p02-3-6": ["c06_copy"], "p02-3-7": ["c07_dict"],
    "p02-4-4": ["c03_compare_logic"], "p02-4-5": ["c04_ternary"], "p02-5-1": ["c05_while_break"],
    "p02-5-3": ["c05_while_break"], "p02-5-5": ["c05_while_break"], "p02-5-6": ["c07_dict", "c05_for_range"],
    "p02-c2": ["c06_slicing", "c05_for_range"], "p02-c3": ["c06_list", "c05_for_range"],
    "p03-1-3": ["c09_function_def"], "p03-2-1": ["c09_function_def", "c06_tuple"],
    "p03-3-1": ["c09_function_def"], "p03-4-3": ["c09_scope"], "p04-1-3": ["c09_pass_by"],
    "p04-2-1": ["c09_function_def", "c06_tuple"], "p04-4-1": ["c09_pass_by"], "p04-4-3": ["c09_scope"],
    "p04-5-5": ["c09_function_def", "c05_for_range"],
}

# ---------------------------------------------------------------- left out
LEAVE_OUT = {
    "src/.env": "secrets file; never read",
    "src/owm_test.py": "calls the OpenWeatherMap web API with a key loaded from src/.env",
    "src/backup.sh": "empty file (the shell script of the Linux lab 07 was never written)",
    "main.py": "PyCharm's sample script, not the learner's work",
    "src/exercise/__init__.py": "uv project scaffold (prints 'Hello from exercise!')",
    "memo": "personal note or a file written by running write_read.py in the repository root",
    "memo.txt": "personal note",
    "scores": "file written by running line_by_line.py in the repository root",
    "todo": "file written by running todo_list.py in the repository root",
    "greeting.txt": "empty personal file",
    "Oct-15/today.txt": "personal note",
    "README.md": "empty",
    "docs/proj.md": "the learner's planning note for the team project (movie booking), outside the midterm",
    "pyproject.toml": "project configuration (dependencies include pyowm and python-dotenvx)",
    "uv.lock": "lock file",
    ".python-version": "configuration",
    ".gitignore": "configuration",
    ".vscode/extensions.json": "editor configuration",
    ".vscode/settings.json": "editor configuration",
    "docs/linear algebra.pdf": "lecture deck of the same author as the Python decks (Canva, 170 pages); page 1 names its author and the professor whose material it adapts; not one of the ten decks of this wave",
    "docs/AMP-Chapter-11.pdf": "third-party book chapter",
    "docs/chap6.pdf": "third-party book chapter",
    "docs/02-backtracking-new.pdf": "third-party book chapter",
    "docs/linear-algebra-in-fruitland-part1-2.pdf": "third-party article of unknown origin",
    "docs/바이브코딩_핸드제스처.pdf": "handout of another course (MediaPipe hand gestures)",
    "docs/파이썬_조별_프로젝트_안내.pdf": "team project handout of the Python course",
}
THIRD_PARTY = {
    "docs/AMP-Chapter-11.pdf": {
        "title": "Applied Mathematical Programming, Chapter 11: Dynamic Programming",
        "authors": "Stephen P. Bradley, Arnoldo C. Hax, Thomas L. Magnanti (Addison-Wesley, 1977)",
        "public_url": "https://web.mit.edu/15.053/www/AMP-Chapter-11.pdf",
        "check": "2026-12-08: HEAD 200, application/pdf, Content-Length 2256135 equals the local file's size",
    },
    "docs/chap6.pdf": {
        "title": "Algorithms, Chapter 6: Dynamic programming",
        "authors": "S. Dasgupta, C. H. Papadimitriou, U. V. Vazirani (page headers of the PDF)",
        "public_url": "https://people.eecs.berkeley.edu/~vazirani/algorithms/chap6.pdf",
        "check": "2026-12-08: HEAD 200, application/pdf, Content-Length 309419 equals the local file's size",
    },
    "docs/02-backtracking-new.pdf": {
        "title": "Algorithms, Chapter 2: Backtracking",
        "authors": "Jeff Erickson",
        "public_url": "https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf",
        "check": "2026-12-08: downloaded; same chapter and same opening text, a different revision (public: 26 pages, local '-new': 28 pages, different SHA-256). Link it as the published edition.",
    },
    "docs/linear-algebra-in-fruitland-part1-2.pdf": {
        "title": "과일나라로 배우는 선형대수 (1부, 2부)",
        "authors": "unknown (PDF printed by headless Chrome; no author or address in the file)",
        "public_url": None,
        "check": "no public address found in the file",
    },
    "docs/바이브코딩_핸드제스처.pdf": {
        "title": "AI 바이브코딩으로 배우는 파이모디플러스, 18차시 포즈·제스처 인식 (MediaPipe)",
        "authors": "a course handout; PDF metadata names its maker's channel handle",
        "public_url": None, "check": "not looked for",
    },
    "docs/파이썬_조별_프로젝트_안내.pdf": {
        "title": "파이썬 조별 프로젝트: 클래스와 함수로 나만의 프로그램 만들기",
        "authors": "course handout; PDF metadata names its maker's channel handle",
        "public_url": None, "check": "not looked for",
    },
}

# ================================================================ helpers


def git(*args):
    return subprocess.run(["git", "-C", str(EX), "-c", "core.quotepath=false", *args],
                          capture_output=True, text=True, encoding="utf-8").stdout


EXPLICIT = ["docs", "src", "tests", "Oct-15", ".vscode", "README.md", "greeting.txt", "main.py", "memo",
            "memo.txt", "pyproject.toml", "scores", "todo", "uv.lock", ".gitignore", ".python-version"]
tracked = set(git("ls-files", "--", *EXPLICIT).splitlines())
porcelain = {}
for line in git("status", "--porcelain=v1", "--", *EXPLICIT).splitlines():
    code, path = line[:2], line[3:].strip('"')
    porcelain[path] = code

SKIP_DIRS = {"members", ".ipynb_checkpoints", "__pycache__", ".git", ".venv", ".idea", ".jupyter",
             ".pytest_cache", ".ruff_cache"}
files = []
TOP_FILES = ["README.md", "greeting.txt", "main.py", "memo", "memo.txt", "pyproject.toml", "scores", "todo",
             "uv.lock", ".gitignore", ".python-version"]
for name in TOP_FILES:  # explicit names: the repository root is not listed
    if (EX / name).is_file():
        files.append(EX / name)
skipped_dirs = defaultdict(int)
for top in ("docs", "src", "tests", "Oct-15", ".vscode"):
    stack = [EX / top]
    while stack:
        d = stack.pop()
        for f in d.iterdir():
            if f.is_dir():
                if f.name in SKIP_DIRS:
                    skipped_dirs[f.relative_to(EX).as_posix()] += sum(1 for _ in f.rglob("*") if _.is_file()) \
                        if f.name != "members" else 0
                    continue
                stack.append(f)
            else:
                files.append(f)


def kind_of(rel):
    if rel.endswith(".ipynb"):
        return "notebook"
    if rel.endswith(".py"):
        return "test" if rel.startswith("tests/") else "script"
    if rel.endswith(".pdf"):
        return "pdf"
    if rel.endswith((".csv", ".txt")) and rel.startswith(("docs/", "src/")):
        return "data"
    return "other"


status = json.loads((EXD / "runs" / "status.json").read_text(encoding="utf-8"))
practice = json.loads((EXD / "runs" / "practice.json").read_text(encoding="utf-8"))
deck_ids = {v: k for k, v in DECK_FILES.items()}
inventory = []
for f in sorted(files, key=lambda p: p.relative_to(EX).as_posix()):
    rel = f.relative_to(EX).as_posix()
    k = kind_of(rel)
    git_state = porcelain.get(rel, "tracked" if rel in tracked else "untracked")
    if git_state not in ("tracked", "untracked"):
        git_state = {"M": "modified", "??": "untracked", "D": "deleted"}.get(git_state.strip(), git_state)
    entry = {"path": rel, "kind": k, "bytes": f.stat().st_size, "git": git_state}
    stem = Path(rel).stem
    if rel in LEAVE_OUT:
        entry.update(decision="leave out", reason=LEAVE_OUT[rel])
        if rel in THIRD_PARTY:
            entry["source"] = THIRD_PARTY[rel]
    elif rel in deck_ids:
        entry.update(decision="include", where=f"deck {deck_ids[rel]} (text-only deck of the site kit, stage kit:text)")
    elif k == "script":
        name = Path(rel).name
        entry.update(decision="include", where="exercise page: practice code by chapter",
                     concepts=SCRIPTS[name], run=status.get(rel))
        if name in SCRIPT_NOTES:
            entry["note"] = SCRIPT_NOTES[name]
        if "linux" in SCRIPTS[name]:
            entry["where"] = "exercise page: outside the midterm (Linux lab)"
    elif k == "test":
        name = Path(rel).name
        entry.update(decision="include", where="exercise page: tests", concepts=TESTS[name], run=status.get(rel))
        if name in TEST_NOTES:
            entry["note"] = TEST_NOTES[name]
    elif k == "notebook":
        if "py-practice" in rel:
            entry.update(decision="include", where="exercise page: practice problems (split into problems, map.json practice)",
                         run=status.get(rel))
        else:
            group, concepts, topic = NOTEBOOKS.get(stem, ("programmers", [], "프로그래머스 풀이"))
            entry.update(decision="include", where=f"exercise page: notebooks ({group})", group=group,
                         topic=topic, concepts=concepts, run=status.get(rel))
            if group == "empty":
                entry.update(decision="leave out", reason="no content (one line, never run)")
    elif k == "data":
        entry.update(decision="include", where="input or output data of a notebook or script; not shown")
    else:
        entry.update(decision="leave out", reason="not covered by a rule; check by hand")
    inventory.append(entry)

# ---------------------------------------------------------------- programmers ids
lad = json.loads((SP / "guide" / "ladder.json").read_text(encoding="utf-8"))
ladder = {}
for st in lad["stages"]:
    for it in st["items"]:
        ladder[it["id"]] = {"title": it["title"], "guide": f"stage {st['n']} ({st['title']})", "level": it.get("level")}
for it in lad["kit_rest"]:
    ladder[it["id"]] = {"title": it["title"], "guide": "kit_rest", "level": it.get("level")}
saved_titles = {}
for f in (SP / "guide" / "lessons").glob("lesson_*.html"):
    m = re.search(r"<title>코딩테스트 연습 - (.*?) \| 프로그래머스 스쿨</title>", f.read_text(encoding="utf-8", errors="replace"))
    if m:
        saved_titles[int(f.stem.split("_")[1])] = m.group(1).strip()
prog = defaultdict(list)
for e in inventory:
    if e["kind"] == "notebook":
        nb = json.loads((EX / e["path"]).read_text(encoding="utf-8"))
        for i, c in enumerate(nb["cells"]):
            for m in re.finditer(r"school\.programmers\.co\.kr/learn/courses/30/lessons/(\d+)", "".join(c["source"])):
                ref = f"{e['path']}#cell{i}"
                if ref not in prog[int(m.group(1))]:
                    prog[int(m.group(1))].append(ref)
programmers = []
for pid in sorted(prog):
    g = ladder.get(pid)
    programmers.append({
        "id": pid, "url": f"https://school.programmers.co.kr/learn/courses/30/lessons/{pid}",
        "title": (g or {}).get("title") or saved_titles.get(pid),
        "guide": (g or {}).get("guide"), "where": prog[pid],
    })

# ---------------------------------------------------------------- deck page titles (first line only)
deck_titles = {}
for did in DECK_FILES:
    j = json.loads((DECKS / f"{did}.json").read_text(encoding="utf-8"))
    deck_titles[did] = {}
    for p in j["pages"]:
        if p["n"] in NAME_PAGES.get(did, []):
            continue
        lines = [ln.strip() for ln in p["text"].splitlines() if ln.strip()]
        deck_titles[did][p["n"]] = lines[0][:60] if lines else ""

# ---------------------------------------------------------------- questions and sources
qs = {q["n"]: q for q in json.loads((SP / "midterm" / "data" / "questions.json").read_text(encoding="utf-8"))["questions"]}
src = json.loads((SP / "midterm" / "data" / "sources.json").read_text(encoding="utf-8"))
chapter_title = {}
for b in src["books"]:
    for c in b["chapters"]:
        chapter_title[f"{b['vol']}.{c['n']}"] = c["title"]
chapter_mismatch = []
for key, (label, ch, qlist, decks) in C.items():
    for n in qlist:
        qch = f"{qs[n]['book']}.{qs[n]['chapter']}"
        if ch != qch:
            chapter_mismatch.append(f"{key} ({ch}) has question {n} of chapter {qch}")

# ---------------------------------------------------------------- map
items_by_concept = defaultdict(list)
for e in inventory:
    for c in e.get("concepts", []):
        items_by_concept[c].append(e["path"])
practice_out = []
for p in practice:
    nbno = p["id"][1:3]
    part = p["id"].split("-")[1][0] if "-c" in p["id"] else p["id"].split("-")[1]
    concepts = PRACTICE.get(p["id"]) or PRACTICE_PART_DEFAULT[(nbno, part)]
    for c in concepts:
        items_by_concept[c].append(p["id"])
    practice_out.append({**p, "concepts": concepts,
                         "chapters": sorted({C[c][1] for c in concepts if C[c][1]}),
                         "questions": sorted({n for c in concepts for n in C[c][2]})})

chapters = defaultdict(lambda: {"concepts": []})
for key, (label, ch, qlist, decks) in C.items():
    pages = {}
    for d, r in decks.items():
        rng = list(range(r[0], r[1] + 1))
        pages[d] = [{"page": n, "title": deck_titles[d].get(n)} for n in rng if n in deck_titles[d]]
    chapters[ch or "none"]["concepts"].append({
        "key": key, "label": label, "questions": qlist, "items": items_by_concept.get(key, []),
        "deck_pages": {d: [r[0], r[1]] for d, r in decks.items()}, "deck_page_titles": pages,
    })
for ch, v in chapters.items():
    v["title"] = chapter_title.get(ch, "책 밖의 주제" if ch == "none" else None)
    v["questions"] = sorted({n for c in v["concepts"] for n in c["questions"]})

covered = {n for c in C.values() for n in c[2]}
uncovered = [n for n in range(1, 121) if n not in covered]

names = {
    "rule": "no name of a person may appear on a page; these places carry one (the name itself is not copied here)",
    "places": [
        {"where": "docs/2026-09-08.ipynb, cell 0 (markdown)", "what": "author line ('작성자: ...')"},
        {"where": "docs/2026-09-08.ipynb, cells 34 and 47 (code and output)",
         "what": "the given name of the Python decks' author in Latin letters, in example strings"},
        {"where": "deck py5 page 3, deck py7 page 3", "what": "author's name under the title"},
        {"where": "deck py4 page 30", "what": "a person's name as the value in a dictionary example"},
        {"where": "deck git pages 1 to 30", "what": "the author's name in every page header; PDF metadata Author"},
        {"where": "decks py3 to py9, pyenv: PDF metadata Author", "what": "the author's initials"},
        {"where": "docs/linear algebra.pdf page 1", "what": "author and the professor whose material it adapts (left out)"},
        {"where": "docs/바이브코딩_핸드제스처.pdf, docs/파이썬_조별_프로젝트_안내.pdf", "what": "a maker's channel handle (left out)"},
        {"where": "deck pyenv page 26", "what": "a university mail domain, no name"},
        {"where": "deck py8a page 2", "what": "a Discord invite link (leave out of pages)"},
        {"where": "src/*.py, notebooks", "what": "example names such as 철수, 영희, 민수 are fictional examples (fine)"},
    ],
}

out_map = {
    "made": "2026-12-08", "stage": "ex:map (site-1208b)",
    "sources": {"questions": "SP/midterm/data/questions.json", "books": "SP/midterm/data/sources.json",
                "deck_text": "pypdfium2 text of the PDFs in EX/docs (tools/pdf_text.py); titles are first lines only"},
    "decks": {d: {"file": f, "pages": len(json.loads((DECKS / f'{d}.json').read_text(encoding='utf-8'))['pages'])}
              for d, f in DECK_FILES.items()},
    "chapters": dict(sorted(chapters.items(), key=lambda kv: (kv[0] == "none", [int(x) for x in kv[0].split(".")] if kv[0] != "none" else []))),
    "questions_1_120_without_item": uncovered,
    "cross_chapter_questions": chapter_mismatch,
    "practice": practice_out,
    "notebooks": {k: {"group": v[0], "concepts": v[1], "topic": v[2]} for k, v in NOTEBOOKS.items()},
    "notebook_diff_note": NOTEBOOK_DIFF_NOTE,
    "programmers": programmers,
    "names": names,
}
inv_out = {
    "made": "2026-12-08", "repo": "C:/opt/sesac/exercise (working tree as it is)",
    "skipped_folders": {"rule": "members, .git, .venv, .idea, .jupyter, .pytest_cache, .ruff_cache, .ipynb_checkpoints, __pycache__",
                        "file_counts": dict(skipped_dirs)},
    "files": inventory,
    "third_party": THIRD_PARTY,
}
(EXD / "inventory.json").write_text(json.dumps(inv_out, ensure_ascii=False, indent=1), encoding="utf-8")
(EXD / "map.json").write_text(json.dumps(out_map, ensure_ascii=False, indent=1), encoding="utf-8")
from collections import Counter  # noqa: E402

print("files", len(inventory), Counter(e["decision"] for e in inventory), Counter(e["kind"] for e in inventory))
print("concepts", len(C), "practice", len(practice_out), "programmers", len(programmers),
      "in guide", sum(1 for p in programmers if p["guide"]), "with title", sum(1 for p in programmers if p["title"]))
print("questions 1-120 without item:", uncovered)
print("cross-chapter questions:", chapter_mismatch)
print("concepts without items:", [k for k in C if not items_by_concept.get(k)])
