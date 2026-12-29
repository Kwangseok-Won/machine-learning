---
id: generative-guide
title: 이 페이지와 교재 2권
title_en: This page and volume 2 of the textbook
source: own
minutes: 10
words: openpi, consistency, shortcut
summary: 찾는 것이 이 페이지의 어디에 있는지, 교재 2권의 어느 절과 이어지는지, 로봇의 정책 어디에서 쓰이는지를 표 하나에 모았습니다. 글마다 다른 글자와 번호의 방향도 한곳에 적었습니다.
---

> **자료** 교재 2권의 [15장](book2:15), [19.11절](book2:19.11)과 우리 사이트의 [시험 대비 121~180번](page:midterm3)에서 정리했습니다. 로봇 쪽의 자리는 [18장 모방 학습](page:ch18)과 [19장 로봇 파운데이션 모델](page:ch19) 페이지입니다.

교재 2권의 15장은 옷 사진을 그리는 모델을 코드로 만듭니다. 이 페이지는 같은 모델을 숫자 하나로 줄여 손으로 따라가고, 교재에 없는 흐름 맞추기(flow matching)까지 간 뒤, 로봇의 정책(policy)이 그것을 어떻게 쓰는지로 잇습니다. 코드와 그림을 먼저 보고 싶다면 교재부터, 식의 까닭이 궁금하다면 여기부터 읽습니다.

### 찾아가기 {#generative-guide-map}

