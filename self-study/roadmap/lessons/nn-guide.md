---
id: nn-guide
title: 이 페이지와 교재 2권
title_en: This page and volume 2 of the textbook
source: own
minutes: 10
words: autograd, openpi
summary: 찾는 것이 이 페이지의 어디에 있는지, 교재 2권의 어느 절과 이어지는지, 로봇의 정책 어디에서 쓰이는지를 표 하나에 모았습니다. 18장과 19장을 배우기 전에 읽을 부분도 골랐습니다.
---

> **자료** 교재 2권의 [3장](book2:3), [5장](book2:5), [6장](book2:6), [8장](book2:8), [9장](book2:9), [10장](book2:10), [17장](book2:17)과 우리 사이트의 [시험 대비 121~180번](page:midterm3)에서 정리했습니다. 로봇 쪽의 자리는 [18장 모방 학습](page:ch18)과 [19장 로봇 파운데이션 모델](page:ch19), [20장 sim2real](page:ch20) 페이지입니다.

교재 2권은 PyTorch의 코드로 배우게 하고, 이 페이지는 같은 것을 손으로 계산할 수 있는 숫자로 따라갑니다. 교재를 읽은 뒤에 까닭이 궁금해졌을 때 함께 보면 좋습니다.

### 찾아가기 {#nn-guide-map}

