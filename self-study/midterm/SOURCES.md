# 중간고사 풀이 보충의 자료 지도

이 문서는 풀이를 쓰는 단계와 검토하는 단계가 읽는 자료 지도입니다. 장마다 무엇을 먼저 읽고 무엇을 링크할지 적었습니다. 2026-12-07에 단계 `midterm:map`이 만들었습니다. 기계가 읽는 같은 내용은 `midterm/data/sources.json`에 있습니다.

- 원고 커밋: `playideas/python-book` main의 `ef89393f254f7315fe31dcdd8f7fc12eabe488b8` (2026-10-25 21:30 UTC). 세 권 모두 이 커밋의 원고를 씁니다.
- 경로 표기: `SP` = `C:/opt/sesac/machine-learning-self-study/self-study`, `M` = `SP/midterm`, `R` = `SP/robotics`.
- 원고 본문은 CC BY-NC-SA 4.0, 코드는 MIT입니다.

## 1. 자료가 있는 곳

| 자료 | 위치 | 쓰는 법 |
|---|---|---|
| 1권 원고 20장 | `M/web/vol1/NN-*.md` | 1권 문항의 1차 근거 |
| 2권 원고 21장 | `M/web/vol2/NN-*.md` | 2권 문항의 1차 근거 |
| 3권 원고 1~12장 | `SP/guide/web/vol3/NN-*.md` | 3권 문항의 1차 근거. 같은 커밋의 파일과 sha256이 모두 같아서 `M/web/vol3/`은 만들지 않았습니다 |
| 원고의 제목과 앵커 | `M/data/sources.json`의 `books[].chapters[].headings` | `level`, `text`, `anchor`, `line`(원고의 행 번호) |
| 사이트 페이지의 절 | `SP/site/anchors.json`, `sources.json`의 `site` | 링크할 수 있는 id와 제목 |
| 3권 수업 노트 | `R/day2/notes.md`, `R/ch4/notes.md` ~ `R/ch12/notes.md` | 차시별 절의 행 범위는 아래 3권 부분과 `sources.json`의 `site[].notes` |
| 3권 상태 파일 | `R/ch4/STATE.md` ~ `R/ch12/STATE.md` | 교안과 원고의 오류, 실행 결과와 교안 숫자의 차이 |
| 3권 영문 코드와 실행 결과 | `R/en/<NN-name>/` (`README.md` 파일 대응표, `outputs/` 검증된 출력) | 코드 문항의 출력 확인 |
| 교안 글 | `SP/decks/data/<id>.json`의 `pages[n-1].text` | 교안 쪽의 글. `est`는 고친 글 `SP/decks/fixed/est.json`이 따로 있습니다 |
| 수업 진도 | `R/course-index/data.json` (`chapters`, `decks[].sessions`) | 차시, 날짜, 교안 쪽 범위 |
| 강의 자료(검증용) | `C:/opt/sesac/machine-learning`, `C:/opt/sesac/robotics` | 읽기만 합니다. 사이트에서 링크할 수 없습니다 |

원고에서 절을 찾는 법은 이렇습니다.

```python
import json
src = json.load(open("C:/opt/sesac/machine-learning-self-study/self-study/midterm/data/sources.json", encoding="utf-8"))
ch = src["books"][1]["chapters"][4]          # vol. 2, chapter 5
for h in ch["headings"]:
    if h["level"] == 2:
        print(h["line"], h["text"], h["anchor"])
```

## 2. 링크 쓰는 법 (함께 보기)

`### 함께 보기`의 한 줄은 `- [종류:대상] 한국어 설명`입니다. 페이지 빌드가 대상이 있는지 확인하고, 없으면 멈춥니다. 링크 설명에는 그 절이 이 문항의 무엇을 가르치는지 적습니다.

| 종류 | 형식 | 예 |
|---|---|---|
| 원고 절 | `[book:<권>/<장>#<앵커>]` | `- [book:1/9#93-자기-자신을-부르는-함수-재귀] 1권 9.3절 재귀: 기저 사례와 호출 스택` |
| 사이트 절 | `[site:<키>#<id>]`, 페이지 맨 위는 `[site:<키>]` | `- [site:ch8#s2] 8장 2차시: 상보 필터와 1차원 칼만 필터` |
| 교안 쪽 | `[deck:<id>#p<쪽>]` | `- [deck:est#p22] 칼만 필터의 예측과 갱신을 한 쪽에 정리한 교안 (8.3절)` |
| 다른 문항 | `[q:<번호>]` | `- [q:187] 점 로봇의 비례 이득을 묻는 187번` |
| 다른 1차 자료 | `[url:<https 주소>]` | `- [url:https://docs.python.org/3/reference/simple_stmts.html#the-nonlocal-statement] nonlocal 문의 언어 참조` |

원고 앵커 예 (모두 `sources.json`에서 복사한 값입니다).

