# progress, stage claims (clip)
- read head, brief, BRIEF, kit README/STATE, lesson, quiz, figure texts. PDFs in /home/user/scratch/rm/ch19/pdf
- papers read by grep (check/g.sh <id> <regex>). Findings so far: loss floor 8.4 is not reachable (whole batch: simplex, 9.4); "짝끼리 거의 같은 방향" wrong for real CLIP (modality gap, cos ~0.3); paper gives reasons for fine-grained (sec 3.1.5?) so "이유를 적은 것은 거리 분류뿐" to check; SigLIP has MAP head not [CLS]; CLIP also trained 5 ResNets, CLIPort uses RN50; OK-Robot memory = voxels; quiz "계산이 4배" is images processed; probability only among given prompts; OWL-ViT/v2 score is per-query sigmoid; CLIPort pink.
- Hugging Face reachable: next, venv in ch19/env, run CLIP ViT-B/32 (params, logit scale, real cosines), then clip.py, claims-clip.md, sources.md
- ch19/env + hf + check/run_models.py -> check/runs.txt done (real CLIP cos 0.31, 72 deg; no prompt fits -> banana 0.77)
- figure embedding-space: after training I1 is nearer to T2 (20 deg) than to T1 (22 deg): error; quiz etc. noted; next korean test, clip.py, md files
- clip.py: OK (check/clip.txt). Next: write claims-clip.md, sources.md
complete: claims-clip.md, sources.md, check/clip.py (OK: 171), check/run_models.py, check/run_korean.py; envs in ch19/env, weights in ch19/hf