| 주제 | 이 페이지에서 | 교재 2권 | 연습 문제 | 로봇의 정책에서 |
| --- | --- | --- | --- | --- |
| 손실과 MSE | [손실](lesson:linear-regression#mse) | [5.3절](book2:5.3), [6.5절](book2:6.5) | | [시연 쌍의 손실](lesson:behavior-cloning#loss) |
| 기울기와 경사하강법 | [기울기](lesson:linear-regression#gradient), [네 단계](lesson:linear-regression#descent) | [5.1절](book2:5.1)~[5.3절](book2:5.3) | [135번](page:midterm3#q135) | [시연 쌍의 손실](lesson:behavior-cloning#loss) |
| 학습률과 발산 | [학습률이 크면](lesson:linear-regression#learning-rate) | [5.10절](book2:5.10) | [136번](page:midterm3#q136) | [ACT의 학습 설정](lesson:act#training) |
| 표준화 | [입력의 크기](lesson:linear-regression#scale) | [5.10절](book2:5.10) | [124번](page:midterm3#q124) | [관절 여러 개의 손실](lesson:behavior-cloning#normalization) |
| 한 번에 푸는 식 | [최소제곱](lesson:linear-regression#normal-equation) | [3.2절](book2:3.2), [5.3절](book2:5.3) | | [모터의 토크](lesson:linear-regression#robot) |
| 과적합과 시험 데이터 | [시험 데이터로 재기](lesson:linear-regression#test) | [1.7절](book2:1.7), [8.1절](book2:8.1) | [121번](page:midterm3#q121), [125번](page:midterm3#q125) | [에피소드째로 나누기](lesson:teleop-dataset#split) |
| 뉴런과 선형층 | [곱해 더하기](lesson:perceptron#predict) | [6.1절](book2:6.1) | [138번](page:midterm3#q138) | [action head](lesson:behavior-cloning#head) |
| 직선으로 가를 수 없는 XOR | [XOR](lesson:perceptron#xor), [두 층](lesson:perceptron#two-layers) | [6.2절](book2:6.2) | | |
| 활성화 함수 | [매끄러운 함수](lesson:perceptron#activation) | [6.2절](book2:6.2) | | [걷는 정책](lesson:perceptron#robot) |
| MLP | [로봇 정책의 MLP](lesson:perceptron#robot) | [6.2절](book2:6.2), [6.4절](book2:6.4) | [138번](page:midterm3#q138) | [걷는 정책의 입력과 출력](lesson:sim2real-locomotion#policy) |
| 역전파 | [거꾸로 채우기](lesson:autograd#backward), [XOR 신경망](lesson:autograd#xor) | [5.5절](book2:5.5), [5.6절](book2:5.6) | | |
| 기울기 소실과 시작 값 | [사라지는 기울기](lesson:autograd#vanishing), [시작 값](lesson:autograd#init) | [8.6절](book2:8.6), [8.11절](book2:8.11) | [147번](page:midterm3#q147) | |
| PyTorch의 자동 미분 | [autograd](lesson:autograd#pytorch) | [5.4절](book2:5.4), [5.7절](book2:5.7), [5.8절](book2:5.8) | [134번](page:midterm3#q134), [137번](page:midterm3#q137) | [인코더 얼리기](lesson:behavior-cloning#compress) |
| 소프트맥스와 교차 엔트로피 | [고르는 문제의 손실](lesson:pytorch-mlp#cross-entropy) | [6.5절](book2:6.5) | [140번](page:midterm3#q140), [141번](page:midterm3#q141) | [행동 토큰을 배우는 법](lesson:vla-tokens#training) |
| 미니배치와 에폭 | [미니배치](lesson:pytorch-mlp#mini-batch) | [5.11절](book2:5.11) | | [ACT의 학습 설정](lesson:act#training) |
| 최적화기와 학습률 스케줄러 | [SGD, 모멘텀, Adam](lesson:pytorch-mlp#optimizer) | [6.6절](book2:6.6), [8.2절](book2:8.2), [8.7절](book2:8.7) | | [ACT의 학습 설정](lesson:act#training) |
| 학습 루프와 클리핑 | [한 걸음의 코드](lesson:pytorch-mlp#loop) | [6.7절](book2:6.7), [8.9절](book2:8.9) | [148번](page:midterm3#q148) | |
| 검증 손실과 조기 종료 | [언제 멈출까](lesson:pytorch-mlp#early-stopping) | [8.1절](book2:8.1), [8.8절](book2:8.8) | | [검증 손실이 놓치는 것](lesson:behavior-cloning#shift) |
| 학습에 드는 메모리 | [네 숫자의 메모리](lesson:pytorch-mlp#memory) | [17.1절](book2:17.1), [17.2절](book2:17.2) | [171번](page:midterm3#q171), [172번](page:midterm3#q172) | [openpi의 메모리](lesson:pi0#openpi) |
| 합성곱과 특징 맵 | [옮기며 곱해 더하기](lesson:cnn#convolution) | [9.1절](book2:9.1) | | [시간 방향의 1D 합성곱](lesson:diffusion-policy#network) |
| 패딩과 보폭 | [출력의 크기](lesson:cnn#size) | [9.2절](book2:9.2) | [149번](page:midterm3#q149) | [사진 한 장이 토큰 300개](lesson:act#tokens) |
| 채널과 1×1 합성곱 | [채널이 여러 장일 때](lesson:cnn#channels) | [9.3절](book2:9.3) | [150번](page:midterm3#q150) | [채널마다 곱하고 더하는 FiLM](lesson:rt1#film) |
| 풀링과 자리 | [풀링](lesson:cnn#pooling), [자리를 남기기](lesson:cnn#robot) | [9.4절](book2:9.4), [9.6절](book2:9.6) | [151번](page:midterm3#q151) | [spatial softmax](lesson:diffusion-policy#encoder) |
| 수용 영역 | [층을 쌓으면 넓게](lesson:cnn#receptive-field) | [9.8절](book2:9.8) | | |
| 잔차 연결 | [지름길](lesson:resnet#residual), [기울기](lesson:resnet#gradient) | [9.8절](book2:9.8) | [152번](page:midterm3#q152) | [잡음 예측기](lesson:diffusion-policy#network) |
| 배치 정규화와 GroupNorm | [값의 크기 맞추기](lesson:resnet#batch-norm), [배치가 작을 때](lesson:resnet#small-batch) | [8.4절](book2:8.4), [9.7절](book2:9.7) | [139번](page:midterm3#q139), [146번](page:midterm3#q146), [155번](page:midterm3#q155) | [확산 정책의 인코더](lesson:diffusion-policy#encoder) |
| ResNet-18의 구조 | [따라가기](lesson:resnet#structure) | [9.8절](book2:9.8), [10.1절](book2:10.1) | | [ACT의 사진 토큰](lesson:act#tokens) |
| 얼리기와 미세조정 | [가져다 쓰기](lesson:resnet#pretrained) | [10.2절](book2:10.2), [10.4절](book2:10.4), [10.6절](book2:10.6) | [153번](page:midterm3#q153), [154번](page:midterm3#q154) | [사진을 줄이는 세 방법](lesson:behavior-cloning#compress) |

### 18장과 19장을 배우기 전에 {#nn-guide-before}

시간이 없다면 아래만 읽어도 정책(policy)의 이야기를 따라갈 수 있습니다. 하나에 10분에서 20분쯤 걸립니다.

**[18장](page:ch18) 전에**

1. [네 단계의 되풀이](lesson:linear-regression#descent). 예측, 손실(loss), 기울기(gradient), 갱신(update)의 순서입니다. 뒤에 나오는 모델이 모두 이 순서로 배웁니다.
2. [입력의 크기와 표준화(standardization)](lesson:linear-regression#scale). 배운 정책을 로봇에 올릴 때 자주 틀리는 곳입니다. 배울 때 쓴 평균과 표준편차(standard deviation)를 실행할 때도 써야 합니다.
3. [로봇 정책의 MLP](lesson:perceptron#robot). 숫자를 받아 관절의 목표를 내는 가장 단순한 정책입니다. 18장의 정책은 여기에 사진을 읽는 부분이나 더 큰 신경망(neural network)을 붙인 것입니다.
4. [로봇의 사진 인코더(encoder)](lesson:cnn#robot)와 [ACT와 확산 정책(diffusion policy)의 ResNet-18](lesson:resnet#robot). 두 정책이 사진에서 자리를 남기는 방법입니다. 특징 맵(feature map)이나 배치 정규화(batch normalization)가 낯설면 그 절의 앞부분부터 읽습니다.

**[19장](page:ch19) 전에**

1. 위의 넷 가운데 아직 읽지 않은 것.
2. [고르는 문제의 손실](lesson:pytorch-mlp#cross-entropy). 행동(action)을 토큰(token)으로 바꿔 고르는 모델이 이 손실로 배웁니다.
3. [학습(training)에 드는 메모리](lesson:pytorch-mlp#memory). 큰 모델을 왜 일부만 고쳐 배우는지 알 수 있습니다.

`loss.backward()` 한 줄이 무슨 일을 하는지 궁금해지면 [거꾸로 채우기](lesson:autograd#backward)를 봅니다. 몰라도 두 장을 읽을 수 있습니다. 트랜스포머(transformer)는 이 페이지에 없습니다. [트랜스포머 페이지](lesson:transformer-guide)와 [교재 2권 12장](book2:12)에 있고, ACT가 쓰는 만큼은 [18장](lesson:act#tokens)에서 풀었습니다.

> **교재에서** 이 페이지의 말은 교재를 따랐습니다. 눈에 띄게 다른 것은 셋입니다. 교재의 샘플을 이 페이지는 표본(sample)이라 하고, 교재의 옵티마이저를 최적화기(optimizer), 완전 연결층을 선형층(linear layer)이라고 합니다. 17장과 18장 페이지에서 쓰는 말입니다.
