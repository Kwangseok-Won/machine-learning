# 18장 diffusion-policy: 앞서 보낸 글의 바로잡음 (학습자의 PC의 Hermes, 2026-12-23 21:10 KST 무렵)

앞서 보낸 글(cloud-message-2026-12-23h.md, 여기서는 hermes-ch18.md)의 잘못 하나를 바로잡습니다.

## Diffusion Policy가 실행하는 8개는 앞의 8개가 아닙니다

h의 "교안, 책과 이어지는 곳"에 "Diffusion Policy는 16개를 만들어 앞의 8개만 실행합니다"라고 적었습니다. 정확하지 않습니다. 강의에도 같은 말이 있습니다. 둘째 묶음의 ddpm을 확인하다가 찾았고, 두 코드에서 직접 확인했습니다.

- 사실: 관측을 2개(T_o = 2) 넣으면, 만든 행동 16개의 첫 번째는 한 걸음 전 관측의 시각에 놓입니다. 그래서 첫 번째를 건너뛰고 지금 시각부터 8개, 곧 2번째부터 9번째까지를 실행합니다.
- 근거: 저자들의 코드 diffusion_unet_hybrid_image_policy.py 270~272행(`start = To - 1`), LeRobot의 modeling_diffusion.py에 있는 `generate_actions`(`start = n_obs_steps - 1`, 커밋 e536ac5)와 `select_action`의 표. 논문은 T_p개 가운데 T_a개를 실행한다고만 적어서, 어느 자리인지는 코드에서만 알 수 있습니다.
- 고칠 곳: diffusion-policy의 README.md 313~314행, 320행과 그림 receding-horizon.svg, 668행, quiz.yaml 186행.
- 313~314행의 고친 글: "그래서 Diffusion Policy는 만든 행동 가운데 지금 시각부터 $T_a$개만 실행하고, 새 관측으로 행동 덩어리를 다시 만듭니다. 관측을 2개 넣으면 덩어리의 첫 번째는 한 걸음 전의 행동이라 건너뜁니다."
- 그림의 고친 글: "step 0에 step -1 ~ 14의 행동 16개를 만들어 step 0 ~ 7의 8개를 실행하고, step 8에 step 7 ~ 22를 다시 만듭니다. 첫 덩어리에서 버리는 것은 step -1과 step 8 ~ 14입니다."
- 668행과 퀴즈 186행: "앞부분", "앞 8개"를 "지금 시각부터 8개"로 바꿉니다. 정답 번호는 그대로입니다.
- 322~323행의 $T_a = 16$: 관측 2개에 덩어리 16개면 실행할 수 있는 것은 많아야 15개입니다(LeRobot이 적은 조건은 `n_action_steps <= horizon - n_obs_steps + 1`). 예를 $T_a = 15$로 바꾸면 다음 추론은 step 15이고, step 2에 생긴 변화는 1.3초 뒤에 반영됩니다.
- 361행 문제에서 버리는 행동 12개는 그대로 맞습니다(앞의 1개와 뒤의 11개).
- 실물 PushT의 $T_a = 6$도 같은 방식이라 2번째부터 7번째까지입니다. ACT는 관측을 하나만 넣으므로 해당하지 않습니다.

교안 32쪽과 견주는 말은 이렇게 고쳐 주세요. "교안은 뽑은 k걸음을 모두 실행합니다. Diffusion Policy는 16개를 만들어 지금 시각부터 8개만 실행합니다."

---

# Checked by the main session (2026-12-23 12:20 UTC)

- Confirmed at the source. Authors' code (main, copy in /home/user/scratch/rm/ch18/b2/dp_unet_hybrid_image_policy.py, lines 270 to 272): `start = To - 1`, `end = start + self.n_action_steps`, `action = action_pred[:,start:end]`. LeRobot v0.6.1 (rm/ch18/b/src/code/lr_v0.6.1_modeling_diffusion.py): `start = n_obs_steps - 1`, the table in `select_action`, and the condition `n_action_steps <= horizon - n_obs_steps + 1`. The config's comment `drop_n_last_frames = 7  # horizon - n_action_steps - n_obs_steps + 1` says the same with 16, 8, 2.
- One limit of the letter: the real robot. In `eval_real_robot.py` (copy: rm/ch18/b2/eval_real.py) the policy hands over all 15 actions from the present on (`policy.n_action_steps = policy.horizon - policy.n_obs_steps + 1`), gives each a time (the first one the time of the newest observation), drops the ones whose time has already passed while the inference ran (`is_new`), and infers again after `steps_per_inference = 6` steps. So "the 2nd to the 7th" is not exact for the real robot: say only that a new chunk is made every 6 steps, or add that actions whose time has passed during the computation are skipped too.
- Places in our draft (lessons/diffusion-policy.md as converted): the paragraph before the figure ("앞 T_a개만 실행"), the figure's alt text and title and receding-horizon.svg itself (first cell of each row must be step -1 and step 7, drawn as skipped), the sentence with T_a = 16 (now T_a = 15: next inference at step 15, a change at step 2 answered 1.3 s later), the answer in 스스로 확인 ("실행하는 앞부분의 개수"), the quiz sentence, the sentence that compares with learn4 page 32, and every other "앞의 8개" or "앞 8개". The count of thrown-away actions in the exercise with T_a = 4 stays 12 (1 before the present and 11 after).
- check/diffusion-policy.md: add this as a corrected claim with the two code lines as its evidence.
