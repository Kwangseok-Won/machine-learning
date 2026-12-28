# Check of the Robotics Roadmap lesson `clip` (commit 5dc3c08), 2026-12-28

Lines are those of `lessons/clip/README.md`; `quiz` = `quiz.yaml`, `fig` = `figures/*.svg`. CLIP p. = page of the arXiv PDF 2103.00020v1; the other papers likewise (editions in `sources.md`).
"calc" = `check/clip.py` (output `check/clip.txt`, last line `OK: 171`). "run" = `check/run_models.py` and `check/run_korean.py`, released weights on this computer (outputs `check/runs.txt`, `check/runs_korean.txt`).

## (a) Counts

81 claims: holds 57, wrong 5, misleading 6, small 13, not verifiable 0. Three needed statements are missing in the lesson and stand in the table with their line (C20, C40, C78).

Verdicts: **holds**; **wrong** (contradicts a source, a run or a computation); **misleading** (true words, but the reader takes away something false, or a needed condition is missing); **small** (rounding, wording, a side condition); **not verifiable**.

The eight that matter most: C10 (trained pairs do not point the same way), C11 (the figure would choose the wrong caption), C28 (the loss bound), C40 (the probability is only among the given sentences), C52 (left and right are at chance, also for NegCLIP), C56 (the paper does give a reason for fine-grained classes), C78 (CLIP does not read Korean), C73 (why VLAs use SigLIP).

## (b) Claims

