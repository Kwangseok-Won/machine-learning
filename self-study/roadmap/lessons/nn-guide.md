---
id: nn-guide
title: 이 페이지와 교재 2권
title_en: This page and volume 2 of the textbook
source: own
minutes: 10
summary: 찾는 것이 이 페이지의 어디에 있는지, 교재 2권의 어느 절과 이어지는지, 로봇의 정책 어디에서 쓰이는지를 표 하나에 모았습니다. 18장과 19장을 배우기 전에 읽을 부분도 골랐습니다.
---

> **자료** 교재 2권의 [3장](book2:3), [5장](book2:5), [6장](book2:6), [8장](book2:8)과 우리 사이트의 [시험 대비 121~180번](page:midterm3)에서 정리했습니다. 로봇 쪽의 자리는 [18장 모방 학습](page:ch18)과 [20장 sim2real](page:ch20) 페이지입니다.

교재 2권은 PyTorch의 코드로 배우게 하고, 이 페이지는 같은 것을 손으로 계산할 수 있는 숫자로 따라갑니다. 교재를 읽은 뒤에 까닭이 궁금해졌을 때 함께 보면 좋습니다.

### 찾아가기 {#nn-guide-map}

| 주제 | 이 페이지에서 | 교재 2권 | 연습 문제 | 로봇의 정책에서 |
| --- | --- | --- | --- | --- |
| 손실과 MSE | [손실](lesson:linear-regression#mse) | [5.3절](book2:5.3), [6.5절](book2:6.5) | | [시연 쌍의 손실](lesson:behavior-cloning#loss) |
| 기울기와 경사하강법 | [기울기](lesson:linear-regression#gradient), [네 단계](lesson:linear-regression#descent) | [5.1절](book2:5.1)~[5.3절](book2:5.3) | [135번](page:midterm3#q135) | [시연 쌍의 손실](lesson:behavior-cloning#loss) |
| 학습률과 발산 | [학습률이 크면](lesson:linear-regression#learning-rate) | [5.10절](book2:5.10) | [136번](page:midterm3#q136) | [ACT의 학습 설정](lesson:act#training) |
| 표준화 | [입력의 크기](lesson:linear-regression#scale) | [5.10절](book2:5.10) | | [관절 여러 개의 손실](lesson:behavior-cloning#normalization) |
| 한 번에 푸는 식 | [최소제곱](lesson:linear-regression#normal-equation) | [3.2절](book2:3.2), [5.3절](book2:5.3) | | [모터의 토크](lesson:linear-regression#robot) |
| 과적합과 시험 데이터 | [시험 데이터로 재기](lesson:linear-regression#test) | [1.7절](book2:1.7), [8.1절](book2:8.1) | [121번](page:midterm3#q121), [125번](page:midterm3#q125) | [에피소드째로 나누기](lesson:teleop-dataset#split) |
| 뉴런과 선형층 | [곱해 더하기](lesson:perceptron#predict) | [6.1절](book2:6.1) | [138번](page:midterm3#q138) | [action head](lesson:behavior-cloning#head) |
| 직선으로 가를 수 없는 XOR | [XOR](lesson:perceptron#xor), [두 층](lesson:perceptron#two-layers) | [6.2절](book2:6.2) | | |
| 활성화 함수 | [매끄러운 함수](lesson:perceptron#activation) | [6.2절](book2:6.2) | | [걷는 정책](lesson:perceptron#robot) |
| MLP | [로봇 정책의 MLP](lesson:perceptron#robot) | [6.2절](book2:6.2), [6.4절](book2:6.4) | [138번](page:midterm3#q138) | [걷는 정책의 입력과 출력](lesson:sim2real-locomotion#policy) |

### 18장과 19장을 배우기 전에 {#nn-guide-before}

시간이 없다면 아래만 읽어도 정책(policy)의 이야기를 따라갈 수 있습니다.

1. [네 단계의 되풀이](lesson:linear-regression#descent). 예측, 손실(loss), 기울기(gradient), 갱신(update)의 순서입니다. 뒤에 나오는 모델이 모두 이 순서로 배웁니다.
2. [입력의 크기와 표준화(standardization)](lesson:linear-regression#scale). 배운 정책을 로봇에 올릴 때 자주 틀리는 곳입니다. 배울 때 쓴 평균과 표준편차(standard deviation)를 실행할 때도 써야 합니다.
3. [로봇 정책의 MLP](lesson:perceptron#robot). 숫자를 받아 관절의 목표를 내는 가장 단순한 정책입니다. 18장의 정책은 여기에 사진을 읽는 부분이나 더 큰 신경망(neural network)을 붙인 것입니다.

> **교재에서** 이 페이지의 말은 교재를 따랐습니다. 눈에 띄게 다른 것은 하나입니다. 교재가 샘플이라고 부르는 데이터 한 줄을 이 페이지는 표본(sample)이라고 합니다. 17장과 18장 페이지에서 쓰는 말입니다.
