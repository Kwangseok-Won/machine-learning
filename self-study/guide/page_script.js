
const D = {"ladder":{"stages":[{"n":0,"title":"기초 체력 (Lv.0)","goal":"반복문, 조건문, 리스트, 딕셔너리, 2차원 리스트를 도움 없이 씁니다.","exit":"관문 네 문제를 각각 15분 안에 힌트 없이 풉니다. 안 되면 '코딩테스트 입문'을 정답률 높은 순으로 하루 다섯 문제씩 풀고 다시 옵니다.","prep":[{"label":"코딩테스트 입문 (Lv.0)","url":"https://school.programmers.co.kr/learn/challenges/beginner"},{"label":"코딩 기초 트레이닝 (Lv.0)","url":"https://school.programmers.co.kr/learn/challenges/training"},{"label":"과정 교재 파이썬 입문 7장 반복문","url":"https://pilab-textbook.fly.dev/#/python/ch07_loop"},{"label":"과정 교재 파이썬 입문 5장 가변객체","url":"https://pilab-textbook.fly.dev/#/python/ch05_mutable"}],"items":[{"id":120812,"title":"최빈값 구하기","level":0,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/120812","tool":"딕셔너리","seen":true,"hints":["값마다 몇 번 나왔는지 세는 문제입니다. 개수 세기는 딕셔너리로 합니다.","딕셔너리에 값을 키로, 나온 횟수를 값으로 담습니다. 가장 큰 횟수를 구한 뒤 그 횟수를 가진 값이 몇 개인지 셉니다.","한 번 돌며 개수를 세고, 딕셔너리를 다시 돌며 가장 큰 횟수와 같은 값을 모읍니다. 그런 값이 둘 이상인데 하나만 돌려주는 실수가 잦습니다. [7], [1,1,2,2], [0,0,5] 입력을 넣어 보세요."]},{"id":120853,"title":"컨트롤 제트","level":0,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/120853","tool":"리스트","seen":false,"hints":["공백으로 자른 조각을 하나씩 보며 숫자와 Z를 나눠 처리하는 문제입니다.","Z는 바로 앞에 더한 숫자를 취소합니다. 더한 숫자를 리스트에 차례로 넣어 두면 Z가 나왔을 때 마지막 값을 빼면 됩니다.","split으로 자른 조각을 돌며 Z면 리스트의 마지막 값을 꺼내고, 아니면 int로 바꿔 넣은 뒤 끝에 합을 구합니다. isdigit으로 숫자를 가려내면 음수를 놓칩니다. \"10 Z\", \"-3 5 Z\", \"1 2 Z 3\" 입력을 넣어 보세요."]},{"id":120861,"title":"캐릭터의 좌표","level":0,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/120861","tool":"구현","seen":false,"hints":["방향키마다 좌표를 한 칸씩 옮기되, 판 밖으로 나가는 이동은 무시하는 구현 문제입니다.","x가 갈 수 있는 끝은 가로 크기를 2로 나눈 몫이고, y의 끝도 세로 크기로 같게 정합니다. 방향 이름을 키로, 이동량을 값으로 담은 딕셔너리를 두면 편합니다.","방향키를 하나씩 보며 다음 좌표를 먼저 계산하고, 두 축 모두 범위 안일 때만 좌표를 바꿉니다. 가로와 세로 크기를 서로 바꿔 쓰는 실수가 잦습니다. ([\"left\",\"left\"], [1,1]), ([\"right\",\"right\"], [3,5]) 입력을 넣어 보세요."]},{"id":120866,"title":"안전지대","level":0,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/120866","tool":"2차원 리스트","seen":false,"hints":["2차원 리스트를 칸마다 돌며 지뢰 주변을 위험 지역으로 표시하는 문제입니다.","지뢰 하나는 자기 칸을 포함한 3x3 범위를 위험하게 만듭니다. 위험 표시는 원래 board와 따로, 좌표 집합이나 새 2차원 리스트에 담습니다.","두 겹 반복문으로 지뢰를 찾고, 행과 열 차이 -1, 0, 1을 돌며 범위 안 칸을 표시합니다. 원래 board에 1로 표시하면 표시한 칸이 지뢰처럼 퍼집니다. [[0]], [[1]], [[1,0,0],[0,0,0],[0,0,0]] 입력을 넣어 보세요."]}]},{"n":1,"title":"Kit의 Lv.1 일곱 문제","goal":"고득점 Kit 문제를 처음으로 혼자 풉니다.","exit":"일곱 문제 중 다섯 문제 이상을 힌트 1단계 이내로 풉니다.","prep":[{"label":"프로그래머스 Lv.1 목록 (정답률순)","url":"https://school.programmers.co.kr/learn/challenges?order=acceptance_desc&levels=1&languages=python3"}],"items":[{"id":12906,"title":"같은 숫자는 싫어","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12906","tool":"스택","seen":true,"hints":["결과 리스트를 만들며 바로 앞에 넣은 값과 비교하는 문제입니다. 스택처럼 맨 위만 봅니다.","결과 리스트의 마지막 값만 기억하면 됩니다. 지금 값이 그 값과 같으면 건너뛰고 다르면 넣습니다.","arr를 한 번 돌며 결과 리스트가 비었거나 마지막 값과 다를 때만 넣습니다. 빈 리스트에서 마지막 값을 읽으면 오류가 나므로 비었는지부터 확인합니다. [1], [4,4,4], [1,2,1] 입력을 넣어 보세요."]},{"id":1845,"title":"폰켓몬","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/1845","tool":"집합","seen":true,"hints":["고를 수 있는 종류의 수를 묻는 문제입니다. 중복을 없애는 집합을 떠올려 봅니다.","가져갈 수 있는 마리 수는 전체의 절반으로 정해져 있습니다. 종류가 절반보다 많으면 절반이, 적으면 종류 수가 답입니다.","집합으로 종류 수를 구하고 전체 길이의 절반과 비교해 작은 쪽을 돌려줍니다. 종류 수만 돌려주면 종류가 많을 때 틀립니다. [1,1], [5,5,5,5], [1,2,3,4] 입력을 넣어 보세요."]},{"id":42576,"title":"완주하지 못한 선수","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42576","tool":"딕셔너리","seen":true,"hints":["이름마다 사람 수를 세는 문제입니다. 개수 세기는 딕셔너리로 합니다.","참가자 이름은 1씩 더하고 완주자 이름은 1씩 뺍니다. 끝에 1이 남은 이름이 답입니다. 동명이인이 있어 집합만으로는 부족합니다.","두 리스트를 차례로 돌며 개수를 더하고 빼고, 딕셔너리를 돌며 0보다 큰 이름을 찾습니다. 리스트의 remove를 되풀이하면 사람이 많을 때 너무 느립니다. ([\"a\"], []), ([\"a\",\"b\",\"a\"], [\"a\",\"b\"]) 입력을 넣어 보세요."]},{"id":42748,"title":"K번째수","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42748","tool":"정렬","seen":true,"hints":["자르고, 정렬하고, 하나 고르는 일을 명령마다 되풀이하는 문제입니다. 슬라이싱과 정렬을 씁니다.","명령의 i, j, k는 1부터 세는 번호입니다. 파이썬 인덱스는 0부터이므로 자를 때 시작은 1을 빼고 끝은 그대로 둡니다.","commands를 돌며 잘라서 정렬한 리스트의 k번째 값을 결과에 넣습니다. k번째 값도 인덱스로는 하나 작은 자리에 있다는 점을 놓치기 쉽습니다. ([5], [[1,1,1]]), ([3,1,2], [[1,3,3],[2,2,1]]) 입력을 넣어 보세요."]},{"id":86491,"title":"최소직사각형","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/86491","tool":"구현","seen":true,"hints":["명함을 돌려서 넣을 수 있다는 점이 핵심입니다. 모든 명함을 같은 방향으로 맞춰 봅니다.","모든 명함을 긴 변이 가로가 되도록 돌립니다. 그러면 지갑의 가로는 긴 변들의 최댓값, 세로는 짧은 변들의 최댓값입니다.","sizes를 한 번 돌며 명함마다 긴 변과 짧은 변을 나눠 두 최댓값을 갱신하고 마지막에 곱합니다. 돌리지 않고 가로와 세로의 최댓값을 곱하면 더 커집니다. [[3,7]], [[1,10],[10,1]] 입력을 넣어 보세요."]},{"id":42840,"title":"모의고사","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42840","tool":"완전탐색","seen":true,"hints":["세 사람이 찍는 방식은 일정한 패턴의 반복입니다. 패턴을 리스트로 적어 두고 문제마다 비교합니다.","i번 문제에서 한 사람이 찍은 답은 패턴에서 i를 패턴 길이로 나눈 나머지 위치에 있습니다. 세 사람의 점수를 리스트에 모읍니다.","answers를 돌며 세 패턴과 비교해 점수를 올리고, 최고 점수와 같은 사람의 번호를 1부터 오름차순으로 모읍니다. 최고점이 같은 사람이 여럿이면 모두 넣어야 합니다. [1], [2], [5,5,5] 입력을 넣어 보세요."]},{"id":42862,"title":"체육복","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42862","tool":"탐욕법","seen":false,"hints":["빌려줄 수 있는 학생이 앞뒤 중 누구에게 줄지 차례로 정하는 탐욕법 문제입니다.","여벌이 있는데 도난당한 학생은 자기 것을 입어야 하므로 빌려주지도 빌리지도 않습니다. 이 학생을 lost와 reserve 양쪽에서 먼저 지웁니다.","남은 여벌 번호를 작은 순으로 보며 앞 번호 학생이 필요하면 앞에, 아니면 뒤에 줍니다. 입력이 정렬되어 있다는 보장이 없으니 먼저 정렬합니다. (3, [3], [3]), (4, [2,3], [3,4]), (4, [2,4], [3,1]) 입력을 넣어 보세요."]}]},{"n":2,"title":"첫 Lv.2 여섯 문제","goal":"Lv.2 문제를 혼자 풉니다. 이 여섯 문제는 자료구조 지식 없이 반복문과 문자열만으로 풀립니다.","exit":"여섯 문제 중 네 문제 이상을 힌트 없이 풉니다.","prep":[],"items":[{"id":12939,"title":"최댓값과 최솟값","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12939","tool":"문자열","seen":false,"hints":["문자열을 공백으로 잘라 숫자로 바꾼 뒤 비교하는 문제입니다.","잘라 낸 조각을 하나씩 정수로 바꿔 리스트에 담으면 min과 max를 그대로 쓸 수 있습니다.","정수 리스트에서 최솟값과 최댓값을 구해 공백 하나를 사이에 둔 문자열로 이어 돌려줍니다. 조각을 문자열 그대로 비교하면 사전순이 되어 틀립니다. \"-1 -2\", \"10 9\" 입력을 넣어 보세요."]},{"id":12951,"title":"JadenCase 문자열 만들기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12951","tool":"문자열","seen":true,"hints":["글자를 하나씩 보며 단어의 첫 글자인지에 따라 대소문자를 바꾸는 문자열 문제입니다.","문자열의 맨 앞이거나 바로 앞 글자가 공백이면 단어의 첫 글자입니다. 첫 글자는 대문자로, 나머지는 소문자로 바꾸고, 숫자는 upper를 해도 그대로입니다.","앞 글자가 공백이었는지를 변수 하나로 기억하며 한 글자씩 결과에 붙입니다. split()으로 나눠 다시 이으면 연속 공백이 하나로 줄어듭니다. \"a  b\", \"3PEOPLE\", \"hELLO wORLD\" 입력을 넣어 보세요."]},{"id":70129,"title":"이진 변환 반복하기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/70129","tool":"문자열","seen":false,"hints":["문자열이 1 하나만 남을 때까지 같은 변환을 되풀이하는 반복문 문제입니다.","한 번 변환할 때 지우는 0의 개수는 길이에서 1의 개수를 뺀 값입니다. 변환 횟수와 지운 0의 누적 개수 두 값을 들고 다닙니다.","while 반복문 안에서 1의 개수를 세고, 지운 0을 누적하고, 그 개수를 2진 문자열로 바꿔 다음 차례로 넘깁니다. bin의 결과 앞에 붙는 0b를 떼야 합니다. \"1\", \"10\", \"0001\" 입력을 넣어 보세요."]},{"id":12924,"title":"숫자의 표현","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12924","tool":"완전탐색","seen":false,"hints":["시작하는 수를 하나씩 정해 놓고 연속으로 더해 보는 완전탐색 문제입니다.","시작 수를 정하면 합이 n 이상이 되는 순간 더 볼 필요가 없습니다. 그때 합이 정확히 n이면 방법을 하나 셉니다.","바깥 반복문은 시작 수를 1부터 n까지 돌고, 안쪽 while 반복문은 합이 n보다 작은 동안 다음 수를 더합니다. 시작 수를 n의 절반까지만 돌리면 n 하나로 된 표현을 빠뜨립니다. 1, 2, 9 입력을 넣어 보세요."]},{"id":12911,"title":"다음 큰 숫자","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12911","tool":"완전탐색","seen":false,"hints":["n보다 큰 수를 하나씩 올려 보며 조건을 확인하는 완전탐색 문제입니다.","2진수로 바꿨을 때 1의 개수가 같아야 합니다. n의 1의 개수를 먼저 저장하고 후보마다 같은지 비교합니다.","n+1부터 while 반복문으로 하나씩 올리며 bin으로 바꾼 문자열에서 1을 셉니다. n부터 시작하면 n 자신이 답으로 나옵니다. 1, 2, 7 입력을 넣어 보세요."]},{"id":12941,"title":"최솟값 만들기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12941","tool":"정렬","seen":false,"hints":["곱의 합을 가장 작게 만드는 짝을 정하는 문제입니다. 정렬로 짝을 정합니다.","큰 수는 작은 수와 짝을 지어야 합이 작아집니다. 한쪽은 오름차순, 다른 쪽은 내림차순으로 정렬하면 같은 위치끼리 짝이 됩니다.","두 리스트를 반대 방향으로 정렬한 뒤 zip으로 같은 위치의 곱을 모두 더합니다. 두 리스트를 같은 방향으로 정렬하면 오히려 가장 큰 합이 나옵니다. ([1], [5]), ([1,2], [3,4]) 입력을 넣어 보세요."]}]},{"n":3,"title":"딕셔너리와 집합","goal":"개수 세기, 있는지 확인하기, 묶어서 세기를 딕셔너리와 집합으로 합니다.","exit":"세 문제를 모두 힌트 2단계 이내로 풉니다.","prep":[{"label":"연습 탭의 줄 세우기: 개수 세기","url":"#drill-parsons"}],"items":[{"id":138476,"title":"귤 고르기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/138476","tool":"딕셔너리","seen":true,"hints":["크기별로 귤이 몇 개인지 세는 문제입니다. 개수 세기는 딕셔너리로 합니다.","종류 수를 줄이려면 개수가 많은 크기부터 담아야 합니다. 크기 값 자체는 필요 없고 크기별 개수만 있으면 됩니다.","개수들을 내림차순으로 정렬해 앞에서부터 k에서 빼며 몇 번 뺐는지 셉니다. k가 정확히 0일 때만 멈추면 0 아래로 내려가는 경우를 지나칩니다. (1, [5]), (3, [1,1,2,2,3,3]), (4, [1,2,3,4]) 입력을 넣어 보세요."]},{"id":42577,"title":"전화번호 목록","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42577","tool":"집합","seen":true,"hints":["어떤 번호가 다른 번호의 앞부분인지 찾는 문제입니다. 집합에 넣어 두고 찾으면 빠릅니다.","각 번호의 앞부분을 길이 1부터 잘라 그 조각이 집합에 있는지 확인합니다. 번호 길이가 20 이하라 조각 수가 많지 않습니다.","번호마다 자기보다 짧은 앞부분 조각을 모두 만들어 집합에서 찾고, 하나라도 있으면 False입니다. 조각에 번호 전체까지 넣으면 자기 자신이 찾아져 늘 False가 됩니다. [\"12\",\"123\"], [\"123\",\"12\"], [\"1\"] 입력을 넣어 보세요."]},{"id":42578,"title":"의상","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42578","tool":"딕셔너리","seen":false,"hints":["종류별로 옷이 몇 벌인지 세고 경우의 수를 곱으로 구하는 문제입니다.","한 종류에서 고르는 방법은 그 종류의 옷 수에 입지 않는 경우 하나를 더한 만큼입니다. 종류별 개수를 딕셔너리에 담습니다.","딕셔너리의 값마다 1을 더해 모두 곱한 뒤, 아무것도 입지 않는 한 가지를 뺍니다. 마지막에 1을 빼는 것을 잊기 쉽습니다. [[\"a\",\"hat\"],[\"b\",\"hat\"]], [[\"a\",\"hat\"],[\"b\",\"top\"]] 입력을 넣어 보세요."]}]},{"n":4,"title":"정렬","goal":"sorted의 key로 정렬 기준을 직접 만듭니다.","exit":"세 문제를 모두 풉니다.","prep":[],"items":[{"id":12915,"title":"문자열 내 마음대로 정렬하기","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12915","tool":"정렬","seen":false,"hints":["정렬 기준을 직접 정하는 문제입니다. sorted에 기준을 알려 주는 key를 씁니다.","1순위 기준은 n번째 글자, 2순위 기준은 문자열 전체입니다. key가 튜플을 돌려주면 앞 원소부터 차례로 비교합니다.","key 함수가 n번째 글자와 문자열 자체를 묶은 튜플을 돌려주게 해서 한 번에 정렬합니다. n번째 글자만 기준으로 두면 같은 글자끼리 원래 순서가 남아 틀립니다. ([\"ba\",\"aa\"], 1), ([\"b\",\"a\"], 0) 입력을 넣어 보세요."]},{"id":42746,"title":"가장 큰 수","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42746","tool":"정렬","seen":false,"hints":["숫자를 문자열로 바꿔 이어 붙일 순서를 정하는 정렬 문제입니다.","두 조각 중 무엇을 앞에 둘지는 앞뒤로 바꿔 이어 붙인 두 문자열을 비교하면 정해집니다. 그냥 사전순으로 정렬하면 3과 30의 순서가 틀립니다.","두 문자열을 받아 어느 쪽이 앞인지 돌려주는 비교 함수를 만들고, functools의 cmp_to_key로 바꿔 key에 넣습니다. 모두 0이면 답은 \"0\" 한 글자입니다. [0,0], [3,30,34], [12,121] 입력을 넣어 보세요."]},{"id":42747,"title":"H-Index","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42747","tool":"정렬","seen":false,"hints":["인용 횟수를 큰 순서로 정렬하고 앞에서부터 세어 보는 문제입니다.","내림차순으로 정렬했을 때 1부터 센 i번째 논문의 인용 수가 i 이상이면, 적어도 i편이 i번 이상 인용된 것입니다.","i를 1부터 올리며 정렬한 리스트를 돌고, 조건을 만족하는 가장 큰 i를 기록한 뒤 처음 어긋나는 곳에서 멈춥니다. h를 인용 수 값 중에서 고르려 하면 틀립니다. [0], [10], [5,5,5] 입력을 넣어 보세요."]}]},{"n":5,"title":"스택","goal":"가장 최근 것과 짝을 맞추는 문제와, 뒤에 오는 값으로 답이 정해지는 문제를 스택으로 풉니다.","exit":"다섯 문제 중 네 문제 이상을 풉니다.","prep":[{"label":"연습 탭의 줄 세우기: 괄호 검사","url":"#drill-parsons"}],"items":[{"id":12909,"title":"올바른 괄호","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12909","tool":"스택","seen":true,"hints":["아직 닫히지 않은 여는 괄호의 수를 추적합니다. 스택이나 숫자 하나면 됩니다.","닫는 괄호가 나왔는데 열린 것이 없으면 그 자리에서 False입니다.","문자열을 한 번 돌며 여는 괄호면 1을 더하고 닫는 괄호면 1을 뺍니다. 끝까지 본 뒤 열린 괄호가 0개인지 확인하는 마지막 단계를 빠뜨리기 쉽습니다. \")(\", \"(\", \"()()\" 입력을 넣어 보세요."]},{"id":12973,"title":"짝지어 제거하기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12973","tool":"스택","seen":false,"hints":["방금 남긴 글자와 짝을 맞추는 문제입니다. 스택을 씁니다.","스택 맨 위 글자와 지금 글자가 같으면 둘 다 사라집니다. 다르면 지금 글자를 쌓습니다.","글자를 하나씩 보며 맨 위와 같으면 꺼내고 다르면 넣은 뒤, 끝에 스택이 비었으면 1을 돌려줍니다. replace로 같은 쌍을 되풀이해 지우면 길이 100만에서 너무 느립니다. \"a\", \"abba\", \"abab\" 입력을 넣어 보세요."]},{"id":76502,"title":"괄호 회전하기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/76502","tool":"스택","seen":false,"hints":["회전한 문자열마다 올바른 괄호인지 검사하는 문제입니다. 검사는 스택으로 합니다.","왼쪽으로 x칸 회전한 문자열은 앞의 x글자를 뒤로 옮긴 것입니다. 닫는 괄호가 나오면 스택 맨 위가 같은 종류의 여는 괄호여야 합니다.","검사 함수를 따로 만들고, 회전 칸 수를 0부터 길이보다 하나 작은 수까지 돌며 슬라이싱으로 회전해 검사합니다. 닫는 괄호를 만났는데 스택이 비어 있는 경우를 먼저 처리합니다. \"}\", \"()\", \"([)]\" 입력을 넣어 보세요."]},{"id":154539,"title":"뒤에 있는 큰 수 찾기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/154539","tool":"스택","seen":false,"hints":["아직 답을 찾지 못한 원소들을 스택에 모아 두는 문제입니다.","스택에는 인덱스를 넣어야 답 리스트의 어느 자리에 적을지 압니다. 새 값이 스택 맨 위 원소보다 크면 그 원소의 답이 새 값으로 정해집니다.","답을 -1로 채운 리스트를 만들고, 앞에서부터 돌며 맨 위 원소가 지금 값보다 작은 동안 꺼내 답을 적은 뒤 지금 인덱스를 넣습니다. 이중 반복문은 길이 100만에서 시간 초과입니다. [1,1,1,1], [3,1,1,2] 입력을 넣어 보세요."]},{"id":42584,"title":"주식가격","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42584","tool":"스택","seen":true,"hints":["가격이 처음 떨어지는 때를 찾는 문제입니다. 아직 떨어지지 않은 시점을 스택에 모읍니다.","스택에는 인덱스를 넣습니다. 지금 가격이 스택 맨 위 시점의 가격보다 낮으면 그 시점의 답은 두 인덱스의 차이입니다.","앞에서부터 돌며 떨어진 시점들을 꺼내 답을 적고 지금 인덱스를 넣습니다. 끝까지 남은 시점은 마지막 인덱스까지의 거리입니다. 같은 가격은 떨어진 것으로 보지 않습니다. [1,1], [3,2,1], [1,2,3] 입력을 넣어 보세요."]}]},{"n":6,"title":"큐와 시뮬레이션","goal":"먼저 들어온 것부터 처리하는 흐름을 deque로 옮깁니다.","exit":"네 문제를 모두 풉니다. 이 단계가 끝나면 '로봇까지' 탭의 C++ 줄기를 시작합니다.","prep":[],"items":[{"id":159994,"title":"카드 뭉치","level":1,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/159994","tool":"큐","seen":false,"hints":["두 카드 뭉치의 맨 앞만 꺼낼 수 있는 큐 문제입니다.","뭉치마다 다음에 꺼낼 카드의 위치만 기억하면 됩니다. goal의 단어가 두 뭉치 중 어느 쪽의 맨 앞과 같은지 확인합니다.","goal의 단어마다 두 뭉치의 맨 앞과 차례로 비교해 같은 쪽 위치를 옮기고, 둘 다 다르면 No입니다. 위치가 뭉치 끝을 넘었는지 먼저 봅니다. ([\"a\"], [\"b\"], [\"b\",\"a\"]), ([\"a\",\"b\"], [\"c\"], [\"b\",\"a\"]) 입력을 넣어 보세요."]},{"id":42586,"title":"기능개발","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42586","tool":"큐","seen":true,"hints":["앞 기능이 배포될 때 뒤에 끝난 기능이 함께 나가는 흐름입니다. 앞에서부터 차례로 처리하는 큐로 봅니다.","기능마다 완성까지 걸리는 날 수를 먼저 구합니다. 남은 진도를 속도로 나눈 값을 올림한 날입니다. 앞 기능보다 일찍 끝난 기능은 앞 기능과 같은 날 나갑니다.","날 수를 차례로 보며 지금 기준일보다 크면 새 묶음을 1로 시작하고 기준일을 바꾸며, 아니면 마지막 묶음에 1을 더합니다. 나눗셈의 몫만 쓰면 나누어떨어지지 않을 때 하루가 모자랍니다. ([93,97], [3,1]), ([99,1], [1,1]) 입력을 넣어 보세요."]},{"id":42587,"title":"프로세스","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42587","tool":"큐","seen":true,"hints":["맨 앞을 꺼내 실행하거나 다시 뒤로 보내는 큐 문제입니다. deque를 씁니다.","큐에는 우선순위와 처음 위치를 짝으로 넣습니다. 꺼낸 것보다 높은 우선순위가 남아 있으면 뒤에 다시 넣고, 없으면 실행 순서를 하나 올립니다.","popleft로 꺼낸 것보다 큰 값이 남았으면 뒤로 보내고, 아니면 순서를 올리며 처음 위치가 location인지 봅니다. 우선순위만 넣으면 같은 값끼리 구별되지 않습니다. ([1], 0), ([2,1,2], 1), ([1,1,1], 2) 입력을 넣어 보세요."]},{"id":42583,"title":"다리를 지나는 트럭","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42583","tool":"큐","seen":true,"hints":["1초씩 시간을 흘리며 다리 위 상태를 바꾸는 시뮬레이션입니다. 다리를 큐로 봅니다.","다리를 길이만큼 칸이 있는 큐로 두고 빈 칸은 0으로 채웁니다. 다리 위 무게의 합은 변수 하나로 따로 관리합니다.","매 초 맨 앞 칸을 꺼내 무게 합에서 빼고, 다음 트럭이 오를 수 있으면 넣고 아니면 0을 넣습니다. 마지막 트럭이 오른 시각에 다리 길이를 더합니다. 매 초 sum을 새로 구하면 느립니다. (1, 2, [1,1]), (2, 1, [1,1]) 입력을 넣어 보세요."]}]},{"n":7,"title":"BFS와 DFS","goal":"격자와 그래프에서 최단 거리와 이어진 묶음을 구합니다. 과정의 경로 계획 단원과 바로 이어집니다.","exit":"여섯 문제 중 다섯 문제 이상을 풉니다. 과정 실습 rb-lab11-astar의 bfs를 빈 함수에서 씁니다.","prep":[{"label":"연습 페이지 '꺼내는 순서' (2번, 3번 구간)","url":"https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f"},{"label":"과정 교재 로봇 제어 15장 경로 계획 실습","url":"https://pilab-textbook.fly.dev/#/robotics/ch15_planning_lab"},{"label":"과정 실습 rb-lab11-astar","url":"https://pilab-textbook.fly.dev/#/robotics/lab/rb-lab11-astar"}],"items":[{"id":1844,"title":"게임 맵 최단거리","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/1844","tool":"BFS","seen":true,"hints":["격자에서 최단 거리를 구하는 문제입니다. BFS를 씁니다.","칸마다 시작점에서의 거리를 담는 2차원 리스트를 둡니다. 거리가 처음 정해지는 순간 큐에 넣으면 그 값이 최단 거리입니다.","시작 칸을 큐에 넣고, 꺼낸 칸의 상하좌우 중 범위 안이고 벽이 아니며 거리가 아직 없는 칸에 거리를 적고 넣습니다. 꺼낼 때 방문 표시를 하면 같은 칸이 여러 번 들어갑니다. [[1,1]], [[1,0],[0,1]] 입력을 넣어 보세요."]},{"id":154540,"title":"무인도 여행","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/154540","tool":"BFS","seen":true,"hints":["이어진 땅의 묶음마다 합을 구하는 문제입니다. BFS로 한 묶음씩 돕니다.","방문 여부를 2차원 리스트에 저장합니다. 아직 방문하지 않은 땅을 만날 때마다 새 섬이 시작되고, 그 칸에서 BFS를 돌며 숫자를 더합니다.","모든 칸을 이중 반복문으로 보며 새 섬의 첫 칸에서 BFS를 돌려 합을 리스트에 넣고 끝에 정렬합니다. 섬이 하나도 없을 때 빈 리스트를 돌려주면 틀립니다. [\"XXX\",\"XXX\",\"XXX\"], [\"1X1\",\"X1X\",\"1X1\"] 입력을 넣어 보세요."]},{"id":159993,"title":"미로 탈출","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/159993","tool":"BFS","seen":false,"hints":["최단 거리를 두 번 구하는 문제입니다. BFS를 두 번 씁니다.","시작에서 레버까지, 레버에서 출구까지의 거리를 따로 구해 더합니다. 출구 칸은 레버를 당기기 전에도 밟고 지나갈 수 있습니다.","출발과 도착 좌표를 받아 거리를 돌려주는 BFS 함수를 만들어 두 번 부릅니다. 한쪽이 -1인데 그대로 더하면 틀린 값이 나옵니다. 첫 줄이 SEOOL이고 나머지 칸이 모두 O인 5x5 지도와, L의 상하좌우가 모두 X인 지도를 넣어 보세요."]},{"id":154538,"title":"숫자 변환하기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/154538","tool":"BFS","seen":false,"hints":["연산 횟수의 최솟값을 구하는 문제입니다. 수 하나를 칸 하나로 보고 BFS를 씁니다.","세 연산은 모두 수를 키우므로 y보다 커진 수는 버립니다. 수마다 처음 도달한 횟수를 저장하면 그것이 최소 횟수입니다.","x를 큐에 넣고, 꺼낸 수에 세 연산을 적용해 y 이하이고 처음 보는 수만 횟수를 적어 넣습니다. 방문 기록 없이 넣으면 같은 수가 수없이 쌓여 느려집니다. (10, 10, 5), (1, 4, 3), (2, 5, 4) 입력을 넣어 보세요."]},{"id":169199,"title":"리코쳇 로봇","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/169199","tool":"BFS","seen":false,"hints":["한 번 움직이면 끝까지 미끄러지는 판에서 최소 이동 횟수를 구하는 문제입니다. BFS를 씁니다.","BFS에서 한 칸의 이웃은 네 방향으로 끝까지 미끄러져 멈춘 칸들입니다. 멈춘 칸마다 처음 도착한 이동 횟수를 저장합니다.","꺼낸 칸에서 방향마다 다음 칸이 판 밖이거나 D가 될 때까지 while 반복문으로 나아가고, 멈춘 칸이 처음이면 넣습니다. G 위를 지나가기만 하면 도착으로 치지 않습니다. [\"R.G\",\"...\",\"...\"], [\"RG.\",\"...\",\"...\"] 입력을 넣어 보세요."]},{"id":43165,"title":"타겟 넘버","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/43165","tool":"DFS","seen":true,"hints":["숫자마다 더할지 뺄지 두 갈래로 나뉩니다. 모든 갈래를 재귀 DFS로 끝까지 따라갑니다.","재귀 함수에는 지금 몇 번째 숫자를 볼 차례인지와 지금까지의 합을 넘깁니다.","인덱스가 끝에 닿으면 합이 target과 같은지에 따라 1이나 0을 돌려주고, 아니면 더한 쪽과 뺀 쪽을 재귀로 불러 결과를 더합니다. 숫자를 다 쓰기 전에 합을 비교하면 틀립니다. ([1,1], 2), ([1,1], 1), ([1,2], 1) 입력을 넣어 보세요."]}]},{"n":8,"title":"완전탐색","goal":"경우의 수가 작을 때 전부 해 보는 코드를 itertools와 반복문으로 씁니다.","exit":"다섯 문제 중 네 문제 이상을 풉니다.","prep":[],"items":[{"id":42842,"title":"카펫","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42842","tool":"완전탐색","seen":true,"hints":["전체 칸 수를 나누어떨어지게 하는 가로와 세로를 하나씩 정해 보는 완전탐색 문제입니다.","전체 넓이는 갈색과 노란색 칸 수의 합입니다. 가로를 w, 세로를 h라 하면 노란 영역은 (w-2)*(h-2)여야 합니다.","세로를 3부터 올리며 넓이를 나누어떨어지게 하는 가로를 구하고, 노란 칸 수가 맞으면 가로, 세로 순서로 돌려줍니다. 가로를 3부터 올리며 찾으면 가로와 세로가 뒤바뀐 답이 먼저 나옵니다. (8, 1), (12, 4), (18, 6) 입력을 넣어 보세요."]},{"id":42839,"title":"소수 찾기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42839","tool":"완전탐색","seen":true,"hints":["숫자 조각으로 만들 수 있는 수를 모두 만들어 보고 소수인지 확인하는 완전탐색 문제입니다.","길이 1부터 전체 길이까지 조각을 고르는 모든 순서를 만들고 정수로 바꿔 집합에 담습니다. 011과 11은 같은 수라서 집합이 중복을 없앱니다.","itertools의 permutations로 길이마다 순서를 만들고, 집합의 수마다 2부터 제곱근까지 나눠 보는 소수 판별 함수를 부릅니다. 0과 1을 소수로 세는 실수가 잦습니다. \"0\", \"11\", \"011\" 입력을 넣어 보세요."]},{"id":87946,"title":"피로도","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/87946","tool":"완전탐색","seen":true,"hints":["던전이 8개 이하라 들어가는 순서를 모두 해 볼 수 있습니다. 순서를 바꿔 보는 완전탐색입니다.","순서 하나마다 남은 피로도를 들고 앞에서부터 들어갈 수 있는지 확인하며 몇 곳을 돌았는지 셉니다. 모든 순서 중 가장 큰 수가 답입니다.","permutations로 순서를 만들고, 남은 피로도가 최소 필요 피로도 이상일 때만 소모하며 셉니다. 필요 피로도가 큰 던전부터 들어가면 틀릴 때가 있습니다. (1, [[2,1]]), (50, [[50,40],[20,10],[20,10]]) 입력을 넣어 보세요."]},{"id":84512,"title":"모음사전","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/84512","tool":"완전탐색","seen":false,"hints":["만들 수 있는 단어가 많지 않으니 전부 만들어 놓고 순서를 세는 완전탐색 문제입니다.","길이 1부터 5까지 다섯 모음으로 만들 수 있는 단어를 모두 리스트에 담아 정렬하면 사전과 같은 순서가 됩니다.","itertools의 product로 길이마다 단어를 만들어 리스트에 넣고 정렬한 뒤 찾는 단어의 위치를 구합니다. index는 0부터 세므로 1을 더해야 합니다. \"A\", \"E\", \"UUUUU\" 입력을 넣어 보세요."]},{"id":86971,"title":"전력망을 둘로 나누기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/86971","tool":"완전탐색","seen":false,"hints":["전선을 하나씩 끊어 보는 완전탐색에, 끊은 뒤 한쪽 크기를 세는 BFS를 더한 문제입니다.","트리는 전선 하나를 끊으면 정확히 두 덩어리가 됩니다. 한쪽 송전탑 수 a만 세면 다른 쪽은 n에서 a를 뺀 값입니다.","끊을 전선마다 남은 전선으로 인접 리스트를 만들고, 1번 탑에서 BFS로 닿는 탑 수를 셉니다. 절댓값을 잊으면 음수 차이가 최소로 뽑힙니다. (2, [[1,2]]), (3, [[1,2],[2,3]]), (4, [[1,2],[1,3],[1,4]]) 입력을 넣어 보세요."]}]},{"n":9,"title":"힙과 탐욕법","goal":"가장 작은 것을 되풀이해 꺼내는 문제와, 정렬한 뒤 앞에서부터 정하는 문제를 풉니다.","exit":"네 문제 중 세 문제 이상을 풉니다. 조이스틱은 Lv.2에서 어려운 편입니다.","prep":[],"items":[{"id":42626,"title":"더 맵게","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42626","tool":"힙","seen":false,"hints":["가장 작은 두 값을 되풀이해 꺼내는 문제입니다. 힙을 씁니다.","heapq로 리스트를 힙으로 바꾸면 맨 앞이 늘 최솟값입니다. 최솟값이 K 이상이면 모든 음식이 K 이상입니다.","최솟값이 K보다 작은 동안 두 개를 꺼내 섞은 값을 다시 넣고 횟수를 셉니다. 남은 음식이 하나뿐인데 K보다 작은 경우를 빠뜨리면 오류가 납니다. ([1,2], 0), ([0,0], 1), ([1,1], 3) 입력을 넣어 보세요."]},{"id":42885,"title":"구명보트","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42885","tool":"탐욕법","seen":true,"hints":["정렬한 뒤 가장 무거운 사람의 짝을 정하는 탐욕법 문제입니다.","가장 무거운 사람은 어차피 보트 하나를 씁니다. 함께 태울 사람은 가장 가벼운 사람만 확인하면 됩니다.","정렬한 리스트의 양 끝에 인덱스를 두고, 둘이 함께 탈 수 있으면 가벼운 쪽을 한 칸 옮기며, 무거운 쪽은 매번 옮기고 보트를 셉니다. 가벼운 사람끼리 먼저 묶으면 보트가 늘어납니다. ([50], 60), ([40,40,60,60], 100) 입력을 넣어 보세요."]},{"id":42883,"title":"큰 수 만들기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42883","tool":"탐욕법","seen":false,"hints":["앞자리가 클수록 큰 수입니다. 앞에서부터 숫자를 정하는 탐욕법을 스택으로 합니다.","지금 숫자가 스택 맨 위 숫자보다 크고 아직 지울 수 있으면, 맨 위를 지우는 편이 늘 이득입니다.","숫자를 하나씩 보며 지울 횟수가 남았고 맨 위가 지금 숫자보다 작은 동안 꺼낸 뒤 지금 숫자를 넣습니다. 끝까지 봐도 지울 횟수가 남으면 뒤에서 그만큼 잘라야 합니다. (\"4321\", 1), (\"1111\", 2), (\"10\", 1) 입력을 넣어 보세요."]},{"id":42860,"title":"조이스틱","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/42860","tool":"탐욕법","seen":false,"hints":["위아래 조작과 좌우 이동을 따로 계산해 더하는 문제입니다. 좌우 이동은 몇 가지 경로를 비교합니다.","위아래 횟수는 글자마다 A에서 위로 가는 수와 아래로 도는 수 중 작은 값입니다. 좌우 이동은 이어진 A 구간을 건너뛰는 방법에 달려 있습니다.","오른쪽으로만 가는 길이로 시작합니다. 위치 i마다 뒤에 이어진 A들을 건너뛴 첫 위치 j를 찾고, i를 먼저 다녀오는 길과 왼쪽으로 j를 먼저 다녀오는 길을 비교합니다. 한쪽만 따지면 틀립니다. \"A\", \"BAAAB\", \"ABAAAAAAAAABB\" 입력을 넣어 보세요."]}]},{"n":10,"title":"DP 입문","goal":"작은 답으로 큰 답을 만드는 표를 반복문으로 채웁니다.","exit":"네 문제를 모두 풉니다.","prep":[{"label":"연습 페이지 '꺼내는 순서' (6번 구간)","url":"https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f"}],"items":[{"id":12945,"title":"피보나치 수","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12945","tool":"DP","seen":false,"hints":["앞의 두 값으로 다음 값을 만드는 DP 문제입니다. 반복문으로 차례로 채웁니다.","다음 값은 바로 앞 두 값의 합입니다. 앞의 두 값만 변수로 들고 있으면 되고, 매 단계 1234567로 나눈 나머지를 저장합니다.","두 변수를 0과 1로 두고 n번 되풀이하며 한 칸씩 밀어 갑니다. 재귀로 풀면 n이 클 때 너무 느리거나 재귀 깊이 제한에 걸립니다. 2, 3, 100000 입력을 넣어 보세요."]},{"id":12914,"title":"멀리 뛰기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12914","tool":"DP","seen":true,"hints":["칸 수를 하나씩 늘려 가며 방법의 수를 쌓는 DP 문제입니다.","n칸에 도착하는 마지막 점프는 1칸이나 2칸입니다. 그래서 n칸의 방법 수는 한 칸 앞과 두 칸 앞의 방법 수를 더한 값입니다.","1칸은 1가지, 2칸은 2가지로 시작해 반복문으로 n까지 채우고, 더할 때마다 1234567로 나눈 나머지를 남깁니다. n이 1일 때 2칸 값을 답으로 돌려주지 않도록 먼저 처리합니다. 1, 2, 2000 입력을 넣어 보세요."]},{"id":12900,"title":"2 x n 타일링","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12900","tool":"DP","seen":false,"hints":["가로 길이를 하나씩 늘려 가며 채우는 방법의 수를 쌓는 DP 문제입니다.","맨 오른쪽은 세로 타일 하나로 끝나거나 가로 타일 두 개를 쌓아 끝납니다. 그래서 길이 n의 방법 수는 한 칸 짧은 길이와 두 칸 짧은 길이의 방법 수를 더한 값입니다.","길이 1은 1가지, 길이 2는 2가지로 시작해 반복문으로 n까지 채우며 매번 1000000007로 나눈 나머지를 남깁니다. 마지막에만 나누면 수가 너무 커져 느려집니다. 1, 3, 60000 입력을 넣어 보세요."]},{"id":12913,"title":"땅따먹기","level":2,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/12913","tool":"DP","seen":false,"hints":["줄마다 지금까지 얻을 수 있는 최고 점수를 칸별로 적어 나가는 DP 문제입니다.","이번 줄의 한 칸까지 왔을 때의 최고 점수는 그 칸 점수에 앞줄에서 같은 열을 뺀 세 칸의 최고 점수 중 가장 큰 값을 더한 것입니다.","첫 줄을 그대로 시작값으로 두고, 다음 줄마다 네 칸의 새 값을 앞줄 값으로 계산해 바꿉니다. 줄마다 가장 큰 칸만 고르면 같은 열이 이어질 때 틀립니다. [[1,2,3,4]], [[1,1,1,9],[1,1,1,9]] 입력을 넣어 보세요."]}]}],"kit_rest":[{"id":42579,"title":"베스트앨범","level":3,"part":"해시","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42579","seen":false},{"id":42627,"title":"디스크 컨트롤러","level":3,"part":"힙","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42627","seen":false},{"id":42628,"title":"이중우선순위큐","level":3,"part":"힙","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42628","seen":false},{"id":42861,"title":"섬 연결하기","level":3,"part":"탐욕법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42861","seen":false},{"id":42884,"title":"단속카메라","level":3,"part":"탐욕법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42884","seen":true},{"id":42895,"title":"N으로 표현","level":3,"part":"동적계획법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42895","seen":true},{"id":43105,"title":"정수 삼각형","level":3,"part":"동적계획법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43105","seen":true},{"id":42898,"title":"등굣길","level":3,"part":"동적계획법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42898","seen":true},{"id":1843,"title":"사칙연산","level":4,"part":"동적계획법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/1843","seen":false},{"id":42897,"title":"도둑질","level":4,"part":"동적계획법","url":"https://school.programmers.co.kr/learn/courses/30/lessons/42897","seen":false},{"id":43162,"title":"네트워크","level":3,"part":"DFS/BFS","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43162","seen":true},{"id":43163,"title":"단어 변환","level":3,"part":"DFS/BFS","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43163","seen":false},{"id":87694,"title":"아이템 줍기","level":3,"part":"DFS/BFS","url":"https://school.programmers.co.kr/learn/courses/30/lessons/87694","seen":false},{"id":43164,"title":"여행경로","level":3,"part":"DFS/BFS","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43164","seen":false},{"id":84021,"title":"퍼즐 조각 채우기","level":3,"part":"DFS/BFS","url":"https://school.programmers.co.kr/learn/courses/30/lessons/84021","seen":false},{"id":43238,"title":"입국심사","level":3,"part":"이분탐색","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43238","seen":false},{"id":43236,"title":"징검다리","level":4,"part":"이분탐색","url":"https://school.programmers.co.kr/learn/courses/30/lessons/43236","seen":false},{"id":49189,"title":"가장 먼 노드","level":3,"part":"그래프","url":"https://school.programmers.co.kr/learn/courses/30/lessons/49189","seen":false},{"id":49191,"title":"순위","level":3,"part":"그래프","url":"https://school.programmers.co.kr/learn/courses/30/lessons/49191","seen":false},{"id":49190,"title":"방의 개수","level":5,"part":"그래프","url":"https://school.programmers.co.kr/learn/courses/30/lessons/49190","seen":false}]},"drills":{"placement":[{"id":"p1","topic":"연산자","link":"https://pilab-textbook.fly.dev/#/python/ch02_variables","code":"a = 7\nb = 2\nprint(a // b, a % b)\n","options":[{"t":"1 3","why":"//는 몫이고 %는 나머지인데 두 연산자의 역할을 바꿔 읽었습니다."},{"t":"3 1","ok":true},{"t":"3.5 1","why":"//는 소수점 아래를 버리는 몫 연산인데 일반 나눗셈 /처럼 계산했습니다."},{"t":"4 1","why":"3.5를 반올림했지만 //는 소수점 아래를 버립니다."}]},{"id":"p2","topic":"문자열 자르기","link":"https://pilab-textbook.fly.dev/#/python/ch04b_string","code":"s = \"robot\"\nprint(s[1:4])\n","options":[{"t":"obo","ok":true},{"t":"obot","why":"끝 번호 4에 있는 글자는 결과에 들어가지 않습니다."},{"t":"robo","why":"인덱스는 0부터 세므로 1번은 두 번째 글자 o입니다."},{"t":"ob","why":"슬라이스 길이는 끝 번호에서 시작 번호를 뺀 3글자인데 한 글자를 덜 셌습니다."}]},{"id":"p3","topic":"반복문","link":"https://pilab-textbook.fly.dev/#/python/ch07_loop","code":"total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)\n","options":[{"t":"4","why":"total += i는 total을 i로 바꾸지 않고 지금 값에 i를 더합니다."},{"t":"10","ok":true},{"t":"15","why":"range(1, 5)는 끝 값 5를 포함하지 않아 1, 2, 3, 4만 돕니다."},{"t":"1\n3\n6\n10","why":"print는 들여쓰기가 없어서 반복이 모두 끝난 뒤 한 번만 실행됩니다."}]},{"id":"p4","topic":"리스트","link":"https://pilab-textbook.fly.dev/#/python/ch05_mutable","code":"nums = [4, 8, 15]\nnums.append(16)\nprint(nums[-2])\n","options":[{"t":"16","why":"맨 끝 원소가 -1이고 -2는 그 바로 앞 원소입니다."},{"t":"8","why":"append가 16을 맨 뒤에 붙인 뒤의 리스트에서 뒤로부터 세야 합니다."},{"t":"IndexError가 납니다","why":"음수 인덱스는 리스트 뒤에서부터 세는 정상적인 방법입니다."},{"t":"15","ok":true}]},{"id":"p5","topic":"조건문","link":"https://pilab-textbook.fly.dev/#/python/ch06_condition","code":"score = 85\nif score >= 90:\n    print(\"A\")\nelif score >= 80:\n    print(\"B\")\nelif score >= 70:\n    print(\"C\")\nelse:\n    print(\"F\")\n","options":[{"t":"B\nC","why":"elif는 앞의 조건이 참이면 검사하지 않고 건너뜁니다."},{"t":"B","ok":true},{"t":"A","why":"85 >= 90은 거짓이라 첫 번째 블록은 실행되지 않습니다."},{"t":"F","why":"else는 위의 조건이 모두 거짓일 때만 실행됩니다."}]},{"id":"p6","topic":"함수와 return","link":"https://pilab-textbook.fly.dev/#/python/ch08_function","code":"def f(x):\n    print(x * 2)\n\n\ny = f(3)\nprint(y)\n","options":[{"t":"6\nNone","ok":true},{"t":"6\n3","why":"return이 없는 함수는 인자를 돌려주지 않고 None을 돌려줍니다."},{"t":"None","why":"y = f(3)을 실행할 때 함수 안의 print(x * 2)도 함께 실행됩니다."},{"t":"6\n6","why":"함수 안의 print는 화면에 보여 줄 뿐 값을 돌려주지 않습니다."}]},{"id":"p7","topic":"딕셔너리","link":"https://pilab-textbook.fly.dev/#/python/ch05_mutable","code":"count = {}\nfor ch in \"banana\":\n    count[ch] = count.get(ch, 0) + 1\nprint(count[\"a\"], len(count))\n","options":[{"t":"1 3","why":"count.get(ch, 0) + 1은 이전 개수에 1을 더한 값을 다시 저장합니다."},{"t":"3 3","ok":true},{"t":"3 6","why":"len(count)는 딕셔너리의 키 개수이고 키는 b, a, n 세 개입니다."},{"t":"2 3","why":"a가 처음 나올 때도 get이 0을 돌려주고 1을 더하므로 첫 번째도 셉니다."}]},{"id":"p8","topic":"중첩 반복","link":"https://pilab-textbook.fly.dev/#/python/ch07_loop","code":"n = 0\nfor i in range(3):\n    for j in range(i, 3):\n        n += 1\nprint(n)\n","options":[{"t":"9","why":"안쪽 반복은 range(i, 3)이라 i가 커질수록 3번, 2번, 1번으로 줄어듭니다."},{"t":"10","why":"range(3)과 range(i, 3) 모두 끝 값 3을 포함하지 않습니다."},{"t":"3","why":"range(i, 3)은 시작 값 i를 포함합니다."},{"t":"6","ok":true}]},{"id":"p9","topic":"while","link":"https://pilab-textbook.fly.dev/#/python/ch07_loop","code":"x = 10\nsteps = 0\nwhile x > 1:\n    x //= 2\n    steps += 1\nprint(steps)\n","options":[{"t":"4","why":"x가 1이 되면 조건 x > 1이 거짓이라 더 돌지 않습니다."},{"t":"끝나지 않습니다","why":"x //= 2가 x를 매번 줄이므로 언젠가 x > 1이 거짓이 됩니다."},{"t":"1","why":"while은 if와 달리 조건이 참인 동안 몸통을 되풀이합니다."},{"t":"3","ok":true}]},{"id":"p10","topic":"같은 리스트를 가리키는 두 이름","link":"https://pilab-textbook.fly.dev/#/python/ch05_mutable","code":"a = [1, 2]\nb = a\nb.append(3)\nprint(len(a))\n","options":[{"t":"None","why":"None은 append가 돌려주는 값이고 len(a)는 원소 개수를 돌려줍니다."},{"t":"3","ok":true},{"t":"2","why":"b = a는 복사본을 만들지 않고 같은 리스트에 이름을 하나 더 붙입니다."},{"t":"[1, 2, 3]","why":"len()은 리스트에 든 원소의 개수를 숫자로 돌려줍니다."}]},{"id":"p11","topic":"2차원 리스트","link":"https://pilab-textbook.fly.dev/#/python/ch05_mutable","code":"grid = [[1, 2, 3], [4, 5, 6]]\nprint(grid[1][0], len(grid), len(grid[0]))\n","options":[{"t":"2 2 3","why":"grid[1][0]에서 앞 번호 1이 행이고 뒤 번호 0이 열입니다."},{"t":"4 3 2","why":"len(grid)는 행의 개수이고 len(grid[0])은 한 행의 칸 수입니다."},{"t":"1 2 3","why":"인덱스는 0부터 세므로 grid[1]은 두 번째 행입니다."},{"t":"4 2 3","ok":true}]},{"id":"p12","topic":"정렬과 key","link":"https://pilab-textbook.fly.dev/#/python/ch09_advanced_fn","code":"words = [\"bb\", \"a\", \"ccc\"]\nresult = sorted(words, key=len, reverse=True)\nprint(result[0])\n","options":[{"t":"ccc","ok":true},{"t":"3","why":"key=len은 비교 기준만 바꾸고 결과 리스트에는 원래 단어가 들어갑니다."},{"t":"a","why":"reverse=True는 큰 것부터 늘어놓으므로 가장 긴 단어가 맨 앞에 옵니다."},{"t":"bb","why":"sorted는 정렬된 새 리스트를 돌려주고 result[0]은 그 새 리스트의 첫 원소입니다."}]}],"tools":[{"id":"t1","q":"가장 최근에 연 괄호부터 짝을 맞춰 닫아야 합니다.","options":[{"t":"큐","why":"큐는 먼저 넣은 것을 먼저 꺼내므로 가장 최근에 연 괄호를 먼저 볼 수 없습니다."},{"t":"힙","why":"힙은 값의 크기 순서로 꺼내므로 괄호를 연 순서를 따르지 않습니다."},{"t":"집합","why":"집합은 순서를 기억하지 않아 무엇을 마지막에 열었는지 알 수 없습니다."},{"t":"스택","ok":true}]},{"id":"t2","q":"격자 미로에서 출발 칸부터 도착 칸까지 지나는 칸 수가 가장 적은 길의 길이를 구합니다.","options":[{"t":"BFS","ok":true},{"t":"스택","why":"스택으로 깊이 우선으로 가면 처음 찾은 길이 가장 짧다는 보장이 없습니다."},{"t":"완전탐색","why":"가능한 길을 모두 나열하면 길의 수가 너무 많아 시간이 초과됩니다."},{"t":"DP","why":"미로에서는 위아래 양옆으로 오갈 수 있어 표를 채울 순서가 정해지지 않습니다."}]},{"id":"t3","q":"가장 작은 값을 꺼내 처리하고 새 값을 넣는 일을 수만 번 되풀이합니다.","options":[{"t":"스택","why":"스택은 마지막에 넣은 값을 꺼낼 뿐 가장 작은 값을 골라 주지 않습니다."},{"t":"큐","why":"큐는 넣은 순서대로 꺼낼 뿐 가장 작은 값을 골라 주지 않습니다."},{"t":"힙","ok":true},{"t":"정렬","why":"값을 넣을 때마다 리스트 전체를 다시 정렬하면 매번 느려집니다."}]},{"id":"t4","q":"카드 8장을 늘어놓는 순서를 모두 세어도 40320가지뿐이라 하나씩 확인할 수 있습니다.","options":[{"t":"DP","why":"경우가 적어서 겹치는 부분을 표로 정리하는 수고가 필요 없습니다."},{"t":"투 포인터","why":"투 포인터는 정렬된 리스트의 양 끝을 좁히는 기법이라 늘어놓는 순서를 만들지 못합니다."},{"t":"완전탐색","ok":true},{"t":"힙","why":"힙은 가장 작은 값을 빨리 꺼내는 도구라 늘어놓는 순서를 모두 만들어 주지 않습니다."}]},{"id":"t5","q":"이름마다 몇 번 나왔는지 세어 두고, 나중에 이름으로 그 개수를 바로 찾아봅니다.","options":[{"t":"집합","why":"집합은 있는지 없는지만 기억하고 몇 번 나왔는지는 기억하지 않습니다."},{"t":"딕셔너리","ok":true},{"t":"스택","why":"스택은 꺼내는 순서만 정해 줄 뿐 이름으로 값을 찾는 기능이 없습니다."},{"t":"정렬","why":"정렬하면 같은 이름이 모이지만 이름으로 개수를 바로 찾으려면 따로 세어야 합니다."}]},{"id":"t6","q":"번호 10만 개 가운데 서로 다른 번호가 몇 종류인지만 알면 됩니다.","options":[{"t":"큐","why":"큐는 순서대로 꺼내는 도구라 중복을 걸러 주지 않습니다."},{"t":"스택","why":"스택은 넣고 꺼내는 순서만 다룰 뿐 중복을 걸러 주지 않습니다."},{"t":"집합","ok":true},{"t":"완전탐색","why":"모든 쌍을 비교하면 약 50억 번을 비교해야 해서 너무 느립니다."}]},{"id":"t7","q":"회의들을 끝나는 시각이 이른 순서로 한 번 늘어놓은 뒤 앞에서부터 차례로 살펴봅니다.","options":[{"t":"스택","why":"스택은 넣은 순서의 반대로 꺼낼 뿐 시각 순서로 늘어놓지 않습니다."},{"t":"정렬","ok":true},{"t":"딕셔너리","why":"딕셔너리는 키로 값을 찾는 도구라 시각 순서로 늘어놓아 주지 않습니다."},{"t":"힙","why":"새 회의가 중간에 들어오지 않으므로 한 번 정렬하는 쪽이 더 간단합니다."}]},{"id":"t8","q":"먼저 온 손님부터 차례로 처리하고, 일이 남은 손님은 줄 맨 뒤로 다시 보냅니다.","options":[{"t":"집합","why":"집합은 순서를 기억하지 않아 누가 먼저 왔는지 알 수 없습니다."},{"t":"큐","ok":true},{"t":"힙","why":"힙은 값의 크기로 꺼내므로 도착한 순서를 지키지 않습니다."},{"t":"스택","why":"스택은 가장 나중에 온 손님을 먼저 꺼내므로 차례가 뒤집힙니다."}]},{"id":"t9","q":"n번째 답이 n-1번째 답과 n-2번째 답의 합으로 정해지고 n이 10만까지 커집니다.","options":[{"t":"집합","why":"집합은 중복을 없앨 뿐 앞에서 구한 답을 쌓아 가지 못합니다."},{"t":"완전탐색","why":"방법을 하나씩 모두 만들면 경우의 수가 기하급수로 늘어 시간이 초과됩니다."},{"t":"큐","why":"큐는 처리 순서를 정할 뿐 앞에서 구한 답을 저장해 다시 쓰게 해 주지 않습니다."},{"t":"DP","ok":true}]},{"id":"t10","q":"이미 정렬된 숫자 10만 개에서 합이 목표값이 되는 두 수가 있는지 리스트를 한 번만 훑어 확인합니다.","options":[{"t":"완전탐색","why":"모든 쌍을 확인하면 약 50억 쌍이라 시간이 초과됩니다."},{"t":"힙","why":"이미 정렬되어 있어 가장 작은 값을 따로 꺼내 줄 도구가 필요 없습니다."},{"t":"투 포인터","ok":true},{"t":"스택","why":"스택은 마지막 값만 볼 수 있어 양쪽 끝을 함께 움직이지 못합니다."}]},{"id":"t11","q":"날짜순 가격을 앞에서부터 보면서 아직 더 높은 가격을 만나지 못한 날을 쌓아 두고, 새 가격이 오면 가장 최근 날부터 정리합니다.","options":[{"t":"스택","ok":true},{"t":"큐","why":"큐는 가장 오래된 날부터 꺼내므로 가장 최근 날부터 정리할 수 없습니다."},{"t":"집합","why":"집합은 순서를 기억하지 않아 어느 날이 가장 최근인지 알 수 없습니다."},{"t":"정렬","why":"가격을 정렬하면 날짜 순서가 사라집니다."}]},{"id":"t12","q":"컴퓨터들이 선으로 이어져 있을 때 한 컴퓨터에서 다른 컴퓨터까지 가장 적게 건너는 횟수를 구합니다.","options":[{"t":"힙","why":"선마다 건너는 비용이 모두 1이라 큐로 충분하고 힙은 쓸데없이 복잡합니다."},{"t":"DP","why":"연결이 서로 되돌아가는 모양이라 표를 채울 순서가 정해지지 않습니다."},{"t":"BFS","ok":true},{"t":"투 포인터","why":"투 포인터는 정렬된 리스트에서 쓰는 기법이라 연결 관계를 따라가지 못합니다."}]},{"id":"t13","q":"작업이 계속 새로 들어오는 동안 남은 작업 가운데 가장 짧은 것을 매번 골라 처리합니다.","options":[{"t":"정렬","why":"작업이 계속 새로 들어와 한 번 정렬한 순서가 금방 깨집니다."},{"t":"큐","why":"큐는 들어온 순서대로 꺼낼 뿐 가장 짧은 작업을 골라 주지 않습니다."},{"t":"힙","ok":true},{"t":"딕셔너리","why":"딕셔너리는 키로 찾는 도구라 가장 짧은 작업을 빠르게 골라 주지 않습니다."}]},{"id":"t14","q":"네 자리 비밀번호를 0000부터 9999까지 모두 넣어 보아도 1만 번이면 끝납니다.","options":[{"t":"투 포인터","why":"정렬된 리스트에서 두 위치를 좁혀 가는 구조가 없어 투 포인터를 쓸 곳이 없습니다."},{"t":"힙","why":"가장 작은 값을 거듭 꺼낼 일이 없어 힙이 할 일이 없습니다."},{"t":"DP","why":"작은 문제의 답을 다시 쓰는 구조가 없어 표를 만들 이유가 없습니다."},{"t":"완전탐색","ok":true}]}],"parsons":[{"id":"s1","title":"개수 세기","goal":"리스트의 항목을 딕셔너리로 세고 가장 많이 나온 항목을 돌려줍니다.","setup":"","lines":["def most_common(items):","    count = {}","    for item in items:","        count[item] = count.get(item, 0) + 1","    top = max(count.values())","    for key in count:","        if count[key] == top:","            return key"],"groups":[[0],[1],[2],[3],[4],[5],[6],[7]],"note":"top = max(count.values())는 개수를 세는 for가 다 끝난 뒤에 와야 정확한 최댓값을 얻습니다.","tests":["assert most_common([\"a\", \"b\", \"a\"]) == \"a\"","assert most_common([3, 1, 3, 2, 1, 3]) == 3","assert most_common([\"x\"]) == \"x\"","assert most_common([\"p\", \"q\", \"q\"]) == \"q\""]},{"id":"s2","title":"괄호 검사","goal":"둥근 괄호로 된 문자열에서 여는 괄호와 닫는 괄호의 짝이 맞는지 스택으로 확인합니다.","setup":"","lines":["def is_valid(text):","    stack = []","    for ch in text:","        if ch == \"(\":","            stack.append(ch)","        elif not stack:","            return False","        else:","            stack.pop()","    return not stack"],"groups":[[0],[1],[2],[3],[4],[5],[6],[7],[8],[9]],"note":"elif not stack: 검사는 stack.pop()보다 먼저 와야 빈 스택에서 꺼내는 일을 막습니다.","tests":["assert is_valid(\"()\") is True","assert is_valid(\"(())()\") is True","assert is_valid(\"(()\") is False","assert is_valid(\")(\") is False","assert is_valid(\"())(\") is False","assert is_valid(\"\") is True"]},{"id":"s3","title":"큐로 순서대로 처리","goal":"작업을 한 번에 한 단위씩 처리하고, 일이 남은 작업은 큐 뒤로 보내며, 끝난 순서대로 작업 번호를 모읍니다.","setup":"from collections import deque","lines":["def finish_order(works):","    queue = deque(enumerate(works))","    order = []","    while queue:","        name, left = queue.popleft()","        if left > 1:","            queue.append((name, left - 1))","        else:","            order.append(name)","    return order"],"groups":[[0],[1,2],[3],[4],[5],[6],[7],[8],[9]],"note":"queue.append((name, left - 1))는 일이 남았을 때만 실행되도록 if left > 1: 바로 아래에 와야 합니다.","tests":["assert finish_order([2, 1, 3]) == [1, 0, 2]","assert finish_order([1, 1]) == [0, 1]","assert finish_order([3, 1]) == [1, 0]","assert finish_order([]) == []"]},{"id":"s4","title":"격자 BFS","goal":"1은 길이고 0은 벽인 격자에서 왼쪽 위부터 오른쪽 아래까지 지나는 칸 수의 최솟값을 구하고, 갈 수 없으면 -1을 돌려줍니다.","setup":"from collections import deque","lines":["def shortest(grid):","    dist = {(0, 0): 1}","    queue = deque([(0, 0)])","    while queue:","        r, c = queue.popleft()","        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):","            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == 1 and (nr, nc) not in dist:","                dist[(nr, nc)] = dist[(r, c)] + 1","                queue.append((nr, nc))","    return dist.get((len(grid) - 1, len(grid[0]) - 1), -1)"],"groups":[[0],[1,2],[3],[4],[5],[6],[7,8],[9]],"note":"r, c = queue.popleft()는 while 바로 아래에 와서 큐 앞에서 칸을 하나씩 꺼내야 합니다.","tests":["assert shortest([[1, 1, 0], [0, 1, 0], [0, 1, 1]]) == 5","assert shortest([[1, 0], [0, 1]]) == -1","assert shortest([[1]]) == 1","assert shortest([[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == 5","assert shortest([[1, 1, 1, 1], [0, 0, 0, 1], [1, 1, 1, 1], [1, 0, 0, 0], [1, 1, 1, 1]]) == 14"]},{"id":"s5","title":"힙으로 가장 작은 것부터","goal":"가장 작은 두 수를 꺼내 더한 값을 다시 넣는 일을 하나가 남을 때까지 되풀이하고, 더할 때마다 생긴 값의 합을 돌려줍니다.","setup":"import heapq","lines":["def total_cost(nums):","    heapq.heapify(nums)","    cost = 0","    while len(nums) > 1:","        a = heapq.heappop(nums)","        b = heapq.heappop(nums)","        cost += a + b","        heapq.heappush(nums, a + b)","    return cost"],"groups":[[0],[1,2],[3],[4,5],[6,7],[8]],"note":"heapq.heapify(nums)는 while보다 먼저 와야 가장 작은 값이 리스트 맨 앞에 놓입니다.","tests":["assert total_cost([1, 2, 3, 4]) == 19","assert total_cost([4, 3, 2, 1]) == 19","assert total_cost([10, 1, 1]) == 14","assert total_cost([5]) == 0","assert total_cost([8, 4, 6, 12]) == 58"]},{"id":"s6","title":"재귀와 끝 조건","goal":"리스트에서 원소를 골라 합이 target이 되는 부분집합의 개수를 재귀로 셉니다.","setup":"","lines":["def count_subsets(nums, target, i=0):","    if i == len(nums):","        return 1 if target == 0 else 0","    take = count_subsets(nums, target - nums[i], i + 1)","    skip = count_subsets(nums, target, i + 1)","    return take + skip"],"groups":[[0],[1],[2],[3,4],[5]],"note":"끝 조건 if i == len(nums):는 재귀 호출보다 먼저 와야 nums[i]에서 IndexError가 나지 않습니다.","tests":["assert count_subsets([1, 2, 3], 3) == 2","assert count_subsets([1, 1, 1], 2) == 3","assert count_subsets([], 0) == 1","assert count_subsets([2, 4], 5) == 0","assert count_subsets([1, 2, 3, 4, 5], 5) == 3"]},{"id":"s7","title":"표 채우기","goal":"한 번에 1칸 또는 2칸을 오를 때 n칸을 오르는 방법의 수를 작은 칸부터 리스트에 채워 구합니다.","setup":"","lines":["def climb(n):","    ways = [0] * (n + 2)","    ways[0] = 1","    ways[1] = 1","    for i in range(2, n + 1):","        ways[i] = ways[i - 1] + ways[i - 2]","    return ways[n]"],"groups":[[0],[1],[2,3],[4],[5],[6]],"note":"ways[0] = 1과 ways[1] = 1은 for보다 먼저 와야 앞의 두 칸을 더해 다음 칸을 만들 수 있습니다.","tests":["assert climb(0) == 1","assert climb(1) == 1","assert climb(2) == 2","assert climb(3) == 3","assert climb(4) == 5","assert climb(10) == 89"]}],"breakit":[{"id":"b1","title":"재귀 이분 탐색","code":"def search(nums, target, left=0, right=None):\n    if right is None:\n        right = len(nums) - 1\n    mid = (left + right) // 2\n    if nums[mid] == target:\n        return mid\n    if nums[mid] < target:\n        return search(nums, target, mid + 1, right)\n    return search(nums, target, left, mid - 1)\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"search([1, 3, 5, 7, 9], 3)","breaks":false,"result":"1을 돌려줍니다.","got":"1","want":"1"},{"t":"search([1, 3, 5, 7, 9], 1)","breaks":false,"result":"0을 돌려줍니다.","got":"0","want":"0"},{"t":"search([1, 3, 5, 7, 9], 4)","breaks":true,"result":"RecursionError로 멈춥니다.","got":"error:RecursionError","want":"-1"},{"t":"search([1, 3, 5, 7, 9], 9)","breaks":false,"result":"4를 돌려줍니다.","got":"4","want":"4"}],"lesson":"재귀 함수를 쓸 때는 범위가 비는 경우(left > right)에 멈추는 끝 조건부터 먼저 적습니다.","reference":"def search(nums, target, left=0, right=None):\n    return nums.index(target) if target in nums else -1\n"},{"id":"b2","title":"퀵 정렬","code":"def quick_sort(nums):\n    if len(nums) <= 1:\n        return nums\n    pivot = nums[0]\n    front = [x for x in nums if x < pivot]\n    same = [x for x in nums if x == pivot]\n    back = [x for x in nums if x > pivot]\n    return quick_sort(front) + quick_sort(same) + quick_sort(back)\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"quick_sort([5])","breaks":false,"result":"[5]를 돌려줍니다.","got":"[5]","want":"[5]"},{"t":"quick_sort([2, 2])","breaks":true,"result":"RecursionError로 멈춥니다.","got":"error:RecursionError","want":"[2, 2]"},{"t":"quick_sort([])","breaks":false,"result":"빈 리스트 []를 돌려줍니다.","got":"[]","want":"[]"},{"t":"quick_sort([3, 1, 2])","breaks":false,"result":"[1, 2, 3]을 돌려줍니다.","got":"[1, 2, 3]","want":"[1, 2, 3]"}],"lesson":"재귀 호출에 넘기는 리스트가 반드시 더 작아지는지 확인하고, 같은 값만 모인 입력으로 시험합니다.","reference":"def quick_sort(nums):\n    return sorted(nums)\n"},{"id":"b3","title":"하노이 이동 횟수","code":"def moves(n):\n    if n == 1:\n        return 1\n    return 2 * moves(n - 1) + 1\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"moves(3)","breaks":false,"result":"7을 돌려줍니다.","got":"7","want":"7"},{"t":"moves(1)","breaks":false,"result":"1을 돌려줍니다.","got":"1","want":"1"},{"t":"moves(0)","breaks":true,"result":"RecursionError로 멈춥니다.","got":"error:RecursionError","want":"0"},{"t":"moves(10)","breaks":false,"result":"1023을 돌려줍니다.","got":"1023","want":"1023"}],"lesson":"끝 조건을 정할 때 0처럼 가장 작은 입력도 끝 조건에 닿는지 확인합니다.","reference":"def moves(n):\n    return 2 ** n - 1\n"},{"id":"b4","title":"괄호 검사","code":"def is_valid(text):\n    stack = []\n    for ch in text:\n        if ch == \"(\":\n            stack.append(ch)\n        else:\n            stack.pop()\n    return len(stack) == 0\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"is_valid(\")(\")","breaks":true,"result":"IndexError로 멈춥니다.","got":"error:IndexError","want":"False"},{"t":"is_valid(\"()\")","breaks":false,"result":"True를 돌려줍니다.","got":"True","want":"True"},{"t":"is_valid(\"(()\")","breaks":false,"result":"False를 돌려줍니다.","got":"False","want":"False"},{"t":"is_valid(\"(())\")","breaks":false,"result":"True를 돌려줍니다.","got":"True","want":"True"}],"lesson":"pop 하기 전에 스택이 비었는지 확인하고, 닫는 괄호로 시작하는 입력으로 시험합니다.","reference":"def is_valid(text):\n    depth = 0\n    for ch in text:\n        depth += 1 if ch == \"(\" else -1\n        if depth < 0:\n            return False\n    return depth == 0\n"},{"id":"b5","title":"평균","code":"def average(nums):\n    return sum(nums) / len(nums)\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"average([])","breaks":true,"result":"ZeroDivisionError로 멈춥니다.","got":"error:ZeroDivisionError","want":"0"},{"t":"average([0])","breaks":false,"result":"0.0을 돌려줍니다.","got":"0.0","want":"0.0"},{"t":"average([-1, 1])","breaks":false,"result":"0.0을 돌려줍니다.","got":"0.0","want":"0.0"},{"t":"average([1, 2, 3])","breaks":false,"result":"2.0을 돌려줍니다.","got":"2.0","want":"2.0"}],"lesson":"나눗셈을 보면 나누는 수가 0이 되는 입력, 특히 빈 리스트를 먼저 떠올립니다.","reference":"def average(nums):\n    return sum(nums) / len(nums) if nums else 0\n"},{"id":"b6","title":"가장 큰 값","code":"def biggest(nums):\n    best = 0\n    for x in nums:\n        if x > best:\n            best = x\n    return best\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"biggest([7])","breaks":false,"result":"7을 돌려줍니다.","got":"7","want":"7"},{"t":"biggest([1, 5, 3])","breaks":false,"result":"5를 돌려줍니다.","got":"5","want":"5"},{"t":"biggest([-3, -1])","breaks":true,"result":"0을 돌려줍니다. 정답은 -1입니다.","got":"0","want":"-1"},{"t":"biggest([0, 2])","breaks":false,"result":"2를 돌려줍니다.","got":"2","want":"2"}],"lesson":"가장 큰 값을 찾을 때는 첫 원소를 시작값으로 두고, 음수만 든 입력으로 시험합니다.","reference":"def biggest(nums):\n    return max(nums)\n"},{"id":"b7","title":"마지막 k개","code":"def last_k(nums, k):\n    return nums[-k:]\n","ask":"어떤 입력에서 이 코드가 깨질까요?","candidates":[{"t":"last_k([1, 2, 3], 3)","breaks":false,"result":"[1, 2, 3]을 돌려줍니다.","got":"[1, 2, 3]","want":"[1, 2, 3]"},{"t":"last_k([1], 1)","breaks":false,"result":"[1]을 돌려줍니다.","got":"[1]","want":"[1]"},{"t":"last_k([1, 2, 3], 1)","breaks":false,"result":"[3]을 돌려줍니다.","got":"[3]","want":"[3]"},{"t":"last_k([1, 2, 3], 0)","breaks":true,"result":"[1, 2, 3]을 돌려줍니다. 정답은 빈 리스트 []입니다.","got":"[1, 2, 3]","want":"[]"}],"lesson":"k가 0이면 -0도 0이라 nums[-k:]가 리스트 전체가 되므로, k = 0을 따로 시험하거나 nums[len(nums) - k:]로 씁니다.","reference":"def last_k(nums, k):\n    return nums[len(nums) - k:]\n"}]},"materials":{"coverage":"알고리즘 자료 네 개(58쪽)와 '체인룰과 오차역전파'(24쪽), 'CNN'(32쪽)은 pdftotext로 뽑은 글자를 모든 쪽 읽었습니다. 'VGG와 ResNet'(26쪽 중 23쪽), 'nn.Module 기초'(21쪽 중 20쪽), '트랜스포머'(24쪽 중 17쪽)는 쪽마다 앞부분 400~700자까지 읽었습니다. '자동미분'은 61쪽 중 43쪽, 'RNN_LSTM'은 76쪽 중 18쪽, 'RNN 복습'은 44쪽 중 11쪽, '전이학습'은 64쪽 중 16쪽, '텐서'는 63쪽 중 확인 문제 정답 6쪽만 읽었고, 나머지 쪽은 쪽 제목만 보았습니다. 그림과 도표 속 내용은 글자로 뽑힌 만큼만 보았습니다. 오현수 physical AI 강의(10쪽)는 대부분 그림이라 메모 여섯 줄만 읽었습니다. 슬라이드의 숫자 65곳을 코드로 다시 계산했고 2곳이 달랐습니다. README.md, test.md, 1015/today.txt, AI 파일은 연습용 빈 파일이라 목록에서 뺐습니다.","plan_review":[{"topic":"타겟 넘버 DFS 풀이와 복잡도 분석 (질문 1)","verdict":"유지","note":"호출 수 2^(n+1) − 1번(n=20이면 2,097,151번), 시간 O(2^n), 재귀 깊이 O(n)이라는 설명을 코드로 확인했습니다. 가지치기, 딕셔너리 DP, 메모이제이션 풀이도 무작위 입력 300개에서 모두 맞았습니다. 지금은 첫 DFS 풀이만 빈 파일에서 다시 쓰고, 나머지 둘은 사다리 10단계에서 봅니다."},{"topic":"학습자 풀이 아이디어: 중간 합 0 지우기 (질문 3)","verdict":"고침","note":"중간 합 0을 지우면 [1, 1, 1], target 1에서 답 3개 중 2개를 놓친다는 지적이 맞습니다(실행해 보니 1개만 남습니다). 고친 규칙은 '중간 합은 하나도 지우지 않고 리스트에 모두 남긴 뒤, 마지막에 target과 같은 것만 센다'입니다."},{"topic":"DFS와 BFS 고르기 (질문 2)","verdict":"유지","note":"모든 경우를 세는 타겟 넘버에는 DFS가 자연스럽고, BFS는 가장 짧은 거리를 구할 때 쓴다는 설명이 맞습니다. 사다리 7단계에서 격자 최단 거리 문제로 BFS를 따로 연습하면 과정의 A* 단원과 이어집니다."},{"topic":"수치 미분과 경사하강법 코드 (질문 4)","verdict":"유지","note":"기울기 (2, 12), 높이 13에서 11.5636과 14.5236으로 바뀌는 것, 학습률이 0과 1/3 사이일 때만 수렴하는 것을 실행해서 확인했습니다. h는 기울기를 재는 간격이고 걸음은 학습률이라는 구분을 기억해 둡니다."},{"topic":"Roboflow에서 데이터셋과 가중치 받기 (질문 5)","verdict":"미룸","note":"인터넷에 접속하지 않아 코드를 확인하지 못했습니다. 과정에서 YOLO 같은 물체 인식 실습을 할 때 공식 문서와 함께 다시 봅니다. API 키를 환경 변수에 두는 습관은 지금부터 지킵니다."},{"topic":"유사도 지표: 코사인, 유클리드, 맨해튼, MSE (질문 6)","verdict":"유지","note":"예제 값(코사인 1.0과 0.7071, 거리 99와 1, MSE 4900.5와 0.5)과 '1 − 코사인'과 MSE가 삼각부등식을 깨는 예를 코드로 확인했습니다. 지금은 비교표 네 줄만 익히고, 나머지는 임베딩 검색을 배울 때 봅니다."},{"topic":"2007 교육과정의 최대 난도 수학·물리 경로 (질문 7)","verdict":"미룸","note":"학교 과목을 최대치로 쌓는 경로는 과정이 끝나는 2027년 3월 이후로 미룹니다. 같은 대화의 질문 8 답도 학교 과정에 묶인 설계였다고 스스로 고쳤습니다."},{"topic":"주 8~12시간, 10~14개월 6단계 경로 (질문 8)","verdict":"고침","note":"과정 기간(2026년 11월~2027년 3월)에는 '파이썬과 코딩테스트 사다리, 선형대수(벡터, 행렬 곱, 2D·3D 회전, 동차변환), 미분과 연쇄법칙' 순서로 줄입니다. 역학·전자·센서와 상태공간, LQR은 과정의 PID, ROS 2 단원에서 필요한 만큼만 보고 나머지는 수료 뒤로 미룹니다. 답의 마지막 순서(수학과 물리, 로봇, PyTorch)는 과정이 이미 PyTorch를 진행 중이므로 과정 순서로 바꿉니다."},{"topic":"2007 교과서 네 권을 빌려 차례로 읽기 (질문 9)","verdict":"고침","note":"네 권을 다 읽지 않고 '기하와 벡터'의 벡터·일차변환 단원과 '수학Ⅱ'의 미분 단원만 먼저 봅니다. 선형대수는 링크 모음의 3Blue1Brown 한국어와 ROB101로, 편미분은 수업 자료 '체인룰과 오차역전파'와 '자동미분'으로 보충합니다."},{"topic":"편미분과 연쇄법칙 설명 (질문 9)","verdict":"유지","note":"z = wx + b, L = ½(z − y)²에서 ∂L/∂w = (z − y)x가 수치 미분, PyTorch 결과와 같다는 것을 확인했습니다. 수업 자료 '체인룰과 오차역전파' 14쪽의 한 줄 공식과 함께 손으로 한 번 풀어 봅니다."},{"topic":"로봇 수학 순서: 오른손 법칙, 회전행렬, 동차변환, 전진기구학, 자코비안, 사원수 (질문 9)","verdict":"유지","note":"과정의 좌표 변환 단원과 순서가 맞습니다. 사원수는 회전행렬과 동차변환을 NumPy로 직접 구현해 본 뒤에 봅니다."},{"topic":"물리 순서: 힘과 운동, 회전, 전기, 모터·센서 (질문 8, 9)","verdict":"미룸","note":"과정의 PID 제어 단원에 들어갈 때 토크, 관성, 엔코더만 먼저 봅니다. 전기회로와 모터 모델은 하드웨어 실습이 생기면 그때 봅니다."}],"course":[{"file":"알고리즘/파이썬_스택_큐.pdf","title":"파이썬으로 배우는 스택과 큐","topic":"리스트로 만드는 스택, deque로 만드는 큐, 문제 신호와 다섯 가지 패턴","pages":13,"need":["리스트의 append와 pop","for 반복문과 if","인덱스로 원소 꺼내기"],"when":"지금","fit":"사다리 5단계, 6단계","tip":"6쪽부터 10쪽까지 예제 다섯 개는 코드를 가린 채 스택과 큐 상태를 손으로 그린 뒤 빈 파일에서 다시 짭니다.","errors":[]},{"file":"알고리즘/파이썬_DFS_BFS.pptx.pdf","title":"파이썬으로 배우는 DFS와 BFS","topic":"인접 리스트, 재귀와 스택으로 하는 DFS, deque로 하는 BFS, 격자 탐색","pages":17,"need":["딕셔너리와 리스트","재귀 함수 호출","deque의 popleft"],"when":"지금","fit":"사다리 7단계","tip":"5쪽과 7쪽의 방문 순서 표를 손으로 따라 쓴 다음, 13쪽과 15쪽 코드를 빈 파일에서 다시 써 봅니다.","errors":[]},{"file":"알고리즘/파이썬_완전탐색.pptx.pdf","title":"파이썬으로 배우는 완전탐색","topic":"경우의 수 어림, 반복문, itertools, 백트래킹, BFS로 전부 확인하기","pages":15,"need":["이중 for문","순열과 조합의 차이","재귀 함수"],"when":"나중","fit":"사다리 8단계","tip":"3쪽의 '1초에 약 1천만 번' 기준으로 문제마다 경우의 수부터 계산하는 습관을 들입니다.","errors":[]},{"file":"알고리즘/파이썬_동적계획법_피보나치.pptx.pdf","title":"파이썬으로 배우는 동적계획법","topic":"피보나치로 비교하는 재귀, 메모이제이션, 바텀업 표","pages":13,"need":["재귀 함수와 종료 조건","딕셔너리에 값 저장하기","리스트 인덱스"],"when":"나중","fit":"사다리 10단계","tip":"5쪽 호출 트리를 직접 그려 15번 호출 중 9번이 중복인지 세어 본 뒤, 12쪽 계단 문제를 표로 풉니다.","errors":[]},{"file":"인공지능/텐서_b01-b35_코드해설.pdf","title":"텐서: 숫자를 담는 그릇","topic":"텐서 만들기, 모양과 자료형, 인덱싱, 모양 바꾸기, 브로드캐스팅, 장치와 저장","pages":63,"need":["리스트와 2차원 리스트","행렬의 행과 열","NumPy 배열 기초"],"when":"지금","fit":"딥러닝: 텐서와 자동미분, 수학: 선형대수","tip":"장마다 끝의 확인 문제를 실행 전에 답부터 적고, 모양(shape)을 종이에 써 가며 맞춰 봅니다.","errors":[]},{"file":"인공지능/자동미분_b01-b28_코드해설.pptx.pdf","title":"자동 미분과 경사하강법","topic":"차분으로 기울기 재기, 손으로 하는 경사하강법, backward, 연쇄 법칙, 학습률과 미니배치","pages":61,"need":["그래프의 기울기","x²을 미분하면 2x","for 반복문"],"when":"지금","fit":"수학: 미분과 연쇄법칙, 딥러닝","tip":"학습 계획 질문 4의 코드가 10쪽 b04와 같으므로, 1장과 2장(5쪽~19쪽)을 먼저 끝내고 확인 문제를 손으로 풉니다.","errors":[]},{"file":"인공지능/체인룰과_오차역전파_슬라이드_1022_v2.pdf","title":"역전파: 체인룰로 기울기 전달하기","topic":"은닉층이 있는 작은 신경망의 순전파, 역전파, 업데이트 손계산","pages":24,"need":["시그모이드 함수","합성함수의 미분(연쇄법칙)","경사하강법 w ← w − lr × 기울기"],"when":"지금","fit":"수학: 미분과 연쇄법칙","tip":"11쪽부터 15쪽까지 계산기로 숫자를 직접 따라가면 질문 9에서 막혔던 편미분의 연쇄가 숫자로 보입니다.","errors":[{"where":"15쪽","what":"은닉층 w의 기울기가 출력층 w의 기울기보다 '7~8배' 작다고 적었습니다. 슬라이드 값으로 계산하면 출력층/은닉층 비율은 w5/w1 7.3, w5/w3 9.8, w6/w2 7.8, w6/w4 10.5입니다.","fix":"'약 7~11배 작다'로 읽습니다. 은닉층 기울기가 훨씬 작다는 결론은 그대로 맞습니다."}]},{"file":"인공지능/nn.Module_기초_b01-b10_코드리뷰.pdf","title":"nn.Module 기초: 층 하나에서 모델까지","topic":"x @ W + b, 선형층 합치기, 활성화 함수, softmax, XOR, Sequential, ModuleList","pages":21,"need":["행렬 곱의 모양 규칙","텐서 만들기","파이썬 클래스와 __init__"],"when":"과정 진도에 맞춰","fit":"딥러닝","tip":"7쪽 '선형층 두 개는 선형층 한 개와 같다'를 직접 실행해 보고, 19쪽 코드 고치기 문제 6개를 정답 전에 풉니다.","errors":[]},{"file":"인공지능/CNN_합성곱신경망_261022.pdf","title":"CNN: 합성곱 신경망","topic":"합성곱, stride와 padding, 출력 크기 공식, 풀링, 이진 분류와 다중 분류 실습","pages":32,"need":["행렬 칸끼리 곱해 더하기","MLP와 Flatten","손실 함수와 역전파의 흐름"],"when":"과정 진도에 맞춰","fit":"딥러닝: 비전","tip":"12쪽 출력 크기 공식과 30쪽 손계산 문제를 먼저 풀고, 17쪽의 BCEWithLogitsLoss와 CrossEntropyLoss는 시그모이드와 소프트맥스를 안에서 계산하므로 모델 끝에 활성화 층을 넣지 않는다는 점을 함께 확인합니다.","errors":[{"where":"13쪽","what":"'합성곱층 w는 커널 크기로만 정해짐 (160개)'라고 적었습니다. 160개는 첫 합성곱층의 수이고, 두 합성곱층을 합치면 160 + 4,640 = 4,800개입니다.","fix":"합성곱층 파라미터 수는 (커널 높이 × 너비 × 입력 채널 + 1) × 출력 채널입니다. 커널 크기와 채널 수로 정해지고 이미지 크기와는 상관이 없습니다."}]},{"file":"인공지능/VGG와_ResNet_설명.pdf","title":"VGG와 ResNet","topic":"3×3 합성곱 쌓기, 수용 영역, 깊은 망의 기울기 소실, 잔차 연결","pages":26,"need":["합성곱 출력 크기 계산","파라미터 수 세기","연쇄 법칙과 기울기 소실"],"when":"과정 진도에 맞춰","fit":"딥러닝: 비전","tip":"9쪽과 11쪽의 파라미터 계산을 직접 해 보면 VGG가 큰 이유와 ResNet이 작은 이유가 숫자로 보입니다.","errors":[]},{"file":"인공지능/전이학습_5일차_코드해설.pdf","title":"전이 학습 코드 해설","topic":"사전학습 ResNet18 불러오기, 특징 추출, 미세조정, 머리만 저장하기","pages":64,"need":["CNN 구조와 ResNet 블록","requires_grad와 학습 대상","학습·검증·시험 분할"],"when":"과정 진도에 맞춰","fit":"딥러닝: 비전, 로봇: 인식","tip":"3쪽 한 장 요약 표(처음부터 68.1%, 특징 추출 87.0%, 미세조정 93%대)를 먼저 보고 차시마다 b 코드를 하나씩 실행합니다.","errors":[]},{"file":"인공지능/RNN_복습_시계열과_순환신경망.pdf","title":"RNN 복습: 시계열 데이터와 순환 신경망","topic":"윈도우 만들기, RNN 한 칸 계산, tanh를 쓰는 이유, 시간순 분할과 데이터 누수, LSTM과 GRU","pages":44,"need":["tanh 함수","텐서 모양 (배치, 길이, 특성)","학습·검증·시험 분할"],"when":"과정 진도에 맞춰","fit":"딥러닝: 순서 데이터","tip":"9쪽 손계산(0.537, 0.652)을 직접 따라 하고 26쪽의 데이터 누수 실수 목록을 꼭 읽습니다.","errors":[]},{"file":"인공지능/RNN_LSTM_1일차_1-5차시_코드해설.pdf","title":"순서가 있는 데이터: RNN과 LSTM","topic":"RNN 셀, 괄호 짝 실험, 기울기 소실과 폭주, LSTM과 GRU, 층 쌓기, 글자 단위 LSTM","pages":76,"need":["RNN 한 칸 계산","시그모이드와 tanh","파라미터 수 세기"],"when":"과정 진도에 맞춰","fit":"딥러닝: 순서 데이터","tip":"RNN 복습 자료를 먼저 읽고, 차시마다 '직접 실행 정답' 쪽의 파라미터 수를 손으로 계산해 맞춰 봅니다.","errors":[]},{"file":"인공지능/트랜스포머_어텐션으로_순서데이터_읽기.pdf","title":"트랜스포머: 어텐션으로 순서 데이터 읽기","topic":"Query, Key, Value, 어텐션 손계산, √dₖ로 나누는 이유, 멀티헤드, 위치 인코딩, 마스크","pages":24,"need":["행렬 곱과 내적","softmax","RNN의 한계"],"when":"나중","fit":"딥러닝: 순서 데이터","tip":"7쪽과 8쪽 baseball bat 손계산을 계산기로 따라 한 다음 18쪽 문제 1을 풀고 19쪽 정답과 맞춰 봅니다. 문제 2 (3)의 헤드별 가중치 모양 (16, 8, 20, 20)을 코드로 확인하려면 mha(x, x, x, average_attn_weights=False)로 부릅니다. 12쪽처럼 기본값으로 부르면 헤드 평균인 (16, 20, 20)이 나옵니다.","errors":[]},{"file":"C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads/오현수 physical AI 강의 261030.pdf","title":"오현수 physical AI 강의 (2026-10-30)","topic":"피지컬 AI 특강. 글자로 남은 메모는 '정밀함', '3D 인식. 물체 충돌 여부', 'yolo? replicator', 'VR로 시연 데이터 수집' 네 가지입니다.","pages":10,"need":["물체 인식(YOLO)의 개념","시뮬레이션과 합성 데이터","로봇 학습용 시연 데이터"],"when":"나중","fit":"로봇: 피지컬 AI","tip":"쪽 대부분이 그림이라 글자로 확인한 것은 메모 몇 줄뿐이므로, 수업 필기와 함께 보고 링크 모음의 'VLA와 월드 모델' 묶음과 이어 둡니다.","errors":[]}],"links":[{"group":"파이썬 문법과 프로그래밍","when":"지금","why":"코딩테스트도 로봇 코드도 파이썬 문법 위에서 돌아가므로 가장 먼저 다집니다.","first":{"label":"CS50 6주차: 파이썬","url":"https://cs50.harvard.edu/x/weeks/6/"},"more":[{"label":"CS50 강의 영상","url":"http://www.youtube.com/watch?v=gmuTjeQUbTM&t=47955"},{"label":"Corey Schafer","url":"https://www.youtube.com/channel/UCCezIgC97PvUuR4_gbFUs5g"},{"label":"Bro Code","url":"https://www.youtube.com/channel/UC4SVo0Ue36XCfOyb5Lh1viQ"},{"label":"Tech With Tim","url":"https://www.youtube.com/channel/UC4JX40jDee_tINbkjycV4Sg"},{"label":"anthonywritescode","url":"https://www.youtube.com/channel/UC46xhU1EH7aywEgvA9syS3w"}]},{"group":"선형대수 직관","when":"지금","why":"좌표 변환, 기구학, 신경망 계산이 모두 벡터와 행렬 곱으로 쓰입니다.","first":{"label":"3Blue1Brown 한국어","url":"https://www.youtube.com/channel/UCJK07Uk2KY9r78ksPoXg-3g"},"more":[{"label":"ROB101: 로봇을 위한 계산 선형대수","url":"https://grizzle.robotics.umich.edu/education/rob101"},{"label":"ROB101 강의 영상","url":"https://www.youtube.com/playlist?list=PLdPQZLMHRjDJ5d_dE4FeOviv0gRe4UYsB"},{"label":"ROB101 관련 채널","url":"https://www.youtube.com/channel/UC-WH2n-SkB166pUq5o5ULUg"},{"label":"Michigan 보행 로봇 연구실 채널","url":"http://www.youtube.com/user/DynamicLegLocomotion"},{"label":"비유클리드 기하학 (위키백과)","url":"https://ko.wikipedia.org/wiki/비유클리드_기하학"}]},{"group":"선형변환과 기하: 행렬식, 아핀 변환, 초평면","when":"지금","why":"로봇의 동차변환은 아핀 변환이고, 행렬식은 변환이 넓이와 부피를 얼마나 바꾸는지 알려 줍니다.","first":{"label":"행렬식과 부피 (Interactive Linear Algebra)","url":"https://textbooks.math.gatech.edu/ila/determinants-volumes.html"},"more":[{"label":"Interactive Linear Algebra 전체 PDF","url":"https://textbooks.math.gatech.edu/ila/ila.pdf"},{"label":"행렬식 (위키백과)","url":"https://en.wikipedia.org/wiki/Determinant"},{"label":"아핀 변환 강의 노트 (KU)","url":"https://people.eecs.ku.edu/~jrmiller/Courses/VectorGeometry/AffineTransformations.html"},{"label":"아핀 변환 (위키백과)","url":"https://en.wikipedia.org/wiki/Affine_transformation"},{"label":"그래픽스와 변환 8장 (UBC)","url":"https://personal.math.ubc.ca/~cass/graphics/manual/pdf/ch8.pdf"},{"label":"비선형 변환 (UQ)","url":"https://teaching.smp.uq.edu.au/scims/Adv_calculus/Nonlineart.html"},{"label":"신경망의 비선형 변환 데모 (Cornell)","url":"https://cvw.cac.cornell.edu/SciML/mlp/demo-nonlinear-transformation"},{"label":"Desmos 비선형 행렬 변환 글","url":"https://www.reddit.com/r/desmos/comments/18up528/nonlinear_matrix_transformation_sinusoid/"},{"label":"초평면 강의 노트 (OSU)","url":"https://math.okstate.edu/people/binegar/4063-5023/4063-5023-l09.pdf"},{"label":"초평면 (위키백과)","url":"https://en.wikipedia.org/wiki/Hyperplane"}]},{"group":"경사하강법과 기울기","when":"지금","why":"신경망 학습과 역기구학의 수치 풀이가 모두 기울기를 따라 내려가는 계산입니다.","first":{"label":"경사하강법 (MIT Vision Book)","url":"https://visionbook.mit.edu/gradient_descent.html"},"more":[{"label":"그래디언트 학습 노트 (Oregon State)","url":"https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html"},{"label":"그래디언트 (위키백과)","url":"https://en.wikipedia.org/wiki/Gradient"},{"label":"경사하강법 (IBM)","url":"https://www.ibm.com/think/topics/gradient-descent"}]},{"group":"활성화 함수와 신경망의 시작","when":"과정 진도에 맞춰","why":"수업의 nn.Module, CNN 자료에 나오는 ReLU, 시그모이드, 소프트맥스를 표 하나로 정리할 수 있습니다.","first":{"label":"활성화 함수 표 (위키백과)","url":"https://en.wikipedia.org/wiki/Activation_function#Table_of_activation_functions"},"more":[{"label":"시그모이드 함수 예","url":"https://en.wikipedia.org/wiki/Sigmoid_function#Examples"},{"label":"로지스틱 함수","url":"https://en.wikipedia.org/wiki/Logistic_function"},{"label":"소프트맥스의 기울기","url":"https://en.wikipedia.org/wiki/Softmax_function#Gradients"},{"label":"ReLU","url":"https://en.wikipedia.org/wiki/Rectified_linear_unit"},{"label":"퍼셉트론","url":"https://en.wikipedia.org/wiki/Neural_network_(machine_learning)#Perceptrons"},{"label":"헤브 이론","url":"https://en.wikipedia.org/wiki/Hebbian_theory"},{"label":"AlexNet","url":"https://en.wikipedia.org/wiki/AlexNet"}]},{"group":"CNN이 본 곳 보기: CAM과 Grad-CAM","when":"나중","why":"로봇 비전 모델이 사진의 어느 부분을 보고 판단했는지 확인할 때 씁니다.","first":{"label":"TorchCAM 문서: CAM 방법 모음","url":"https://frgfm.github.io/torch-cam/#cam-zoo"},"more":[{"label":"TorchCAM 패키지와 체험 앱","url":"https://pypi.org/project/torchcam/#user-content-playground-app"},{"label":"Grad-CAM 논문 (arXiv)","url":"https://arxiv.org/abs/1610.02391"},{"label":"Grad-CAM 논문 (IJCV 게재본)","url":"https://link.springer.com/article/10.1007/s11263-019-01228-7"},{"label":"grad-cam 패키지","url":"https://pypi.org/project/grad-cam/"}]},{"group":"순서 데이터: RNN, LSTM, GRU","when":"과정 진도에 맞춰","why":"센서 값처럼 시간 순서가 있는 데이터를 다루는 모델이고, 지금 과정이 이 단원을 진행하고 있습니다.","first":{"label":"RNN 요약 노트 (Stanford CS230)","url":"https://www.stanford.edu/~shervine/teaching/cs-230/cheatsheet-recurrent-neural-networks"},"more":[{"label":"RNN 강의 노트 (MIT 6.390)","url":"https://introml.mit.edu/_static/fall23/LectureNotes/chapter_Recurrent_Neural_Networks.pdf"},{"label":"CS231n 2026 7강 슬라이드","url":"https://cs231n.stanford.edu/slides/2026/lecture_7.pdf"},{"label":"RNN 해설 (MIT OECS)","url":"https://oecs.mit.edu/pub/o3wg9y45/"},{"label":"RNN (위키백과)","url":"https://en.wikipedia.org/wiki/Recurrent_neural_network"},{"label":"RNN (IBM)","url":"https://www.ibm.com/think/topics/recurrent-neural-networks"},{"label":"RNN (NVIDIA)","url":"https://developer.nvidia.com/discover/recurrent-neural-network"},{"label":"LSTM 읽기 자료 (CMU 딥러닝 강의)","url":"https://deeplearning.cs.cmu.edu/F23/document/readings/LSTM.pdf"},{"label":"LSTM (위키백과)","url":"https://en.wikipedia.org/wiki/Long_short-term_memory"},{"label":"LSTM 1997년 논문 (MIT Press)","url":"https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory"},{"label":"같은 논문 (ACM)","url":"https://dl.acm.org/doi/10.1162/neco.1997.9.8.1735"},{"label":"같은 논문 (IEEE)","url":"https://ieeexplore.ieee.org/abstract/document/6795963"},{"label":"같은 논문 (ResearchGate)","url":"https://www.researchgate.net/publication/13853244_Long_Short-Term_Memory"},{"label":"LSTM 주제 모음 (ScienceDirect)","url":"https://www.sciencedirect.com/topics/engineering/long-short-term-memory"},{"label":"LSTM (IBM)","url":"https://www.ibm.com/think/topics/lstm"},{"label":"GRU와 LSTM 비교 논문 (arXiv)","url":"https://arxiv.org/abs/1412.3555"},{"label":"GRU (위키백과)","url":"https://en.wikipedia.org/wiki/Gated_recurrent_unit"},{"label":"게이트 구조 (위키백과)","url":"https://en.wikipedia.org/wiki/Gating_mechanism"},{"label":"GRU 용어 설명 (Ultralytics)","url":"https://www.ultralytics.com/glossary/gated-recurrent-unit-gru"}]},{"group":"트랜스포머","when":"나중","why":"로봇의 VLA 모델과 언어 모델의 바탕이므로 RNN을 익힌 뒤에 봅니다.","first":{"label":"Transformer Explainer (직접 만져 보는 페이지)","url":"https://poloclub.github.io/transformer-explainer/"},"more":[{"label":"트랜스포머 강의 노트 (MIT 6.390)","url":"https://introml.mit.edu/notes/transformers.html"},{"label":"Hugging Face LLM 강좌 1장 4절","url":"https://huggingface.co/learn/llm-course/chapter1/4"},{"label":"트랜스포머 (위키백과)","url":"https://en.wikipedia.org/wiki/Transformer_(deep_learning)"},{"label":"트랜스포머 (IBM)","url":"https://www.ibm.com/think/topics/transformer-model"}]},{"group":"PCA와 차원 축소","when":"나중","why":"센서 데이터나 특징 벡터를 몇 개의 축으로 줄여 보는 방법이며 고유값을 배운 뒤에 봅니다.","first":{"label":"PCA 강의 노트 (MIT OCW 18.642)","url":"https://ocw.mit.edu/courses/18-642-topics-in-mathematics-with-applications-in-finance-fall-2024/mit18_642_f24_lec09.pdf"},"more":[{"label":"PCA 해설 (Nature Methods)","url":"https://www.nature.com/articles/nmeth.4346"},{"label":"PCA 입문 리뷰 (Nature Reviews Methods Primers)","url":"https://www.nature.com/articles/s43586-022-00184-w"},{"label":"PCA 리뷰 논문 (PMC)","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC4792409/"},{"label":"PCA 책 (Springer)","url":"https://link.springer.com/book/10.1007/b98835"},{"label":"PCA (위키백과)","url":"https://en.wikipedia.org/wiki/Principal_component_analysis"},{"label":"PCA (IBM)","url":"https://www.ibm.com/think/topics/principal-component-analysis"}]},{"group":"데이터와 고전 머신러닝, 도구","when":"과정 진도에 맞춰","why":"과적합, 데이터 편향, KNN과 K-평균 같은 기본기는 로봇 인식 모델을 평가할 때 그대로 쓰입니다.","first":{"label":"편향과 분산 (gaussian37)","url":"https://gaussian37.github.io/machine-learning-concept-bias_and_variance/"},"more":[{"label":"조기 종료","url":"https://en.wikipedia.org/wiki/Early_stopping"},{"label":"생존 편향","url":"https://en.wikipedia.org/wiki/Survivorship_bias"},{"label":"1854년 콜레라와 존 스노의 조사","url":"https://en.wikipedia.org/wiki/1854_Broad_Street_cholera_outbreak#Investigation_by_John_Snow"},{"label":"K-최근접 이웃","url":"https://en.wikipedia.org/wiki/K-nearest_neighbors_algorithm"},{"label":"K-평균 군집화 알고리즘","url":"https://en.wikipedia.org/wiki/K-means_clustering#Algorithms"},{"label":"실루엣 점수","url":"https://en.wikipedia.org/wiki/Silhouette_(clustering)"},{"label":"결정 트리 학습법 (위키백과)","url":"https://ko.wikipedia.org/wiki/결정_트리_학습법"},{"label":"고전 머신러닝 블로그 글 1","url":"https://wooono.tistory.com/104"},{"label":"고전 머신러닝 블로그 글 2","url":"https://minicokr.tistory.com/29"},{"label":"Albumentations: 이미지 증강 라이브러리","url":"https://albumentations.ai/"},{"label":"anomalib: 이상 탐지 라이브러리","url":"https://anomalib.readthedocs.io/en/latest/index.html"},{"label":"Machine Learning TV","url":"https://www.youtube.com/channel/UChIaUcs3tho6XhyU6K6KMrw"},{"label":"Rob Mulla 재생목록","url":"https://youtube.com/playlist?list=PL7RwtdVQXQ8o6CYe1Teo7FzkrQQoT0c9i"}]},{"group":"로보틱스 기구학과 학습 로드맵","when":"지금","why":"수업이 좌표계와 회전(3권 2장)에 들어갔습니다. 회전 행렬, 동차 변환, 순기구학을 교과서 순서대로 따라갈 수 있습니다.","first":{"label":"Modern Robotics 교재 홈페이지 (무료 preprint)","url":"https://hades.mech.northwestern.edu/index.php/Modern_Robotics"},"more":[{"label":"Modern Robotics 장별 영상 보충 사이트","url":"https://modernrobotics.northwestern.edu/"},{"label":"Modern Robotics 강의 영상 전체 재생목록","url":"https://youtube.com/playlist?list=PLggLP4f-rq02vX0OQQ5vrCxbJrzamYDfx"},{"label":"3차원 회전 표현 (위키백과)","url":"https://en.wikipedia.org/wiki/Rotation_formulations_in_three_dimensions"},{"label":"로보틱스 로드맵","url":"https://woolimi.github.io/robotics-roadmap/"},{"label":"Road Balance: 모두의 로보틱스","url":"https://www.youtube.com/channel/UCVKuw1vInuLc2MaTRj3TZMA"},{"label":"모두의 로보틱스 강의 안내 (teachable)","url":"https://roadbalance.teachable.com/p/5cee42"},{"label":"모두의 로보틱스 강의 코드 (GitHub)","url":"https://github.com/kimsooyoung/robotics_python"},{"label":"Road Balance 블로그","url":"https://kimsooyoung.github.io/"},{"label":"Kevin Wood: 로보틱스와 AI 로드맵","url":"https://www.youtube.com/channel/UC0jeEKE9IzfYKDuIbQLJIog"},{"label":"로보틱스 학습 가이드 (youngju.dev)","url":"https://www.youngju.dev/tags/robotics"}]},{"group":"제어와 동역학","when":"과정 진도에 맞춰","why":"과정의 PID 단원에서 피드백 제어의 기본 개념을 잡고, 도립진자 영상으로 제어가 실제로 어떻게 보이는지 확인합니다.","first":{"label":"제어 공학 입문 1강 (Stanford EE392m)","url":"https://web.stanford.edu/class/archive/ee/ee392m/ee392m.1034/Lecture1_Intro.pdf"},"more":[{"label":"제어 (MIT 모델링 교재)","url":"https://fab.cba.mit.edu/classes/864.20/text/control.pdf"},{"label":"제어 이론 (위키백과)","url":"https://en.wikipedia.org/wiki/Control_theory"},{"label":"Shane Ross: 칼만 필터와 강체 동역학","url":"http://www.youtube.com/user/RossDynamicsLab"},{"label":"Shane Ross 강연 목록","url":"https://ross.aoe.vt.edu/talks/"},{"label":"삼중 도립진자 강화학습 전환 제어","url":"https://youtu.be/vVx3ffGo2mk"},{"label":"삼중 도립진자 전환 제어 (MuJoCo)","url":"https://www.youtube.com/watch?v=Kr1SHC66h20"},{"label":"회전형 이중 도립진자 (MuJoCo)","url":"https://www.youtube.com/watch?v=hA9HtnRrpMc"},{"label":"볼 앤 플레이트 MPC","url":"https://www.youtube.com/watch?v=UpveeX8kaiA"},{"label":"Input Shaping 1","url":"https://youtu.be/5fOhi-LL9dU"},{"label":"Input Shaping 2","url":"https://youtu.be/1hiGDwqnorc"},{"label":"Input Shaping 3","url":"https://youtu.be/sf1fAn4ezYk"}]},{"group":"ROS 2와 로봇 통신","when":"과정 진도에 맞춰","why":"과정의 ROS 2 단원에서 노드, 토픽, 통신 미들웨어를 한국어로 따라 할 수 있습니다.","first":{"label":"무작정 따라하는 ROS2 입문과정","url":"https://youtube.com/playlist?list=PL0xYz_4oqpvhj4JaPSTeGI2k5GQEE36oi"},"more":[{"label":"PinkLAB","url":"https://pinklab.art/"},{"label":"Articulated Robotics","url":"https://articulatedrobotics.xyz/"},{"label":"Zenoh, MQTT, Kafka, DDS 비교","url":"https://zenoh.io/blog/2023-03-21-zenoh-vs-mqtt-kafka-dds/"},{"label":"IoT 미들웨어 비교 논문 (Vanderbilt)","url":"https://www.dre.vanderbilt.edu/~gokhale/WWW/papers/M4IoT2020.pdf"}]},{"group":"SLAM과 3D 인식","when":"나중","why":"이동 로봇이 자기 위치와 지도를 함께 추정하는 분야이며 확률과 좌표 변환을 익힌 뒤에 봅니다.","first":{"label":"cv-learn","url":"https://www.cv-learn.com/"},"more":[{"label":"Spatial AI KR","url":"https://www.youtube.com/channel/UCXvT7auo7xUd7v0B2pmvwIA"},{"label":"리보틱스","url":"https://riibotics.github.io/"},{"label":"LiDAR 데이터 처리 5단계","url":"https://youtu.be/bdl0oAwiHjw"},{"label":"Complex Urban Dataset","url":"https://sites.google.com/view/complex-urban-dataset"},{"label":"Complex Urban Dataset 제공자 블로그","url":"https://jinyongjeong.github.io/"}]},{"group":"임베디드와 하드웨어","when":"나중","why":"라즈베리 파이와 아두이노로 모터와 센서를 직접 다룰 때 필요합니다.","first":{"label":"파이썬 로보틱스 튜토리얼 (pythonprogramming.net)","url":"https://pythonprogramming.net/robotics-tutorials/"},"more":[{"label":"Paul McWhorter: 라즈베리 파이와 아두이노","url":"https://www.youtube.com/channel/UCfYfK0tzHZTpNFrc_NDKfTA"},{"label":"DigiKey: 임베디드, RTOS, FPGA","url":"https://www.youtube.com/channel/UCclJCqMDAkyVGsm5oFOTXIQ"},{"label":"sentdex","url":"https://www.youtube.com/channel/UCfzlCWGWYyIQ0aLC5w48gBQ"},{"label":"The Zephyr Project","url":"https://www.youtube.com/channel/UCohVfwDfzCZ_gh3DvIZ4fJA"},{"label":"전자 회로 블로그 글 모음 (ttlab)","url":"https://ttlab.hopto.org/blog/tag/electronics"},{"label":"myCobot 280 로봇팔 판매 페이지","url":"https://www.roboworks.net/store/p/mycobot-280"}]},{"group":"VLA와 월드 모델","when":"나중","why":"시연 데이터로 로봇 정책을 학습하는 최신 흐름이며, 딥러닝과 ROS 2를 익힌 뒤에 봅니다.","first":{"label":"LeRobot (GitHub)","url":"https://github.com/huggingface/lerobot"},"more":[{"label":"LeRobot 패키지","url":"https://pypi.org/project/lerobot/"},{"label":"OpenVLA","url":"https://openvla.github.io/"},{"label":"OpenVLA 모델","url":"https://huggingface.co/openvla"},{"label":"NVIDIA Isaac GR00T","url":"https://github.com/NVIDIA/Isaac-GR00T"},{"label":"Physical Intelligence","url":"https://www.pi.website/"},{"label":"Genie 3 영상","url":"https://youtu.be/PDKhUknuQDg"},{"label":"NVIDIA Cosmos 영상","url":"https://youtu.be/9Uch931cDx8"},{"label":"Olmo 3 영상","url":"https://youtu.be/7A2_YPtN1Eo"},{"label":"중국 휴머노이드 톈궁 울트라 기사","url":"https://m2.dongascience.com/ko/news/79606"}]},{"group":"로봇 업계, 채용, 오픈소스","when":"나중","why":"어떤 회사가 어떤 로봇을 만들고 어떤 사람을 뽑는지 보며 진로를 정할 때 참고합니다.","first":{"label":"채용 공고 모음 (JD Hub)","url":"https://jellycoding0.github.io/jd-hub/#jobs"},"more":[{"label":"로보티즈 (위키백과)","url":"https://ko.wikipedia.org/wiki/로보티즈"},{"label":"레인보우로보틱스 (위키백과)","url":"https://ko.wikipedia.org/wiki/레인보우로보틱스"},{"label":"HD현대로보틱스 (위키백과)","url":"https://ko.wikipedia.org/wiki/HD현대로보틱스"},{"label":"한화로보틱스 (위키백과)","url":"https://ko.wikipedia.org/wiki/한화로보틱스"},{"label":"씨메스로보틱스","url":"https://www.cmesrobotics.ai/"},{"label":"위로보틱스 ALLEX","url":"https://rih.wirobotics.com/allex"},{"label":"로브로스 채널","url":"https://www.youtube.com/channel/UCtEl9YsvT_FFYjOshfNob4w"},{"label":"Boston Dynamics 채널","url":"https://www.youtube.com/channel/UC7vVhkEfw4nOGp8TyDk7RcQ"},{"label":"Figure AI (위키백과)","url":"https://en.wikipedia.org/wiki/Figure_AI"},{"label":"Figure 채널","url":"https://www.youtube.com/channel/UCYlq-KmwPjc1DtsGmthFqSQ"},{"label":"Optimus (위키백과)","url":"https://en.wikipedia.org/wiki/Optimus_(robot)"},{"label":"Optimus 영상","url":"https://youtu.be/DrNcXgoFv20"},{"label":"Unitree Robotics (위키백과)","url":"https://en.wikipedia.org/wiki/Unitree_Robotics"},{"label":"FANUC (위키백과)","url":"https://en.wikipedia.org/wiki/FANUC"},{"label":"Generalist 채널","url":"https://www.youtube.com/channel/UCwV9z8IGmbUQUb5D8KSv3mQ"},{"label":"Foundation Robotics 채널","url":"https://www.youtube.com/channel/UCp-QkkuLX29f2ppcVx-_cBg"},{"label":"Gesture Platforms: 그리퍼와 로봇 핸드","url":"https://www.youtube.com/channel/UCZchHR_EA-1ALq4CE5qZlaQ"},{"label":"NumFOCUS 후원 오픈소스 목록","url":"https://numfocus.org/sponsored-projects"}]},{"group":"나중에 볼 것","when":"나중","why":"지금 로봇 과정과 바로 이어지지 않거나, 주소와 이름만으로 내용을 확인하지 못한 링크입니다.","first":{"label":"Learn Three.js 재생목록","url":"https://www.youtube.com/playlist?list=PLpPnRKq7eNW3fl6UUawZ76XkuMb6W_L4O"},"more":[{"label":"Three.js로 만든 3D 웹사이트 재생목록","url":"https://www.youtube.com/playlist?list=PLUVZjQltoA3zCtFfd8eu-5mVUBurNIlKE"},{"label":"React Three Fiber 실전 재생목록","url":"https://www.youtube.com/playlist?list=PLWP0narTpO8n9YwsTLVO7-vbIzLELrwwS"},{"label":"React Three Fiber 소개 영상","url":"https://www.youtube.com/watch?v=shKkyr-5vKA"},{"label":"Dev 재생목록","url":"https://www.youtube.com/playlist?list=PLRIk4_lZEbVOJ8onpiYGqpWAjxFcEXE1N"},{"label":"gym-anything 로보틱스 페이지","url":"https://gym-anything.github.io/robotics/"},{"label":"techrraforming 아카데미","url":"https://www.techrraforming.com/academy"}]}]},"kakao":{"groups":[{"title":"언덕 모양과 PyTorch 기울기","date":"2026-11-04","files":["KakaoTalk_20261104_140123922.png","KakaoTalk_20261104_140400203.png"],"summary":"2변수 함수의 그래프를 옆에서 본 단면과 위에서 본 등고선으로 나누어 보는 설명과, PyTorch로 기울기를 구하는 네 줄짜리 코드입니다. 손으로 미분한 값과 w.grad가 같은지 직접 계산해 보는 용도로 씁니다."},{"title":"그레이디언트 강의 노트 1","date":"2026-11-04","files":["KakaoTalk_20261104_230824490.png","KakaoTalk_20261104_230825002.png","KakaoTalk_20261104_230825704.png","KakaoTalk_20261104_230826189.png"],"summary":"편미분을 모은 벡터인 그레이디언트, 방향미분, 등위곡선과의 수직 관계, 경사하강법을 한 흐름으로 정리한 긴 대화 화면입니다. 230825704는 앞의 두 장을 포함하는 전체 화면이고, 230826189는 활용 분야와 핵심 수식 다섯 개로 끝나는 마지막 부분입니다."},{"title":"그레이디언트 강의 노트 2","date":"2026-11-05","files":["KakaoTalk_20261105_084928535.png","KakaoTalk_20261105_091854043.png","KakaoTalk_20261105_091918812.png"],"summary":"11월 4일 노트와 같은 주제를 장 단위로 다시 설명하고, 등고선과 그레이디언트의 관계와 확인 문제 네 개를 덧붙인 화면입니다. 앞의 두 장은 화면이 매우 길어 축소된 상태로만 볼 수 있었고, 세부 수식은 마지막 장에서만 확인했습니다."},{"title":"활성화 함수와 퍼셉트론","date":"2026-11-10","files":["KakaoTalk_20261110_205659509.png","KakaoTalk_20261110_213059529.png","KakaoTalk_20261110_213102574.png"],"summary":"퍼셉트론의 역사와 XOR 문제에서 출발해, 활성화 함수 없이 층을 쌓으면 하나의 아핀 변환으로 합쳐진다는 점을 보여 주는 자료입니다. ReLU나 계단 함수가 있어야 결정 경계가 여러 개의 직선 조각으로 꺾인다는 결론을 표로 정리합니다."},{"title":"선형 변환, 아핀 변환, 비선형 변환","date":"2026-11-11","files":["KakaoTalk_20261111_121245062.png","KakaoTalk_20261111_121249811.png","KakaoTalk_20261111_121253629.png"],"summary":"선형 변환의 두 조건, 원점을 옮기는 아핀 변환, 직선을 휘게 만드는 비선형 변환을 예제 계산과 함께 비교하는 긴 대화 화면입니다. PyTorch의 nn.Linear가 수학적으로 아핀 변환이라는 점과 ReLU가 신경망에 비선형성을 넣는 방식을 연결합니다."},{"title":"비선형 변환 그림 모음","date":"2026-11-11","files":["KakaoTalk_20261111_121301924.png","KakaoTalk_20261111_121301924_01.jpg","KakaoTalk_20261111_121301924_02.jpg","KakaoTalk_20261111_121301924_03.png","KakaoTalk_20261111_121301924_04.png","KakaoTalk_20261111_121301924_05.png"],"summary":"격자가 변환을 거치며 휘는 모습, 선형과 비선형 변환의 분류, 특징 공간으로 옮겨 평면으로 나누는 그림을 모은 자료입니다. 같은 날 노트의 설명을 눈으로 확인하는 보조 그림으로 씁니다."},{"title":"초평면과 SVM","date":"2026-11-12","files":["KakaoTalk_20261112_085741104.png","KakaoTalk_20261112_090009123.png","KakaoTalk_20261112_090022546.png","KakaoTalk_20261112_090039231.png"],"summary":"n차원 공간에서 차원이 하나 낮은 초평면을 w^T x + b = 0으로 나타내고, 법선벡터 w가 평면을 두 영역으로 나누는 원리를 설명합니다. 퍼셉트론의 결정 경계, SVM의 마진, 비선형 변환으로 원형 경계를 평면으로 바꾸는 방법까지 이어집니다."}],"items":[{"file":"KakaoTalk_20261104_140123922.png","date":"2026-11-04","kind":"문서","title":"x² + 3y² 언덕의 두 가지 모습","points":["z = x² + 3y²를 옆에서 보면 그릇 모양이고 위에서 보면 등고선이 겹겹이 놓입니다.","등고선 x² + 3y² = c는 x 방향 반지름이 √c, y 방향 반지름이 √(c/3)인 타원이므로 가로로 길쭉합니다.","같은 높이의 점을 이은 선이 등고선입니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":"글자 그림은 바닥이 평평하게 그려졌지만 y = 0 단면은 z = x²라서 바닥이 둥근 포물선이므로, 그림은 대략적인 모양으로만 봅니다."},{"file":"KakaoTalk_20261104_140400203.png","date":"2026-11-04","kind":"코드","title":"PyTorch로 기울기 구하기","points":["requires_grad=True로 만든 텐서는 이후 계산을 기록합니다.","손실 (3w - 10)²에 backward()를 부르면 w.grad에 미분값이 저장됩니다.","w = 0에서 미분값은 6(3w - 10) = -60이고, 실제로 실행하면 tensor(-60.)이 출력됩니다.","파이썬은 한글 변수 이름도 허용합니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261104_230824490.png","date":"2026-11-04","kind":"문서","title":"그레이디언트는 가장 가파르게 오르는 방향","points":["f(x, y) = 4x² + y²의 그레이디언트는 (8x, 2y)입니다.","그레이디언트는 각 변수로 편미분한 값을 벡터로 묶은 것입니다.","한 점에서 그레이디언트는 가장 빨리 증가하는 방향과 그 증가율을 알려 줍니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":"삽입된 그림의 함수는 ½(x² + y²)라서 등고선이 원으로 그려졌고, 본문 함수 4x² + y²의 등고선은 세로로 길쭉한 타원입니다."},{"file":"KakaoTalk_20261104_230825002.png","date":"2026-11-04","kind":"문서","title":"방향미분과 등위곡선","points":["방향미분 값은 그레이디언트와 이동 방향 사이 각도가 0°일 때 가장 크고 90°일 때 0, 180°일 때 가장 작습니다.","단위벡터 u에 대한 방향미분의 최댓값은 그레이디언트의 크기와 같습니다.","등위곡선을 따라가면 함수값이 변하지 않으므로 ∇f · t = 0이고, 그레이디언트는 등위곡선에 수직입니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":"삽입된 등고선 그림은 가로로 길쭉하지만, 4x² + y² = k는 세로 반지름 √k가 가로 반지름 √k/2의 두 배이므로 세로로 길쭉한 타원이 맞습니다."},{"file":"KakaoTalk_20261104_230825704.png","date":"2026-11-04","kind":"문서","title":"그레이디언트 노트 전체 화면","points":["그레이디언트 정의, 편미분 계산, 가장 가파른 방향, 방향미분, 등위곡선을 차례로 다룹니다.","점 (1, 1)에서 4x² + y²의 그레이디언트는 (8, 2)이고 내려가는 방향은 (-8, -2)입니다.","230824490과 230825002가 이 화면의 일부입니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":"230825002와 같은 등고선 그림이 들어 있으며, 4x² + y² = k의 등고선은 세로로 길쭉한 타원입니다."},{"file":"KakaoTalk_20261104_230826189.png","date":"2026-11-04","kind":"문서","title":"경사하강법의 한계와 핵심 수식","points":["학습률이 너무 크면 최솟값을 지나치고, 복잡한 함수에서는 지역 최솟값에 머물 수 있습니다.","모멘텀, Adam, 그레이디언트 클리핑이 이런 문제를 줄이는 기법입니다.","경사하강법은 θ ← θ - η∇L(θ)로 그레이디언트의 반대 방향으로 이동합니다.","그레이디언트는 신경망 학습, 로봇 궤적 최적화, 수치최적화에 쓰입니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261105_084928535.png","date":"2026-11-05","kind":"문서","title":"그레이디언트 노트 장별 설명 1","points":["그레이디언트와 방향미분을 장 단위로 나누어 설명하는 긴 대화 화면입니다.","화면이 매우 길어 축소된 상태로만 볼 수 있었고 세부 수식은 확인하지 못했습니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261105_091854043.png","date":"2026-11-05","kind":"문서","title":"그레이디언트 노트 장별 설명 2","points":["084928535와 같은 주제를 이어서 다루는 긴 대화 화면입니다.","화면이 매우 길어 축소된 상태로만 볼 수 있었고 세부 수식은 확인하지 못했습니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261105_091918812.png","date":"2026-11-05","kind":"문서","title":"등고선과 그레이디언트, 확인 문제","points":["f(x, y) = x² + 2y²의 등고선 x² + 2y² = c는 타원이고, 그레이디언트는 그 등고선에 수직입니다.","그레이디언트가 (2, 4)이면 가장 빨리 증가하는 단위 방향은 (1/√5, 2/√5)이고 최대 증가율은 2√5입니다.","가장 빨리 감소하는 방향의 방향미분은 -2√5입니다.","마지막 장은 방향미분, 최대 증가 방향, 최대 증가율 공식을 요약합니다."],"fit":"수학: 미적분 (그레이디언트)","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261110_205659509.png","date":"2026-11-10","kind":"문서","title":"활성화 함수 유무에 따른 결과 비교표","points":["활성화 함수가 없는 두 층 신경망은 직선 하나와 같아서 XOR 네 점을 모두 맞히지 못합니다.","ReLU나 계단 함수를 넣으면 XOR 네 점을 모두 맞히는 띠 모양 경계가 생깁니다.","ReLU 은닉 노드가 많으면 원을 16각형처럼 직선 조각으로 근사할 수 있습니다.","층을 쌓아 직선을 여러 개 만들고 활성화 함수로 각 직선을 자르는 두 가지가 함께 있어야 경계가 꺾입니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261110_213059529.png","date":"2026-11-10","kind":"문서","title":"퍼셉트론에서 다층 퍼셉트론까지","points":["1943년 인공 뉴런 모델과 1958년 퍼셉트론은 가중합 z = w₁x₁ + ... + wₙxₙ + b에 계단 함수를 적용합니다.","단층 퍼셉트론은 직선 하나로만 나누므로 XOR을 풀지 못합니다.","은닉층을 넣은 다층 퍼셉트론은 은닉층의 활성화 함수 덕분에 XOR을 풉니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261110_213102574.png","date":"2026-11-10","kind":"문서","title":"활성화 함수가 없으면 층이 합쳐집니다","points":["W₂(W₁x + b₁) + b₂ = (W₂W₁)x + (W₂b₁ + b₂)이므로 두 층이 아핀 변환 하나로 합쳐집니다.","3(2x) = 6x처럼 선형 함수를 겹쳐도 선형이지만, 3·ReLU(2x)는 음수 입력에서 0이 되어 꺾입니다.","시그모이드, tanh, ReLU, 항등 함수를 바꿔 보는 실험 화면이 있으며, 계산식 줄에 코드 문자열이 그대로 보이는 표시 오류가 있습니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121245062.png","date":"2026-11-11","kind":"문서","title":"아핀 변환 계산 예제","points":["아핀 변환은 f(x) = Ax + b로 선형 변환 뒤에 평행이동을 더한 것입니다.","A = [[1, 0.5], [0, 1]], b = (1, -1)이면 점 (2, 4)는 (5, 3)으로 옮겨집니다.","f(x) = 2x는 선형이고 f(x) = 2x + 3은 f(0) = 3이라서 선형 조건을 만족하지 않는 아핀 변환입니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121249811.png","date":"2026-11-11","kind":"문서","title":"nn.Linear와 비선형 변환","points":["선형 변환은 f(x + y) = f(x) + f(y)와 f(cx) = cf(x)를 만족하고 f(0) = 0입니다.","nn.Linear(2, 3)은 y = xAᵀ + b를 계산하므로 bias=True이면 아핀 변환입니다.","x², sin x, eˣ는 Ax + b 꼴로 쓸 수 없는 비선형 함수입니다.","u = x, v = y²로 바꾸면 직선 y = x가 포물선 v = u²가 됩니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121253629.png","date":"2026-11-11","kind":"문서","title":"ReLU와 다층 신경망의 비선형성","points":["ReLU(x) = max(0, x)는 음수를 0으로 바꾸고 양수는 그대로 둡니다.","은닉층 사이에 ReLU를 넣으면 h = σ(W₁x + b₁) 꼴이 되어 층이 하나로 합쳐지지 않습니다.","격자를 비선형 변환으로 휘게 하는 대화형 시연 자료를 소개합니다.","마지막에 개념 확인 문제 네 개가 있습니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121301924.png","date":"2026-11-11","kind":"도표","title":"비선형 변환의 국소 선형 근사","points":["비선형 변환 g(x) = (g₁(x, y), g₂(x, y))는 격자의 정사각형을 휘어진 모양으로 바꿉니다.","한 점 근처를 크게 확대하면 휘어진 격자가 거의 평행사변형으로 보입니다.","작은 영역에서는 비선형 변환을 선형 변환으로 근사할 수 있다는 그림입니다."],"fit":"수학: 선형대수","when":"나중","check":""},{"file":"KakaoTalk_20261111_121301924_01.jpg","date":"2026-11-11","kind":"도표","title":"직선이 휘는 비선형 변환","points":["비선형 변환을 거치면 격자의 직선이 곡선으로 바뀝니다.","선형 변환에서는 직선이 직선으로 남고 원점이 고정된다는 점과 대비됩니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121301924_02.jpg","date":"2026-11-11","kind":"도표","title":"선형 변환과 비선형 변환의 분류","points":["이동, 강체, 닮음, 아핀, 사영 변환은 선형 쪽으로 분류됩니다.","비선형 변형과 광학 흐름은 비선형 쪽으로 분류됩니다.","움직임으로 생기는 변환을 종류별로 나눈 그림입니다."],"fit":"수학: 선형대수","when":"나중","check":"그림의 linear 묶음은 넓은 뜻입니다. 이동과 아핀 변환은 원점을 옮길 수 있어 같은 날 노트의 선형 변환 조건 f(0) = 0과 맞지 않고, 사영 변환은 아핀 변환에도 들지 않습니다."},{"file":"KakaoTalk_20261111_121301924_03.png","date":"2026-11-11","kind":"도표","title":"특징 공간으로 옮겨 평면으로 나누기","points":["입력 공간에서 곡선으로만 나뉘는 두 종류의 점이 있습니다.","변환 φ로 차원을 높인 특징 공간에서는 평면 하나로 나눌 수 있습니다.","SVM의 커널 방법이 이 생각을 씁니다."],"fit":"딥러닝","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261111_121301924_04.png","date":"2026-11-11","kind":"도표","title":"변환 분류 그림 축소본","points":["121301924_02와 같은 그림을 작게 줄인 파일입니다.","선형 변환과 비선형 변환을 두 묶음으로 나눈 분류 그림입니다."],"fit":"수학: 선형대수","when":"나중","check":""},{"file":"KakaoTalk_20261111_121301924_05.png","date":"2026-11-11","kind":"도표","title":"Desmos 비선형 좌표 변환 시연","points":["F(x, y) = y - sin x, G(x, y) = x - sin y로 좌표를 바꾸면 격자가 물결 모양으로 휩니다.","변환된 좌표계에서 그래프를 그릴 때는 행렬의 역행렬을 곱해 새 좌표 X, Y를 구합니다.","2×2 행렬의 행렬식은 D = M₁₁M₂₂ - M₁₂M₂₁입니다."],"fit":"수학: 선형대수","when":"나중","check":""},{"file":"KakaoTalk_20261112_085741104.png","date":"2026-11-12","kind":"문서","title":"초평면의 차원과 여차원","points":["초평면은 전체 공간보다 차원이 하나 낮은 평평한 부분 공간입니다.","1차원에서는 점, 2차원에서는 직선, 3차원에서는 평면이 초평면입니다.","여차원은 전체 차원에서 부분 공간의 차원을 뺀 값이고 초평면의 여차원은 1입니다.","3차원 공간의 직선은 여차원이 3 - 1 = 2라서 초평면이 될 수 없습니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261112_090009123.png","date":"2026-11-12","kind":"문서","title":"초평면의 식과 법선벡터","points":["초평면은 w₁x₁ + ... + wₙxₙ + b = 0, 즉 wᵀx + b = 0으로 쓰고 w는 0벡터가 아닙니다.","2x + 3y - 6 = 0은 y = -2x/3 + 2이고 (3, 0)과 (0, 2)를 지납니다.","직선 위 두 점의 차 (3, -2)와 w = (2, 3)의 내적은 0이므로 w는 직선에 수직인 법선벡터입니다.","g(x) = wᵀx + b의 그레이디언트가 w라서 w는 함수값이 가장 빨리 커지는 방향입니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261112_090022546.png","date":"2026-11-12","kind":"문서","title":"초평면이 공간을 나누는 방식과 SVM","points":["wᵀx + b의 부호가 양수, 0, 음수인지에 따라 점이 초평면의 어느 쪽에 있는지 정해집니다.","2x + 3y - 6에 (1, 1)을 넣으면 -1이므로 음의 영역에 있습니다.","퍼셉트론은 ŷ = step(wᵀx + b)이고 결정 경계는 wᵀx + b = 0입니다.","SVM은 yᵢ(wᵀxᵢ + b) ≥ 1 조건에서 ½‖w‖²를 최소화해 마진 2/‖w‖를 가장 크게 만듭니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""},{"file":"KakaoTalk_20261112_090039231.png","date":"2026-11-12","kind":"문서","title":"비선형 변환으로 원을 평면으로 바꾸기","points":["φ(x₁, x₂) = (x₁, x₂, x₁² + x₂²)로 3차원에 올리면 원 x₁² + x₂² = 1이 평면 z = 1 위에 놓입니다.","원래 공간의 원형 경계가 새 공간에서는 평평한 초평면이 되며, 이것이 커널 SVM의 생각입니다.","(x, y)를 (x + sin y, y + sin x)로 바꾸는 시각화 자료도 소개합니다.","법선벡터 찾기, 방향벡터와의 내적 등 확인 문제 네 개와 요약 표가 있습니다."],"fit":"수학: 선형대수","when":"과정 진도에 맞춰","check":""}]},"robotics":{"asof":"2026-11-27","start":"2026-11-16","lead":["과정의 로봇기초 수업이 2026-11-16(월)에 시작됐습니다. 교재는 파이썬 백과 3권입니다. 2026-11-26(목)까지 로봇 기초 과정에서 3권 1장부터 7장까지, 로봇 추정과 제어 과정에서 8장 센서와 칼만 필터를 나갔습니다. 11/23부터 11/26까지 오후에는 팀프로젝트를 했습니다.","실습 코드는 내 PC의 robotics 저장소 src 폴더에 있습니다. 여기에는 무엇을 언제 어떻게 볼지만 적었습니다."],"course":{"repo":"C:/opt/sesac/robotics","handout":"docs/수업1일차.md","slides":"docs/로봇기초-1일차_수정본.pdf","slides2":"docs/로봇기초-2일차.pdf","book":{"label":"파이썬 백과 3권 원고 (GitHub)","url":"https://github.com/playideas/python-book/tree/main/manuscript-vol3/chapters"},"chapters":[{"n":1,"title":"로봇이란: 감지하고 판단하고 움직이는 기계","dir":"src/01-what-is-a-robot","files":"b01~b25 실습 25개, 공용 모듈 3개","modules":["avoidance_tools.py","box_scene.py","point_robot.py"],"topics":["감지·판단·행동 고리","로봇의 종류와 자유도","몸의 부품: 액추에이터와 센서","시간과 제어 주기","왜 시뮬레이션부터인가","이 책의 지도","안전 먼저","실습: 장애물을 비켜 가는 점 로봇"],"must":[{"file":"b04_slip_noise.py","opt":"--slip 0.4","what":"미끄러짐과 센서 잡음이 있을 때 열린 고리와 닫힌 고리의 남은 거리를 20번씩 재서 비교합니다."},{"file":"b13_period.py","opt":"--gain 2","what":"제어 주기 다섯 가지로 1차원 비례 제어를 돌려 목표를 얼마나 지나치는지 봅니다."},{"file":"b23_three_tries.py","opt":"--obstacle-y 0.6","what":"목표만 보고 가기, 장애물에서 밀려나기, 밀려나면서 옆으로 돌기의 세 규칙으로 달려 보고, 장애물에 부딪혔는지와 목표에 닿았는지를 비교합니다."}],"need":["반복문과 함수","numpy 배열 계산","터미널에서 옵션을 붙여 실행하기"],"fit":"로봇: 제어. 제어 주기는 3권 12장 PID에서 다시 나옵니다. 12.2절과 12.5절이 1장 1.4절을 다시 부르고, 12.5절은 1.4절의 '한 번에 고치는 비율'(이득 × 주기)을 다시 씁니다.","tip":"실행하기 전에 출력을 예측해 적습니다. 수업 안내문의 순서도 예측 3분, 실행과 비교 10분, 기록과 설명 7분입니다.","check":"수업 안내문은 이득×주기 규칙이 지연과 속도 제한이 없는 1차원 모델에만 맞는다고 적었습니다. 그 모델에서는 한 번 고칠 때마다 남은 거리가 (1 - 이득×주기)배가 됩니다. 그래서 이득×주기가 2보다 작으면 목표로 모이고, 2이면 같은 폭으로 계속 흔들리고, 2보다 크면 점점 멀어집니다. b13_period.py의 기본 이득은 4라서 주기 0.6초에서 이득×주기가 2.4가 되고, 4초 뒤 목표에서 10.5m 떨어져 있습니다. --gain 2로 돌리면 다섯 주기 모두 목표로 모입니다.","day":1},{"n":2,"title":"좌표계와 회전: 로봇은 세상을 어떻게 재나","dir":"src/02-frames-rotations","files":"b01~b24 실습 24개, 공용 모듈 3개","modules":["gyro_data.py","quaternion_tools.py","rotation_tools.py"],"topics":["좌표계: 원점과 세 개의 축","평면에서 돌리기","3차원에서 돌리기","오일러 각: 롤·피치·요","축과 각도: 회전 벡터","쿼터니언","자세 사이를 부드럽게: slerp","동차 변환: 위치와 자세를 한 행렬에","MuJoCo로 검산하기","자주 하는 실수","실습: 자이로로 자세 추적하기"],"must":[{"file":"b08_order.py","opt":"","what":"회전 두 개의 순서를 바꾸면 결과가 달라지는 것을 확인합니다."},{"file":"b18_homogeneous.py","opt":"--yaw 180","what":"방 좌표로 잰 컵 위치를 로봇 좌표로 옮기고, 되돌려서 검산합니다."}],"need":["행렬과 벡터의 곱","sin, cos와 도, 라디안","numpy의 @ 연산"],"fit":"수학: 선형대수, 삼각법과 회전. 로봇까지 탭 수학 순서의 1번과 2번입니다.","tip":"행렬을 종이에 먼저 곱해 보고 실행 결과와 맞춥니다. 행렬 곱은 오른쪽 행렬부터 적용됩니다. 고쳐서 다시 나온 1일차 슬라이드는 4차시에 2장 들어가며부터 2.5절까지, 5차시에 2.6절부터 2.12절까지를 둡니다. 그보다 먼저 나온 수업 안내문은 쿼터니언 합성, SLERP, 자이로 적분을 선택 자료로 적었습니다.","check":"수업 안내문에 따르면 교재 59쪽의 '하늘 보기(피치 +90도)'는 배포 코드의 축 약속(+x 앞, +y 왼쪽, +z 위)에서는 아래 보기입니다. rotation_tools.py의 Ry(90)을 [1, 0, 0]에 곱하면 [0, 0, -1]이 나옵니다. 직접 실행해 확인했습니다.","day":1},{"n":3,"title":"기구학: 관절을 돌리면 손끝은 어디로 갈까","dir":"src/03-kinematics","files":"b01~b26 실습 25개, 공용 모듈 5개","modules":["두링크.py","야코비안도구.py","팔도구.py","팔모델.py","회전도구.py"],"topics":["관절과 링크","2링크 팔의 순기구학","일반 순기구학: 관절마다 곱해 나가기","역기구학: 공식으로 풀기","야코비안: 관절 속도와 손끝 속도","수치 역기구학: 조금씩 다가가기","특이점: 팔을 쭉 폈을 때","관절 한계와 여유 자유도","MuJoCo로 검산하기","실습: 손끝으로 그림 그리기"],"must":[{"file":"b03_fk2_trig.py","opt":"","what":"삼각 함수로 2링크 팔의 손끝 위치를 구합니다."},{"file":"b10_ik2_analytic.py","opt":"","what":"손끝 목표에서 관절 각도를 공식으로 구합니다. 답이 팔꿈치 위와 팔꿈치 아래 두 개입니다."},{"file":"b12_jac_fd.py","opt":"","what":"관절을 조금 돌려 보고 손끝이 움직인 양을 재서 야코비안을 구합니다."},{"file":"b15_ik_newton2.py","opt":"","what":"오차를 보고 손끝을 목표로 한 걸음씩 옮기는 수치 역기구학입니다."},{"file":"b18_pinv_dls.py","opt":"","what":"특이점 근처에서 의사역행렬과 DLS(감쇠 최소 제곱)의 관절 속도를 비교합니다."},{"file":"b22_redundant.py","opt":"","what":"링크 셋인 팔로 손끝 (x, y)만 맞추고, I − J⁺J를 곱해 손끝을 붙잡은 채 관절만 움직입니다."},{"file":"b23_mujoco_check.py","opt":"","what":"무작위 관절 각도 100개에서 MuJoCo가 계산한 손끝 위치, 자세, 야코비안을 우리 계산과 비교합니다. 차이는 모두 1e-15 미만입니다."},{"file":"b25_draw_heart.py","opt":"","what":"손끝으로 하트를 그립니다. 바로 앞 점의 관절 각도에서 출발하므로 점마다 세 번만 고치면 됩니다."}],"need":["삼각 함수와 2장의 동차 변환","행렬 곱과 역행렬","미분의 뜻(작게 바꾸고 변화량 나누기)"],"fit":"수학 순서 3번(미적분과 자코비안). 손끝 위치를 관절 각도로 미분한 행렬이 3.5절의 야코비안입니다.","tip":"2일차 슬라이드는 6차시부터 8차시까지 3장 전체를, 9차시와 10차시에 4장을 잡았습니다. 수업 정리 문서에 따르면 11/17 오후에 2일차 교안을 마무리했습니다. 아래 자습 페이지 '손끝과 관절 사이'에서 3.1절부터 3.10절까지 절마다 다시 봅니다.","check":"내 PC의 b13_velocity.py는 '간격 = 0.001' 뒤에 '# 1hz' 주석이 붙어 있습니다. 0.001초 간격은 1초에 1000번이므로 1kHz입니다. 이 줄은 0.001초 동안만 실제로 움직여 보고 거리를 나눠 속도를 잰다는 뜻입니다.","day":2}]},"study":{"site":{"title":"로봇 수업 자습서","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a"},"lead":"수업 색인과 자습 페이지를 artifact 하나에 묶은 사이트 '로봇 수업 자습서'가 있습니다. 첫 화면인 수업 색인에서 날짜, 교안 쪽, 자습 절, 실험실 예제로 찾아갑니다. 아래 링크는 새 탭에서 사이트의 그 페이지를 엽니다.","rows":[{"n":1,"title":"로봇이란","dates":"11/16 오전·오후, 11/17 오후(3차시 재수업)","links":[],"card":true,"blocks":0,"examples":0},{"n":2,"title":"좌표계와 회전","dates":"11/16 오후, 11/17 오후(재수업)","links":[{"label":"변환 행렬 자료실","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#materials"},{"label":"기구학 위키 여덟 편","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#wiki"}],"card":true,"blocks":0,"examples":0},{"n":3,"title":"기구학","dates":"11/17","links":[{"label":"3장 손끝과 관절 사이","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#day2"},{"label":"기구학 위키 여덟 편","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#wiki"},{"label":"변환 행렬 자료실","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#materials"}],"card":true,"blocks":11,"examples":30},{"n":4,"title":"MuJoCo 입문","dates":"11/17(9~10차시), 11/18 보강(13~18차시)","links":[{"label":"4장 MuJoCo 입문","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch4"}],"card":false,"blocks":7,"examples":37},{"n":5,"title":"ROS 2 기초","dates":"11/19. 11/20 오전 기록에도 launch가 남은 범위로 적혀 있습니다.","links":[{"label":"5장 ROS 2 기초","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch5"}],"card":false,"blocks":5,"examples":26},{"n":6,"title":"URDF와 시각화","dates":"11/20(25, 26차시), 11/23 오전(28차시). 24, 27차시는 기록이 없습니다.","links":[{"label":"6장 URDF와 시각화","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch6"}],"card":false,"blocks":5,"examples":36},{"n":7,"title":"하드웨어","dates":"11/23 오전(11/23 판 28쪽까지), 11/24 오전, 11/25 오전(25차시)","links":[{"label":"7장 하드웨어: 서보, 센서, 직렬 통신","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch7"}],"card":false,"blocks":5,"examples":30},{"n":8,"title":"센서와 칼만 필터","dates":"11/25 오전(1~3차시), 11/26 오전(4~5차시)","links":[],"card":false,"blocks":0,"examples":0}],"pages":[{"label":"로봇 수업 색인","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a","what":"수업 날짜에서 교안 쪽, 자습 절, 실험실 예제로 찾아가는 색인입니다. 사이트의 첫 페이지입니다."},{"label":"3장 손끝과 관절 사이","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#day2","what":"3장 기구학을 순기구학(forward kinematics), 역기구학(inverse kinematics), 야코비안(Jacobian), 특이점(singularity) 순서로 위젯과 영문 코드와 함께 다시 걷습니다."},{"label":"4장 MuJoCo 입문","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch4","what":"장면을 XML로 적고, 시간을 한 걸음씩 진행하고, 모터와 센서를 단 팔로 상자를 밀기까지 차시 순서대로 봅니다."},{"label":"5장 ROS 2 기초","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch5","what":"노드(node), 토픽(topic), QoS, 서비스(service), 파라미터(parameter), 액션(action), launch를 차시 순서대로 봅니다."},{"label":"6장 URDF와 시각화","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch6","what":"팔을 URDF 한 장으로 적고 xacro, robot_state_publisher, tf2로 좌표계 나무를 다룹니다. 마지막에 DH 표와 SO-101, myCobot을 봅니다."},{"label":"7장 하드웨어: 서보, 센서, 직렬 통신","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch7","what":"서보의 전원과 PWM에서 시작해 직렬 통신(UART), Feetech 패킷, 눈금 보정, 제어 고리, IMU를 지나 가상 SO-101 팔까지 갑니다."},{"label":"기구학 위키 여덟 편","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#wiki","what":"3장 수업에 나온 개념을 영어 위키백과 문서 여덟 편의 한국어 번역과 데모로 다시 읽습니다."},{"label":"변환 행렬 자료실","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#materials","what":"동차 변환(homogeneous transformation)과 DH 자료 여섯 편과 그림 한 장을 번역하고 Modern Robotics의 절과 이었습니다."},{"label":"벡터 공간에서 노름과 랭크까지","url":"https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#linalg","what":"벡터에서 출발해 열공간과 랭크(rank), 노름(norm), 특잇값 분해(SVD)를 지나 로봇 팔의 특이 자세까지 그림으로 오릅니다."}],"lab":"3장부터 7장까지의 자습 페이지에는 예제마다 강의 코드 실험실(class code lab) 블록이 있습니다. 블록은 강의실 서버가 그 예제를 실행한 결과를 보여 주고, 3D 기록이 있는 예제는 재생(replay)으로 다시 봅니다. 3장과 4장의 예제 3개는 브라우저에서 바로 계산하는 실시간 실험 장면(live scene)입니다.","note":"수업 날짜는 수업 색인과 같습니다. 색인은 교안과 수업 저장소의 수업 정리 문서(docs/2026년 11월 16~26일 로봇 AI 수업 정리.md)로 만들었습니다.","en":"self-study/robotics/en","en_note":"교재 코드를 영어 이름으로 다시 쓴 파일은 저장소의 self-study/robotics/en 폴더에 있습니다. 2장 한 파일과 3장부터 7장까지 장마다 폴더가 있고, 자습 페이지의 코드 블록이 이 파일을 보여 줍니다. 이름, 주석, 출력 문구를 영어로 바꾸고 계산은 그대로 두었습니다."},"book":{"rows":[{"n":1,"title":"로봇이란: 감지하고 판단하고 움직이는 기계","taught":true,"first_day":"11/16","fit":"수업 1일차. 열린 고리와 닫힌 고리, 제어 주기입니다."},{"n":2,"title":"좌표계와 회전: 로봇은 세상을 어떻게 재나","taught":true,"first_day":"11/16","fit":"수업 1일차. 수학 순서 1번(선형대수)과 2번(삼각법과 회전)입니다."},{"n":3,"title":"기구학: 관절을 돌리면 손끝은 어디로 갈까","taught":true,"first_day":"11/17","fit":"수업 2일차. 수학 순서 3번(미적분과 자코비안)의 야코비안(3.5절). 강의 코드 lec2_kinematics, lec7_jacobian, lec19_3D_manipulator."},{"n":4,"title":"MuJoCo 입문: 컴퓨터 속 로봇 실험실","taught":true,"first_day":"11/17","fit":""},{"n":5,"title":"ROS 2 기초: 로봇 프로그램을 여러 조각으로","taught":true,"first_day":"11/19","fit":"ROS 2와 리눅스 줄기."},{"n":6,"title":"URDF와 시각화: 로봇의 몸을 파일로 적기","taught":true,"first_day":"11/20","fit":""},{"n":7,"title":"하드웨어: 서보·센서·직렬 통신·작은 컴퓨터","taught":true,"first_day":"11/23","fit":""},{"n":8,"title":"센서와 칼만 필터: 흔들리는 숫자에서 진짜 값 찾기","taught":true,"first_day":"11/25","fit":"수학 순서 5번(확률과 추정). 강의 코드 lec15_observability."},{"n":9,"title":"로봇 비전: 카메라로 세상을 재기","taught":false,"first_day":"","fit":""},{"n":10,"title":"사람 자세와 동작 추정: 로봇이 사람을 읽는 법","taught":false,"first_day":"","fit":""},{"n":11,"title":"SLAM 입문: 지도를 그리며 내 위치 찾기","taught":false,"first_day":"","fit":"로봇 알고리즘 줄기의 SLAM."},{"n":12,"title":"PID 제어: 목표를 따라가는 가장 오래된 지혜","taught":false,"first_day":"","fit":"수학 순서 4번(미분방정식과 제어). 강의 코드 lec12_feedback_linearization."},{"n":13,"title":"경로 계획: 부딪히지 않는 길 찾기","taught":false,"first_day":"","fit":"사다리 7단계(BFS)와 9단계(힙). 원고에 BFS, 다익스트라, A*와 함께 deque, heapq가 나옵니다."},{"n":14,"title":"내비게이션: 바퀴 로봇을 목적지까지","taught":false,"first_day":"","fit":"차동 구동(14.1절). 강의 코드 lec3_dd_mobile_robot."},{"n":15,"title":"매니퓰레이션: 물건을 잡고 옮기기","taught":false,"first_day":"","fit":""},{"n":16,"title":"MPC 맛보기: 앞을 내다보며 움직이기","taught":false,"first_day":"","fit":"수학 순서 6번(최적화). 강의 코드 lec13_linear_control, advanced_mpc."},{"n":17,"title":"강화 학습: 시행착오로 배우는 로봇","taught":false,"first_day":"","fit":"강의 코드 rl_simple_pendulum."},{"n":18,"title":"모방 학습: 보고 따라 하는 로봇","taught":false,"first_day":"","fit":""},{"n":19,"title":"로봇 파운데이션 모델과 언어 지시: \"빨간 상자를 파란 그릇에 넣어 줘\"","taught":false,"first_day":"","fit":""},{"n":20,"title":"sim2real: 시뮬레이션에서 현실로","taught":false,"first_day":"","fit":""},{"n":21,"title":"종합 프로젝트: 책상 정리 로봇 팔","taught":false,"first_day":"","fit":""}],"note":"장 제목과 절 제목은 2026-11-17에 GitHub의 3권 원고에서 읽었습니다. 13장 원고에는 BFS가 15번, deque가 5번, heapq가 7번 나옵니다. 21개 장 원고 어디에도 '재귀'라는 낱말은 없습니다. 수업 날짜는 수업 저장소의 수업 정리 문서(docs/2026년 11월 16~26일 로봇 AI 수업 정리.md)를 따랐고, 표에는 그 장을 처음 배운 날을 적었습니다."},"companion":{"title":"Modern Robotics","lead":["Kevin M. Lynch와 Frank C. Park의 교재 'Modern Robotics: Mechanics, Planning, and Control'(Cambridge University Press, 2017)입니다.","교재 홈페이지에 무료 preprint와 연습 문제, 선형대수 복습 자료가 있습니다. 한국어 번역판(acorn Publishing Korea)이 있다는 안내도 있습니다.","영상 보충 사이트는 2장부터 13장까지 장별로 강의 영상을 모아 두었습니다.","3권에서 코드로 본 주제를 다른 교재의 설명과 영상으로 다시 볼 때 씁니다. 수업 진도와 같은 주제의 장만 골라 봅니다."],"links":[{"label":"교재 홈페이지 (무료 preprint)","url":"https://hades.mech.northwestern.edu/index.php/Modern_Robotics"},{"label":"장별 영상 보충 사이트","url":"https://modernrobotics.northwestern.edu/"},{"label":"강의 영상 전체 재생목록","url":"https://youtube.com/playlist?list=PLggLP4f-rq02vX0OQQ5vrCxbJrzamYDfx"}],"rows":[{"book":"3권 2장 좌표계와 회전","mr":"3장 Rigid-Body Motions","taught":true},{"book":"3권 3장 기구학","mr":"4장 Forward Kinematics, 5장 Velocity Kinematics and Statics, 6장 Inverse Kinematics","taught":true},{"book":"3권 12장 PID 제어","mr":"11장 Robot Control","taught":false},{"book":"3권 13장 경로 계획","mr":"10장 Motion Planning, 9장 Trajectory Generation","taught":false},{"book":"3권 14장 내비게이션","mr":"13장 Wheeled Mobile Robots","taught":false},{"book":"3권 15장 매니퓰레이션","mr":"12장 Grasping and Manipulation","taught":false},{"book":"운동 방정식 세우기 (강의 코드 lec4_dynamics, lec6_db_pendulum. 3권 원고에는 '라그랑주'라는 낱말이 없습니다)","mr":"8장 Dynamics of Open Chains","taught":false}],"tip":"수업 1일차와 같은 주제의 영상은 3.2.1 Rotation Matrices(두 편)와 3.3.1 Homogeneous Transformation Matrices입니다. 2일차와 같은 주제의 영상은 4.1.1과 4.1.2(순기구학), 5.1.1 Space Jacobian, 5.3 Singularities, 6.2 Numerical Inverse Kinematics(두 편)입니다.","note":"교재 홈페이지와 영상 보충 사이트에 적힌 장 제목과 영상 제목만 2026-11-17에 확인했습니다. Modern Robotics 본문은 읽지 않았고, 제목이 같은 주제를 가리키는 장끼리 맞대었습니다.","check":"Modern Robotics 4장(Forward Kinematics)의 영상 제목은 지수 곱(Product of Exponentials) 공식입니다(4.1.1, 4.1.2). DH 파라미터는 부록 C의 제목(Denavit-Hartenberg Parameters)으로 나옵니다. 3권 3장은 3.3절에서 관절마다 4×4 변환 행렬을 곱해 나가고, 같은 절에서 DH 파라미터를 1955년의 관례로 소개합니다. Modern Robotics 본문은 읽지 않았으므로 두 교재의 풀이가 어떻게 다른지는 확인하지 못했습니다."},"lecture":{"repo":"C:/opt/sesac/robotics_python","lead":["Road Balance의 '모두의 로보틱스' 강의 코드입니다. 내 PC의 robotics_python 폴더에 받아 두었습니다.","README는 원자료가 Pranav Bhounsule의 로보틱스 강의라고 밝힙니다.","파이썬 파일이 없는 images, geogebra 폴더를 빼면 폴더 40개에 파이썬 파일 325개가 있습니다."],"links":[{"label":"모두의 로보틱스 강의 안내","url":"https://roadbalance.teachable.com/p/5cee42"},{"label":"강의 코드 저장소 (GitHub)","url":"https://github.com/kimsooyoung/robotics_python"}],"setup":["README가 적은 준비물은 3.8.0보다 높은 버전의 Python과 numpy, sympy, scipy, control, matplotlib입니다.","수업 저장소가 정한 패키지 목록(pyproject.toml, uv.lock)에는 numpy, scipy, matplotlib, mujoco가 있고 sympy와 control은 없습니다(2026-11-27 확인).","numpy, scipy, matplotlib만 쓰는 폴더는 hand_and_finger, lec10_optimization, lec1_python_basics, lec21_raibert_hopper, lec24_partial_feedback_linearization, lec2_kinematics, lec3_dd_mobile_robot, lec8_hdb_system입니다. import 문으로 판단했고 실행해 보지는 않았습니다.","강의 코드를 돌릴 때는 robotics_python 폴더에 가상환경을 따로 만들고 필요한 패키지를 설치합니다. 수업 환경은 그대로 둡니다.","파이썬 파일 325개 가운데 120개가 plt.show를 부릅니다. 그중 90개는 block=False 없이 부르므로 그림 창을 닫아야 다음 줄로 넘어갑니다."],"groups":[{"when":"지금","note":"수업 1일차에 배운 2장의 회전과 동차 변환, 2일차에 배운 3장의 기구학, 11/25와 11/26에 배운 8장의 칼만 필터가 나오는 폴더입니다.","items":[{"dir":"lec1_python_basics","title":"파이썬 기초: 그래프, 애니메이션, 행렬","py":4,"book":"3권 2장 2.2절","extra":[],"tip":"matrix.py의 rot_mat은 수업 b03_rot2d.py의 회전2d와 같은 2×2 회전 행렬입니다. rot_mat은 라디안을, 회전2d는 도를 받습니다."},{"dir":"lec2_kinematics","title":"동차 변환 행렬과 순기구학","py":6,"book":"3권 2장 2.8절, 3장 3.2절","extra":[],"tip":"manipulator_forward.py는 링크 두 개짜리 팔의 끝점을 동차 변환 두 개의 곱으로 구합니다. 실행하면 theta1과 theta2를 입력하라고 묻습니다. 수업 b18_homogeneous.py와 b19_chain.py 다음에 읽습니다."},{"dir":"lec17_3D_rotations","title":"3차원 회전과 오일러 각","py":3,"book":"3권 2장 2.3절, 2.4절","extra":["sympy"],"tip":"main_commutativity.py는 x축 회전과 y축 회전의 순서를 바꿔 비교합니다. 수업 b08_order.py와 같은 주제이고, 이 파일이 쓰는 외부 패키지는 numpy와 matplotlib뿐입니다."},{"dir":"lec7_jacobian","title":"야코비안과 쓰임새","py":9,"book":"3권 3장 3.5절","extra":["sympy"],"tip":"수업 2일차 3.5절 다음에 엽니다. 손끝 위치를 관절 각도로 미분한 행렬이 야코비안입니다."},{"dir":"lec19_3D_manipulator","title":"3차원 매니퓰레이터와 역기구학","py":6,"book":"3권 3장, 15장","extra":["sympy"],"tip":"DH_to_Homogeneous.py부터 봅니다. DH 값 네 개(theta, d, a, alpha)로 만든 행렬 네 개를 곱해 동차 변환 하나를 만듭니다."},{"dir":"lec15_observability","title":"관측 가능성과 칼만 필터","py":6,"book":"3권 8장","extra":["control"],"tip":"8장의 1차원 칼만 필터를 손으로 한 번 돌려 본 뒤에 엽니다."}]},{"when":"과정 진도에 맞춰","note":"수업이 해당 장에 닿았을 때 엽니다.","items":[{"dir":"lec12_feedback_linearization","title":"PD 제어와 피드백 선형화","py":28,"book":"3권 12장","extra":["sympy"],"tip":"3a_pendulum_pd 폴더의 진자 PD 제어부터 봅니다. 수업 1장의 닫힌 고리가 여기로 이어집니다."},{"dir":"lec11_traj_generation","title":"궤적 생성: 3차와 5차 다항식","py":11,"book":"3권 13장 13.5절","extra":["sympy"],"tip":"3권 13.5절은 경로에 시간을 매길 때 사다리꼴 속도를 씁니다. 이 폴더에는 3차와 5차 다항식으로 궤적을 만드는 cubic_numeric.py, quintic_numeric.py가 있습니다. 같은 문제의 다른 풀이로 비교합니다."},{"dir":"lec3_dd_mobile_robot","title":"차동 구동 로봇의 순기구학과 역기구학","py":4,"book":"3권 14장 14.1절","extra":[],"tip":"diff_drive_fk.py는 속도 v와 회전 속도 omega를 받아 로봇의 위치와 방향을 한 걸음씩 적분합니다. 두 바퀴 속도와의 관계식은 주석에 있습니다."},{"dir":"lec13_linear_control","title":"선형 제어: LQR","py":8,"book":"3권 16장","extra":["control","sympy"],"tip":"16장에서 LQR을 읽은 뒤에 엽니다. 로봇까지 탭에 요약한 수학 순서 글은 LQR을 미뤄도 된다고 했습니다."},{"dir":"advanced_mpc","title":"선형 MPC","py":8,"book":"3권 16장","extra":["control","osqp","vpython"],"tip":"spring_damper_mpc.py의 스프링과 댐퍼 예제부터 봅니다."},{"dir":"rl_simple_pendulum","title":"강화 학습: 단진자","py":13,"book":"3권 17장","extra":["control","gymnasium","rsl_rl","stable_baselines3","torch","tqdm","yaml"],"tip":"PyTorch와 강화 학습 라이브러리가 필요합니다. 17장을 배운 뒤에 엽니다."}]}],"later":{"dirs":["advanced_casadi","advanced_dircol","advanced_discretize","advanced_ilqr","advanced_ilqr_mpc","advanced_tvlqr","backflip","hand_and_finger","inverted_pendulum","lec10_optimization","lec14_bicopter","lec16_3D_dynamics","lec18_quadcopter","lec20_slip","lec21_raibert_hopper","lec22_dynamic_walker","lec23_powered_walker","lec24_partial_feedback_linearization","lec25_closed_chains","lec26_closed_chain_ctrl","lec27_cython","lec28_zero_reference_model","lec29_3d_biped","lec4_dynamics","lec5_sympy","lec6_db_pendulum","lec8_hdb_system","lec9_passive_walker"],"why":"폴더 이름과 import 문으로 보면 동역학, 보행 로봇, 최적 제어가 대부분입니다. 이 28개 폴더 가운데 17개가 sympy를 씁니다. 3권 원고에는 '라그랑주'와 'sympy'라는 낱말이 없습니다. 수학 순서 4번(미분방정식과 제어)을 지난 뒤에 봅니다."},"checks":["README의 강의 목록은 16번을 3차원 회전, 17번을 3차원 동역학으로 적었습니다. 폴더 이름은 lec16_3D_dynamics, lec17_3D_rotations로 반대입니다. 파일 이름을 보면 폴더 이름이 내용과 맞습니다."]},"plan":["수업 시간에는 로보틱스 실습을 하고, 오전 알고리즘 시간에는 사다리를 그대로 이어 갑니다.","3권 13장 13.2절은 격자 위의 길 찾기를 deque(큐)와 heapq(힙)로 구현합니다. 수업이 그 장에 닿기 전에 사다리 7단계(BFS와 DFS)를 마치는 것을 목표로 잡습니다. 다익스트라와 A*에 쓰는 힙은 9단계에서 다룹니다.","수업에서 막힌 수학은 로봇까지 탭의 수학 순서에서 자리를 찾아 메웁니다. 2장의 회전 행렬은 1번과 2번, 3장의 야코비안은 3번, 8장의 칼만 필터는 5번(확률과 추정)입니다.","강의 코드는 수업에서 같은 주제를 배운 뒤에 엽니다. 수업 코드로 먼저 예측하고 실행한 다음, 강의 코드에서 같은 계산을 찾아 비교합니다."],"coverage":"수업 저장소는 안내문(docs/수업1일차.md), 실습 파일 이름, 필수 실습 5개의 코드, b03_rot2d.py의 함수 머리를 읽었고, rotation_tools.py의 회전 함수를 불러 계산해 보았습니다. 슬라이드(docs/로봇기초-1일차_수정본.pdf)는 표지, 시간표, 차시별 책 범위만 확인했습니다. 2일차 슬라이드(docs/로봇기초-2일차.pdf)는 pdftotext로 뽑은 글에서 표지, 시간표, 예제 머리글과 3.7절부터 3.10절까지의 요약 문장을 확인했습니다. 3장 카드의 확인할 점은 내 PC의 b13_velocity.py를 읽고 적었습니다. 수업 날짜와 장은 수업 색인의 데이터와 수업 정리 문서(docs/2026년 11월 16~26일 로봇 AI 수업 정리.md)에서 읽었습니다. 자습 페이지의 설명은 사이트의 페이지 목록과 같은 글이고, 실험실 블록과 예제 수는 사이트용으로 만든 페이지 파일에서 셌습니다. 패키지 목록은 수업 저장소의 pyproject.toml과 uv.lock을 읽고, 그 버전대로 만든 환경에서 import할 수 있는지 확인했습니다. 강의 코드 저장소는 README, 폴더와 파일 이름, import 문, 위에 이름을 적은 파일을 읽었고 실행하지는 않았습니다. 3권 원고는 장 제목, 절 제목, 낱말 수와 위에 적은 대목(3.3절의 DH 부분, 3.5절, 12.2절, 12.5절, 13.2절, 13.5절)만 확인했습니다."}};
const STAGES = D.ladder.stages, KIT = D.ladder.kit_rest, DR = D.drills, MAT = D.materials, KK = D.kakao, RB = D.robotics;
const QN = DR.placement.length;
const KEY = 'honja.v1', TABKEY = 'honja.tab';
const TRACE_URL = 'https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f';
const TABS = [['today', '오늘'], ['start', '출발점'], ['ladder', '사다리'], ['drills', '연습'], ['method', '방법'], ['robot', '로봇까지'], ['map', '자료 지도']];
const LIVE = ['alone', 'hint', 'answer'];
const GAPS = [1, 3, 7];
const WHENS = ['지금', '과정 진도에 맞춰', '나중'];
const ITEM = {};
STAGES.forEach(st => st.items.forEach(it => { ITEM[String(it.id)] = { it, st }; }));
KIT.forEach(it => { if (!ITEM[String(it.id)]) ITEM[String(it.id)] = { it, st: null }; });

/* ---------- helpers ---------- */
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const link = (url, label, cls) => `<a${cls ? ` class="${cls}"` : ''} href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`;
function B(label, act, a, b, cls, extra) {
  a = a == null ? '' : String(a); b = b == null ? '' : String(b);
  return `<button type="button" class="${cls || 'btn'}" data-act="${act}" data-a="${esc(a)}" data-b="${esc(b)}" data-k="${esc(act + '|' + a + '|' + b)}"${extra || ''}>${label}</button>`;
}
function codeBlock(text, empty) {
  const lines = Array.isArray(text) ? text : String(text || '').replace(/\n$/, '').split('\n');
  if (!lines.length || (lines.length === 1 && !lines[0])) return `<div class="code empty">${esc(empty || '')}</div>`;
  return `<div class="code">${lines.map((l, i) => `<div class="l"><span class="n">${i + 1}</span><span class="c">${esc(l)}</span></div>`).join('')}</div>`;
}
function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
function today() {
  if (typeof window !== 'undefined' && window.__today) return window.__today;
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}
function addDays(s, n) { const p = s.split('-').map(Number); return new Date(Date.UTC(p[0], p[1] - 1, p[2] + n)).toISOString().slice(0, 10); }
let lastStamp = 0;
function stamp() { const t = Math.max(Date.now(), lastStamp + 1); lastStamp = t; return t; }
function stable(x) {
  if (Array.isArray(x)) return '[' + x.map(stable).join(',') + ']';
  if (x && typeof x === 'object') return '{' + Object.keys(x).sort().filter(k => x[k] !== undefined).map(k => JSON.stringify(k) + ':' + stable(x[k])).join(',') + '}';
  return JSON.stringify(x === undefined ? null : x);
}
const okIndex = q => q.options.findIndex(o => o.ok);

/* ---------- state ---------- */
function blank() { return { v: 1, t: 0, start: { n: null, t: 0 }, prob: {}, placement: { ans: [], t: 0 }, drills: { tools: {}, parsons: {}, breakit: {} } }; }
function clean(x) {
  const b = blank();
  if (!x || typeof x !== 'object') return b;
  if (typeof x.t === 'number') b.t = x.t;
  if (x.start && typeof x.start === 'object') b.start = { n: typeof x.start.n === 'number' ? x.start.n : null, t: +x.start.t || 0 };
  if (x.prob && typeof x.prob === 'object') for (const k in x.prob) { const e = x.prob[k]; if (e && typeof e === 'object') b.prob[k] = Object.assign({}, e); }
  if (x.placement && typeof x.placement === 'object') b.placement = { ans: Array.isArray(x.placement.ans) ? x.placement.ans.slice(0, QN) : [], t: +x.placement.t || 0 };
  if (x.drills && typeof x.drills === 'object') for (const kind of ['tools', 'parsons', 'breakit']) {
    const src = x.drills[kind];
    if (src && typeof src === 'object') for (const k in src) if (src[k] && typeof src[k] === 'object') b.drills[kind][k] = Object.assign({}, src[k]);
  }
  return b;
}
function newer(x, y) { if (!x) return y; if (!y) return x; return (+y.t || 0) > (+x.t || 0) ? y : x; }
function merge(a, b) {
  const m = blank();
  m.t = Math.max(a.t || 0, b.t || 0);
  m.start = newer(a.start, b.start);
  for (const k of new Set(Object.keys(a.prob).concat(Object.keys(b.prob)))) m.prob[k] = newer(a.prob[k], b.prob[k]);
  m.placement = newer(a.placement, b.placement);
  for (const kind of ['tools', 'parsons', 'breakit']) {
    const A = a.drills[kind], Bk = b.drills[kind];
    for (const k of new Set(Object.keys(A).concat(Object.keys(Bk)))) m.drills[kind][k] = newer(A[k], Bk[k]);
  }
  return m;
}
let S = (() => { try { return clean(JSON.parse(lsGet(KEY))); } catch (e) { return blank(); } })();
const ui = {
  tab: 'today', pview: 0, confirm: null, drill: 'tools', ti: 0, pz: DR.parsons[0].id, placed: {}, flash: null, bi: 0, more: {}, focus: null,
};
ui.pview = Math.min(S.placement.ans.length, QN);
(() => { const t = lsGet(TABKEY); if (TABS.some(x => x[0] === t)) ui.tab = t; })();

/* ---------- saving ---------- */
let cloud = 'local', cloudRef = null, saveTimer = null, inflight = false, again = false, dirty = false, lastSaved = null;
const CHIP = {
  local: ['chip', '이 기기에 저장 중'],
  ok: ['chip ok', '계정에 저장됨. 다른 기기에서도 이어집니다.'],
  err: ['chip no', '계정 저장에 실패했습니다. 이 기기에는 저장됩니다.'],
  off: ['chip no', '계정에 저장할 수 없어 이 기기에만 저장합니다.'],
  full: ['chip no', '계정 저장 공간이 가득 차서 이 기기에만 저장합니다.'],
};
/* Codes after which no later write can succeed in this visit (db.d.ts): stop writing. */
const STOP = ['invalid_argument', 'revoked', 'not_granted', 'capability_disabled', 'capability_removed', 'transform_error', 'quota_exceeded'];
function body() { return JSON.parse(JSON.stringify({ v: 1, t: S.t, start: S.start, prob: S.prob, placement: S.placement, drills: S.drills })); }
function saveLocal() { lsSet(KEY, JSON.stringify(body())); }
/* Another tab on this device may have saved since this one loaded: keep its newer entries. */
function readLocal() { try { const r = lsGet(KEY); return r ? clean(JSON.parse(r)) : null; } catch (e) { return null; } }
function commit() {
  const disk = readLocal();
  if (disk) {
    const pl = S.placement;
    S = merge(S, disk);
    if (S.placement !== pl) ui.pview = Math.min(S.placement.ans.length, QN);
  }
  S.t = stamp();
  saveLocal();
  dirty = true;
  if (cloudRef) schedule();
}
function schedule() { clearTimeout(saveTimer); saveTimer = setTimeout(writeCloud, 1500); }
const wait = ms => new Promise(r => setTimeout(r, ms));
async function setOnce(b) {
  try { await cloudRef.set(b); return null; } catch (e) { return (e && e.code) || 'unavailable'; }
}
async function writeCloud() {
  clearTimeout(saveTimer); saveTimer = null;
  if (!cloudRef || !dirty) return;
  if (inflight) { again = true; return; }
  dirty = false;
  const b = body(), key = stable(b);
  if (key !== lastSaved) {
    inflight = true;
    let code = await setOnce(b);
    if (code && STOP.indexOf(code) < 0) { await wait(500 + Math.random() * 1000); if (cloudRef) code = await setOnce(b); }
    inflight = false;
    if (!code) { lastSaved = key; cloud = 'ok'; }
    else if (STOP.indexOf(code) >= 0) { cloudRef = null; cloud = code === 'quota_exceeded' ? 'full' : 'off'; }
    else { cloud = 'err'; dirty = true; }
    render();
  }
  if (again) { again = false; dirty = true; await writeCloud(); }
}
if (typeof window !== 'undefined') window.__flush = () => writeCloud();
function withTimeout(p, ms) {
  return new Promise((res, rej) => {
    const t = setTimeout(() => rej({ code: 'timeout' }), ms);
    Promise.resolve(p).then(v => { clearTimeout(t); res(v); }, e => { clearTimeout(t); rej(e); });
  });
}
async function initCloud() {
  const c = typeof window !== 'undefined' ? window.claude : null;
  if (!c || typeof c.use !== 'function') return;
  try {
    const both = await Promise.all([c.use('db'), c.use('user')]);
    const db = both[0], user = both[1];
    if (!db || !user) return;
    const uid = await user.id();
    if (!uid) return;
    const ref = db.doc('data/users/' + uid + '/ladder');
    const snap = await withTimeout(ref.get(), 10000);
    cloudRef = ref; cloud = 'ok';
    if (snap && snap.exists) {
      const remote = clean(snap.data());
      lastSaved = stable(remote);
      const merged = merge(S, remote);
      if (stable(merged) !== stable(S)) { S = merged; ui.pview = Math.min(S.placement.ans.length, QN); saveLocal(); }
      if (stable(merged) !== stable(remote)) dirty = true;
    } else if (S.t > 0) dirty = true;
    if (dirty) schedule();
  } catch (e) { cloud = 'err'; }
  render();
}

/* ---------- review schedule ---------- */
function entry(id) { return S.prob[String(id)] || null; }
function dueDate(e) {
  if (!e || LIVE.indexOf(e.s) < 0 || !e.d) return null;
  const n = e.n || 0;
  if (e.s === 'alone') return n >= 1 ? null : addDays(e.d, 7);
  if (n >= GAPS.length) return null;
  return addDays(e.last || e.d, GAPS[n]);
}
function isDue(e) { const d = dueDate(e); return !!d && d <= today(); }
function isDone(e) { return !!e && LIVE.indexOf(e.s) >= 0; }
function dueList() {
  return Object.keys(ITEM).filter(id => ITEM[id].st && isDue(entry(id))).sort((a, b) => dueDate(entry(a)) < dueDate(entry(b)) ? -1 : 1);
}
function placementScore() { return S.placement.ans.reduce((n, a, i) => n + (a === okIndex(DR.placement[i]) ? 1 : 0), 0); }
function placementDone() { return S.placement.ans.length >= QN; }
function recStage(score) { return score >= 10 ? 1 : 0; }
function startStage() {
  if (typeof S.start.n === 'number') return S.start.n;
  return placementDone() ? recStage(placementScore()) : 0;
}
function stageDone(st) { return st.items.filter(it => isDone(entry(it.id))).length; }
function nextProblem() {
  const s0 = startStage();
  for (const st of STAGES) {
    if (st.n < s0) continue;
    const it = st.items.find(x => !isDone(entry(x.id)));
    if (it) return { it, st };
  }
  return null;
}

/* ---------- actions ---------- */
function setTab(t) { if (!TABS.some(x => x[0] === t)) return; ui.tab = t; lsSet(TABKEY, t); ui.focus = 'tab|' + t + '|'; }
function gotoProblem(id) {
  setTab('ladder'); render();
  try { const el = document.getElementById('p-' + id); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'start' }); } catch (e) { /* ignore */ }
}
function pickPlacement(i, o) {
  if (i !== S.placement.ans.length || i >= QN) return;
  S.placement.ans.push(o);
  S.placement.t = stamp();
  if (S.placement.ans.length === QN) S.start = { n: recStage(placementScore()), t: stamp() };
  commit();
}
function placementNext() { ui.pview = Math.min(ui.pview + 1, QN); ui.focus = null; }
function retake() { ui.pview = 0; if (!S.placement.ans.length) return; S.placement = { ans: [], t: stamp() }; commit(); }
function setStart(n) { n = +n; if (!(n >= 0 && n < STAGES.length) || S.start.n === n) return; S.start = { n, t: stamp() }; commit(); }
function mark(id, s) {
  id = String(id);
  const via = s === 'blank' ? 'blank' : null;
  if (s === 'blank') s = 'hint';
  if (LIVE.indexOf(s) < 0 || !ITEM[id]) return;
  const old = S.prob[id] || {};
  if (isDone(old) && old.s === s && (old.via || null) === via) return;
  const e = Object.assign({}, old);
  if (!isDone(e)) { e.d = today(); e.n = 0; e.last = null; }
  e.s = s; e.via = via; e.t = stamp();
  S.prob[id] = e; commit();
}
function clearProb(id) {
  id = String(id);
  const old = S.prob[id] || {};
  if (!old.s) return;
  S.prob[id] = { h: old.h || 0, t: stamp() };
  commit();
}
function askHint(id, k) {
  const e = entry(id) || {};
  if (k !== (e.h || 0) + 1 || k > 3) return false;
  ui.confirm = { id: String(id), k };
  ui.focus = 'hintYes|' + id + '|' + k;
  return true;
}
function confirmHint(id, k) {
  id = String(id);
  const e = Object.assign({}, S.prob[id] || {});
  if (k !== (e.h || 0) + 1 || k > 3) return false;
  e.h = k; e.t = stamp(); S.prob[id] = e; ui.confirm = null; commit();
  return true;
}
function cancelHint() { const c = ui.confirm; ui.confirm = null; if (c) ui.focus = 'hint|' + c.id + '|' + c.k; }
function reviewAgain(id) {
  id = String(id); const e = S.prob[id];
  if (!isDue(e)) return;
  S.prob[id] = Object.assign({}, e, { n: (e.n || 0) + 1, last: today(), t: stamp() }); commit();
}
function reviewStuck(id) {
  id = String(id); const e = S.prob[id];
  if (!isDue(e)) return;
  S.prob[id] = Object.assign({}, e, { n: 0, last: today(), s: e.s === 'alone' ? 'hint' : e.s, t: stamp() }); commit();
}
function toggleKit(id) {
  id = String(id); const e = S.prob[id];
  S.prob[id] = e && e.s === 'kit' ? { t: stamp() } : { s: 'kit', d: today(), t: stamp() };
  commit();
}
function setDrill(d) { if (['tools', 'parsons', 'breakit'].indexOf(d) >= 0) ui.drill = d; }
function pickTool(i, o) {
  const q = DR.tools[i]; if (!q) return;
  const cur = S.drills.tools[q.id];
  if (cur && cur.pick != null) return;
  S.drills.tools[q.id] = { pick: o, ok: o === okIndex(q), t: stamp() }; commit();
}
function navTool(d) { ui.ti = Math.max(0, Math.min(DR.tools.length - 1, ui.ti + d)); }
function resetTools() {
  ui.ti = 0;
  if (!DR.tools.some(q => S.drills.tools[q.id] && S.drills.tools[q.id].pick != null)) return;
  DR.tools.forEach(q => { S.drills.tools[q.id] = { pick: null, ok: false, t: stamp() }; }); commit();
}
function setPuzzle(id) { if (DR.parsons.some(p => p.id === id)) ui.pz = id; }
function puzzle(id) { return DR.parsons.find(p => p.id === id); }
function currentGroup(p, placed) {
  for (const g of p.groups) { const rest = g.filter(i => placed.indexOf(i) < 0); if (rest.length) return rest; }
  return [];
}
let flashTimer = null;
function tapLine(id, idx) {
  const p = puzzle(id); if (!p) return false;
  const placed = ui.placed[id] || (ui.placed[id] = []);
  if (placed.length === p.lines.length) return false;
  if (currentGroup(p, placed).indexOf(idx) < 0) {
    ui.flash = { id, idx };
    clearTimeout(flashTimer);
    flashTimer = setTimeout(() => { ui.flash = null; render(); }, 650);
    return false;
  }
  ui.flash = null;
  placed.push(idx);
  if (placed.length === p.lines.length && !(S.drills.parsons[id] && S.drills.parsons[id].done)) { S.drills.parsons[id] = { done: true, t: stamp() }; commit(); }
  return true;
}
function resetPuzzle(id) { ui.placed[id] = []; ui.flash = null; }
function shuffled(p) {
  let h = 0; for (const ch of p.id) h = (Math.imul(h, 31) + ch.charCodeAt(0)) >>> 0;
  const idx = p.lines.map((_, i) => i);
  for (let i = idx.length - 1; i > 0; i--) { h = (Math.imul(h, 1103515245) + 12345) >>> 0; const j = h % (i + 1); const t = idx[i]; idx[i] = idx[j]; idx[j] = t; }
  if (idx.every((v, i) => v === i)) idx.push(idx.shift());
  return idx;
}
function pickBreak(i, o) {
  const q = DR.breakit[i]; if (!q) return;
  const cur = S.drills.breakit[q.id];
  if (cur && cur.pick != null) return;
  S.drills.breakit[q.id] = { pick: o, ok: !!q.candidates[o].breaks, t: stamp() }; commit();
}
function navBreak(d) { ui.bi = Math.max(0, Math.min(DR.breakit.length - 1, ui.bi + d)); }
function resetBreak(i) {
  const q = DR.breakit[i]; if (!q) return;
  const cur = S.drills.breakit[q.id]; if (!cur || cur.pick == null) return;
  S.drills.breakit[q.id] = { pick: null, ok: false, t: stamp() }; commit();
}
function toggleMore(i) { ui.more[i] = !ui.more[i]; ui.focus = 'more|' + i + '|'; }

const ACT = {
  tab: a => setTab(a),
  openDrill: (a, b) => openDrill(a, b),
  go: a => gotoProblem(a),
  pick: (a, b) => pickPlacement(+a, +b),
  pnext: () => placementNext(),
  retake: () => retake(),
  setStart: a => setStart(+a),
  mark: (a, b) => mark(a, b),
  clear: a => clearProb(a),
  hint: (a, b) => askHint(a, +b),
  hintYes: (a, b) => confirmHint(a, +b),
  hintNo: () => cancelHint(),
  again: a => reviewAgain(a),
  stuck: a => reviewStuck(a),
  kit: a => toggleKit(a),
  drill: a => setDrill(a),
  tpick: (a, b) => pickTool(+a, +b),
  tnav: a => navTool(+a),
  treset: () => resetTools(),
  pz: a => setPuzzle(a),
  line: (a, b) => tapLine(a, +b),
  preset: a => resetPuzzle(a),
  bpick: (a, b) => pickBreak(+a, +b),
  bnav: a => navBreak(+a),
  breset: a => resetBreak(+a),
  more: a => toggleMore(+a),
};

/* ---------- render: shared pieces ---------- */
const STATUS_TXT = { alone: '혼자 풀었음', hint: '힌트로 풀었음', answer: '풀이를 봤음' };
const seenChip = it => it.seen ? '<span class="chip seen">풀이를 본 적 있음</span>' : '';
function stageOf(id) { const x = ITEM[String(id)]; return x && x.st; }
function reviewLine(id, e) {
  if (!isDone(e)) return '';
  const dd = dueDate(e);
  if (!dd) return `<div class="review"><span class="chip ok">다시 풀기 끝</span><span class="quiet">이 문제는 끝났습니다.</span></div>`;
  if (dd <= today()) {
    return `<div class="review"><span class="chip now">오늘 다시 풀 차례</span><span class="quiet">빈 파일을 열고 풀이를 보지 않고 풉니다.</span>`
      + B('빈 화면에서 다시 풀었다', 'again', id, '', 'btn sm go') + B('다시 막혔다', 'stuck', id, '', 'btn sm') + '</div>';
  }
  const left = e.s === 'alone' ? '확인 1번' : `${GAPS.length - (e.n || 0)}번 남음`;
  return `<div class="review"><span class="chip">다시 풀 날 ${esc(dd)}</span><span class="count">${esc(left)}</span></div>`;
}
function probRow(it) {
  const id = String(it.id), e = entry(id) || {}, h = e.h || 0;
  const pressed = (on) => ` aria-pressed="${on ? 'true' : 'false'}"`;
  let acts = it.seen
    ? B('빈 화면에서 풀었다', 'mark', id, 'blank', 'btn sm', pressed(e.s === 'hint' && e.via === 'blank'))
    : B('혼자 풀었다', 'mark', id, 'alone', 'btn sm', pressed(e.s === 'alone'));
  acts += B('힌트 보고 풀었다', 'mark', id, 'hint', 'btn sm', pressed(e.s === 'hint' && e.via !== 'blank'));
  acts += B('풀이를 봤다', 'mark', id, 'answer', 'btn sm', pressed(e.s === 'answer'));
  if (isDone(e) || h) acts += B('지우기', 'clear', id, '', 'btn sm');
  let hints = '';
  for (let k = 1; k <= 3; k++) {
    if (k <= h) hints += `<p class="hint"><b>힌트 ${k}</b>${esc(it.hints[k - 1])}</p>`;
  }
  const c = ui.confirm && ui.confirm.id === id ? ui.confirm : null;
  if (c) {
    const yes = c.k === 1 ? '15분 이상 직접 해 봤습니다' : '10분 더 해 봤습니다';
    hints += `<div class="confirm"><p>힌트 ${c.k}${c.k === 2 ? '를' : '을'} 엽니다. 연 힌트는 다시 닫히지 않습니다.</p>${B(yes, 'hintYes', id, c.k, 'btn sm go')}${B('더 해 보겠습니다', 'hintNo', id, c.k, 'btn sm')}</div>`;
  }
  let hb = '';
  for (let k = 1; k <= 3; k++) {
    if (k <= h) continue;
    if (k === h + 1 && !c) hb += B(`힌트 ${k} 열기`, 'hint', id, k, 'btn sm');
    else hb += `<button type="button" class="btn sm" disabled>힌트 ${k} 잠김</button>`;
  }
  return `<li id="p-${esc(id)}">
    <div class="ph">${link(it.url, it.title, 'pt')}<span class="lv">Lv.${esc(it.level)}</span><span class="tag">${esc(it.tool)}</span>${seenChip(it)}${isDone(e) ? `<span class="chip q">${STATUS_TXT[e.s]}</span>` : ''}</div>
    <div class="acts">${acts}</div>
    ${reviewLine(id, e)}
    <div class="hints">${hints}${hb ? `<div class="acts">${hb}</div>` : ''}</div>
  </li>`;
}

/* ---------- render: tabs ---------- */
function renderTabs() {
  return TABS.map(t => B(esc(t[1]), 'tab', t[0], '', 'tab', ` aria-pressed="${t[0] === ui.tab}"`)).join('');
}
function renderToday() {
  const chip = CHIP[cloud] || CHIP.local;
  let h = `<div class="bar"><span class="${chip[0]}" id="store-chip">${esc(chip[1])}</span><span class="count">오늘 ${esc(today())}</span></div>`;
  const due = dueList();
  h += '<section class="sec"><h2>오늘 다시 풀 문제</h2>';
  if (!due.length) h += '<p class="quiet lead">오늘 다시 풀 문제는 없습니다. 사다리에서 "힌트 보고 풀었다"나 "풀이를 봤다"로 표시한 문제는 1일, 3일, 7일 뒤에 여기에 나옵니다.</p>';
  else h += '<ul class="list">' + due.map(id => {
    const x = ITEM[id], e = entry(id);
    return `<li class="panel card"><div class="ph"><span class="sn">${x.st.n}</span>${link(x.it.url, x.it.title, 'pt')}<span class="lv">Lv.${esc(x.it.level)}</span><span class="chip q">${STATUS_TXT[e.s]}</span></div>${reviewLine(id, e)}</li>`;
  }).join('') + '</ul>';
  h += '</section>';

  const nx = nextProblem();
  h += '<section class="sec"><h2>다음 문제</h2>';
  if (nx) {
    h += `<div class="panel card"><p class="quiet"><span class="sn">${nx.st.n}</span> ${esc(nx.st.title)}</p>
      <div class="ph">${link(nx.it.url, nx.it.title, 'pt')}<span class="lv">Lv.${esc(nx.it.level)}</span><span class="tag">${esc(nx.it.tool)}</span>${seenChip(nx.it)}</div>
      <p class="quiet">방법 탭의 순서대로 40~50분을 씁니다. 힌트는 사다리에서 엽니다.</p>
      <div class="bar">${B('사다리에서 보기', 'go', nx.it.id, '', 'btn go')}</div></div>`;
  } else h += '<p class="quiet lead">시작 단계부터 10단계까지 모든 문제를 표시했습니다. 방법 탭의 졸업 기준으로 넘어갑니다.</p>';
  h += '</section>';

  const levels = [...new Set(STAGES.flatMap(st => st.items.map(it => it.level)))].sort();
  const cnt = (lv, s) => STAGES.flatMap(st => st.items).filter(it => it.level === lv && (entry(it.id) || {}).s === s).length;
  const fin = lv => STAGES.flatMap(st => st.items).filter(it => it.level === lv && isDone(entry(it.id)) && !dueDate(entry(it.id))).length;
  const tot = lv => STAGES.flatMap(st => st.items).filter(it => it.level === lv).length;
  const cleared = STAGES.filter(st => stageDone(st) === st.items.length).length;
  const kitDone = KIT.filter(it => (entry(it.id) || {}).s === 'kit').length;
  h += `<section class="sec"><h2>진행</h2>
    <p class="lead">통과한 단계 <b>${cleared} / ${STAGES.length}</b>. 시작 단계는 ${startStage()}단계입니다. Kit의 Lv.3 이상은 ${kitDone} / ${KIT.length} 풀었습니다.</p>
    <div class="tw"><table><thead><tr><th>수준</th><th class="num">혼자</th><th class="num">힌트</th><th class="num">풀이 봄</th><th class="num">다시 풀기 끝</th><th class="num">전체</th></tr></thead><tbody>`
    + levels.map(lv => `<tr><td>Lv.${lv}</td><td class="num">${cnt(lv, 'alone')}</td><td class="num">${cnt(lv, 'hint')}</td><td class="num">${cnt(lv, 'answer')}</td><td class="num">${fin(lv)}</td><td class="num">${tot(lv)}</td></tr>`).join('')
    + '</tbody></table></div></section>';

  h += '<section class="sec"><h2>출발점 확인</h2>';
  if (placementDone()) {
    const sc = placementScore();
    h += `<p class="lead">${sc} / ${QN} 맞혔습니다. 추천 시작은 ${recStage(sc)}단계${sc <= 6 ? '이고, 틀린 주제의 교재 장을 먼저 복습합니다' : '입니다'}. 지금 시작 단계는 ${startStage()}단계입니다.</p>
      <div class="bar">${B('결과 보기', 'tab', 'start', '', 'btn')}</div>`;
  } else {
    h += `<p class="lead">아직 하지 않았습니다. 짧은 코드 ${QN}개를 읽고 출력을 고릅니다. 결과로 시작 단계를 정합니다.</p>
      <div class="bar">${B('출발점 확인하기', 'tab', 'start', '', 'btn go')}</div>`;
  }
  h += '</section>';
  return h;
}
function renderStart() {
  let h = `<section class="sec"><h2>출발점 확인</h2>
    <p class="lead">짧은 코드 ${QN}개를 읽고 출력을 고릅니다. 실행하지 말고 머리로 따라갑니다. 고르면 바로 맞았는지 알려 줍니다.</p></section>`;
  const ans = S.placement.ans;
  if (ui.pview < QN) {
    const i = ui.pview, q = DR.placement[i], picked = ans[i], answered = picked != null, ok = okIndex(q);
    h += `<section class="panel card"><div class="bar"><span class="count">${i + 1} / ${QN}</span><span class="tag">${esc(q.topic)}</span></div>
      ${codeBlock(q.code)}
      <p class="q">이 코드를 실행하면 무엇이 나옵니까?</p>
      <div class="opts">${q.options.map((o, j) => {
        let cls = 'opt';
        if (answered && j === ok) cls += ' right';
        else if (answered && j === picked) cls += ' wrong';
        return B(`<span class="k">${'ABCD'[j]}</span><span class="o">${esc(o.t)}</span>`, 'pick', i, j, cls, answered ? ' disabled' : '');
      }).join('')}</div>`;
    if (answered) {
      h += picked === ok
        ? '<p class="fb ok"><b>맞습니다.</b></p>'
        : `<p class="fb no"><b>틀렸습니다.</b> ${esc(q.options[picked].why || '')} 정답은 ${'ABCD'[ok]}입니다. ${link(q.link, q.topic + ' 장 다시 보기')}</p>`;
      h += `<div class="bar">${B(i + 1 < QN ? '다음 문제' : '결과 보기', 'pnext', '', '', 'btn go')}</div>`;
    }
    h += '</section>';
  } else {
    const sc = placementScore(), rec = recStage(sc);
    const missed = DR.placement.filter((q, i) => ans[i] !== okIndex(q));
    h += `<section class="panel card"><h3>결과: ${sc} / ${QN}</h3>
      <p>추천 시작은 <b>${rec}단계</b>입니다. ${sc >= 10 ? '10~12개를 맞히면 1단계에서 시작합니다.' : sc >= 7 ? '7~9개를 맞히면 0단계에서 시작합니다.' : '6개 이하이면 아래 틀린 주제의 교재 장을 먼저 복습하고 0단계에서 시작합니다.'}</p>
      <p>코드를 읽는 힘과 코드를 쓰는 힘은 서로 다른 능력입니다. 이 확인은 읽기만 봅니다. 진짜 확인은 0단계 관문 네 문제를 도움 없이 푸는 것입니다.</p>
      ${missed.length ? `<p class="lab">틀린 주제</p><ul class="bul">${missed.map(q => `<li>${link(q.link, q.topic)}</li>`).join('')}</ul>` : '<p class="quiet">틀린 주제가 없습니다.</p>'}
      <div class="bar">${B('처음부터 다시 하기', 'retake', '', '', 'btn')}</div></section>`;
  }
  h += `<section class="sec"><h2>시작 단계 직접 정하기</h2>
    <p class="quiet lead">추천과 다르게 시작하고 싶으면 고릅니다. 지금은 ${startStage()}단계입니다.</p>
    <div class="acts">${STAGES.map(st => B(`${st.n}단계`, 'setStart', st.n, '', 'btn sm', ` aria-pressed="${st.n === startStage()}"`)).join('')}</div></section>`;
  return h;
}
function renderLadder() {
  const s0 = startStage();
  let h = `<section class="sec"><h2>사다리</h2><p class="lead">단계마다 문제를 위에서부터 풉니다. 힌트는 순서대로 하나씩 열립니다. <span class="chip seen legend">풀이를 본 적 있음</span>이 붙은 문제는 "빈 화면에서 풀었다"로 표시해도 다시 풀기 일정을 거칩니다.</p></section>`;
  for (const st of STAGES) {
    const done = stageDone(st), m = st.items.length;
    h += `<section class="panel stage${st.n === s0 ? ' here' : ''}" id="stage-${st.n}">
      <div class="stage-h"><span class="sn">${st.n}</span><h3>${esc(st.title)}</h3>${st.n === s0 ? '<span class="chip now">시작 단계</span>' : ''}${done === m ? '<span class="chip ok">통과</span>' : ''}<span class="count">${done} / ${m}</span></div>
      <div class="stage-m"><p><span class="lab">목표</span> ${esc(st.goal)}</p><p><span class="lab">통과 기준</span> ${esc(st.exit)}</p>
      ${st.prep && st.prep.length ? `<div class="prep"><span class="lab">먼저 볼 것</span>${st.prep.map(prepLink).join('')}</div>` : ''}</div>
      <ul class="probs">${st.items.map(probRow).join('')}</ul></section>`;
  }
  const parts = [];
  KIT.forEach(it => { if (parts.indexOf(it.part) < 0) parts.push(it.part); });
  h += `<section class="panel card" id="kit-rest"><h3>Kit의 Lv.3 이상</h3><p class="quiet">10단계 뒤에 푸는 나머지 Kit 문제입니다. 다시 풀기 일정 없이 체크만 합니다.</p><div class="kit">`
    + parts.map(part => `<div class="kit-part"><p class="lab">${esc(part)}</p>${KIT.filter(it => it.part === part).map(it => {
      const on = (entry(it.id) || {}).s === 'kit';
      return `<div class="kit-row" id="p-${esc(it.id)}">${B(on ? '풀었음' : '풀었다', 'kit', it.id, '', 'btn sm', ` aria-pressed="${on}"`)}${link(it.url, it.title, 'pt')}<span class="lv">Lv.${esc(it.level)}</span>${seenChip(it)}</div>`;
    }).join('')}</div>`).join('') + '</div></section>';
  return h;
}
function toolScore() { const v = DR.tools.map(q => S.drills.tools[q.id]).filter(x => x && x.pick != null); return [v.filter(x => x.ok).length, v.length]; }
function breakScore() { const v = DR.breakit.map(q => S.drills.breakit[q.id]).filter(x => x && x.pick != null); return [v.filter(x => x.ok).length, v.length]; }
function renderDrills() {
  const ts = toolScore(), bs = breakScore();
  const ps = DR.parsons.filter(p => (S.drills.parsons[p.id] || {}).done).length;
  let h = `<section class="sec"><h2>연습</h2><p class="lead">문제를 풀 때 쓰는 기본기를 따로 연습합니다. 도구를 고르고, 줄을 세우고, 코드를 깨뜨려 봅니다.</p>
    <div class="segs">${[['tools', '도구 고르기', `${ts[0]} / ${DR.tools.length}`], ['parsons', '줄 세우기', `${ps} / ${DR.parsons.length}`], ['breakit', '깨뜨리기', `${bs[0]} / ${DR.breakit.length}`]]
      .map(x => B(`${x[1]} <span class="count">${x[2]}</span>`, 'drill', x[0], '', 'seg', ` aria-pressed="${ui.drill === x[0]}"`)).join('')}</div></section>`;

  // tools
  const ti = ui.ti, tq = DR.tools[ti], tr = S.drills.tools[tq.id], tp = tr && tr.pick != null ? tr.pick : null, tok = okIndex(tq);
  h += `<section class="panel card" id="drill-tools"${ui.drill === 'tools' ? '' : ' hidden'}>
    <div class="bar"><span class="count">${ti + 1} / ${DR.tools.length}</span><span class="count">맞힘 ${ts[0]} / 푼 것 ${ts[1]}</span></div>
    <p class="q">${esc(tq.q)}</p><p class="quiet">어떤 도구를 쓰겠습니까?</p>
    <div class="opts">${tq.options.map((o, j) => {
      let cls = 'opt';
      if (tp != null && j === tok) cls += ' right'; else if (tp != null && j === tp) cls += ' wrong';
      return B(`<span class="k">${'ABCD'[j]}</span><span>${esc(o.t)}</span>`, 'tpick', ti, j, cls, tp != null ? ' disabled' : '');
    }).join('')}</div>
    ${tp == null ? '' : tp === tok ? '<p class="fb ok"><b>맞습니다.</b></p>' : `<p class="fb no"><b>틀렸습니다.</b> ${esc(tq.options[tp].why || '')}</p>`}
    <div class="bar">${B('이전', 'tnav', -1, '', 'btn', ti === 0 ? ' disabled' : '')}${B('다음', 'tnav', 1, '', 'btn go', ti === DR.tools.length - 1 ? ' disabled' : '')}${B('처음부터 다시', 'treset', '', '', 'btn')}</div></section>`;

  // parsons
  const p = puzzle(ui.pz), placed = ui.placed[p.id] || [], full = placed.length === p.lines.length;
  const fl = ui.flash && ui.flash.id === p.id ? ui.flash.idx : null;
  h += `<section class="panel card" id="drill-parsons"${ui.drill === 'parsons' ? '' : ' hidden'}>
    <div class="acts">${DR.parsons.map(x => B(`${esc(x.title)}${(S.drills.parsons[x.id] || {}).done ? ' <span class="count">완성</span>' : ''}`, 'pz', x.id, '', 'btn sm', ` aria-pressed="${x.id === p.id}"`)).join('')}</div>
    <h3>${esc(p.title)}</h3><p>${esc(p.goal)}</p>
    <p class="quiet">줄을 실행 순서대로 누릅니다. 틀린 줄은 잠깐 빨갛게 깜박입니다.</p>
    ${p.setup ? `<p class="lab">주어진 코드</p>${codeBlock(p.setup)}` : ''}
    <p class="lab">세운 줄</p>${codeBlock(placed.map(i => p.lines[i]), '아직 없습니다. 아래에서 첫 줄을 고릅니다.')}`;
  if (!full) {
    h += `<p class="lab">남은 줄</p><div class="opts one">${shuffled(p).filter(i => placed.indexOf(i) < 0).map(i => B(esc(p.lines[i]), 'line', p.id, i, 'opt pl' + (fl === i ? ' flash' : ''))).join('')}</div>`;
  } else {
    h += `<p class="fb ok"><b>완성했습니다.</b> ${esc(p.note)}</p>
      <p class="lab">전체 코드</p>${codeBlock((p.setup ? p.setup.replace(/\n$/, '') + '\n\n' : '') + placed.map(i => p.lines[i]).join('\n'))}
      ${p.tests && p.tests.length ? `<p class="lab">확인용 테스트</p>${codeBlock(p.tests)}` : ''}`;
  }
  h += `<div class="bar">${B('다시 세우기', 'preset', p.id, '', 'btn')}</div></section>`;

  // breakit
  const bi = ui.bi, bq = DR.breakit[bi], br = S.drills.breakit[bq.id], bp = br && br.pick != null ? br.pick : null;
  h += `<section class="panel card" id="drill-breakit"${ui.drill === 'breakit' ? '' : ' hidden'}>
    <div class="bar"><span class="count">${bi + 1} / ${DR.breakit.length}</span><span class="count">맞힘 ${bs[0]} / 푼 것 ${bs[1]}</span></div>
    <h3>${esc(bq.title)}</h3>${codeBlock(bq.code)}<p class="q">${esc(bq.ask)}</p>
    <div class="opts one">${bq.candidates.map((c, j) => {
      let cls = 'opt';
      if (bp != null && c.breaks) cls += ' right'; else if (bp != null && j === bp) cls += ' wrong';
      return B(`<span class="k">${'ABCD'[j]}</span><span class="o">${esc(c.t)}</span>`, 'bpick', bi, j, cls, bp != null ? ' disabled' : '');
    }).join('')}</div>`;
  if (bp != null) {
    h += `${bq.candidates[bp].breaks ? '<p class="fb ok"><b>맞습니다.</b></p>' : '<p class="fb no"><b>이 입력에서는 깨지지 않습니다.</b></p>'}
      <div class="tw"><table class="wide"><thead><tr><th>입력</th><th>실제 결과</th><th>나온 값</th><th>나와야 할 값</th></tr></thead><tbody>
      ${bq.candidates.map(c => `<tr><td><code>${esc(c.t)}</code></td><td>${c.breaks ? '<span class="chip no">깨짐</span> ' : '<span class="chip ok">통과</span> '}${esc(c.result)}</td><td><code>${esc(c.got)}</code></td><td><code>${esc(c.want)}</code></td></tr>`).join('')}
      </tbody></table></div><p class="fb"><b>배울 점.</b> ${esc(bq.lesson)}</p>`;
  }
  h += `<div class="bar">${B('이전', 'bnav', -1, '', 'btn', bi === 0 ? ' disabled' : '')}${B('다음', 'bnav', 1, '', 'btn go', bi === DR.breakit.length - 1 ? ' disabled' : '')}${bp != null ? B('이 문제 다시', 'breset', bi, '', 'btn') : ''}</div></section>`;

  h += `<section class="panel card"><h3>한 줄씩 따라가기</h3><p>재귀, BFS, DP를 한 단계씩 추적하는 연습은 별도 페이지에 있습니다. 다음에 무엇이 꺼내질지 먼저 맞히고 확인합니다.</p><p>${link(TRACE_URL, '꺼내는 순서 열기')}</p></section>`;
  return h;
}
/* A prep link that starts with # points inside this page. A new-tab anchor cannot reach it, so it becomes a button. */
function openDrill(d, pz) { setDrill(d); if (pz) setPuzzle(pz); setTab('drills'); }
function prepLink(p) {
  if (p.url.charAt(0) !== '#') return link(p.url, p.label);
  const d = p.url.slice(1).replace('drill-', '');
  /* "연습 탭의 줄 세우기: 괄호 검사" opens that puzzle, not whichever one was open last. */
  const pz = d === 'parsons' ? DR.parsons.find(x => p.label.endsWith(': ' + x.title)) : null;
  return B(esc(p.label), 'openDrill', d, pz ? pz.id : '', 'btn sm');
}
/* Study pages of one chapter in the site (each link opens the site in a new tab), with its lab blocks. */
function studyCell(r) {
  let h = r.links.length ? r.links.map(x => link(x.url, x.label)).join(', ')
    : `<span class="quiet">${r.card ? '자료 지도 탭의 카드' : '아직 없습니다'}</span>`;
  if (r.blocks) h += `<br><span class="quiet">실험실 블록 ${esc(r.blocks)}개, 예제 ${esc(r.examples)}개</span>`;
  return h;
}
function renderRobotNow() {
  const S = RB.study;
  return `<h2>지금 수업 진도</h2>
    <p class="lead">${esc(RB.lead[0])}</p>
    <p class="lead">${esc(RB.plan[1])}</p>
    <p class="lab">장별 수업 날짜와 자습 페이지</p>
    <div class="tw"><table><thead><tr><th>장</th><th>수업 날짜</th><th>자습 페이지</th></tr></thead><tbody>
    ${S.rows.map(r => `<tr><td>${esc(r.n)}장 ${esc(r.title)}</td><td>${esc(r.dates)}</td><td>${studyCell(r)}</td></tr>`).join('')}
    </tbody></table></div>
    <p class="small">${esc(S.note)}</p>
    <div class="start-link"><span class="lab">사이트</span>${link(S.site.url, S.site.title + ' 열기')}</div>
    <div class="bar">${B('로보틱스 수업 자료 열기', 'tab', 'map', '', 'btn go')}</div>`;
}
function renderRobotics() {
  const C = RB.course, L = RB.lecture;
  let h = `<section class="sec" id="robotics"><h2>로보틱스 수업과 강의 코드</h2>${RB.lead.map(x => `<p class="lead">${esc(x)}</p>`).join('')}`;

  h += `<p class="lab">수업 진도</p><div class="grid2">` + C.chapters.map(c => `<article class="panel card">
      <div class="bar"><span class="chip now">수업 ${esc(c.day)}일차</span><span class="count">3권 ${esc(c.n)}장</span></div>
      <h3>${esc(c.title)}</h3>
      <dl class="kv"><dt>폴더</dt><dd><code>${esc(c.dir)}</code>, ${esc(c.files)}</dd>
      <dt>다루는 것</dt><dd>${c.topics.map(esc).join(', ')}</dd>
      <dt>먼저 알 것</dt><dd>${c.need.map(esc).join(', ')}</dd>
      <dt>맞는 곳</dt><dd>${esc(c.fit)}</dd><dt>읽는 법</dt><dd>${esc(c.tip)}</dd></dl>
      <p class="lab">${c.day === 1 ? '1일차 필수 실습' : `${esc(c.day)}일차 슬라이드 예제`}</p>
      <ul class="bul">${c.must.map(m => `<li><code>${esc(m.file)}</code> ${esc(m.what)}${m.opt ? ` 비교할 옵션은 <code>${esc(m.opt)}</code>입니다.` : ''}</li>`).join('')}</ul>
      <div class="err"><span class="w">확인할 점</span><span>${esc(c.check)}</span></div>
    </article>`).join('') + '</div>';
  h += `<p class="small">수업 안내문은 <code>${esc(C.handout)}</code>, 슬라이드는 <code>${esc(C.slides)}</code>와 <code>${esc(C.slides2)}</code>입니다. 교재 원고는 ${link(C.book.url, C.book.label)}에서 읽습니다.</p>`;
  const S = RB.study;
  h += `<p class="lab">자습 사이트</p><article class="panel card"><p>${esc(S.lead)}</p>
      <ul class="bul">${S.pages.map(x => `<li>${link(x.url, x.label)} ${esc(x.what)}</li>`).join('')}</ul>
      <p>${esc(S.lab)}</p>
      <p class="quiet">${esc(S.en_note).replace(esc(S.en), `<code>${esc(S.en)}</code>`)}</p></article>`;

  h += `<p class="lab">3권 목차와 이 가이드</p>
    <div class="tw"><table><thead><tr><th class="num">장</th><th>제목</th><th>이 가이드와 닿는 곳</th></tr></thead><tbody>
    ${RB.book.rows.map(r => `<tr><td class="num">${esc(r.n)}</td><td>${esc(r.title)}${r.taught ? ` <span class="chip now">수업 ${esc(r.first_day)}</span>` : ''}</td><td>${esc(r.fit)}</td></tr>`).join('')}
    </tbody></table></div><p class="small">${esc(RB.book.note)}</p>`;

  const M = RB.companion;
  h += `<p class="lab">함께 볼 교재</p><article class="panel card"><h3>${esc(M.title)}</h3>${M.lead.map(x => `<p>${esc(x)}</p>`).join('')}
      <div class="start-link"><span class="lab">링크</span>${M.links.map(x => link(x.url, x.label)).join(' ')}</div>
      <div class="tw"><table><thead><tr><th>3권</th><th>Modern Robotics</th></tr></thead><tbody>
      ${M.rows.map(r => `<tr><td>${esc(r.book)}${r.taught ? ' <span class="chip now">수업에서 배움</span>' : ''}</td><td>${esc(r.mr)}</td></tr>`).join('')}
      </tbody></table></div>
      <p>${esc(M.tip)}</p><p class="small">${esc(M.note)}</p>
      <div class="err"><span class="w">확인할 점</span><span>${esc(M.check)}</span></div></article>`;

  h += `<p class="lab">모두의 로보틱스 강의 코드</p><article class="panel card">${L.lead.map(x => `<p>${esc(x)}</p>`).join('')}
      <div class="start-link"><span class="lab">링크</span>${L.links.map(x => link(x.url, x.label)).join(' ')}</div>
      <p class="lab">실행 준비</p><ul class="bul">${L.setup.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
      ${L.checks.map(x => `<div class="err"><span class="w">확인할 점</span><span>${esc(x)}</span></div>`).join('')}</article>`;
  for (const g of L.groups) {
    h += `<p class="lab">${esc(g.when)}</p><p class="quiet">${esc(g.note)}</p><div class="grid2">` + g.items.map(it => `<article class="panel card">
        <div class="bar"><span class="tag">${esc(it.book)}</span><span class="count">파이썬 파일 ${esc(it.py)}개</span></div>
        <h3>${esc(it.title)}</h3>
        <dl class="kv"><dt>폴더</dt><dd><code>${esc(it.dir)}</code></dd>
        <dt>추가 패키지</dt><dd>${it.extra.length ? it.extra.map(esc).join(', ') : '없음'}</dd>
        <dt>읽는 법</dt><dd>${esc(it.tip)}</dd></dl></article>`).join('') + '</div>';
  }
  h += `<p class="lab">나중</p><article class="panel card"><p>${esc(L.later.why)}</p><p class="quiet">${L.later.dirs.map(d => `<code>${esc(d)}</code>`).join(', ')}</p></article>`;

  h += `<p class="lab">사다리와 함께 가는 법</p><article class="panel card"><ul class="bul">${RB.plan.map(x => `<li>${esc(x)}</li>`).join('')}</ul></article>`;
  h += `<p class="small">${esc(RB.coverage)}</p></section>`;
  return h;
}
function renderMap() {
  const V = { '유지': 'chip ok', '고침': 'chip no', '미룸': 'chip mute' };
  let h = renderRobotics();
  h += `<section class="sec"><h2>공부 계획 검토</h2><p class="lead quiet">예전 공부 계획의 항목마다 유지, 고침, 미룸을 정했습니다.</p>
    <div class="panel">${MAT.plan_review.map(r => `<div class="verdict"><span class="${V[r.verdict] || 'chip'}">${esc(r.verdict)}</span><div><p><b>${esc(r.topic)}</b></p><p class="quiet">${esc(r.note)}</p></div></div>`).join('')}</div></section>`;

  h += `<section class="sec"><h2>수업 자료 지도</h2><p class="lead">수업 자료 파일은 내 PC의 수업 자료 폴더에 있습니다. 여기에는 무엇을 언제 어떻게 읽을지만 적었습니다.</p>`;
  for (const w of WHENS) {
    const list = MAT.course.filter(c => c.when === w);
    if (!list.length) continue;
    h += `<p class="lab">${esc(w)}</p><div class="grid2">` + list.map(c => `<article class="panel card">
      <h3>${esc(c.title)}</h3><p class="quiet">${esc(c.topic)}</p>
      <dl class="kv"><dt>파일</dt><dd><code>${esc(c.file)}</code>, ${esc(c.pages)}쪽</dd><dt>맞는 곳</dt><dd>${esc(c.fit)}</dd>
      ${c.need && c.need.length ? `<dt>먼저 알 것</dt><dd>${c.need.map(esc).join(', ')}</dd>` : ''}<dt>읽는 법</dt><dd>${esc(c.tip)}</dd></dl>
      ${c.errors && c.errors.length ? `<p class="lab">자료에서 확인한 오류</p>${c.errors.map(e => `<div class="err"><span class="w">${esc(e.where)}</span><span>${esc(e.what)}</span><span><b>고친 내용</b> ${esc(e.fix)}</span></div>`).join('')}` : ''}
    </article>`).join('') + '</div>';
  }
  h += `<p class="small">${esc(MAT.coverage)}</p></section>`;

  h += `<section class="sec"><h2>링크 정리</h2>`;
  let gi = 0;
  for (const w of WHENS) {
    const list = MAT.links.map((g, i) => [g, i]).filter(x => x[0].when === w);
    if (!list.length) continue;
    h += `<p class="lab">${esc(w)}</p><div class="grid2">` + list.map(([g, i]) => {
      gi++;
      const open = !!ui.more[i];
      return `<article class="panel card"><h3>${esc(g.group)}</h3><p class="quiet">${esc(g.why)}</p>
        <div class="start-link"><span class="lab">여기서 시작</span>${link(g.first.url, g.first.label)}</div>
        ${g.more && g.more.length ? `${B(open ? '접기' : `더 보기 (${g.more.length})`, 'more', i, '', 'btn sm', ` aria-expanded="${open}"`)}
        <ul class="more bul" id="more-${i}"${open ? '' : ' hidden'}>${g.more.map(l => `<li>${link(l.url, l.label)}</li>`).join('')}</ul>` : ''}</article>`;
    }).join('') + '</div>';
  }
  h += '</section>';

  h += `<section class="sec" id="kakao"><h2>카카오톡으로 받은 자료</h2><p class="lead quiet">카카오톡으로 받은 파일을 묶음별로 정리했습니다. 그림은 싣지 않고 내용만 적었습니다.</p>`;
  for (const g of KK.groups) {
    const items = g.files.map(f => KK.items.find(it => it.file === f)).filter(Boolean);
    h += `<article class="panel card"><div class="bar"><span class="count">${esc(g.date)}</span><h3>${esc(g.title)}</h3></div><p>${esc(g.summary)}</p>
      <div class="grid2">${items.map(it => `<div class="card panel">
        <div class="bar"><span class="tag">${esc(it.kind)}</span><span class="chip">${esc(it.when)}</span></div>
        <p><b>${esc(it.title)}</b></p>
        ${it.points && it.points.length ? `<ul class="bul">${it.points.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
        <p class="quiet">맞는 곳: ${esc(it.fit)}</p>
        ${it.check ? `<div class="err"><span class="w">확인할 점</span><span>${esc(it.check)}</span></div>` : ''}
      </div>`).join('')}</div></article>`;
  }
  h += '</section>';
  return h;
}

/* ---------- render ---------- */
const $ = id => document.getElementById(id);
function render() {
  let key = ui.focus;
  if (!key) { try { const ae = document.activeElement; key = ae && ae.getAttribute ? ae.getAttribute('data-k') : null; } catch (e) { key = null; } }
  ui.focus = null;
  $('tabs').innerHTML = renderTabs();
  $('panel-today').innerHTML = renderToday();
  $('panel-start').innerHTML = renderStart();
  $('panel-ladder').innerHTML = renderLadder();
  $('panel-drills').innerHTML = renderDrills();
  $('robot-now').innerHTML = renderRobotNow();
  $('panel-map').innerHTML = renderMap();
  for (const t of TABS) $('panel-' + t[0]).hidden = t[0] !== ui.tab;
  if (key && typeof document.querySelector === 'function') {
    try { const el = document.querySelector('[data-k="' + key.replace(/["\\]/g, '\\$&') + '"]'); if (el && el.focus && !el.disabled) el.focus({ preventScroll: true }); } catch (e) { /* ignore */ }
  }
}
function dispatch(act, a, b) {
  const f = ACT[act];
  if (!f) return;
  f(a, b);
  render();
}
document.addEventListener('click', ev => {
  const t = ev.target && ev.target.closest ? ev.target.closest('[data-act]') : null;
  if (!t || t.disabled) return;
  dispatch(t.getAttribute('data-act'), t.getAttribute('data-a'), t.getAttribute('data-b'));
});
try { if (typeof location !== 'undefined' && location.hash === '#drill-parsons') { ui.tab = 'drills'; ui.drill = 'parsons'; } } catch (e) { /* ignore */ }
render();
initCloud();