- `[book:2/5#56-연쇄-법칙-기울기가-거꾸로-흐르는-이유]` 2권 5.6절
- `[book:2/12#122-점수를-d의-제곱근으로-나누는-이유]` 2권 12.2절
- `[book:3/3#35-야코비안-관절-속도와-손끝-속도]` 3권 3.5절
- `[book:3/8#83-1차원-칼만-필터-예측하고-고치고]` 3권 8.3절
- `[book:3/10#106-사진-한-장의-3d-깊이-모호성과-hmr]` 3권 10.6절

지킬 것은 이렇습니다.

1. 원고 앵커는 손으로 만들지 않습니다. `sources.json`의 `anchor`를 그대로 씁니다. 앵커 규칙은 GitHub과 같습니다. 소문자로 바꾸고, 글자, 숫자, `_`, `-`, 빈칸 밖의 문자를 지우고(마침표, 쌍점, 괄호, `①`, `²`, `×`, `·`도 지워집니다), 빈칸마다 `-`로 바꾸고, 같은 제목이 다시 나오면 `-1`, `-2`를 붙입니다. 코드 블록 안의 `#` 줄은 제목이 아닙니다. 19개 장(1권 4, 2권 11, 3권 4)을 GitHub Markdown API로 그려 모든 앵커가 같은 것을 확인했습니다(`M/tools/headings.py --check-github`).
2. 사이트 id는 `SP/site/anchors.json`에 있는 것만 씁니다. 사이트에 합류한 페이지 키는 `index`, `day2`, `ch4`~`ch12`, `depth`, `team`, `wiki`, `materials`, `trainer`, `linalg`, `rank`, `detgrad`, `symbols`, `labcopy`입니다. `anchors.json`에 있는 `guide`는 사이트 페이지가 아닙니다(혼자 푸는 사다리는 별도 아티팩트입니다).
3. 장 페이지 `ch4`~`ch9`의 id는 차시 단위(`s13`, `s1`처럼)와 `before`, `terms`, `quiz`, `files`, `next` 같은 몇 개입니다(`ch5`에는 `terms-slides`, `appendix-b`도 있습니다). 절 단위 id는 `day2`(`s31`~`s310`), `ch10`, `ch11`, `ch12`, `depth`에 있습니다. 같은 id라도 페이지마다 뜻이 다릅니다(`ch5#s21`은 QoS, `ch7#s21`은 전기와 모터).
4. 교안 쪽은 1부터 셉니다. 같은 수업의 판이 여럿이면 최신 판을 링크합니다. 7장은 `hw`(개선본), 8장은 `est`(보강판), 9장과 10장은 `vision2`(보충 자료 추가판), 6장 28차시는 `urdf`와 보강 `urdf28`입니다. 다른 판의 쪽은 확인에만 씁니다.
5. 링크 대상의 내용을 읽고 나서 링크합니다. 제목만 보고 고르지 않습니다.

## 3. 확인하는 법

- 코드 문항: 문항의 코드를 자기 스크래치 폴더에 파일로 쓰고 `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 C:/opt/sesac/machine-learning/.venv/Scripts/python.exe -I <파일>`로 실행합니다(Python 3.14.10). 출력은 `### 해 보기`에 찍힌 그대로 옮깁니다.
- 1권과 2권의 인쇄본 PDF가 강의 자료에 있습니다. `C:/opt/sesac/machine-learning/docs/python-encyclopedia-vol1-python.pdf`(1,134쪽)와 `python-encyclopedia-vol2-pytorch.pdf`(1,120쪽)이고, 2026-10-22에 만든 판입니다. 원고 커밋은 2026-10-25입니다. 차례를 몇 곳 맞춰 보니 같았습니다(1권 6.6~6.9절, 2권 4.11~4.12절). 문항이 원고에 없는 문장을 인용하면 이 PDF에서 찾고, 찾은 쪽을 `출처`에 적습니다.
- 2권 예제 코드: `C:/opt/sesac/machine-learning/docs/dl/예제코드/<NN-name>/`에 원고의 코드 블록이 블록 하나당 파일 하나로 있습니다(1~15장만 있고 16~21장은 없습니다). 파일 맨 위 주석에 원고의 절과 행 번호가 있습니다. 원본은 Python 3.12와 PyTorch 2.14.1로 출력을 만들었습니다. 이 PC의 `PY`는 PyTorch 2.15라서 난수에 기대는 숫자는 다를 수 있습니다. 실행은 스크래치 복사본에서만 합니다.
- 3권 코드: `R/en/<NN-name>/outputs/`의 출력이 검증된 결과입니다. 영문판은 원본과 같은 숫자를 냅니다(각 `README.md`의 확인 기록). 원본은 `C:/opt/sesac/robotics/src/<NN-name>/`(읽기 전용)이고, 실행하려면 스크래치로 복사합니다. MuJoCo가 필요한 코드는 `PY`에 MuJoCo가 없으니 `outputs/`를 씁니다.
- 3권 교안과 원고의 오류: 장 페이지의 `#before` 절(고쳐 읽을 곳, 숫자 차이)과 그 장의 `STATE.md`에 모여 있습니다. 문항이 교안의 틀린 숫자를 따랐는지 여기서 먼저 봅니다.

