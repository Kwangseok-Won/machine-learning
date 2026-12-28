# progress nn stage b
- 2026-12-28: read all briefs, both finished lessons, guide, autograd original. Next: book sections, convert autograd, check
- also read pytorch-mlp original to its end (once is enough)
- autograd: converted (raw), all numbers verified with torch 2.16.0 (rm/nn/tmp/ag_torch.py), sources fetched (rm/nn/src: baydin.txt, rumel-1.png, doc_*.txt = PyTorch 2.16 docs). Decided: figures keep computational-graph chain-rule fan-out sigmoid-slope xor-net-forward xor-net-backward xor-loss(labels overlap: fix) xor-learned symmetry autograd-graph; new terms 계산 그래프, 지역 기울기, 자동 미분, 기울기 소실, 잎 텐서, reverse-mode/forward-mode (English); optimizer stays 최적화기. Corrections: 0.25^n only for sigmoid slopes (weights left aside); second backward fails only when an operation saved values (a+b runs twice)
- autograd: lesson written, builds, figures edited, check/autograd.py written. Next: check/autograd.md, tests, look
- autograd DONE: record 37/3/6, test_roadmap ALL CHECKS PASSED, figures looked at light; look.js running. Next: pytorch-mlp sources (LeRobot, robomimic, Adam, He), then convert, write
