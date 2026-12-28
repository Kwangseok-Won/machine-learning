---
id: transformer-guide
title: 이 페이지와 교재 2권
title_en: This page and volume 2 of the textbook
source: own
minutes: 15
words: top-k, CLS
summary: 찾는 것이 이 페이지의 어디에 있는지, 교재 2권의 어느 절과 이어지는지, 로봇의 정책 어디에서 쓰이는지를 표 하나에 모았습니다. 18장과 19장을 배우기 전에 읽을 부분도 골랐습니다.
---

> **자료** 교재 2권의 [10장](book2:10), [12장](book2:12), [13장](book2:13), [14장](book2:14)과 우리 사이트의 [시험 대비 121~180번](page:midterm3)에서 정리했습니다. 로봇 쪽의 자리는 [18장 모방 학습](page:ch18)과 [19장 로봇 파운데이션 모델](page:ch19) 페이지입니다.

교재 2권은 트랜스포머(transformer)를 PyTorch 코드로 만들고, 영화 리뷰의 느낌을 가려내고, 언어 모델(language model)을 고쳐 가르칩니다. 이 페이지는 그 속의 계산을 작은 숫자로 따라갑니다. 교재에 없는 두 가지, 행동(action)을 줄이는 토큰(token)과 사진을 읽는 트랜스포머를 더하고, 로봇의 정책(policy)에서 어디에 쓰이는지 잇습니다.

### 찾아가기 {#transformer-guide-map}