| No. | Line | Claim | Source and place, or computation | Verdict |
| --- | --- | --- | --- | --- |
| C1 | 41 | COCO detector with 80 names knows "cup", cannot pick "파란 머그컵" | learn4 p. 46, manuscript 19.1 (b01 prints the 80 names) | holds |
| C2 | 45, 542 | OK-Robot: 58.5% in 10 unseen homes, no training there | OK-Robot p. 1 abstract, p. 6 III-A | holds |
| C3 | 50 | ImageNet about 1.28 million labelled photos, 1000 classes | CLIP p. 6 (3.1.3), p. 39 Table 9 (1,281,167) | holds |
| C4 | 64 | 400 million pairs; 500,000 queries; words occurring at least 100 times in English Wikipedia and others; at most 20,000 pairs per query | CLIP p. 3 (2.2) and its footnote 1 | holds |
| C5 | 65 | "그래서 흔한 단어와 드문 단어가 고르게 들어옵니다" | CLIP p. 3: "approximately class balance". 20,000 is a ceiling only; the mean is 400 million / 500,000 = 800 (calc) | small |
| C6 | 72~83, 88 | Generating word by word is slowest; bag-of-words needs 1/3 of the photos, contrastive 1/4 of that | CLIP p. 4 (2.3) and Figure 2 ("three times slower", "a further 4x", x axis: images processed) | holds |
| C7 | quiz 19 | In the same comparison "같은 정확도에 드는 계산이 bag-of-words 예측보다도 4 배 적었다" (also choice 1) | Figure 2 counts images, not computation. p. 4 says the language model alone already uses twice the compute of the image encoder | small |
| C8 | 104 | "image encoder 는 ViT 구조라서" | CLIP p. 4 and 5 (2.4, 2.5): five ResNets and three ViTs. The lesson's own CLIPort uses CLIP ResNet-50 (CLIPort p. 5) | misleading |
| C9 | 106 | A position looks at the tokens before it; only EOT has seen the whole sentence | CLIP p. 5; code `clip/model.py` 331~333 (mask), 354 (EOT = largest token number). A position also sees itself, and the empty positions after EOT see it too, but are not used | small |
| C10 | 122, 123, fig embedding-space | After training "짝끼리 거의 같은 방향을 가리키고" | run: ten photos with fitting captions, CLIP ViT-B/32: matched cosine 0.31 (0.29 to 0.36), an angle of 72°, others 0.15; two photos are closer to each other (0.49) than a photo to its own caption. SigLIP B/16: 0.12, 83°. Liang et al. 2022, p. 1 and 2, Figure 1: images and texts in "two completely separate regions" (modality gap). The lesson's own zero-shot example has 0.30 | wrong |
| C11 | fig embedding-space | In the right half each photo is nearest to its own caption | calc from the SVG's end points: cat photo to cat caption 22°, cat photo to DOG caption 20°. Row I₁ and column T₂ choose wrong | wrong |
| C12 | 109 | ViT-B/32: both outputs become 512 numbers | run: projections 768 to 512 and 512 to 512 | holds |
| C13 | 112~117 | Unit length, dot product = cosine; [3, 4] and [4, 3] give 0.96 | calc, two ways | holds |
| C14 | 118 | Without unit length "밝은 사진이라 vector 가 길게" would score high everywhere | The rule holds (calc); that a bright photo gives a long vector is an invented reason, and the pixels are normalised first (`clip.py`, preprocess) | small |
| C15 | 130~138, fig dual-encoder | 50 tokens, width 768 and 512, 12 layers, vocabulary 49,408, 77 tokens, paper 49,152 and 76, 151,277,313 parameters | calc from the shapes; run; CLIP p. 5; OpenAI notebook "Interacting with CLIP" prints the same | holds |
| C16 | 140 | ViT-L/14: 257 tokens at 224 px | calc | holds |
| C17 | fig dual-encoder | "a photo of a cat." = 6 tokens + 2 | run (tokenizer) | holds |
| C18 | 149~155, fig contrastive-matrix | The table 0.8, 0.7, 0.9 and what a row and a column mean | calc (figure = text); stated as an example. True cosines are about 0.3 and 0.15 with a scale of 100 (C10) | holds |
| C19 | 160 | In-batch negatives, none collected | CLIP p. 4 (2.3), Figure 3 | holds |
| C20 | 160 | Condition missing: another pair's caption can also fit the photo | SigLIP p. 9 (4.10) on noisy pairs; general. Two cat photos in one batch are then treated as wrong pairs | small |
| C21 | 171~176, fig row-softmax | Row I₂: 6, 7, 2; 0.2676, 0.7275, 0.0049; loss 0.318; rows 0.049, 0.318, 0.000; columns 0.086; total 0.104 | calc; torch `cross_entropy` | holds |
| C22 | 176, 202, 209 | "평균 0.122" over the rows | calc: 0.1227, so 0.123. The lesson averaged rounded terms | small |
| C23 | 194, 198 | Sums 1.0004 and 1.1356, probabilities 0.9996 and 0.8806 | calc: 1.0005, 1.1357, 0.9995, 0.8805 | small |
| C24 | 181~183 | Name InfoNCE from van den Oord et al. 2018, from noise-contrastive estimation | 1807.03748v2 p. 3 (2.3) "which we will call InfoNCE". CLIP p. 4: the objective itself is older (Sohn 2016, multi-class N-pair loss); the two directions come with Zhang et al. 2020 | holds |
| C25 | 211~214 | The formula, both directions averaged | CLIP Figure 3; calc by hand, torch, autograd | holds |
| C26 | 218~225 | Later table: about 0.0014 | calc | holds |
| C27 | 230~243 | Slope = probability − right answer; 0.2676, −0.2725, 0.0049; more than 50 times | calc by autograd and finite difference; the ratio is e⁴ = 54.6. This is the slope for the logit; for the cosine it is 1/τ = 10 times as large, and the column adds its share (0.387 in all for this cell) | holds |
| C28 | 275~278, 285~293, quiz 150 | At τ = 1 "가장 좋은 경우" the other scores are all −1, loss 8.4, so perfect embeddings lower it by only 2 | calc: right for ONE row. All rows at once cannot be there: the average other score is at least −1/(B−1). Best loss 9.40 for B = 32,768 (B = 3: 0.369, probability 0.691), found by proof and by optimisation. The loss can fall by 1.0, not 2 | wrong |
| C29 | 246~249 | Batch 32,768; 32,767 negatives; about 1.07 billion cells | CLIP p. 5 (2.5); calc | holds |
| C30 | 244~247 | A larger batch gives harder negatives and so finer distinctions | Plausible; not without limit: SigLIP p. 4, Figure 2: saturation at about 32k, "a very large batch size hurts both losses" when trained from scratch. The lesson says the first half later (496) | small |
| C31 | 250 | At the start all scores are near 0, loss log B = 10.4 | run: untrained CLIP of this shape: cosines −0.07 to 0.01, loss 2.312 for ten pairs (log 10 = 2.303) | holds |
| C32 | 256~263 | Exercise with 4 pairs: 1.386 and 3 | calc | holds |
| C33 | 267~283, fig temperature | τ = 1 and 0.1: probabilities and losses; order unchanged; same operation as in GPT | calc; volume 2, 14.3 | holds |
| C34 | 297, 298 | τ is learned, starts at 0.07 (scale 14.3), stored as a logarithm | CLIP p. 4 (2.3), p. 5 (2.5), Figure 3; `clip/model.py` 295 | holds |
| C35 | 299 | Limit 100; without it training was unstable | CLIP p. 5 (2.5) "which we found necessary to prevent training instability" | holds |
| C36 | 300, 305 | Published weight 4.6052 = scale 100 | run | holds |
| C37 | 303~305 | A smaller τ is not always better | calc; C35. "τ 를 줄이면 loss 가 내려갑니다" holds only while the right scores are the largest of their rows and columns | small |
| C38 | 307~314 | Exercise: scale 50 | calc | holds |
| C39 | 319~340, fig zero-shot | 0.30, 0.27, 0.18, 0.22 give 0.952, 0.047, 0, 0; without the scale 0.265, 0.257, 0.235, 0.244 | calc | holds |
| C40 | 341~343 | With 100 the probability says "얼마나 확신하는지" | calc: 0.25 and 0.23 give 0.881, so do 0.10 and 0.08. run: a cat photo with "truck", "banana", "airplane" gets 0.77 for banana, with cosine 0.20. The softmax only divides among the given sentences | misleading |
| C41 | 344, 345 | Best model 76.2% on ImageNet, equal to the original ResNet-50, without its 1.28 million labels | CLIP p. 6 and 7 (3.1.3, Table 1). The model is ViT-L/14@336px (p. 5) | holds |
| C42 | 349~357 | +1.3%p for the template, +3.5%p more for 80 | CLIP p. 7 and 8 (3.1.4); "almost 5%" together | holds |
| C43 | 358~360 | The ensemble costs nothing at classification time | CLIP p. 8 | holds |
| C44 | 362~365 | "crane" twice in ImageNet; "a type of pet" helped | CLIP p. 7 and 8 | holds |
| C45 | 368~373 | Average and normalise again: [0.707, 0.707]; the notebook does it with 80 templates | calc; `Prompt_Engineering_for_ImageNet.ipynb` (`zeroshot_classifier`) | holds |
| C46 | 376~379 | OK-Robot: 171 trials, wrong object 9.3% is the largest single cause, two nearly equal sentences | OK-Robot p. 6, p. 7, Figure 7 | holds |
| C47 | 382~385 | MNIST 88.4% against 92.5% for logistic regression on pixels; almost no similar photos | CLIP p. 46 Table 14, p. 19 (6) | holds |
| C48 | 388~396 | Exercise 0.881 | calc | holds |
| C49 | 407 | Counting is weak (CLEVRCounts) | CLIP p. 9 (3.1.5), p. 8 Figure 5 (−18.2), p. 19 | holds |
| C50 | fig limits | "두 마리" 0.30, "세 마리" 0.29 as an example | run: two cats: 0.286 (two), 0.272 (three), 0.263 (four): close, and the right one wins | holds |
| C51 | 408 | CLIP ViT-B/32: 59% over all relations, 56% spatial, chance 50% | Yuksekgonul p. 4, p. 17 Table 2, p. 20 Table 6 | holds |
| C52 | 408, 424, 431~438, quiz 238~250 | For "왼쪽 컵": a hard negative with the relation changed teaches it; "NegCLIP … 81%까지" | Table 2: "to the left of" and "to the right of", 7,741 questions each (77% of the spatial ones): CLIP 0.49, NegCLIP 0.50. The 81% is the mean over all kinds of relations, verbs included, with equal weight ("Macro Accuracy", p. 20); spatial 0.66; every spatial question counted once: 0.50 and 0.55 (calc). NegCLIP swaps nouns, adjectives, adverbs, verb phrases (p. 7), it was not built for left and right | misleading |
| C53 | 409 | Below task-specific models on cars, flowers, aircraft | CLIP p. 19 (6) | holds |
| C54 | 409, 628, fig limits | "세밀한 구분에 약합니다" as a general rule | CLIP p. 8: "a wide spread": Stanford Cars +28.9 and Food101 +22.5 over a linear classifier on ResNet-50 features, Flowers102 −12.5, FGVCAircraft −11.3, Birdsnap (birds) −3.2 | misleading |
| C55 | 410 | Distance to the nearest car is weak | CLIP p. 9, Figure 5 (−34.0), p. 19 "near random" | holds |
| C56 | 418~420 | "CLIP 논문이 이유를 적은 것은 거리 분류뿐" | CLIP p. 8: for the fine-grained data sets "we suspect these difference are primarily due to varying amounts of per-task supervision between WIT and ImageNet"; for MNIST p. 19 (almost no such photos), which the lesson itself cites at 384 | wrong |
| C57 | fig limits | "설명 글은 대개 "새" 라고만 쓴다", without "가설" | no source; the text (418) calls it a hypothesis | small |
| C58 | 412~416 | Hypothesis: words alone suffice, so no pressure to encode order; retrieval stays good without order | Yuksekgonul p. 1, p. 6 (3, "we hypothesize"), Figure 2 | holds |
| C59 | quiz 225~234 | The same as a fact: "순서를 배우지 않았기 때문이다", and "무작위(50%)와 비슷하게" for the horse and grass sentence | The paper: hypothesis. For "eating" CLIP has 0.57 on 21 questions (Table 2) | small |
| C60 | 421~423 | NegCLIP: 59%, 63% without negatives, 81% | p. 20 Table 6. Table 2 prints 0.59, 0.64, 0.80 for the same models | holds |
| C61 | 425~427 | One vector for the whole photo blurs where; robot models use patches or another part | CLIPort p. 1; OWL-ViT p. 2; OpenVLA p. 3 ("patch-as-token") | holds |
| C62 | 443~448, 464~470 | Softmax needs all-gathers and the B×B matrix; captions go round the ring; D permutes beat two all-gathers | SigLIP p. 3 and 4 (3.3), Figure 1; calc: three devices give the full loss | holds |
| C63 | 450, 451, quiz 261 | SigLIP uses "같은 두 encoder", only the loss changes | The loss is the subject of the paper, yes. The released models have an attention pooling head over all patches and no [CLS] (run: 196 positions for 196 patches, `SiglipMultiheadAttentionPoolingHead`; SigLIP 2 p. 9: "we use a MAP head instead of a CLS token") | small |
| C64 | 452~484, fig siglip | Sigmoid values, nine cells, 2.292, 0.764 | calc; torch `logsigmoid` and `binary_cross_entropy_with_logits` | holds |
| C65 | 486~492 | Start t = 10, b = −10; share 0.00003; 99.997% of the loss from the other cells at b = 0 | SigLIP p. 3 (3.2), p. 9; calc: per photo 22,713 at b = 0 against 11.5 at b = −10. run: the trained B/16 ends at t = 117, b = −12.9 | holds |
| C66 | 493~495 | Clearly better below 16k (SigLiT); gap closes; from scratch the peak comes earlier and is slightly higher | SigLIP p. 4, Figure 2 | holds |
| C67 | 496, 497 | Up to one million; saturation at about 32k; 84.5% with four TPUv4 in two days | SigLIP p. 1, p. 4, p. 6 (g/14, batch 20k) | holds |
| C68 | 499~510 | Exercise 0.018 and 0.693 | calc | holds |
| C69 | 519~537, fig applications | YOLO-World compares box embeddings with CLIP's text embeddings; names can be computed beforehand and stored as weights | YOLO-World p. 2, p. 4 (3.2, formula 1), p. 5 (text encoder frozen in pre-training). The score has a learned scale and shift | holds |
| C70 | 530~533 | LVIS 1203 names, 35.4 AP, 52 photos per second on V100; GLIP-T 26.0 at 0.12; Grounding DINO-T 27.4 at 1.5 | YOLO-World p. 6, p. 7 Table 2 (LVIS minival, Fixed AP) | holds |
| C71 | 539~541, fig open-vocab-pick, 591~597 | OK-Robot stores "물체마다" place and embedding; any new sentence finds another object, "그대로 쓰고" | OK-Robot p. 3: the memory is a grid of 5 cm voxels with averaged embeddings; what enters it was detected with a fixed large list of names (from ScanNet200); it stays static after the scan. An object that was not detected, or was moved later, is not found | misleading |
| C72 | 542, 543 | 82.4% after better queries, tidying and leaving out hard objects | OK-Robot p. 2 | holds |
| C73 | 570, 571, quiz 334~346 | SigLIP's output lies in the same space as words, "언어 model 이 … 함께 다루기 쉽습니다" (the quiz's right answer) | The shared space is that of SigLIP's OWN text encoder, for the pooled vector. The language model has another space: PaliGemma p. 3 trains a linear layer in between, OpenVLA p. 4 a small MLP. PaliGemma p. 2 gives performance and size as the reason; p. 4: CLIP and SigLIP "typically lack" spatial understanding, so the encoder is trained further; OpenVLA p. 6: training it further was "crucial" | wrong |
| C74 | 575~578 | PaliGemma = SigLIP So400m + Gemma-2B; π0 starts from PaliGemma; OpenVLA = SigLIP + DINOv2 + Llama 2; SmolVLA = SmolVLM-2 with SigLIP, 64 tokens | PaliGemma p. 1, 2; π0 p. 4 (names PaliGemma only); OpenVLA p. 4; SmolVLA p. 4 | holds |
| C75 | 580~582 | Prismatic about 10%p above LLaVA; authors credit spatial reasoning | OpenVLA p. 6 ("roughly 10% in absolute success rate", "We attribute"). LLaVA uses CLIP ViT-L/14 (2304.08485 p. 4) | holds |
| C76 | 583, quiz 345 | VLAs pass on "patch token 을 전부", "[CLS] 하나 대신" | SigLIP has no [CLS] (C63). SmolVLA merges neighbours down to 64 tokens per photo, as the lesson's own table says | small |
| C77 | 547~563 | CLIPort: What and Where, CLIP frozen, 9 real tasks, 179 pairs, one model; "pink"; 45.8 to 75.7 | CLIPort p. 1, 2, 5, 7, 8 (Table 2, 4.2). Both streams are joined and serve picking and placing (p. 4 Figure 2) | holds |
| C78 | 44, 58, 72, 96, 319~340 | "아무 문장이나" can be compared; all examples are Korean sentences | CLIP p. 3: English queries. run: ten photos with Korean captions: right in 2 of 10 rows, the ten captions are almost one vector (0.965). English: 10 of 10. SigLIP B/16 and SigLIP 2: Korean 10 of 10. learn4 p. 51: "빨간 상자" finds the arm's base with 0.09 | misleading |
| C79 | 553~556 | Transporter: top view, pick, then best fit of the crop; learns from scratch, no language | CLIPort p. 2; Transporter Networks 2010.14406v3 p. 1, 4 | holds |
| C80 | 586~589 | CLIP only scores, it makes no action | OK-Robot p. 3, 4 (the grasps are also filtered with a sentence, by LangSam) | holds |
| C81 | 606~641 | Summary answers | as C10, C52, C54, C73 above; "큰 차이가 없습니다" for 59 against 50 fits the paper (p. 4 "near or below chance") | holds |