| 주제 | 이 페이지에서 | 교재 2권 | 연습 문제 | 로봇의 정책에서 |
| --- | --- | --- | --- | --- |
| 줄였다가 되살리기 | [오토인코더](lesson:vae#autoencoder) | [15.1절](book2:15.1), [15.2절](book2:15.2) | | [latent action](lesson:groot#latent-action) |
| 아무 데서나 뽑을 수 없는 까닭 | [빈 자리](lesson:vae#gaps) | [15.5절](book2:15.5) | | |
| VAE의 인코더 | [점 대신 범위](lesson:vae#encoder) | [15.6절](book2:15.6) | [167번](page:midterm3#q167) | [style을 담는 z](lesson:act#cvae) |
| 재매개변수화 | [뽑으면서 기울기를](lesson:vae#reparam) | [15.6절](book2:15.6) | [167번](page:midterm3#q167) | [style을 담는 z](lesson:act#cvae), [SAC의 행위자](lesson:off-policy#gaussian) |
| KL 발산과 ELBO | [손실의 두 항](lesson:vae#kl) | [15.6절](book2:15.6) | | [ACT의 손실](lesson:act#cvae) |
| 두 항의 균형 β | [β](lesson:vae#beta) | [15.6절](book2:15.6) | | [z = 0과 β](lesson:act#z-zero) |
| 새로 뽑기와 보간 | [사이 채우기](lesson:vae#sampling) | [15.6절](book2:15.6) | | [실행할 때의 z](lesson:act#z-zero) |
| 조건을 넣기 | [CVAE](lesson:vae#cvae) | [15.10절](book2:15.10) | | [관측을 조건으로](lesson:diffusion-policy#condition) |
| 잡음을 섞는 길 | [줄이면서 섞기](lesson:ddpm#forward), [건너뛰는 식](lesson:ddpm#jump) | [15.8절](book2:15.8) | [168번](page:midterm3#q168) | [행동에 잡음 섞기](lesson:diffusion-policy#normalize) |
| 단계를 잘게 나누는 까닭 | [큰 단계와 작은 단계](lesson:ddpm#small-steps) | | | |
| 잡음 맞히기와 손실 | [학습 한 번](lesson:ddpm#noise) | [15.8절](book2:15.8) | [168번](page:midterm3#q168) | [잡음 예측기](lesson:diffusion-policy#network) |
| 거꾸로 가는 한 단계 | [빼고, 되돌리고, 더하기](lesson:ddpm#reverse) | [15.8절](book2:15.8) | [168번](page:midterm3#q168) | [다섯 단계의 계산](lesson:diffusion-policy#condition) |
| 갈린 답에서 하나를 고르기 | [두 봉우리](lesson:ddpm#modes) | | | [세 가지 head](lesson:diffusion-policy#heads) |
| 단계 줄이기 | [DDIM](lesson:ddpm#steps) | [15.8절](book2:15.8) | | [DDIM과 성공률](lesson:diffusion-policy#ddim) |
| 잡음에서 데이터로 가는 속도 | [자리마다 정해진 속도](lesson:flow-matching#field) | | | [π0의 계산](lesson:pi0#flow) |
| 엇갈리는 선과 휘는 길 | [선들의 평균](lesson:flow-matching#average), [길이 휘는 까닭](lesson:flow-matching#curve) | | | [시연이 갈릴 때](lesson:pi0#modes) |
| 단계의 수와 묻는 시각 | [단계의 수](lesson:flow-matching#steps), [확산 모델과 견주기](lesson:flow-matching#diffusion) | | | [GR00T의 네 단계](lesson:groot#flow) |
| 평균 속도로 한 번에 가기 | [평균 속도](lesson:one-step-flow#mean-velocity), [MeanFlow](lesson:one-step-flow#meanflow) | | | [한 단계의 시간과 성공률](lesson:one-step-flow#robot) |
| 배운 모델에게 배우기 | [증류와 reflow](lesson:one-step-flow#reflow), [consistency 모델](lesson:one-step-flow#consistency) | [19.11절](book2:19.11) | | [여러 단계 모델을 줄인 정책](lesson:one-step-flow#robot) |
| 작은 두 단계로 큰 한 단계 | [shortcut 모델](lesson:one-step-flow#shortcut) | | | |

만든 그림을 어떻게 채점하는지는 [15.9절](book2:15.9)에, 두 모델을 겨루게 하는 GAN은 [15.7절](book2:15.7)에 있습니다. 이 페이지에는 없습니다.

### 글마다 다른 글자와 방향 {#generative-guide-symbols}

같은 것을 글마다 다르게 적습니다. 헷갈리면 이 표로 돌아옵니다.

| 무엇 | 이 페이지의 DDPM | 교재 2권 | 18장의 확산 정책 | 이 페이지의 흐름 맞추기와 19장의 π0, GR00T N1 |
| --- | --- | --- | --- | --- |
| 만들 것 | \(x_0\) | 사진 x | 행동 \(A\) | \(x_1\), 19장에서는 행동 \(A\) |
| 어디까지 왔나 | 단계 \(t\), 1부터 \(T\) | 단계 t, 0부터 999 | 단계 \(k\), 1부터 \(K\) | 시각 \(\tau\), 0부터 1 |
| 순수한 잡음 | 번호가 가장 클 때 | 번호가 가장 클 때 | 번호가 가장 클 때 | 0 |
| 데이터 | 0 | 0단계를 지난 뒤 | 0 | 1 |
| 신경망이 맞히는 것 | 섞은 잡음 \(\epsilon\) | 섞은 잡음 | 섞은 잡음 \(\epsilon\) | 속도 \(x_1 - \epsilon\), 19장에서는 \(A - \epsilon\) |

같은 \(x_1\)도 뜻이 다릅니다. DDPM에서는 잡음(noise)을 한 단계 섞은 값이고, 흐름 맞추기에서는 완성된 데이터입니다. 아래에 붙은 숫자가 DDPM에서는 단계이고 흐름 맞추기에서는 시각이기 때문입니다.

생성 모델에서 \(\beta\)는 두 가지 뜻으로 나옵니다. [VAE](lesson:vae#beta)와 ACT에서는 손실(loss)에서 KL의 무게이고, [DDPM](lesson:ddpm#forward)과 확산 정책(diffusion policy)에서는 한 단계에 섞는 잡음의 분산(variance)입니다. \(z\)도 그렇습니다. VAE에서는 잠재 벡터(latent vector)이고, 거꾸로 가는 식에서는 새로 뽑은 잡음입니다. 다른 장의 \(\beta\)는 또 다릅니다. 18장의 [DAgger](lesson:dagger#beta)에서는 전문가(expert)가 운전할 확률이고, 19장의 [FiLM](lesson:rt1#film)에서는 더하는 수입니다. 시각의 방향은 글마다 확인해야 합니다. [π0의 코드](lesson:pi0#time)와 [MeanFlow의 논문](lesson:one-step-flow#meanflow)은 0이 데이터이고 1이 잡음입니다. [168번 문제](page:midterm3#q168)는 교재처럼 단계를 0부터 셉니다. 방향이 뒤집히면 속도의 부호도 뒤집힙니다.

### 18장과 19장을 배우기 전에 {#generative-guide-before}

시간이 없다면 아래만 읽어도 됩니다. 하나에 10분쯤 걸립니다.

**[18장](page:ch18) 전에**

1. [점 대신 범위](lesson:vae#encoder)와 [손실의 두 항](lesson:vae#kl)의 앞부분. ACT의 \(z\)와 손실이 여기서 왔습니다.
2. [섞인 잡음 맞히기](lesson:ddpm#noise). 확산 정책이 배우는 법입니다.
3. [평균을 내는데 왜 한쪽에 닿나](lesson:ddpm#modes). 시연(demonstration)이 갈려도 확산 정책이 가운데로 가지 않는 까닭입니다.

**[19장](page:ch19) 전에**

1. 위의 셋째. 답이 갈릴 때 무슨 일이 생기는지를 π0도 같은 방식으로 풉니다.
2. [자리마다 정해진 속도](lesson:flow-matching#field)와 [선 하나로 가르쳐도 되는 까닭](lesson:flow-matching#average). π0와 GR00T N1이 행동(action)을 만드는 법입니다.
3. [로봇에서 한 단계로 줄이면](lesson:one-step-flow#robot). 10단계, 4단계라는 숫자가 나올 때 떠올리면 됩니다.

> **교재에서** 이 페이지의 말은 교재를 따랐습니다. 눈에 띄게 다른 것은 둘입니다. 교재의 표준정규분포를 이 페이지는 띄어서 표준 정규 분포(standard normal distribution)라고 적고, 사진 하나가 차지하는 구름을 범위라고 적습니다.