| 주제 | 이 페이지에서 | 교재 2권 | 연습 문제 | 로봇의 정책에서 |
| --- | --- | --- | --- | --- |
| 토큰과 어휘 | [토큰과 어휘](lesson:tokenizer#vocabulary) | [13.3절](book2:13.3), [14.1절](book2:14.1) | | [세 가지 토큰](lesson:rt1#action-token) |
| BPE와 서브워드 | [합치기](lesson:tokenizer#bpe), [새 글에 적용하기](lesson:tokenizer#encode) | [13.5절](book2:13.5) | [163번](page:midterm3#q163) | [어휘에 행동 넣기](lesson:vla-tokens#action-token) |
| 특수 토큰 | [미리 나누기와 특수 토큰](lesson:tokenizer#pre-tokenization) | [13.6절](book2:13.6) | [164번](page:midterm3#q164) | [CLIP의 시작과 끝 토큰](lesson:clip#encoders) |
| 한국어의 토큰 수 | [어휘의 크기와 한국어](lesson:tokenizer#size) | [13.6절](book2:13.6), [14.1절](book2:14.1) | | |
| 행동을 줄이는 FAST | [FAST](lesson:tokenizer#fast) | | | [π0-FAST](lesson:pi0#fast) |
| 임베딩 | [어텐션이 할 일](lesson:transformer#need) | [13.7절](book2:13.7) | | [CLIP의 임베딩](lesson:clip#encoders) |
| 어텐션 | [점수, 비율, 섞기](lesson:transformer#steps), [쿼리, 키, 값](lesson:transformer#qkv) | [12.1절](book2:12.1), [12.3절](book2:12.3) | | [ACT의 손계산](lesson:act#decoder) |
| √d로 나누기 | [식과 √d](lesson:transformer#scale) | [12.2절](book2:12.2) | [159번](page:midterm3#q159) | |
| 위치 인코딩 | [위치 알려 주기](lesson:transformer#position) | [12.6절](book2:12.6) | [161번](page:midterm3#q161) | [사진 조각의 자리](lesson:act#tokens) |
| 멀티헤드 | [여러 헤드](lesson:transformer#multi-head) | [12.5절](book2:12.5), [12.9절](book2:12.9) | | [ACT의 설정](lesson:act#training) |
| 잔차 연결과 층 정규화 | [두 부품](lesson:transformer#residual) | [12.7절](book2:12.7) | | |
| 블록과 파라미터 수 | [트랜스포머 블록](lesson:transformer#block) | [12.7절](book2:12.7) | [162번](page:midterm3#q162) | [ACT의 층 하나](lesson:act#decoder) |
| 마스크 | [뒤의 토큰 가리기](lesson:gpt#mask) | [12.4절](book2:12.4) | [160번](page:midterm3#q160) | [π0의 마스크](lesson:pi0#mask) |
| 교차 어텐션 | [인코더와 디코더](lesson:transformer#encoder-decoder) | [12.7절](book2:12.7) | | [ACT의 디코더](lesson:act#decoder) |
| 다음 토큰의 확률표 | [확률표](lesson:gpt#next) | [14.2절](book2:14.2) | | [어휘에 행동 넣기](lesson:vla-tokens#action-token) |
| 정답을 만드는 법과 손실 | [글 안의 정답](lesson:gpt#label), [손실](lesson:gpt#loss) | [12.8절](book2:12.8) | | [행동 토큰을 배우는 법](lesson:vla-tokens#training) |
| GPT의 구조 | [GPT-2](lesson:gpt#structure) | [12.8절](book2:12.8) | | [OpenVLA의 세 부분](lesson:vla-tokens#openvla) |
| 한 토큰씩 쓰기, KV 캐시 | [한 토큰씩](lesson:gpt#generate) | [14.2절](book2:14.2) | | [KV 캐시](lesson:pi0#kv-cache) |
| 온도와 top-k | [토큰 고르기](lesson:gpt#sampling) | [14.3절](book2:14.3) | | [행동 토큰 고르기](lesson:vla-tokens#generate) |
| 모델의 크기: 파라미터 수, 메모리, 손실 | [크기를 키우면](lesson:gpt#size) | [14.6절](book2:14.6) | [162번](page:midterm3#q162) | [5B와 55B의 성공률](lesson:vla-tokens#co-fine-tuning) |
| 사진을 조각으로 | [조각](lesson:vit#patch), [벡터로](lesson:vit#embedding) | | | [CLIP의 사진 쪽](lesson:clip#encoders) |
| 요약하는 자리 [CLS] | [요약하는 자리](lesson:vit#cls) | | | [CLIP의 사진 쪽](lesson:clip#encoders) |
| ViT의 크기와 토큰 수 | [구조](lesson:vit#encoder), [잘게 자르면](lesson:vit#cost) | [10.1절](book2:10.1) | | [토큰 64개](lesson:groot#pixel-shuffle), [TokenLearner](lesson:rt1#tokenlearner) |
| ViT와 CNN | [가정과 데이터](lesson:vit#data) | [10.1절](book2:10.1) | | [ResNet-18을 쓰는 정책](lesson:resnet#robot) |
| 사진 토큰을 언어 모델에 넘기기 | [조각을 모두](lesson:vit#robot) | | | [VLA의 눈](lesson:clip#vla), [OpenVLA의 구조](lesson:vla-tokens#openvla) |

큰 모델을 조금만 고치는 LoRA는 이 페이지에 없습니다. 원리는 [2권 14.7절](book2:14.7)과 [165번](page:midterm3#q165), [166번](page:midterm3#q166)에, OpenVLA에 쓴 결과는 [19장](lesson:vla-tokens#lora)에 있습니다.

### 18장과 19장을 배우기 전에 {#transformer-guide-before}

시간이 없다면 아래만 읽어도 정책의 이야기를 따라갈 수 있습니다. 하나에 5분에서 10분쯤 걸립니다.

**[18장](page:ch18) 전에**

1. [세 가지 토큰](lesson:tokenizer#three). 글, 사진, 행동이 모두 토큰이라는 이름으로 들어옵니다. 무엇이 번호이고 무엇이 숫자 묶음인지만 가르면 됩니다.
2. [쿼리(query), 키, 값](lesson:transformer#qkv). 어텐션(attention)의 중심이 되는 계산입니다. 표의 숫자를 한 줄만 직접 계산해 보세요.
3. [위치 알려 주기](lesson:transformer#position). 사진의 칸에 자리를 알려 주지 않으면 물체가 왼쪽인지 오른쪽인지 모릅니다.
4. [인코더(encoder)와 디코더(decoder)](lesson:transformer#encoder-decoder). ACT가 고정된 쿼리로 사진을 읽는 방법이 여기에 있습니다.

**[19장](page:ch19) 전에**

1. 위의 넷 가운데 아직 읽지 않은 것.
2. [뒤의 토큰 가리기](lesson:gpt#mask)와 [한 토큰씩 쓰기](lesson:gpt#generate). RT-2와 OpenVLA가 행동을 글처럼 쓰는 방식이고, 느린 까닭입니다.
3. [사진을 조각으로](lesson:vit#patch) 자르는 데서 [조각을 벡터(vector)로](lesson:vit#embedding) 바꾸는 데까지, 그리고 [로봇은 조각을 모두 씁니다](lesson:vit#robot). 사진 토큰 256개가 어디서 오는지 알 수 있습니다.

π0-FAST까지 읽을 생각이라면 [FAST](lesson:tokenizer#fast)를 더합니다. 손실(loss)과 기울기(gradient)가 낯설면 [딥러닝 기초](lesson:nn-guide#before)의 목록을 먼저 봅니다.

> **교재에서** 이 페이지의 말은 교재 2권을 따랐습니다. 눈에 띄게 다른 것은 둘입니다. 교재 13장이 사전이라고도 하는 토큰의 목록을 이 페이지는 14장처럼 어휘(vocabulary)라고 합니다. 교재의 피드포워드를 이 페이지는 피드포워드 신경망(feed-forward network), 줄여서 FFN이라고 합니다. 로봇을 제어할 때의 [앞먹임(feedforward)](page:ch12#s15-9)과 헷갈리지 않게 하려는 것입니다.