Not checked further: the invented scores in `limits.svg` and `open-vocab-pick.svg` (0.31, 0.26, 0.22, 0.12), which the lesson calls examples.

## (c) What does not hold, with a proposed sentence

**C5 (small, 65).** "흔한 단어의 쌍이 너무 많아지지 않게 하려는 상한입니다. 검색어 하나에 평균 800쌍쯤이라, 드문 단어는 2만 쌍에 한참 못 미칩니다."

**C7 (small, quiz 1).** Say 사진 수 in choice and answer: "같은 정확도에 이를 때까지 본 사진의 수가 단어 맞히기의 4분의 1이었습니다."

**C8 (misleading, 104).** "CLIP 논문은 image encoder로 ResNet 다섯 가지와 ViT 세 가지를 학습했습니다. 여기서는 ViT-B/32를 봅니다. 뒤에 나오는 CLIPort는 ResNet-50을 쓴 CLIP입니다."

**C9 (small, 106).** "각 자리는 자기 자신과 그 앞의 토큰만 봅니다. 그래서 문장을 끝까지 본 EOT 자리의 출력을 씁니다."

**C10 (wrong, 122~124; also fig embedding-space, its caption, and 609).** A trained CLIP separates pairs by a small lead, not by equal direction. This is also why the scale of 100 is needed, so it helps the next part. "학습이 끝나도 사진과 설명의 화살표가 겹치지는 않습니다. 공개된 CLIP ViT-B/32에 사진 10장과 맞는 설명을 넣어 보니, 짝의 코사인 유사도는 평균 0.31(각도로 72°)이고 짝이 다른 칸은 평균 0.15였습니다. 사진은 사진끼리, 글은 글끼리 모이고 둘 사이에는 틈이 남습니다. 이것을 modality gap이라고 합니다. CLIP이 배우는 것은 맞는 짝이 다른 짝보다 높은 점수를 받게 하는 일입니다." Say at the 3×3 table: "숫자는 손으로 계산하기 쉽게 크게 잡은 예입니다. 실제 값은 0.3 안팎이고, 대신 곱하는 수가 100입니다."