## 4. 1권 파이썬 (문항 1~120)

1권은 원고가 거의 유일한 근거입니다. 사이트에는 1권을 가르치는 페이지가 거의 없습니다. 실행 결과 문항(1~60번)은 직접 실행한 출력으로, 개념 문항(61~120번)은 원고의 절과 docs.python.org로 확인합니다. 링크는 원고 절이 중심이고, 언어 규칙에는 `url:`로 Python 공식 문서를 드물게 씁니다.

| 장 | 원고 (`M/web/vol1/`) | 사이트에서 링크할 곳 |
|---|---|---|
| 1 파이썬 첫 걸음 | `01-python-first-steps.md` | 없음 |
| 2 변수와 데이터 | `02-variables-data.md` | 없음 |
| 3 연산과 표현식 | `03-operators.md` | 없음 |
| 4 조건문과 분기 | `04-control-flow.md` | 없음 |
| 5 반복문과 루프 | `05-loops.md` | 없음 |
| 6 리스트와 튜플 | `06-lists-tuples.md` | 없음 |
| 7 딕셔너리와 집합 | `07-dictionaries-sets.md` | 없음 |
| 8 고급 데이터 구조 | `08-advanced-data-structures.md` (deque 596행, Counter 674행) | `[site:trainer#frame-title]` 꺼내는 순서: `deque`의 `popleft`와 `pop`이 BFS와 DFS를 가르는 모습, `Counter`로 경우의 수 세기 |
| 9 함수 | `09-functions.md` (9.2 스코프 182행, global과 nonlocal 221행, 9.3 재귀 251행) | `[site:trainer#frame-title]` 재귀 호출이 스택에 쌓이고 풀리는 순서, `nonlocal answer` |
| 10 함수형 프로그래밍 | `10-functional-programming.md` (10.5 클로저와 스코프 927행) | `[site:trainer#frame-title]` 중첩 함수에서 바깥 변수를 고치는 `nonlocal` |
| 11 객체 지향 프로그래밍 | `11-object-oriented-programming.md` | 없음 |
| 12 파일과 예외 처리 | `12-files-exceptions.md` | 없음 |
| 13 상속과 다형성 | `13-inheritance-polymorphism.md` | 없음 |
| 14 모듈과 패키지 | `14-modules-packages.md` | 없음 |
| 15 반복자, 제너레이터, 코루틴 | `15-iterators-generators-coroutines.md` | 없음 |
| 16 메타프로그래밍과 고급 기법 | `16-metaprogramming-advanced.md` | 없음 |
| 17 표준 라이브러리 핵심 가이드 | `17-standard-library-guide.md` | 없음 |
| 18 데이터베이스 연동 | `18-database-integration.md` | 없음 |
| 19 웹 개발 기초 | `19-web-development-basics.md` | 없음 |
| 20 데이터 분석과 시각화 | `20-data-analysis-visualization.md` | 없음 |

- `trainer`(꺼내는 순서)는 코드 여섯 개(타겟 넘버의 DFS, 격자 BFS에서 꺼내는 쪽 바꾸기, 섬 세기, 괄호 만들기, 재귀 이진 탐색, `Counter`로 푼 동적 계획법)를 한 줄씩 따라가는 페이지입니다(`SP/trainer/traces.json`). id는 `frame-title`(네 가지 코드의 같은 틀) 하나만 있습니다. 재귀, `nonlocal`, `deque`를 묻는 문항에만 링크합니다.
- 1권 6장의 첫 제목은 `# Chapter 6: 리스트와 튜플`처럼 쌍점을 씁니다. 다른 장은 마침표입니다. 앵커에는 영향이 없습니다.

## 5. 2권 딥러닝 (문항 121~180)

원고를 먼저 읽고, 사이트의 수학 페이지와 장 페이지는 개념을 더 깊이 보여 줄 때만 링크합니다. 수학 페이지(`linalg`, `rank`, `detgrad`, `symbols`)는 다른 세션에서 만든 보고서이고, 외부 자료를 인용합니다. 링크하기 전에 그 절을 읽습니다. 강의 자료는 검증에만 씁니다(경로는 `C:/opt/sesac/machine-learning/` 아래).

