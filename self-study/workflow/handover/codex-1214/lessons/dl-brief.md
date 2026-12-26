# Brief for the three pages on deep learning (`nn`, `transformer`, `generative`), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". Fourteen lessons of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) belong to no chapter of the robotics book. They make three pages on a subject:

| Page | Title | Lessons, in this order | Volume 2 of the textbook |
| --- | --- | --- | --- |
| `nn` | 딥러닝 기초 | linear-regression, perceptron, autograd, pytorch-mlp, cnn, resnet | chapters 3, 5, 6, 8, 9, 10 |
| `transformer` | 트랜스포머 | tokenizer, transformer, gpt, vit | chapters 12, 13, 14 |
| `generative` | 생성 모델 | vae, ddpm, flow-matching, one-step-flow | chapter 15 |

A page on a subject has `title:` and `book2:` in `pages/<key>.md` instead of `chapter:` (SP/roadmap/README.md, the table row on `pages/<페이지>.md`).

## Who reads it
The learner had volume 2 of the textbook (deep learning with PyTorch) in class in the autumn of 2026 and practised 60 exam questions on it. They now meet the same nets inside robot policies: ResNet-18 and a transformer in ACT, a denoiser in Diffusion Policy (page `ch18`), ViT, tokens and flow matching in RT-1, OpenVLA, π0 and GR00T (page `ch19`, chapters 18 and 19 of the class, taught from the end of December 2026). So these pages have two uses: to look something up that was forgotten, and to understand the parts of a robot policy. A reader who comes from a link in `ch18` lands in the middle of the page: every part must be understandable with at most one click back.

## Where this job lives
- The prompt names the worktree of the job (`SP` = `<worktree>/self-study`) and its scratch folder. The kit is `SP/roadmap/` (read its `README.md` and `STATE.md`). Another workflow may work on another page in a copy of its own: change as little of the kit's shared files as possible, and list every change to a file that existed (rows added to `terms.tsv`, entries in `links.json`, `sources.json`, `converted.json`, code) in `<scratch folder>/shared-changes.md`.

## The check of the lessons
The learner's PC checks lessons in batches and sends letters (`/home/user/scratch/rm/hermes-*.md`; the prompt names those that exist for this page). A letter is the result of a full check: the numbers were recomputed and the sources looked up. Its Korean sentences are proposals. For a lesson with a letter do NOT repeat the whole check: recompute with `check/<lesson>.py`, look up at its source every correction, what the page states most prominently, and what you change or add yourself; take 10 to 15 further claims as a sample. For a lesson without a letter the stage "claims" of this workflow makes the full check. The record `check/<lesson>.md` says for each claim whether it was checked here or on the PC. A correction that you cannot confirm is not used, and the report says so.

## Material of the class for the same subject
- The textbook, volume 2: `/home/user/scratch/python-book/manuscript-vol2/chapters/<NN-name>.md` (links are written `[2권 12.1절](book2:12.1)`, see README.md). Its example code: `/home/user/machine-learning/docs/dl/예제코드/` and the runs quoted in the manuscript.
- The exam questions with our own long explanations: the page `midterm3` (questions 121 to 180, sources `SP/midterm/content/q121-150.md` and `q151-180.md`; anchors `#q121` to `#q180`). Many of them hold a small experiment that was run with PyTorch 2.15 here.
- Our maths pages: `symbols` (softmax, temperature, cross-entropy, sigmoid, `#s7` to `#s12-4`), `detgrad` (partial derivatives, chain rule, gradient descent, Hessian), `linalg` and `rank` (matrix, rank, attention's rank).
- The robotics decks where the same nets appear: `learn4` (p. 17 the network of behavior cloning, p. 31 diffusion policy, p. 34 pictures as observation, p. 61 and 62 VLA models), `vision2` where a detector is explained. Texts in `SP/decks/data/<deck>.json`.
- The pages that use these nets: `ch17` (policy network, Gaussian policy), `ch18` (built and checked; its lessons act and diffusion-policy have parts on tokens, decoder, CVAE, conditioning, spatial softmax, U-Net, DDIM), `ch19` (planned). Read the part of `ch18` before you write the part it leads to, so that symbols and words are the same (SP/roadmap/lessons/act.md, diffusion-policy.md).

## The page
0. **이 페이지와 교재 2권** (own text, short, `lessons/<key>-guide.md`, in the manner of `lessons/ch17-sessions.md` but without class sessions): a finder table with one row per topic: topic, section of volume 2, exam questions, the place on this page, where a robot policy uses it (page and part). Every link opened and compared. Then half a screen: which three or four parts to read before chapters 18 and 19 of the class.
1. The lessons in the order of the table above. Then the glossary.
- What volume 2 explains at length (a training loop, how to load a data set) gets the short version of the lesson with the link; what it lacks (action tokens, FAST, ViT in a policy, CVAE, flow matching, mean flow) stays whole.
- Boxes "교재에서" (or "수업에서" where a deck does it) say in one or two sentences what the book does with the same thing, with the section, and say once where symbols, words or numbers differ (for example which way the diffusion steps are counted, `t` or `k`, ᾱ, the sign of the predicted noise, the direction of time in flow matching: 0 is noise in one paper and data in another).
- One widget per page is wanted if it shows what no figure can: moving a decision line or training a two-layer net on XOR step by step (`nn`); typing or moving a query and seeing the attention weights (`transformer`); a cloud of points that goes from noise to two peaks with 1, 4, 20 or 100 steps, diffusion beside flow matching (`generative`). It follows README.md's rules for widgets (keyboard, both themes, reduced motion, 400 px, a sentence that says what to look for) and its numbers are tested. If the time is better spent on the text, leave it out and say so.

## Rules worth repeating
- Facts from primary sources (papers read with pdftotext, official documentation and code, model cards, published weights, the textbook, runs). Numbers of a paper with its table or figure. State the edition or commit that was read; say "2026년 12월 현재" where a thing changes quickly.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json).
- The words follow volume 2 where it has a clear Korean word: count them there too (`count_terms.py --book` counts the manuscripts), because the counts so far come from the robotics decks and volume 3.
- Figures: every one looked at in both themes at 1280 and 400 px.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes. No chat service or AI model is named as a helper (the models that a lesson is about are its subject and stay).
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes.
