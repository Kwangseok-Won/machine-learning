# Sources opened for the check of `clip`, 2026-12-28

How read: PDFs from `https://arxiv.org/pdf/<id>`, turned into text with pdftotext, then searched for each claim (`check/g.sh <id> <pattern>` prints the passage with its page). None was read from the first to the last line; the column says which parts were read. The PDFs are in `ch19/pdf/`. The number in brackets is the start of the file's SHA-256.

| Source | Edition | Read |
| --- | --- | --- |
| Radford et al., CLIP | arXiv 2103.00020v1, 48 p. [6478b6e5] | 2.2 to 2.5, Figures 2, 3, 5, 6; 3.1.3 to 3.1.5; 6; Tables 1, 9, 11, 14 |
| Zhai et al., SigLIP | arXiv 2303.15343, PDF without a stamp; the arXiv listing names v4 as the latest [2efade8d] | abstract, Table 1, 3.2, 3.3, Figures 1, 2, 4.1, 4.4, 4.8 to 4.10 |
| Tschannen et al., SigLIP 2 | arXiv 2502.14786v1 [b840240c] | abstract, 2, 2.1 to 2.5, 3.3.1 |
| Yuksekgonul et al., ARO, NegCLIP | arXiv 2210.01936v3 (ICLR 2023) [5a71b1f5] | 1 to 4, Figures 1, 2, Tables 1, 2, 6 |
| Thrush et al., Winoground | arXiv 2204.03162v2 [ca74ebef] | abstract, 4, 5.1 (the lesson does not use it; CLIP is also near or below chance there) |
| Liang et al., Mind the Gap | arXiv 2203.02053, latest listed v2 (NeurIPS 2022) [d65e78d4] | abstract, 1, 2, loss part p. 6 |
| van den Oord et al., CPC | arXiv 1807.03748v2 [5ef5e1ab] | 2.3, formula 4, appendix A.1 heading |
| Minderer et al., OWL-ViT | arXiv 2205.06230, latest listed v2 [3d38f1ae] | abstract, Figure 1, 3.1, 3.2, 4.4 |
| Minderer et al., OWLv2 | arXiv 2306.09683v3 [9037260c] | abstract, 1, Figure 1, 3.1 to 3.3, Table 1, Figure 5 |
| Cheng et al., YOLO-World | arXiv 2401.17270v3 [cfd97fdb] | abstract, 1, 3.1, 3.2, 4.1, 4.2, Tables 2, 5 |
| Liu et al., OK-Robot | arXiv 2401.12202v2 [d063efb4] | abstract, I, II-A, II-B, III-A, III-C, Figure 4 text, appendix lists |
| Shridhar et al., CLIPort | arXiv 2109.12098v1 [3cc19664] | abstract, 1, 3, 4, Tables 1, 2, Figure 2 |
| Zeng et al., Transporter Networks | arXiv 2010.14406v3 [3a5e78b5] | abstract, 3 |
| Beyer et al., PaliGemma | arXiv 2407.07726v2 [aec6edd6] | abstract, 1, 3.1, 3.2, 5.5, 5.6 |
| Kim et al., OpenVLA | arXiv 2406.09246v3 [353c37df] | abstract, 2, 3.1, 3.4, 5.3 |
| Black et al., π0 | arXiv 2410.24164v4 [fbdfba56] | III, start of IV (SigLIP is not named, PaliGemma is) |
| Shukor et al., SmolVLA | arXiv 2506.01844v1 [6fc9d430] | 3.1, 4, Table 2 |
| Liu et al., LLaVA | arXiv 2304.08485 [dc8bace3] | Figure 1 (vision encoder) |

| Code, weights, class material | Edition | Read or run |
| --- | --- | --- |
| github.com/openai/CLIP: `clip/model.py`, `clip/clip.py`, the notebooks Interacting_with_CLIP and Prompt_Engineering_for_ImageNet | HEAD d05afc4 | encoder, mask, EOT, logit scale; cells and stored outputs |
| github.com/google-research/big_vision: `two_towers.py`, `text_transformer.py` | HEAD 7f662ce | temperature and bias at the start, pooling |
| huggingface.co/openai/clip-vit-base-patch32 | 3d74acf and c237dc4 (two snapshots in the cache) | run on this CPU |
| huggingface.co/google/siglip-base-patch16-224 | 7fd15f0 | run |
| huggingface.co/google/siglip2-base-patch16-224 | 75de2d5 | run (Korean captions) |
| huggingface.co/google/owlv2-base-patch16-ensemble | cfd3195 | run on the class picture; same five scores and boxes as the deck |
| transformers 5.27.1, `modeling_owlv2.py`, `image_processing_owlv2.py`, `modeling_siglip.py` | installed package | class head, sigmoid, one name per box |
| Ten photos: six of COCO val2017 (images.cocodataset.org), four of scikit-image 0.24.0 | | captions are our own (`run_models.py`, `run_korean.py`). For our measurement only: check the licences before a photo goes on a page |
| Deck `learn4` | `SP/decks/data/learn4.json` | pages 43 to 70, all text |
| python-book, volume 3 chapter 19; volume 2 chapters 6, 8, 10, 12, 13, 14 | commit 10a63b4 | 19 introduction and 19.1 to 19.4 in full, 19.5 to 19.9 headings only; of volume 2 the passages on softmax, cross-entropy, first loss, temperature, embedding, cosine similarity |
| Course repository, `src/19-foundation-models/` | HEAD 6e544a5 | `b05_owl_detect.py`, `b06_owl_limits.py`, `시각언어.py`, `찾기도구.py` (read, not run: the picture is the manuscript's `ch19/scene.png`) |

Downloaded but not used: GLIP 2112.03857v2 and Grounding DINO 2303.05499 (their numbers come from YOLO-World's Table 2), LiT 2111.07991v3, 2310.19785v1.

Not opened: Sohn 2016 and Zhang et al. 2020 (named after CLIP p. 4), NCE's own paper, the blog of Lilian Weng, the code of OK-Robot, NegCLIP, CLIPort, YOLO-World and openpi. The class scene could not be drawn here (MuJoCo finds no EGL). The accuracies of the papers were not measured again.

The ten photos are a small sample: 0.31, 72° and "2 of 10" are measurements of these ten, not of CLIP in general. The paper on the modality gap supports the first two; for Korean there is only this run and the deck's one word.