| 장 | 원고 (`M/web/vol2/`) | 사이트에서 링크할 곳 | 강의 자료 (검증용) |
|---|---|---|---|
| 1 머신러닝이란 | `01-what-is-ml.md` | 없음 | `docs/dl/예제코드/01-what-is-ml/`, `docs/lecture1_basic.ipynb`, `docs/25AI-2-ML분류.pdf` |
| 2 데이터 준비 | `02-data-preparation.md` | 없음 | `예제코드/02-data-preparation/`, `docs/2026-10-27-sklearn.ipynb`(Pipeline), `docs/2026-10-28.ipynb` |
| 3 고전 머신러닝 | `03-classic-ml.md` | `symbols#s10`, `#s10-2`, `#s10-3`(시그모이드와 로짓), `symbols#s12-1`(로지스틱 회귀와 이진 크로스 엔트로피, 계수 0.7이면 오즈 2.014배), `ch11#s12-4b`(확률, 오즈, 로그 오즈를 숫자로) | `예제코드/03-classic-ml/`, `docs/2026-10-29.ipynb`(Ridge, 임계값, AUC), `docs/2026-11-04.ipynb`(지표) |
| 4 텐서 | `04-tensors.md` | `linalg#s5`, `rank#s5`(행렬은 기저의 도착지, Ax는 열의 선형결합), `linalg#s6`, `rank#s6`(내적) | `예제코드/04-tensors/`, `docs/2026-11-02.ipynb`, `docs/pytorch/*.ipynb`, `docs/2026-10-27-numpy.ipynb` |
| 5 자동 미분과 경사하강법 | `05-autograd.md` | `detgrad#s3`(편미분), `#s5`, `#s5-2`(그레이디언트, 가장 가파른 방향), `#s6`, `#s6-1`(연쇄 법칙), `#s6-4`(역전파: L=(wx+b−y)² 예), `#s8`(경사 하강법, 학습률의 상한), `symbols#s4`(그레이디언트 노름과 멈춤 조건) | `예제코드/05-autograd/`, `docs/체인룰과_오차역전파_슬라이드_1022_v2.pdf`, `docs/퍼셉트론_학습_슬라이드_1020.pdf`, `src/perceptron.py` |
| 6 nn.Module과 학습 루프 | `06-nn-module.md` | `symbols#s7`, `#s7-1`(소프트맥스), `#s8`, `#s8-2`(크로스 엔트로피의 기울기 s−y), `#s8-3`(최댓값 빼기, 안정한 계산), `#s10`, `#s12-2`(시그모이드 활성화가 은닉층에서 물러난 이유), `rank#s11-1`(선형 층의 출력은 열공간 안) | `예제코드/06-nn-module/`, `docs/lecture2_DNN_09071530_CM.ipynb`, `docs/2026-10-13-torch.ipynb` |
| 7 데이터 파이프라인 | `07-data-pipeline.md` | 없음 | `예제코드/07-data-pipeline/`, `docs/Lecture7_Data_augmentation_new.ipynb` |
| 8 학습 잘 시키기 | `08-training-well.md` | `symbols#s4`(가중치 감쇠의 L2 노름, 그레이디언트 클리핑), `detgrad#s8`(학습률) | `예제코드/08-training-well/`, `src/overfitting/과적합막기.pdf`, `src/overfitting/code/` |
| 9 CNN | `09-cnn.md` | 로봇 수업에서 쓰는 CNN 사례만: `ch9#s8`(9.8절 Faster R-CNN 검출기, MobileNetV3 몸통, 가중치 74MB), `ch10#s9-2`(Keypoint R-CNN, ResNet-50 FPN), `ch10#s9-3`(히트맵) | `예제코드/09-cnn/`, `docs/CNN_합성곱신경망_261022.pdf`, `docs/CNN_실습*.ipynb` |
| 10 전이 학습 | `10-transfer-learning.md` | `ch10#s9-2`(사전학습 모델을 2권 10장과 같은 방법으로 불러 씀), `ch9#s8`(COCO 가중치를 그대로 쓰는 검출기) | `예제코드/10-transfer-learning/`, `docs/lecture5_transferLearning.ipynb`, `docs/transfer_learning/` |
| 11 RNN과 LSTM | `11-rnn-lstm.md` | `symbols#s12-2`(σ′≤¼의 곱과 기울기 소실), `symbols#s12-3`(LSTM과 GRU의 게이트) | `예제코드/11-rnn-lstm/`, `docs/rnn/` |
| 12 어텐션과 트랜스포머 | `12-transformer.md` | `symbols#s9`(어텐션의 소프트맥스와 온도), `symbols#s7-4`(평행이동 불변성, 온도), `rank#s11-4`(소프트맥스와 어텐션의 랭크) | `예제코드/12-transformer/`, `docs/transformer/`, `docs/lecture11_Attention.ipynb` |
| 13 한국어 NLP | `13-korean-nlp.md` | `rank#s11-1`(임베딩 벡터와 코사인 유사도) | `예제코드/13-korean-nlp/`, `docs/25AIS-2-HF.pdf` |
| 14 LLM과 LoRA | `14-llm-lora.md` | `rank#s11-3`(LoRA: ΔW=BA), `linalg#s11`(r=8이면 학습할 수가 256분의 1) | `예제코드/14-llm-lora/`, `docs/25AIS-2-HF.pdf` |
| 15 생성 모델 | `15-generative-models.md` | 없음 | `예제코드/15-generative-models/`, `docs/lecture6_GAN.ipynb`, `docs/lecture8_dimension reduction and segmentation.ipynb` |
| 16 GPU와 성능 | `16-gpu-performance.md` | 없음 | 없음 |
| 17 분산 학습 | `17-distributed-training.md` | 없음 | 없음 |
| 18 실험 관리와 재현성 | `18-experiment-management.md` | 없음 | 없음 |
| 19 ONNX와 양자화 | `19-onnx-quantization.md` | 없음 | `docs/lecture9_NetworkAnalysis.ipynb`(onnx, onnxruntime) |
| 20 FastAPI 서빙 | `20-model-serving.md` | 없음 | 없음 |
| 21 맛집 추천 | `21-capstone-recommender.md` | `rank#s11-3`(행렬 완성: 사용자×항목 행렬의 낮은 랭크) | 없음 |

