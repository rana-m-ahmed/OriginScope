# CF-224 model qualification

Real official checkpoint: `OwensLab/commfor-model-224`.
Weight revision: `26afc31e6b40c312c3fd42c05a758be62446215b`.
Weight SHA-256: `a6cc439d5a6d2dfadd60c77d27a2838ad55b34e601ecd30f46ad97266d6ac4e0`.
Code revision: `ee5b71d43db0f3779e1edd64ee927b13f2dd6ad4`.
Processor repository revision: `3540a3f0d688f8bf492a8aed48613b891f88047e`.
See `ml/cf224-manifest.json` for exact processor semantics/hash, upstream file hashes and tested runtime.

Primary sources: [official code](https://github.com/JeongsooP/Community-Forensics),
[official checkpoint/model card](https://huggingface.co/OwensLab/commfor-model-224),
[official processor](https://huggingface.co/OwensLab/commfor-data-preprocessor).
The model card declares MIT. Upstream MIT license is retained in `ml/upstream/LICENSE`.
No rights to external datasets/images are inferred from that software/model license.

## What ran

Real weights loaded strictly in both the official `ViTClassifier` and reconstructed adapter.
The official constructor's pretrained base download was disabled only to avoid downloading weights that the full
task checkpoint immediately replaces. Reference class/transform definitions are extracted from reviewed pinned
local source in the qualification tool, avoiding unrelated training imports and network access.

Three deterministic textured JPEG QA rasters, one EXIF-rotated, exercised RGB decode, short-edge resize 256,
bilinear antialias, center crop 224, tensor conversion and ImageNet normalization. Native encoded orientation is kept.
Maximum tensor difference = 0; maximum raw-logit difference = 0 on this exact CPU float32 runtime (tolerance 1e-5).
Receipt: `cf224-parity.json`. The worker integration test then scored the identical first JPEG and matched its native
reference logit. The browser suite also ran real CF-224 on a transport QA PNG at four viewport widths.

Direction derives from official real:0/fake:1 labels, BCEWithLogitsLoss and sigmoid use; higher is synthetic.
No policy threshold, accuracy, calibration, AUROC or held-domain validation is claimed. No fixture is asserted to be
a genuine camera capture or representative generated image. Consent-cleared positive/negative scene controls and
an independently admitted benchmark remain required. The team's own ViT is NOT_TRAINED.

## Runtime

Python 3.12.10; torch 2.14.0+cpu; torchvision distribution 0.29.0 (module reports 0.29.0+cpu);
timm 1.0.31; Pillow 13.0.0; 2 torch CPU threads. Hardware identity and per-inference times are in the JSON receipt.
This is local implementation qualification, not a GPU/production release certification.
An optional local ML environment reused already-installed CPU PyTorch via system-site packages, with project-local
torchvision/timm/backend installs. No global package was modified. Clean optional installation needs separate replay.
