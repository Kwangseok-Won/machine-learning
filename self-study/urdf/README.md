# URDF 편집과 모델 검사

[6장 24차시](https://kwangseok-won.github.io/machine-learning/ch6/index.html#s24) 또는 [URDF 교안 8쪽](https://kwangseok-won.github.io/machine-learning/decks/urdf/index.html#p8)에서 `waist_only` 예제의 **코드 편집**을 누릅니다. [두 링크 팔](https://kwangseok-won.github.io/machine-learning/ch6/index.html#code-two_link_arm.urdf)의 `two_link_arm.urdf`에서도 같은 도구를 사용합니다.

1. `<parent link="base_link"/>`에서 링크 이름을 지우고 따옴표 안에서 **자동 완성** 또는 Ctrl+Space를 누릅니다. 모델에 선언한 링크 이름이 나타납니다.
2. `<child link="link1"/>`을 `<child link="link2"/>`로 고칩니다. 정의되지 않은 링크 이름에 밑줄이 나타납니다. **오류 위치**를 누르면 해당 코드로 이동합니다.
3. **원본 보기**로 수업 코드와 비교합니다. **편집 계속**으로 돌아가면 수정본이 남아 있습니다. **원래대로**를 누르면 수정한 내용을 지우고 수업 코드를 복원합니다.

긴 코드는 코드 영역 안에서 위아래로 스크롤합니다. 편집기의 **복사**와 **수정본 복사**는 화면 밖의 코드도 포함하며 줄 번호는 제외합니다.

## URDF 버전

수업의 ROS 2 Lyrical에 맞춰 [urdfdom 6.0.0의 XSD](https://github.com/ros/urdfdom/blob/6.0.0/xsd/urdf.xsd)를 사용합니다. 브라우저 편집기는 [URDF 버전 규칙](https://github.com/ros/urdfdom/blob/6.0.0/README.md#urdf-versioning)에 따라 `<robot>`의 `version`을 읽고 자동 완성과 검사 기준을 바꿉니다.

| 문서의 버전 | 편집기에서 확인할 내용 |
| --- | --- |
| 생략 또는 `1.0` | 첫 예제의 기본값입니다. `<limit>`에 `effort`와 `velocity`를 적습니다. |
| `1.1` | `<geometry>`에서 `<capsule>`을 쓸 수 있습니다. `<origin>`의 회전은 `rpy` 또는 `quat_xyzw` 중 하나로 지정합니다. |
| `1.2` | `<limit>`에 `acceleration`, `deceleration`, `jerk`를 쓸 수 있습니다. `revolute`와 `prismatic` 관절은 `lower`와 `upper`가 필요합니다. |

브라우저에서는 XSD에서 추출한 요소와 속성 규칙, 벡터 길이, 링크와 관절의 중복 이름, 링크 참조, 루트 링크 수와 순환 등을 검사합니다. 원문에 완전한 URDF가 있는 코드에만 적용합니다. XML 조각과 Xacro 예제는 일반 XML 편집 기능을 유지합니다. 브라우저에서 Xacro 매크로를 실행하거나 외부 메시 파일을 불러오지 않습니다.

## VS Code와 GitHub Actions

[공용 워크스페이스](../mjcf.code-workspace)를 열고 XML by Red Hat 확장을 설치하면 `*.urdf` 파일에 저장소의 XSD를 연결합니다. [MJCF 설정](../mjcf/README.md)도 함께 들어 있습니다. VS Code의 XSD 검사는 여러 URDF 버전의 요소를 함께 허용합니다.

[모델 검사 워크플로](../../.github/workflows/study-urdf.yml)는 예제 원문과 Xacro를 펼친 URDF를 XSD와 `check_urdf`로 검사합니다. 26차시와 28차시에서 팔 길이를 바꿨을 때 관절 위치가 바뀌는지도 확인합니다. [수업의 오류 예제](../robotics/en/06-urdf/b04_urdf_mistakes.py) 세 개는 XSD를 통과해도 `check_urdf`에서 회전 관절의 제한 누락, 없는 링크 참조, 루트 링크 중복을 각각 검출해야 합니다.

`self-study`에서 다음 명령을 실행합니다.

```sh
python -B urdf/generate.py --check
python -B mjcf/generate.py --check
uv run --no-project --python 3.12 --with xacro==2.2.0 --with cmeel-urdfdom==6.0.0 --with lxml==6.1.1 python -B urdf/check_models.py
pnpm test
node portal/test/published_urdf.mjs
```

마지막 명령은 Playwright의 Chromium으로 GitHub Pages를 검사합니다. `COURSE_URL`에 슬래시로 끝나는 로컬 주소를 지정할 수도 있습니다.

## 스키마 갱신

ROS 배포판의 urdfdom을 갱신할 때는 릴리스의 `xsd/urdf.xsd`를 확인하고 이 폴더의 XSD를 해당 버전의 원본 한 개로 교체합니다. [생성기](generate.py)의 버전과 SHA-256, 버전별 편집 규칙과 테스트, 라이선스 표기를 확인합니다. 다음 명령으로 편집기 규칙, 워크스페이스와 배포 파일을 다시 만듭니다.

```sh
python -B urdf/generate.py
python -B mjcf/generate.py
pnpm build
pnpm --filter robotics-slide-figures run licenses
python -B site/build_site.py ch6
```

`urdf-6.0.0.xsd`는 urdfdom의 원본이고 `schema.json`은 이 파일에서 추출한 편집기 규칙입니다. [BSD 3-Clause 라이선스](LICENSE)가 적용됩니다.