- 표의 사이트 링크는 모두 `[site:<키>#<id>]`로 씁니다. 예: `- [site:detgrad#s6-4] 역전파가 국소 기울기를 곱하고 경로마다 더하는 과정`.
- 강의 자료의 짝은 파일 이름과 노트북의 제목 칸으로 정했습니다. PDF 교안(25AI, 25AIS)은 pdftotext로 한글이 거의 나오지 않아 파일 이름과 표지의 영어 낱말로만 짝지었습니다. 근거로 쓰려면 먼저 열어 봅니다.

## 6. 3권 로봇 (문항 181~300)

3권은 사이트가 가장 두껍습니다. 장마다 원고, 노트, 영문 코드의 출력, 교안이 차시 단위로 맞물립니다. 순서는 이렇습니다. 원고의 해당 절을 읽고, 노트에서 같은 차시를 읽고, 숫자는 `outputs/`로 확인하고, 교안 쪽은 `decks/data`의 글로 찾습니다. 함께 보기에는 원고 절, 그 차시의 사이트 절, 교안 쪽을 하나씩 두는 것이 기본입니다.

### 1장 로봇이란 (원고 `SP/guide/web/vol3/01-what-is-a-robot.md`)

- 사이트에 1장 자습 페이지가 없습니다. 링크: `[site:index#chapters]`(책 장별 자료), `[site:index#deck-basics1]`, 교안 `basics1`.
- 교안 `basics1`: 1차시 3~15쪽 감지·판단·행동 고리(원고 들어가며~1.1), 2차시 16~28쪽 자유도, 부품, 제어 주기(1.2~1.4), 3차시 29~41쪽 시뮬레이션, 안전, 장애물 피하기(1.5~1.9).
- 코드: 영문판이 없습니다. 원본은 `C:/opt/sesac/robotics/src/01-what-is-a-robot/`(읽기 전용, 스크래치로 복사해 실행), GitHub은 `[url:https://github.com/playideas/python-book/tree/ef89393f254f7315fe31dcdd8f7fc12eabe488b8/build-src/vol3/v3c01]`.
- 교안 `makeup`(특별 단원: 로봇 구성, 59쪽)은 로봇의 역사, 업계, 부품(관절 모듈, 하모닉 드라이브, 힘·토크 센서), 컴퓨터의 층, 사례 20대를 다룹니다. 원고 범위 밖이라 문항 근거로는 쓰지 않고, 문항이 그런 사례를 물을 때 참고로만 씁니다.

### 2장 좌표계와 회전 (원고 `02-frames-rotations.md`)

- 사이트: 자습 페이지가 따로 없습니다. `wiki`의 `a-tm`(변환 행렬; `tm-s7` 2차원 회전, `tm-s12` 3차원 회전, `tm-s14` 합성과 역변환, `tm-s16` 아핀 변환), `a-er`(오일러-로드리게스 공식; `er-s6` 회전각과 회전축, `er-s7` 쿼터니언), `a-gl`(짐벌 락; `gl-s9` 오일러 각에서 자유도를 잃는 과정; 위키 역주가 2.4절과 3.7절에 이어 줍니다), `materials`의 `a-guide`, `guide-s2`(같은 변환, 다른 표기), `a-ece`, `ece-s1`, `ece-s2`, `ece-s4`(동차 변환 행렬과 성질), `a-mih`, `mih-s2`(회전 변환), `a-rod`, `rod-s1`(회전 벡터), `a-png`.
- 교안 `basics1`: 4차시 42~54쪽 회전 행렬, 오일러 각, 회전 벡터(2장 들어가며~2.5), 5차시 55~68쪽 쿼터니언, 동차 변환, 자이로 실습(2.6~2.12).
- 코드: `R/en/02-frames-rotations/`(`b20_frames_plot.py`, `rotation_tools.py`), 파일 대응은 `R/en/README.md`. 노트는 `R/day2/notes.md` 1071~1108행(`b20_frames_plot.py`, 2.8절)만 2장을 다룹니다.

### 3장 기구학 (원고 `03-kinematics.md`)

