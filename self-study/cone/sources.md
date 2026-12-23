# 마찰 원뿔 풀이 페이지의 자료 기록

교안 「학습과현장-1일차_추가 자료」 33쪽과 34쪽의 마찰 원뿔을 푸는 페이지가 쓰는 자료입니다. 2026-12-23에 클라우드 세션에서 읽었습니다. 웹 자료는 받은 사본을 스크래치에 두고 읽었고, 여기에는 요약과 짧은 인용만 적습니다.

## 자료

| 번호 | 자료 | 위치 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|---|
| 1 | 교안 「학습과현장-1일차_추가 자료」(`learn1b`, 128쪽) | 수업 저장소 `docs/` | SHA-256 앞 16자 `a3b4d27be5e41336` | 24~45쪽의 글(교안 키트의 `learn1b.json`)을 모두 읽음. 26~43쪽은 pypdfium2로 1600 px 너비로 그려 그림으로 봄. 33쪽의 선, 34쪽 그래프의 축, 35쪽 왼쪽 그림의 선은 그 그림에서 픽셀로 잼 | 24~45쪽 끝까지. 나머지 쪽은 읽지 않음 |
| 2 | 교재 『파이썬 완전 백과사전』 3권 15장 원고 | 교재 저장소 `manuscript-vol3/chapters/15-manipulation.md` | 커밋 `7d15f7a`(2026-12-22) | 글로 읽음 | 들어가며, 15.1절, 15.2절 끝까지. 15.4절부터는 15.2절이 가리키는 곳만 |
| 3 | 교재 3권 4.3절 원고(비탈) | 같은 저장소 4장 | `7d15f7a` | 글로 읽음 | 4.3절 끝까지 |
| 4 | 수업 코드 `집게.py`, `집게시험장면.py`, `b03`, `b04`, `b05`, `lab2.py`와 4장 `b09_slope.py` | 수업 저장소 `src/15-manipulation`, `src/04-mujoco-basics` | 앞의 다섯은 `84266b6`(2026-12-15), `lab2.py`는 `cf7741d`(2026-12-16), `b09`는 `8f282a7`(2026-11-19) | 끝까지 읽고 스크래치 사본에서 돌림. 교재 저장소의 `build-src/vol3/v3c15`와 같은 이름의 다섯 파일은 바이트까지 같음 | 끝까지 |
| 5 | MuJoCo 문서: Computation(접촉, 마찰 원뿔, 부드러운 접촉, 알고리즘), Modeling(접촉 매개변수, Preventing slip, 기본값 조정), XML reference(`option`의 `cone`, `impratio`, `fricmix`, `geom`의 `condim`, `friction`), API reference(`mj_contactForce`) | `https://mujoco.readthedocs.io/en/stable/` | stable = 4.2.0(2026-12-16). 같은 문장이 4.0.1과 3.17.0의 문서에도 있는지 견줌 | HTML을 받아 글로 바꿔 읽음 | 적은 절은 끝까지. 문서 전체는 아님 |
| 6 | Modern Robotics 12.2.1절 영상 쪽과 대본 | `https://modernrobotics.northwestern.edu/nu-gm-book-resource/12-2-1-friction/` | 2026-12-23에 받은 쪽 | 글로 읽음 | 대본 끝까지 |
| 7 | Modern Robotics(2017년 5월 공개본) 484~487쪽, 그림 12.18 | 공개 PDF | SHA-256 앞 16자 `ba8b441e970173d0` | 글과 485쪽 그림 | 12.2.1절 끝까지 |
| 8 | 영문 위키백과 "Friction" | `en.wikipedia.org` | 판 1390799154 | MediaWiki API로 받은 위키 글 | 글 끝까지. 마찰 계수 표는 훑어봄 |
| 9 | Stanford CS237B 5강 노트 | `https://web.stanford.edu/class/cs237b/pdfs/lecture/lecture_5.pdf` | SHA-256 앞 16자 `e0ac7ee4733fa3ce`, 7쪽 | 글과 3쪽 그림(그림 5.2) | 7쪽 끝까지 |
| 10 | 학습자가 만든 레슨 「마찰 원뿔과 force closure」 | 공개 저장소와 `https://kwangseok-won.github.io/ai-robotics-study/docusaurus/lessons/friction-cone/` | 저장소 커밋 `95fa900` | 무엇을 다루는지 알기 위해 읽음. 가운데의 증명과 코드는 훑어봄 | 일부 |
| 11 | 수업 용어 기준 `hbkb/terms.json`과 2026-12-15의 용어 결정 | `self-study/` | 이 작업 트리의 판 | 접촉, 좌표계 용어를 찾음 | 일부 |