**C11 (wrong, fig embedding-space).** Redraw: every photo nearest to its own caption (for example photos at 60°, 15°, 155° and captions at 72°, 3°, 143°), or better a sketch with two groups (photos, captions) in the same order. Label it 그림으로 보인 예: it is no projection of measured vectors, though 122 says "2 차원으로 줄여 그린 것".

**C14 (small, 118).** Leave the bright photo out: "길이를 1로 맞추면 긴 벡터라는 까닭만으로 모든 설명과 높은 점수를 받는 일이 없습니다."

**C20 (small, 160).** Add: "같은 묶음에 고양이 사진이 두 장 들어오면, 맞는 설명인데도 짝이 아닌 것으로 다뤄집니다. 이런 칸은 조금 잘못된 신호를 줍니다."

**C22, C23 (small, 176, 194, 198, 202, 209).** 0.123; 1.0005 and 0.9995; 1.1357 and 0.8805. The total stays 0.104. In 202 write (0.0495 + 0.3181 + 0.0005) ÷ 3 = 0.123.

**C28 (wrong, 275~278 and the fold 285~293; quiz 150 can stay, "아래로 내려가지 않는다" is true).** Reason: put all photos at u_i and captions at v_i with length 1. The sum of all B² scores is (Σu)·(Σv). With right scores of 1 it is |Σu|² ≥ 0, so the others average at least −1/(B−1); in general the gap between the mean of the other scores and the mean of the right ones is at least −B/(B−1), and the average of the convex loss is smallest there. "한 줄만 보면 가장 좋은 점수는 정답 1, 나머지 −1입니다. 그런데 모든 사진과 설명이 한꺼번에 그럴 수는 없습니다. 서로 반대를 가리키는 화살표를 셋만 그려 봐도 알 수 있습니다. 셋일 때 가장 좋은 배치는 120°씩 벌어진 모양이고, 나머지 점수는 −0.5입니다. 32,768쌍이면 나머지 점수의 평균은 거의 0이 한계입니다. 그래서 손실은 9.4에서 멈춥니다. 시작할 때의 10.4에서 1밖에 줄지 않습니다." The fold's formula then has e^{−1/(B−1)} in place of e^{−1}. With τ = 0.01 the bound is still practically 0.