- 사이트: `day2` 전체. 절 id는 원고 절과 같습니다. `s31` 관절과 링크, `s32` 2링크 순기구학, `s33` 일반 순기구학, `s34` 역기구학 공식, `s35` 야코비안, `s36` 수치 역기구학, `s37` 특이점, `s38` 관절 한계와 여유 자유도, `s39` MuJoCo로 검산, `s310` 손끝으로 그리기, `terms` 용어집.
- 더 깊이: `wiki#a-dh`(`dh-s3` 네 매개변수, `dh-s4` DH 행렬, `dh-s7` 수정 DH), `wiki#a-cos`(코사인 법칙, 2링크 역기구학), `wiki#a-sin`, `wiki#a-invtrig`와 `wiki#invtrig-atan2`(atan2), `wiki#a-jac`(`jac-s3`, `jac-s4`), `materials#a-dh`(`dh-s6`, `dh-s7`, `dh-s9` 표준 DH와 수정 DH로 같은 팔), `materials#guide-s3`(DH 관례 두 가지), `materials#a-mr`, `mr-s2`(Modern Robotics와 맞춰 읽기), `linalg#s12`, `rank#s12-1`, `rank#s12-2`(특이 자세와 랭크, 영공간과 여유 자유도), `detgrad#s7`, `detgrad#s9`(야코비 행렬식이 0이 되는 자세).
- 교안 `basics2`: 6차시 3~15쪽 순기구학(3장 들어가며~3.3), 7차시 16~28쪽 역기구학, 야코비안, 수치 역기구학(3.4~3.6), 8차시 29~41쪽 특이점, 한계와 여유, 검산, 그리기(3.7~3.11).
- 노트 `R/day2/notes.md`: 3.1 91~162행, 3.2 163~272행, 3.3 273~398행, 3.4 399~517행, 3.5 518~657행, 3.6 658~790행, 3.7 791~918행, 3.8 919~1070행.
- 코드: `R/en/03-kinematics/`(b01~b26, 대응표는 `R/en/README.md`), 출력은 `R/day2/page/outputs/`.

### 4장 MuJoCo 입문 (원고 `04-mujoco-basics.md`)

- 사이트 `ch4`: `s13` 장면을 글로 적는다(4.1~4.2), `s14` 설계도, 상태, 시간(4.1~4.3), `s15` 사진을 찍고 채점한다(4.3~4.4), `s16` 모터로 관절을 움직인다(4.5~4.6), `s17` 센서, 접촉, timestep(4.7~4.9), `s18` 팔을 조립해 상자를 민다(4.10~4.11), `before`, `terms`, `files`, `quiz`.
- 교안 `mujoco`: 13차시 4~17쪽, 14차시 18~23쪽, 15차시 24~31쪽, 16차시 32~37쪽, 17차시 38~41쪽, 18차시 42~49쪽. 교안 `basics2`의 9차시 42~54쪽(4장 들어가며~4.4), 10차시 55~68쪽(4.5~4.11)도 같은 범위입니다.
- 노트 `R/ch4/notes.md`: 13차시 104~407행, 14차시 408~581행, 15차시 582~781행, 16차시 782~983행, 17차시 984~1240행, 18차시 1241~1473행, 용어집 1592~1656행, 점검 문제와 답 1715~1773행.
- 코드: `R/en/04-mujoco-basics/`(`README.md`, `outputs/`).

### 5장 ROS 2 기초 (원고 `05-ros2-basics.md`)

- 사이트 `ch5`: `s19` 왜 나누나, 첫 노드(5장 들어가며~5.2), `s20` 토픽(5.3), `s21` QoS, 서비스, 파라미터(5.4~5.6), `s22` 실행기와 시간, 패키지, 액션(5.7~5.9), `s23` launch, 점 로봇 세 노드, 로그와 녹화(5.10~5.13), `appendix-b`, `terms`, `terms-slides`, `quiz`.
- 교안 `ros2`: 19차시 4~23쪽, 20차시 24~44쪽, 21차시 45~65쪽, 22차시 66~90쪽, 23차시 91~114쪽.
- 노트 `R/ch5/notes.md`: 19차시 107~321행, 20차시 322~532행, 21차시 533~763행, 22차시 764~993행, 23차시 994~1217행, 용어집 1248~1313행, 점검 1385~1461행.
- 코드: `R/en/05-ros2-basics/`. 출력은 WSL의 ROS 2 컨테이너에서 실행한 결과입니다(`R/ch5/STATE.md`의 `fix:ch56`).

### 6장 URDF와 시각화 (원고 `06-urdf.md`)

