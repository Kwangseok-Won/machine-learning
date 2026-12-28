# MuJoCo XML 모델 검사

## 브라우저에서 연습하기

[4장 13차시](https://kwangseok-won.github.io/machine-learning/ch4/index.html#s13)의 첫 번째 MJCF 예제에서 **코드 편집**을 누릅니다. [로봇 기초 교안 44쪽](https://kwangseok-won.github.io/machine-learning/decks/basics2/index.html#p44), [MuJoCo 교안 12쪽](https://kwangseok-won.github.io/machine-learning/decks/mujoco/index.html#p12), [팀 장면](https://kwangseok-won.github.io/machine-learning/team/index.html#code-desk-v0)에서도 같은 도구를 씁니다.

1. `<worldbody>` 안에 `<bo`를 입력하고 **자동 완성** 또는 Ctrl+Space를 누릅니다. `body`가 후보에 나타납니다.
2. `<geom>`의 `type="sphere"`를 `type="cube"`로 고칩니다. 허용된 값 목록에서 상자는 `box`로 표시됩니다. **오류 위치**를 누르면 해당 코드로 이동합니다.
3. **원래대로**를 누르면 실습을 시작할 때의 코드로 돌아갑니다. 복사한 코드에는 줄 번호가 들어가지 않습니다.

편집기는 원문이 완전한 MJCF 모델일 때만 MuJoCo 규칙을 적용합니다. 브라우저에서는 요소의 위치, 속성 이름, 필수 속성, 허용 값과 벡터 길이 등을 검사합니다. 외부 모델을 불러오거나 물리 시뮬레이션을 실행하지 않습니다. [URDF 모델 검사](../urdf/README.md)에는 ROS의 규칙을 사용합니다.

## VS Code에서 사용하기

[워크스페이스](../mjcf.code-workspace)를 열고 추천 확장인 [XML by Red Hat](https://marketplace.visualstudio.com/items?itemName=redhat.vscode-xml)을 설치합니다. `xml.fileAssociations`가 다음 파일에 저장소 안의 XSD를 연결합니다. 기존 모델에 스키마 주소를 추가할 필요가 없습니다.

| 대상 | 실행 환경의 버전 출처 | 공식 XSD |
| --- | --- | --- |
| 수업 예제를 저장한 `*.mjcf` 파일 | [실험실 기록](../robotics/lab/data/lessons.json)의 `source.class_server.mujoco` | [3.17.0](https://github.com/google-deepmind/mujoco/blob/3.17.0/src/xml/generated/mjcf.xsd) |
| 팀 프로젝트의 `robotics/team/repo/scenes/*.xml` | [uv.lock](../robotics/team/repo/uv.lock)의 `mujoco` | [4.0.1](https://github.com/google-deepmind/mujoco/blob/4.0.1/src/xml/generated/mjcf.xsd) |
| ROS 2의 `*.urdf` 파일 | [ROS 2 Lyrical](https://github.com/ros/rosdistro/blob/master/lyrical/distribution.yaml)의 `urdfdom` | [urdfdom 6.0.0](https://github.com/ros/urdfdom/blob/6.0.0/xsd/urdf.xsd) |

MuJoCo는 스키마 버전 고정을 요구하지 않습니다. 수업에서는 실행 환경에서 지원하는 속성을 제안하려고 버전을 맞춥니다. 예를 들어 `<geom castshadow="false" .../>`의 `castshadow`는 4.0.1에서 지원합니다. 3.17.0에서는 알 수 없는 속성으로 처리합니다.

Xacro 파일은 매크로를 펼쳐서 `.urdf` 파일로 저장한 뒤 검사합니다. 워크스페이스는 `.urdf.xacro` 원본에 URDF 스키마를 연결하지 않습니다.

## 검사와 버전 갱신

[공식 XSD 문서](https://mujoco.readthedocs.io/en/latest/XMLreference.html#xsd-schema)에서 설명하듯이 XSD만으로 모든 제약을 표현할 수 없습니다. [GitHub Actions](../../.github/workflows/study-mjcf.yml)는 완전한 모델을 XSD로 검사한 뒤 MuJoCo로 컴파일하고 한 스텝을 실행합니다. 예를 들어 움직이는 물체에 질량과 관성이 없으면 XSD를 통과해도 컴파일 단계에서 발견합니다.

`self-study`에서 Python 3.11 이상으로 실행합니다. 팀 장면 검사에는 MuJoCo Menagerie에서 SO-101 모델을 받기 위한 인터넷 연결이 필요합니다.

```sh
python -B mjcf/generate.py --check
uv run --no-project --python 3.12 --with lxml==6.1.1 --with mujoco==3.17.0 python -B mjcf/test_models.py
uv run --no-project --python 3.12 --with lxml==6.1.1 --with mujoco==3.17.0 python -B mjcf/check_models.py class
uv run --no-project --python 3.12 --with lxml==6.1.1 --with mujoco==4.0.1 --with mujoco-menagerie==2026.11.4 python -B mjcf/check_models.py team
pnpm test
```

실행 환경을 갱신할 때는 해당 MuJoCo 릴리스의 `src/xml/generated/mjcf.xsd`를 `mjcf/mjcf-<버전>.xsd`로 저장합니다. 원본을 확인하고 `generate.py`의 SHA-256 목록과 버전별 테스트, 라이선스 표기를 갱신합니다. 아래 순서로 워크스페이스 설정, 편집기 규칙, 배포 파일을 다시 만듭니다.

```sh
python -B mjcf/generate.py
pnpm build
pnpm --filter robotics-slide-figures run licenses
python -B site/build_site.py ch4
```

`mjcf-*.xsd`는 Google DeepMind의 [MuJoCo](https://github.com/google-deepmind/mujoco) 릴리스에 포함된 원본입니다. `schema.json`은 두 XSD의 요소와 속성 규칙을 편집기용으로 추출한 파일입니다. [Apache License 2.0](LICENSE)이 적용됩니다.