- 10번은 지도로만 썼습니다. 이 페이지의 사실은 1~9번에서 직접 확인했고, 글과 코드는 하나도 옮기지 않았습니다(그 저장소의 코드는 AGPL입니다). 이론을 더 알고 싶은 사람을 위해 9절에서 링크합니다.
- 읽지 못한 자료는 없습니다.

## 페이지가 문서에서 가져온 말

영어 원문은 확인하기 위해 짧게만 적습니다. 페이지에는 우리말로 풀어 썼습니다.

| 페이지 | 문서 | 원문 |
|---|---|---|
| 5절 "각뿔의 모서리가 모두 원뿔 안" | Computation, Friction cones | "all basis vectors lie within the elliptic friction cone we are approximating" |
| 5절 "마찰 방향을 몇 배 단단하게", "마찰 계수를 키우지는 않는다", "각뿔과 함께 쓰는 것은 권하지 않는다" | XML reference, `impratio` | "reducing slow slippage without increasing the actual friction coefficient", "it is not recommended to use high impratio values with pyramidal cones" |
| 5절 "되돌리는 힘이 없고 빠르기에 맞서는 힘만", "예상된 동작" | Modeling, Preventing slip(Slow slippage) | "friction dimensions have no position residual and are purely damped", "This is expected behavior" |
| 5절 "문서가 권하는 설정" | Modeling, 기본값 조정 | `cone="elliptic"`, impratio "10 for manipulation"(4.0.1 문서부터 있고 3.17.0 문서에는 없음. 나머지 문장은 세 판에 모두 있음) |
| 1절 "미끄러지기 시작하면 마찰이 조금 줄기도 합니다" | Modern Robotics 484쪽(MuJoCo 문서가 아님) | "Often two friction coefficients are defined, a static friction coefficient μs and a kinetic (or sliding) friction coefficient μk, where μs ≥ μk" |
| 4절 "첫 축이 면에 수직인 방향" | API reference, `mj_contactForce`와 접촉의 `frame` | 접촉 좌표계의 첫 축이 법선이고, 힘은 첫 도형에서 둘째 도형으로 작용함 |

이 말들은 모두 실행으로도 확인했습니다. 각뿔의 한계는 방향 13개에서 쟀고, impratio 10에서 흐르는 빠르기는 원뿔 설정에서 정확히 10분의 1이었습니다(`data.json`의 `limit`, `creep_rate`). 39쪽의 0.5 kg 상자를 기본 설정으로 들면 이 흐름 때문에 3.0 N(최소의 1.22배)에서도 놓칩니다(`lab2_default`).

## 자료끼리의 관계에서 확인한 것

- 교재와 교안 34쪽은 접촉점이 **받는** 힘(손가락이 상자에 주는 힘)을 그립니다. Modern Robotics 그림 12.18과 CS237B 그림 5.2도 물체 안쪽으로 원뿔을 엽니다. 교안 33쪽은 손가락 없이 면 바깥쪽에 원뿔을 세웁니다.
- 교재의 b04 출력은 열 이름을 "타원 원뿔 + impratio=10"이라고 적고, 교안 32쪽은 "타원"이라고 줄여 적습니다.
- 교재는 "수직축"을 "접촉면에 수직인 축"이라고 먼저 풀고 씁니다. 교안 34쪽은 "수직축"만 적습니다.
