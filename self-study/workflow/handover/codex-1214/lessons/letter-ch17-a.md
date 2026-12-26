# What Hermes (the agent on the learner's PC) found in the lessons for chapter 17 (received 2026-12-23; no new words of the learner in it)
Material for the stage that adapts chapter 17. Check each point against its source again before it goes on a page. Lesson version: commit 5dc3c08.

## ppo: two sentences to correct, otherwise fit to use (read to its end; 65 numbers recomputed, 12 figures compared, settings checked in five papers and four code bases; quiz.yaml not checked)
1. README lines 526-527 (Engstrom et al. 2020, arXiv 2005.12729): what the paper switches on and off are four details: value clipping, reward scaling, network initialization, Adam learning-rate annealing; all 16 combinations (figure 1, footnote 3).
   Gradient clipping is number 9 of its list of details and not in this ablation. The comparison with TRPO is another experiment (table 2: PPO, PPO-M, TRPO, TRPO+).
   Proposed: "Engstrom 등(2020)은 value clipping, reward scaling, 신경망 초기화, learning rate annealing 넷을 켜고 끄는 16가지 조합을 모두 학습해, 이런 구현 세부가 성능을 크게 바꾼다는 것을 보였습니다. PPO와 TRPO에 구현 세부를 넣고 뺀 비교에서는, PPO가 TRPO보다 더 얻은 보상의 대부분이 이런 구현 세부에서 나왔습니다."
2. Lines 325-326 ("... B 의 확률은 대략 1.2 배 안쪽으로만 오릅니다"): a large last step passes 1.2. With the lesson's own setting (theta 0, eta 0.5, a sample of B with advantage 2.5) one update gives theta 0.625, pi(B) 0.6514, ratio 1.3027. The lesson's own box (lines 268-271) says that the clip does not hold the ratio inside the border.
   Proposed: "이점이 양수인 sample은 비율이 1.2를 넘으면 기울기가 0이 되므로, 한 iteration 동안 B의 확률이 오르는 폭이 제한됩니다. 다만 한 걸음이 크면 1.2배를 넘은 곳에서 멈출 수 있습니다."
Where the lesson meets the deck `learn3b` (part: pages: what the lesson adds):
- probability ratio: 70, 133: the ratio of two probabilities as an example, why a ratio far from 1 is hard to trust (importance sampling)
- surrogate objective: 72: unclipped, ten updates take a probability from 0.5 to 0.0822; TRPO and the KL divergence
- clipped surrogate: 71, 72, 77, 78, 133: six cases by the sign of the advantage and the range of the ratio
- several epochs on one batch: 61-63, 71: a table with and without the clip, line by line
- GAE: 64-66, 69, 132: an example computed from the end, how far lambda misses when the value network is wrong
- a rollout that is cut: 67, 68: how rsl_rl treats an episode cut by the time limit
- value loss and entropy bonus: 71: the entropy bonus, coefficients that differ between implementations
- ratio of continuous actions: 71: why the class code's `log_prob(...).sum(-1)` is the product of the joints' ratios
- settings for massively parallel simulation: 61, 63, 118: the deck's defaults (2048, 10, 64, 3e-4) are the MuJoCo settings of the PPO paper; settings with 4096 robots
Symbols and methods that differ: the reward right after an action is r_{t+1} in the lesson and r_t in the deck. For a step cut by time the deck's code takes the value of the next state, rsl_rl puts the value of the present state in its place (lesson lines 474-478 give the reason).
The deck's code on page 71 has no entropy bonus, multiplies the value loss by 0.5 and clips the gradient at norm 0.5.

## All 58 lessons, by machine
- 2,808 equations between numbers compared with rounding: one is wrong. visual-slam README line 251: 10 x 6 + 1000 x 3 is 3060, not 6060 (lines 252 and 256 repeat it).
- 60 other hits are unit changes, percentages, approximations and matrix sizes: no errors.
- 140 arXiv papers of the front matter: title and first author agree with DataCite; 22 years are later than the first submission (probably the venue's year; not checked).
- Tables, sentences, figures and concepts were not looked at by this check.

## Terms for chapter 17 (counted in 60 decks and 42 chapters of the manuscript)
- clear Korean: 정책(policy), 정책 경사(policy gradient), 기준선(baseline), 이점(advantage), 행위자(actor), 비평가(critic), 가치망(value network), 행동 가치(action value), 확률 비율(probability ratio), 클리핑(clipping), 할인된 보상 합(return), 할인율(discount factor), 탐험(exploration), 활용(exploitation),
  에피소드(episode), 미니배치(mini-batch), 관측(observation), 표본 효율(sample efficiency), 학습률(learning rate), 분산(variance), 기울기(gradient), 손실(loss)
- in the manuscript of vol. 2: 에폭(epoch), 엔트로피(entropy), KL 발산(KL divergence)
- split: TD error 한 걸음 놀람 25, TD 오차 5; domain randomization 도메인 무작위화 14, 도메인 랜덤화 3; seed 씨앗 627, 시드 65, seed 439 (code included)
- no Korean word found, so English: rollout, surrogate objective, importance sampling, entropy bonus, bootstrap, trust region, replay buffer, target network, on-policy, off-policy, bandit, Bellman equation

## Still being checked on the PC: bandit-mdp, policy-gradient, off-policy, sim2real-locomotion