**C30 (small, 244).** Add the limit found later: "효과에는 끝이 있습니다. SigLIP의 실험에서는 3만 2천쯤에서 더 좋아지지 않았습니다."

**C37 (small, 304).** "짝의 점수가 이미 가장 클 때 τ를 줄이면 손실이 내려갑니다. 짝이 1등이 되지 못한 줄에서는 τ가 0에 가까워질수록 손실이 끝없이 커집니다."

**C40 (misleading, 341~343; quiz zero-shot 2 can stay).** "이 확률은 우리가 넣은 문장들끼리 나눠 가진 몫입니다. 맞는 문장이 하나도 없어도 합은 1입니다. 고양이 사진에 트럭, 바나나, 비행기만 물었더니 공개된 CLIP은 바나나에 77%를 주었습니다. 코사인 유사도는 0.20으로 낮았습니다. 그래서 물체가 있는지 없는지는 이 확률로 알 수 없습니다." This leads directly to the class: OWLv2 scores each name alone with a sigmoid, so "a banana" gave no box (learn4 p. 51).

**C52 (misleading, 408, 424, 437; quiz limits 2).** "왼쪽과 오른쪽은 더 어렵습니다. 같은 시험에서 '왼쪽에', '오른쪽에'를 묻는 문제는 CLIP이 49%, NegCLIP도 50%로 동전 던지기와 같았습니다. 81%는 '먹는다', '탄다' 같은 동사까지 모든 관계를 같은 무게로 평균한 값입니다. 공간 관계만 평균하면 66%입니다." For the exercise: "관계만 다른 설명을 negative로 넣으면 그 차이를 구별하라는 신호가 생깁니다. 다만 NegCLIP의 방법으로 왼쪽과 오른쪽은 나아지지 않았습니다." run on the class photo: "right of" 0.262, "left of" 0.264, the wrong one wins.