- 사이트 `ch6`: `s24` URDF의 뼈대와 rpy 약속(6장 들어가며~6.2), `s25` visual, collision, inertial(6.3~6.4), `s26` xacro와 robot_state_publisher(6.5~6.6), `s27` tf2, RViz와 MuJoCo(6.7~6.8), `s28` SO-101과 myCobot, 손끝 궤적(6.9~6.12), `before`, `terms`, `quiz`, `files`.
- 교안 `urdf`: 24차시 6~25쪽, 25차시 26~48쪽, 26차시 49~66쪽, 27차시 67~84쪽, 28차시 85~113쪽. 보강 `urdf28` 1~48쪽은 28차시를 다시 다룹니다.
- 노트 `R/ch6/notes.md`: 24차시 138~414행, 25차시 415~710행, 26차시 711~952행, 27차시 953~1173행, 28차시 1174~1537행, 용어집 1566~1650행, 점검 1717~1807행.
- 코드: `R/en/06-urdf/`.

### 7장 하드웨어 (원고 `07-hardware.md`)

- 사이트 `ch7`: `s21` 전기와 모터(7장 들어가며~7.2), `s22` 직렬 통신과 Feetech 패킷(7.3~7.4), `s23` 가짜 서보 버스, 눈금과 보정(7.5~7.6), `s24` 제어 고리, 재시도, 센서, 작은 컴퓨터(7.7~7.10), `s25` SO-101과 myCobot, 가상 팔(7.11~7.14), `before`, `terms`, `quiz`, `files`.
- 교안 `hw`(개선본): 21차시 3~14쪽, 22차시 15~27쪽, 23차시 28~40쪽, 24차시 41~51쪽, 25차시 52~67쪽. 11/23 판 `hw2`는 같은 내용이 8~84쪽(29~33차시)에 있습니다.
- 노트 `R/ch7/notes.md`: 21차시 150~450행, 22차시 451~787행, 23차시 788~1090행, 24차시 1091~1332행, 25차시 1333~1719행, 용어집 1750~1863행, 점검 1931~2027행.
- 코드: `R/en/07-hardware/`.

### 8장 센서와 칼만 필터 (원고 `08-kalman.md`)

- 사이트 `ch8`: `s1` 센서는 어떻게 틀리나(8장 들어가며~8.1), `s2` 상보 필터와 1차원 칼만 필터(8.2~8.3), `s3` 행렬 칼만 필터(8.4), `s4` 확장 칼만 필터, UKF와 파티클 필터(8.5~8.6), `s5` 필터 진단과 얼음판 바퀴 로봇(8.7~8.9), `before`(숫자 차이, 고쳐 읽을 곳), `terms`, `quiz`. 더 깊이: `detgrad#s7`, `wiki#a-jac`, `wiki#jac-s3`(EKF의 야코비 행렬).
- 교안 `est`(보강판): 1차시 3~15쪽, 2차시 16~30쪽, 3차시 31~45쪽, 4차시 46~59쪽, 5차시 60~74쪽. 이 교안은 고친 글이 있습니다(`SP/decks/fixed/est.json`; 수식은 TeX, 교안 자체의 오류 12곳이 기록되어 있습니다). 첫 판 `est0`은 확인에만 씁니다.
- 노트 `R/ch8/notes.md`: 1차시 131~336행, 2차시 337~604행, 3차시 605~831행, 4차시 832~1109행, 5차시 1110~1449행, 용어집 1467~1543행, 점검 1588~1678행.
- 코드: `R/en/08-kalman/`.

### 9장 로봇 비전 (원고 `09-robot-vision.md`)

- 사이트 `ch9`: `s6` 카메라 모델과 카메라 보정(9장 들어가며~9.3), `s7` 깊이 영상과 색으로 물체 찾기(9.4~9.5), `s8` ArUco, 손눈 보정, 신경망 검출기, 두 카메라 실습(9.6~9.11), `before`, `terms`, `quiz`.
- 교안 `vision2`(보충 자료 추가판): 6차시 4~19쪽, 7차시 20~36쪽, 8차시 37~57쪽. 개정판 `vision`은 4~18, 19~35, 36~53쪽, 첫 판 `vision0`은 3~14, 15~27, 28~42쪽입니다.
- 노트 `R/ch9/notes.md`: 6차시 158~505행, 7차시 506~862행, 8차시 863~1346행(9.8 신경망 검출기 1115행부터), 용어집 1371~1459행, 점검 1501~1577행.
- 코드: `R/en/09-robot-vision/`. `b18_detector.py`의 검출 수는 Windows 3개, 원고 4개입니다(노트 1493행).

### 10장 사람 자세와 동작 추정 (원고 `10-human-pose.md`)

