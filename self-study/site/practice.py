"""Chapter experiments that need no local robot hardware."""

from html import escape
from textwrap import dedent

# Each entry has a title, a prompt, a complete program and its initial output.
CHAPTERS = {
    "ch1": (
        "목표까지 남은 거리",
        "gain을 0.5에서 1.2로 바꾸고 위치가 목표 1 m를 처음 넘어서는 시점을 찾습니다.",
        """
        gain = 0.5
        position = 0.0
        for step in range(4):
            position += gain * (1 - position)
            print(round(position, 4))
        """,
        "0.5\n0.75\n0.875\n0.9375",
    ),
    "ch2": (
        "좌표계의 회전",
        (
            "점 (2, 1)을 원점 둘레로 돌립니다. "
            "90도를 \u221290도로 바꾸면 어느 좌표의 부호가 달라질까요?"
        ),
        """
        from math import cos, sin, radians

        angle = radians(90)
        x, y = 2, 1
        u = x * cos(angle) - y * sin(angle)
        v = x * sin(angle) + y * cos(angle)
        print(round(u, 3), round(v, 3))
        """,
        "-1.0 2.0",
    ),
    "day2": (
        "두 링크의 끝점",
        (
            "어깨 각도를 고정하고 팔꿈치 각도만 90도에서 0도로 바꿉니다. "
            "링크 길이의 단위는 m입니다."
        ),
        """
        from math import cos, sin, radians

        shoulder, elbow = radians(0), radians(90)
        x = 0.4 * cos(shoulder) + 0.3 * cos(shoulder + elbow)
        y = 0.4 * sin(shoulder) + 0.3 * sin(shoulder + elbow)
        print(round(x, 3), round(y, 3))
        """,
        "0.4 0.3",
    ),
    "ch4": (
        "시뮬레이션 시간 간격",
        (
            "자유 낙하를 반암시적 오일러 방법으로 계산합니다. "
            "steps를 10에서 100으로 바꾸고 1초 뒤 낙하 거리를 이론값 4.905 m와 "
            "비교합니다."
        ),
        """
        steps = 10
        dt = 1 / steps
        speed = distance = 0
        for _ in range(steps):
            speed += 9.81 * dt
            distance += speed * dt
        print(round(distance, 5))
        """,
        "5.3955",
    ),
    "ch5": (
        "구독자가 읽을 수 있는 메시지",
        (
            "ROS 2의 Keep Last를 길이가 제한된 큐로 단순화합니다. "
            "깊이를 2에서 4로 바꿔 마지막까지 남는 번호를 비교합니다."
        ),
        """
        from collections import deque

        depth = 2
        queue = deque(maxlen=depth)
        for sequence in range(1, 6):
            queue.append(sequence)
        print(list(queue))
        """,
        "[4, 5]",
    ),
    "ch6": (
        "URDF의 관절 제한",
        (
            "관절의 하한과 상한을 XML에서 읽습니다. "
            "요청 각도를 1.2 rad에서 \u22121.0 rad로 바꾸고 허용 범위를 확인합니다."
        ),
        """
        import xml.etree.ElementTree as ET

        limit = ET.fromstring('<limit lower="-0.5" upper="0.8"/>')
        lower, upper = float(limit.get("lower")), float(limit.get("upper"))
        request = 1.2
        print(max(lower, min(request, upper)))
        """,
        "0.8",
    ),
    "ch7": (
        "엔코더로 각도 읽기",
        (
            "한 바퀴를 4,096칸으로 나누는 엔코더를 가정합니다. "
            "count를 바꿔 45도가 되는 값을 찾습니다."
        ),
        """
        ticks_per_turn = 4096
        count = 1024
        degrees = 360 * count / ticks_per_turn
        print(degrees)
        """,
        "90.0",
    ),
    "ch8": (
        "칼만 필터의 측정 갱신",
        (
            "거리 예측은 1 m, 측정값은 0.8 m입니다. "
            "측정 잡음의 분산을 0.01에서 0.16으로 바꿔 추정값을 비교합니다."
        ),
        """
        prediction, measurement = 1.0, 0.8
        variance, noise = 0.04, 0.01
        gain = variance / (variance + noise)
        estimate = prediction + gain * (measurement - prediction)
        print(round(gain, 3), round(estimate, 3))
        """,
        "0.8 0.84",
    ),
    "ch9": (
        "영상 좌표에서 거리 구하기",
        (
            "핀홀 카메라의 주점에서 오른쪽으로 60 px 떨어진 점입니다. "
            "깊이를 두 배로 늘리면 카메라 좌표 x는 어떻게 될까요?"
        ),
        """
        focal_px = 600
        u, center = 380, 320
        depth_m = 1.5
        x = (u - center) * depth_m / focal_px
        print(x)
        """,
        "0.15",
    ),
    "ch10": (
        "두 카메라로 깊이 추정하기",
        (
            "수평으로 나란한 카메라의 간격은 0.2 m입니다. "
            "오른쪽 영상의 x 좌표를 260 px에서 290 px로 바꾸고 깊이를 비교합니다."
        ),
        """
        left_x, right_x = 320, 260
        focal_px, baseline_m = 600, 0.2
        disparity = left_x - right_x
        if disparity > 0:
            print(focal_px * baseline_m / disparity)
        """,
        "2.0",
    ),
    "ch11": (
        "두 스캔의 이동량",
        (
            "서로 짝이 맞는 점 세 개에서 x 방향 이동량의 평균을 구합니다. "
            "마지막 관측값 2.5를 3.1로 바꾸고 오차를 봅니다."
        ),
        """
        target = [1, 2, 3]
        source = [0.5, 1.5, 2.5]
        shifts = [a - b for a, b in zip(target, source)]
        print(round(sum(shifts) / len(shifts), 3))
        """,
        "0.5",
    ),
    "ch12": (
        "제어기와 토크 한계",
        (
            "비례 제어기가 요청한 토크와 모터의 한계 5 N·m를 비교합니다. "
            "kp를 20에서 10으로 낮춰 봅니다."
        ),
        """
        kp = 20
        error_rad = 0.4
        limit = 5
        requested = kp * error_rad
        actual = max(-limit, min(requested, limit))
        print(requested, actual)
        """,
        "8.0 5",
    ),
    "ch13": (
        "장애물을 돌아가는 최단 경로",
        (
            "가중치가 같은 간선을 너비 우선 탐색으로 따라갑니다. "
            "blocked를 빈 집합으로 바꿔 경로가 짧아지는지 확인합니다."
        ),
        """
        from collections import deque

        graph = {"A": "BC", "B": "D", "C": "E", "E": "D", "D": ""}
        blocked = {"B"}
        queue = deque(["A"])
        seen = {"A"}
        while queue:
            path = queue.popleft()
            if path[-1] == "D":
                print(path)
                break
            for node in graph[path[-1]]:
                if node not in seen | blocked:
                    seen.add(node)
                    queue.append(path + node)
        """,
        "ACED",
    ),
    "ch14": (
        "순수 추종의 회전 속도",
        (
            "목표점을 로봇 앞쪽 0.8 m, 왼쪽 0.6 m에 둡니다. "
            "y의 부호를 바꾸고 각속도(rad/s)가 어떻게 변하는지 봅니다."
        ),
        """
        speed = 0.5
        x, y = 0.8, 0.6
        curvature = 2 * y / (x * x + y * y)
        print(round(speed * curvature, 3))
        """,
        "0.6",
    ),
    "ch15": (
        "미끄러지지 않는 조건",
        (
            "두 접촉면이 각각 5 N으로 물체를 누릅니다. "
            "마찰계수를 0.4에서 0.2로 내리면 무게 3 N을 지탱할 수 있을까요?"
        ),
        """
        friction = 0.4
        normal_per_finger = 5
        weight = 3
        max_force = 2 * friction * normal_per_finger
        print(max_force, max_force >= weight)
        """,
        "4.0 True",
    ),
    "ch16": (
        "한 단계 앞의 비용 비교",
        (
            "위치에 입력을 더하는 간단한 모델입니다. "
            "입력 비용의 가중치를 0.1에서 3으로 키우면 어떤 입력을 고를까요?"
        ),
        """
        position = 1.0
        weight = 0.1
        actions = [-1.0, -0.5, 0.0]

        def cost(u):
            return (position + u) ** 2 + weight * u ** 2

        print(min(actions, key=cost))
        """,
        "-1.0",
    ),
    "ch17": (
        "미래 보상 할인하기",
        (
            "마지막에만 보상을 받습니다. "
            "할인율을 0.9에서 0.5로 낮추고 첫 단계의 수익을 비교합니다."
        ),
        """
        rewards = [0, 0, 1]
        gamma = 0.9
        value = 0
        for reward in reversed(rewards):
            value = reward + gamma * value
        print(round(value, 3))
        """,
        "0.81",
    ),
    "ch18": (
        "행동 복제의 오차",
        (
            "세 시점의 전문가 행동과 예측 행동을 비교합니다. "
            "마지막 예측을 0.6으로 바꿔 평균 제곱 오차가 줄어드는지 확인합니다."
        ),
        """
        expert = [0.2, 0.4, 0.6]
        predicted = [0.2, 0.5, 0.8]
        errors = [(a - b) ** 2 for a, b in zip(expert, predicted)]
        print(round(sum(errors) / len(errors), 4))
        """,
        "0.0167",
    ),
    "ch19": (
        "언어 지시와 물체 후보",
        (
            "이미 인식한 물체 목록에서 색과 종류를 모두 확인합니다. "
            "지시를 파란 상자로 바꾸면 어떤 후보가 남을까요?"
        ),
        """
        objects = [(1, "red", "cup"), (2, "red", "box"), (3, "blue", "box")]
        target = ("red", "box")
        matches = [i for i, color, kind in objects if (color, kind) == target]
        print(matches)
        """,
        "[2]",
    ),
    "ch20": (
        "시뮬레이션과 실제 성공률",
        (
            "두 환경의 시도 횟수가 다릅니다. "
            "실제 성공 횟수를 14에서 17로 늘리고 성공률의 차이를 %p로 비교합니다."
        ),
        """
        simulation = 90 / 100
        real = 14 / 20
        print(round(100 * (simulation - real), 1))
        """,
        "20.0",
    ),
    "ch21": (
        "배달 뒤 남은 배터리",
        (
            "로봇 현장으로 1일차 49쪽의 배달 기록입니다. 100%에서 출발해 "
            "1초에 0.1퍼센트포인트, 1 m에 1퍼센트포인트를 씁니다. "
            "같은 거리를 가면서 10초 더 기다리면 잔량은 몇 %가 될까요?"
        ),
        """
        elapsed_s = 56.9
        distance_m = 22.4
        used = 0.1 * elapsed_s + 1.0 * distance_m
        print(round(100 - used, 2))
        """,
        "71.91",
    ),
    "ch22": (
        "멈출 때까지 이동한 거리",
        (
            "로봇 현장으로 2일차 35쪽과 38쪽을 비교합니다. 지연 시간에는 속도가 일정합니다. "
            "이후에는 일정한 크기로 감속합니다. 초속 1 m를 1.04 m로 바꾸면 "
            "정지 거리가 0.8 m를 넘을까요?"
        ),
        """
        speed_mps = 1.0
        delay_s = 0.25
        deceleration_mps2 = 1.0
        coasting_m = speed_mps * delay_s
        braking_m = speed_mps ** 2 / (2 * deceleration_mps2)
        print(round(coasting_m + braking_m, 4))
        """,
        "0.75",
    ),
    "ch23": (
        "자세를 기록하는 값과 자유도",
        (
            "로봇 현장으로 3일차 13쪽의 모형입니다. 자유롭게 움직이는 블록마다 "
            "위치 3개와 회전을 나타내는 쿼터니언(quaternion) 성분 4개를 저장합니다. "
            "블록을 8개로 늘리면 qpos 길이와 자유도는 각각 얼마일까요?"
        ),
        """
        joints = 6 + 2
        blocks = 5
        qpos_size = joints + blocks * (3 + 4)
        degrees_of_freedom = joints + blocks * (3 + 3)
        print(qpos_size, degrees_of_freedom)
        """,
        "43 38",
    ),
    "ch24": (
        "명령 뒤 반복되는 시각 도장",
        (
            "로봇 현장으로 4일차 17쪽에서 다룬 드라이버의 예입니다. "
            "명령 직전보다 큰 시각 도장(timestamp)이 두 번 연속 같아지는 첫 값을 찾습니다. "
            "마지막 7을 8로 바꾸면 왜 None이 나올까요?"
        ),
        """
        before_s = 5
        stamps_s = [5, 5, 6, 7, 7]
        repeated_s = None
        for first, second in zip(stamps_s, stamps_s[1:]):
            if first > before_s and first == second:
                repeated_s = first
                break
        print(repeated_s)
        """,
        "7",
    ),
}


def starter(key: str | None = None) -> str:
    if key:
        title, task, code, expected = CHAPTERS[key]
    else:
        title = "자유 연습장"
        task = (
            "교안을 보며 여기에 직접 코드를 작성합니다. "
            "시작 예제는 0.1과 0.2의 합입니다. "
            "round()를 써서 소수 첫째 자리까지 출력해 보세요."
        )
        code, expected = "print(0.1 + 0.2)", "0.30000000000000004"
    return (
        '<details class="py-practice" id="python-practice">'
        f"<summary>Python 실습 · {escape(title)}</summary>\n"
        f"<p>{escape(task)}</p>\n"
        "<p>먼저 Python 실행을 누릅니다. "
        "코드 편집으로 값을 바꾼 뒤 수정본 실행을 누릅니다. "
        "Pyodide가 브라우저에서 계산합니다. 직접 확인한 코드만 실행하세요.</p>\n"
        f'<pre data-lang="python"><code>{escape(dedent(code).strip())}</code></pre>\n'
        "<p>처음 실행한 결과와 비교하세요.</p>"
        f'<pre class="out">{escape(expected)}</pre>\n</details>'
    )