**C54 (misleading, 409, 628; fig limits third panel).** "세밀한 구분은 문제마다 다릅니다. ResNet-50의 특징으로 배운 분류기와 견주면 차의 모델은 28.9%포인트 높았고, 꽃의 종은 12.5%포인트, 비행기 기종은 11.3%포인트 낮았습니다. 그 문제에 맞춰 만든 모델보다는 셋 다 낮습니다." Birds in the figure: use flowers or aircraft; for birds the gap was small (−3.2).

**C56 (wrong, 418~420).** "CLIP 논문은 거리 분류는 학습 데이터에 없을 법한 일이라서, 세밀한 구분은 문제마다 학습 데이터에 든 예의 양이 달라서일 것이라고 짐작했습니다. 개수에 약한 까닭은 적지 않았습니다."

**C57, C59 (small, fig limits, quiz limits 1).** "설명 글이 '새'라고만 적어서일 수 있습니다(가설)". Quiz: "저자들이 세운 가설은 무엇일까요?"

**C63, C76 (small, 450, 583, quiz robot-use 3).** "SigLIP에는 [CLS]가 없고, 모든 조각의 출력을 어텐션으로 모아 벡터 하나를 만듭니다. VLA는 이렇게 모으기 전의 조각별 출력을 씁니다. SmolVLA는 이웃한 조각을 합쳐 사진 한 장을 64개로 줄입니다."

**C71 (misleading, 539, 596; fig open-vocab-pick bottom line).** "OK-Robot의 기억은 5cm 칸마다 적은 임베딩입니다. 방을 훑을 때 미리 준비한 긴 이름 목록으로 물체를 찾아 두었으므로, 그때 찾지 못한 물체나 나중에 옮긴 물체는 문장을 바꿔도 나오지 않습니다."

**C73 (wrong, 570, 571; quiz robot-use 3, choice and answer).** "사진 인코더의 출력은 언어 모델의 공간에 바로 놓이지 않습니다. 그래서 둘 사이에 선형층이나 작은 MLP를 두고 함께 학습합니다. SigLIP을 고르는 까닭으로 PaliGemma의 저자들은 크기에 견주어 성능이 좋다는 점을 들었습니다. 위치를 아는 힘은 모자라다고 보고 이 인코더도 이어서 학습합니다. OpenVLA는 이 학습이 꼭 필요했다고 적고, DINOv2를 곁들입니다." Quiz: change the right choice to "설명 글로 배운 특징이 좋고 크기가 알맞기 때문이고, 조각별 출력을 넘긴다".