- 사이트 `ch10`: 절 단위 id가 있습니다. 9차시 `s9-intro`, `s9-1`~`s9-1c`(10.1 COCO 17점, 팔의 순기구학), `s9-2`~`s9-2c`(10.2 Keypoint R-CNN), `s9-3`, `s9-3b`(10.3 히트맵과 회귀), `s9-4`(10.4 합성 사람), `s9-mistakes`. 10차시 `s10-5`~`s10-5c`(10.5 투영 행렬과 삼각측량, 기준선), `s10-6`(10.6 깊이 모호성), `s10-7`(10.7 떨림 줄이기), `s10-8`~`s10-8c`(10.8 각도, 외적과 arctan2, 리타게팅), `s10-9`(10.9 개인정보와 안전), `s10-10`, `s10-10b`(10.10 실습), `s10-mistakes`. 그 밖에 `before-1`~`before-5`, `terms`, `quiz-s9`, `quiz-s10`.
- 10.6절은 `depth` 페이지가 따로 풀어 줍니다: `depth#glance`, `#ray`(픽셀 하나는 광선 하나), `#circle`(뼈 길이는 공), `#arm`(손목까지 2×2=4), `#class`(수업 예제의 숫자), `#code`, `#known`, `#check`. 숫자는 `SP/depth/data.json`.
- 교안 `vision2`: 9차시 58~74쪽, 10차시 75~95쪽. `vision`은 54~69, 70~86쪽, `vision0`은 43~55, 56~69쪽입니다.
- 노트 `R/ch10/notes.md`: 9차시 141~611행, 10차시 612~1210행, 용어집 1237~1318행, 점검 1356~1437행.
- 코드: `R/en/10-human-pose/`.

### 11장 SLAM 입문 (원고 `11-slam.md`)

- 사이트 `ch11`: 11차시 `s11-intro`, `s11-1`~`s11-1e`(11.1 라이다, 평면 포즈 3×3 행렬), `s11-2`~`s11-2c`(11.2 오도메트리), 12차시 `s12-3`~`s12-3h`(11.3 ICP, SVD), `s12-4`~`s12-4d`(11.4 점유 격자, 로그 오즈), 13차시 `s13-5`~`s13-5d`(11.5 파티클 필터, 납치된 로봇), `s13-6`, `s13-6b`(11.6 포즈 그래프), `s13-7`, `s13-8`, `s13-8b`(11.7~11.8), `s13-9`(11.9 정리), 차시마다 `-try`, `-summary`, `-mistakes`, 그리고 `before-1`~`before-4`, `terms`, `quiz-s11`~`quiz-s13`. 로그 오즈와 시그모이드는 `symbols#s12-4`, `symbols#s12-1`도 있습니다.
- 교안 `slampid`: 11차시 4~20쪽, 12차시 21~36쪽, 13차시 37~51쪽.
- 노트 `R/ch11/notes.md`: 11차시 114~583행, 12차시 584~1066행, 13차시 1067~1528행, 용어집 1549~1651행, 점검 1691~1765행. 학습자가 보낸 참고 자료는 `R/ch11/sources.md`에 있습니다.
- 코드: `R/en/11-slam/`.

### 12장 PID 제어 (원고 `12-pid.md`)

- 사이트 `ch12`: 14차시 `s14-intro`, `s14-servo`, `s14-1`~`s14-1d`(12.1 오차, 진자 실험대, 열 줄 PID, 계단 응답 지표), `s14-2`, `s14-2b`(12.2 position 액추에이터가 P), `s14-3`(12.3 D), `s14-4`(12.4 I), `s14-5`, `s14-5b`(12.5 이산 시간), `s14-6`(12.6 포화와 와인드업), 15차시 `s15-7`, `s15-7b`(12.7 미분 킥, 잡음), `s15-8`~`s15-8c`(12.8 튜닝, 지글러-니콜스), `s15-9`, `s15-9b`(12.9 피드포워드), `s15-10`(12.10 계단식 제어), `s15-11`, `s15-11b`(12.11 여러 관절), `s15-12`(12.12 실습), `s15-next`(12.13), 차시마다 `-try`, `-summary`, `-mistakes`, 그리고 `before-1`~`before-4`, `terms`, `quiz-s14`, `quiz-s15`.
- 교안 `slampid`: 14차시 52~68쪽, 15차시 69~84쪽.
- 노트 `R/ch12/notes.md`: 14차시 110~774행, 15차시 775~1431행, 용어집 1457~1537행, 점검 1573~1653행.
- 코드: `R/en/12-pid/`.

## 7. 다시 만들기

```bash
cd C:/opt/sesac/machine-learning-self-study/self-study
PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe
$PY -I -X utf8 midterm/tools/fetch_manuscripts.py --sha ef89393f254f7315fe31dcdd8f7fc12eabe488b8   # M/web/ (git-ignored)
$PY -I -X utf8 midterm/tools/headings.py --check-github   # counts; three chapters compared with GitHub
$PY -I -X utf8 midterm/tools/gen_sources.py              # M/data/sources.json
```

`gen_sources.py`의 표(`VOL3_EXTRA`, `VOL12_SITE`, `VOL2_COURSE`)가 손으로 고른 부분입니다. 표의 사이트 id는 `anchors.json`으로, 경로는 디스크에서 확인하고, 없으면 멈춥니다. 교안의 `titles`는 쪽마다 원래 글의 첫 두 줄이라서 순서가 어긋난 쪽이 있을 수 있습니다.