**C78 (misleading, everywhere the examples are Korean).** Once, at the two encoders: "이 절의 예문은 읽기 쉽게 우리말로 옮긴 것입니다. OpenAI의 CLIP은 영어 설명으로 배웠습니다. 우리말 설명 10개를 넣어 보니 거의 같은 벡터가 되어, 사진 10장 가운데 2장만 맞혔습니다. 실제로 쓸 때는 영어로 적습니다."

## (d) What the site has already

| Part of the lesson | Already on our site | What to keep | Deck learn4 | Manuscript |
| --- | --- | --- | --- | --- |
| 정해진 class 목록의 한계 | `ch19#ch19-sessions-detect` (80 names, `bowl` but no `box`); `ch15#classical-pick-by-name` | Two sentences and the figure `fixed-vs-open`; link back | 46 | 19.1 「이름표가 정해진 눈」; vol. 3, 9.8 |
| 사진과 글 4억 쌍, 세 방법 비교 | none | All | 45, 50 ("수억 쌍") | 19.1, 19.4 |
| 두 encoder와 임베딩 공간 | `ch18#act-tokens` (tokens of a photo), `ch18#diffusion-policy-encoder` (names CLIP's ViT once), `linalg#s6` (dot product); rt1 in this page (one sentence = 512 numbers) | All; ViT itself in three sentences until the transformer page exists | 48 ("비전 인코더", "사진 조각") , 50 ("한 공간의 화살표") | 19.3, 19.4; vol. 2: 13.7, 4.11, 10.1 |
| 유사도 행렬, 소프트맥스, 교차 엔트로피, 기울기 | `midterm3` questions 140, 141 (cross-entropy, first loss log of the number of classes); `symbols` (softmax, Σ); `ch18#diffusion-policy-encoder` (softmax by hand) | The 3×3 example and the row; the slope table; the long table in a fold | none | vol. 2: 6.2, 6.5, 8.11 (first loss), 14.3 |
| 온도 | `ch17#off-policy-temperature` (α), `ch16` MPPI | Keep, with one reminder: here it divides scores inside a softmax, as in vol. 2, 14.3 | none in 43~70 (learn2b 107: MPPI) | vol. 2: 14.3 |
| zero-shot 분류, 문구 | `ch19#ch19-sessions-detect` (words change the score) | All; the ensemble's arithmetic in a fold | 51 (red box 0.27, red cube 0.61) | 19.4 「말 고르기와 문턱」 |
| 개수, 위치, 세밀한 구분 | `ch19#ch19-sessions-19` (SmolVLM's answers) | All, with C52, C54, C56 | 49 (left or right answered rightly by a VLM) | 19.3 |
| SigLIP | none | The idea, the nine cells, −10; sharing over devices short or in a fold | 50 | 19.4 |
| Detection and picking | `ch19#ch19-sessions-detect`, `ch19#ch19-sessions-depth`, `ch15#classical-pick-by-name`, `ch20#real-robot-by-name` | OWL-ViT and OWLv2 first (the class uses OWLv2), YOLO-World short, OK-Robot | 50, 51, 52, 53, 60 | 19.4, 19.5 |
| CLIPort | none (`ch15#classical-pick` has the top view idea) | Short: what and where, 179 pairs, pink | 57, 62 | 19.6 |
| SigLIP in VLAs | `ch19#ch19-sessions-vla`; vla-tokens and pi0 of this page | The table, with C73; the rest belongs to those lessons | 48, 61 | 19.3, 19.6 |

### Differences between lesson and class

- **Score.** Lesson: cosine × 100, softmax over the sentences. OWL-ViT and OWLv2: (cosine + shift) × scale, both computed per patch, then a sigmoid for every name alone (OWL-ViT p. 6; transformers `modeling_owlv2.py` 960~990 and `image_processing_owlv2.py` 169). run on the class picture: all five scores of learn4 p. 50 came out equal (0.27, 0.28, 0.72, 0.16, 0.43), asked together or alone. It is the SigLIP form, so SigLIP is the bridge to the class. The deck's "점수는 확률이 아니라 순위로" fits.
- **One box, one name.** When "a red box" and "a red cube" are asked in one list, the class's helper returns only "a red cube" for the red box: each box keeps the name with the highest score (sigmoids 0.275 and 0.607), and "a red box" vanishes. In the class they were asked separately.
- **What was trained.** Deck p. 50 and manuscript 19.4 say that photo patches and texts were matched on hundreds of millions of pairs. In fact whole photos were matched first (CLIP), the pooling is removed, then the patches learn names from boxes (OWL-ViT p. 3, Figure 1); OWLv2 adds boxes that OWL-ViT drew itself on web photos (OWLv2 p. 2, Figure 1). A simplification, no error: "사진 전체와 글의 짝으로 먼저 배우고, 조각마다 이름을 맞히는 일은 네모가 표시된 사진으로 다시 배웁니다."
- **온도.** The lesson divides by τ and stores 1/τ; volume 2 (14.3) divides logits by 온도 when it draws a token; `ch17` and `ch16` use the word for α and for MPPI. Same effect (flat or peaked), different use.
- **log.** Lesson `log`, volume 2 `-log` and `ln`: natural logarithm in all.
- **배치 / 묶음.** Volume 2 writes 배치 and the shape as `(묶음, 클래스 수)`; `ch18` uses 덩어리 for action chunks. Write 배치 here.
- **토큰 count.** Deck p. 48: 874 tokens for one photo in SmolVLM (it cuts the photo into tiles); SmolVLA uses 64 per photo without tiles (SmolVLA p. 4). The two numbers need one sentence if both stand on the page.
- **Slides.** No slide of learn4, p. 43 to 53, reads wrong against these sources.

## (e) Terms missing in `terms.tsv`

Counts Korean/English in the decks `learn*` and `field*`, in volume 3 chapters 14 to 20, and in volume 2 (method of `count_terms.py`). "generic" = the Korean word is common, but not in this sense.

| English | Korean counted | Decks | Vol. 3 | Vol. 2 | Proposed |
| --- | --- | --- | --- | --- | --- |
| contrastive learning | 대조 학습 | 0/0 | 0/0 | 0/0 | English; "짝과 짝이 아닌 것을 견주며 배우는 방법" |
| image encoder | 비전 인코더 | 1/0 | 1/0 | 0/0 | English, once "수업의 비전 인코더" |
| text encoder | (none) | 0 | 0 | 0 | English |
| patch | 조각 | 31/0 (partly generic) | 17/1 | 85/0 | 조각, 사진 조각 (learn4 48, 50) |
| projection (to 512) | 투영 | 16/3 generic (camera) | 3/0 | 0/0 | English, or say 행렬을 곱해 길이를 맞춥니다 |
| positive, negative | 양성, 음성 | 0 | 0 | 38, 25 generic (metrics) | English in Latin letters; in running text 짝, 짝이 아닌 칸 |
| hard negative | (none) | 0 | 0 | 0 | English: 헷갈리는 negative |
| InfoNCE, NCE, logit scale | (none) | 0 | 0 | 0 | English |
| similarity matrix | 유사도 행렬 | 0 | 0 | 0 | 유사도 행렬 (유사도 is in the table, 16 in vol. 2) |
| class | 클래스 | 10/26 | 4/0 | 113/1 | 클래스 |
| accuracy | 정확도 | 12/0 | 3/0 | 210/1 | 정확도 |
| template | 틀 | generic | generic | 템플릿 7 | 문장 틀(template) |
| bag-of-words | (none) | 0 | 0 | 0 | English: 순서를 버린 낱말 모음 |
| caption | 설명 글 | 1/0 | 2/0 | 0/0 | 설명 글 (learn4 50, 19.4) |
| alt text | (none) | 0 | 0 | 0 | English |
| logistic regression | 로지스틱 회귀 | 0/0 | 0/0 | 21/1 | 로지스틱 회귀 |
| closed vocabulary | 닫힌 어휘 | 2/0 | 2/1 | 0/0 | 닫힌 어휘 |
| open-vocabulary detector | 개방 어휘 검출기 | 3/0 | 6/1 | 0/0 | 개방 어휘 검출기 |
| vision-language-action | 비전-언어-행동 | 0/0 | 2/1 | 0/0 | VLA, once spelled out |
| language-conditioned policy | (none; 언어 지시 1, 2) | 0 | 0 | 0 | 언어 지시를 받는 정책(language-conditioned policy) |
| semantic stream, spatial stream | (none) | 0 | 0 | 0 | English: 무엇을 맡는 갈래, 어디를 맡는 갈래 |
| modality gap | (none) | 0 | 0 | 0 | English |
| attention pooling, [CLS], EOT | (none) | 0 | 0 | 0 | English |
| average precision (AP) | (none) | 0 | 0 | 0 | English |
| all-gather | (none) | 0 | 0 | 0/1 | English, or leave out |
| device | 장치 | 39/2 | 11/0 | 59/1 | 장치 |
| voxel | 복셀 | 0 | 0 | 0 | English: 5cm짜리 정육면체 칸 |
| fine-grained | (none) | 0 | 0 | 0 | 세밀한 구분(fine-grained classification) |

Already in the table and to be used: 온도, 소프트맥스, 로짓, 교차 엔트로피, 임베딩, 코사인 유사도, 내적, 시그모이드, 정규화, 인코더, 트랜스포머, 인과 마스크, 배치, 레이블, 프롬프트, 앙상블, 문턱, 파운데이션 모델, 비전-언어 모델, 개방 어휘, 미세조정, 편향, zero-shot (English), bounding box (English).
