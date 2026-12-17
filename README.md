# Can we trust the atoms? — a raw-data trust layer for enhanced STEM column measurements

**Microscopy Hackathon 3 · Challenge 1.18** (starter: [DL4EM/michack3-trustworthy-atoms](https://github.com/DL4EM/michack3-trustworthy-atoms), commit `cd3a286`)

> A cleaner image is not a better measurement. We re-test every atomic column reported after
> enhancement **against the raw counts**, and turn that test into calibrated per-column
> probabilities, positional uncertainties, image-level confidence and explicit
> *invented* / *erased* flags.

**Executable deliverable:** [`notebooks/trustworthy_atoms.ipynb`](notebooks/trustworthy_atoms.ipynb) ·
**Two-page summary:** [`docs/summary.md`](docs/summary.md) ·
**All numbers:** [`outputs/RESULTS.md`](outputs/RESULTS.md) ·
**Video:** [`docs/video_script.md`](docs/video_script.md), [`docs/slides.md`](docs/slides.md)

<!-- RESULTS-HEADLINE -->

## What we built

| Component | What it does | Trained / tuned on |
|---|---|---|
| **F\*** fixed finder (`src/trustatoms/finder.py`) | Local shot-noise map → matched Gaussian filter → CFAR threshold in local-noise units → lattice-scaled disk NMS → Gaussian-weighted centroid. Label-free per image. | 241-trial random search, ladder **validation** split only |
| **Enhancer zoo** (`denoisers.py`) | Gaussian, median, TV, wavelet, NLM, BM3D (Anscombe + data-estimated σ), U-Net denoiser; plus *misspecified* σ = 1 stress tests | a-priori settings, choices made on validation |
| **Direct atom model** (`unet.py`) | 3-seed U-Net ensemble → column heatmap; ensemble std = epistemic disagreement | ParticleLocSeg **training archive** (10 000 images) only |
| **Raw-data evidence** (`evidence.py`) | Joint weighted LS fit of the *raw* image, `I = B + Σ A_k·PSF(x − p_k)`, Poisson–Gaussian weights: conditional GLRT `z_k = A_k/σ(A_k)`, Cramér–Rao bound, local χ² | label-free |
| **Trust model** (`calibrate.py`, `scripts/fit_trust.py`) | Gradient boosting + isotonic → `P(true column)`. *Agnostic* version uses raw evidence + geometry only and is applied unchanged to unseen enhancers | validation, grouped 5-fold CV |
| **Image confidence** | expected F1 from calibrated column probabilities → isotonic → predicted F1 | validation (out-of-fold) |
| **Positional σ** | `σ = sqrt((a·CRLB)² + b²)` by Rayleigh maximum likelihood | validation |
| **Primary submission `fused`** | heatmap ∪ F\* ∪ permissive raw candidates, keep `P > 0.5` | — |

Why it is physics-based: the decision "is this column real?" is a likelihood-ratio test on the
measured counts with the measured noise model, *conditional on all neighbouring columns*, so a
column hallucinated between two real ones has no evidence of its own, while a column a
denoiser removed still has it. The positional uncertainty is the information-theoretic bound
of the same model, empirically recalibrated.

## Rigour and leakage control

* All tuning, model selection and calibration used **only** the ladder validation split
  (96 base scenes × 12 noise variants), the training archive, or label-free statistics.
  Variants of a scene never cross a split or a CV fold.
* **Frozen before evaluation** (`configs/frozen.json`: commit, SHA-256 of finder parameters,
  trust models and all checkpoints). `scripts/predict.py` refuses to run on held-out data if any
  artefact hash differs. Experimental and test data were run once, after freezing.
* Headline numbers use the **starter's official scorer** (2 px one-to-one matching, failure =
  image F1 < 0.8). Every image is scored; full-coverage results come first.
* CIs resample whole base scenes (synthetic) or images (experimental, n = 10: small).
* The U-Net denoiser was trained on 80 validation scenes, so it is evaluated on test only and is
  not used by the trust model. The heatmap model never saw ladder or experimental data.
* **Declared deviations** (also in `BITACORA`-style log in the notebook):
  1. Post-hoc *border analysis* on the experimental images (decided after seeing results) —
     reported separately, never replaces the official score.
  2. Post-freeze *scale normalisation* and *tiled evidence* to run the frozen models on the
     Wei benchmark (other magnifications, up to 1024 px). No parameter was tuned on Wei.
  3. The 10 experimental reference counts / NN spacings were printed once during data
     inspection (not used for any decision).
* Units are pixels: ParticleLocSeg has no per-image calibration; synthetic scenes are procedural
  Gaussian lattices, not dose-calibrated simulations.

## Reproduce

```bash
conda create -n mic118 python=3.11 && conda activate mic118
pip install -r requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cu124   # or CPU wheel
git clone https://github.com/DL4EM/michack3-trustworthy-atoms external/starter/michack3-trustworthy-atoms
pip install -e "external/starter/michack3-trustworthy-atoms[synthetic,wei]" && pip install -e .

# data (MD5/SHA-256 verified by the starter converter)
python -m atoms_challenge.cli prepare --source data/raw/experimental_test_set.pkl --out data/prepared/experimental
python -m atoms_challenge.cli prepare --kind ladder --allow-large --source data/raw/simulated_SSIM_test_set.pkl --out data/prepared/ladder-all
python scripts/export_training_archive.py          # dataset.pkl -> npy (heatmap training)

# development (validation only)
python scripts/tune_finder.py
python scripts/train_unet.py --task heatmap --seed 0   # also seeds 1, 2
python scripts/train_unet.py --task denoise
for e in raw gaussian median nlm tv wavelet nlm_sigma1 wavelet_sigma1 bm3d_sigma1 unet_heatmap; do
  python scripts/build_features.py --dataset ladder-all --split validation --enhancer $e; done
python scripts/fit_trust.py && python scripts/freeze.py

# held-out evaluation (refuses to run if artefacts changed after freezing)
python scripts/predict.py --dataset ladder-all --split test --methods <list>
python scripts/predict.py --dataset experimental --split test --methods <list>
python scripts/evaluate.py --dataset ladder-all --split test
python scripts/evaluate.py --dataset experimental --split test
python scripts/border_analysis.py                   # post-hoc, secondary
python scripts/make_figures.py && python scripts/results_tables.py
```

Submission CSVs in the official format (`image_id,x,y,confidence,image_confidence`) are in
`submission/`; `*.extras.csv` add `sigma_px` and the *unsupported* flag, `*.erased.csv` list
raw-supported columns the method did not report.

## Repository map

```
src/trustatoms/   finder, denoisers, evidence (GLRT/CRLB), trust features, calibration, U-Net, pipeline, scale
scripts/          tune_finder, train_unet, build_features, fit_trust, freeze, predict, evaluate,
                  border_analysis, make_figures, results_tables, build_notebook
configs/          finder_tuned.json, tuning_finder.csv, trust_fit_report.json, frozen.json
models/, checkpoints/   trust models, U-Net weights (heatmap seeds 0–2, denoiser)
outputs/scores/   official scorer outputs + report.json per dataset;  outputs/RESULTS.md
figures/          all figures;  docs/  summary, video script, slides;  tests/  unit tests
```

## Data, licences, attribution

ParticleLocSeg (Eliasson & Erni, npj Comput. Mater. 2024; Zenodo 10.5281/zenodo.10887716, CC BY 4.0).
Wei et al. benchmark (Microsc. Microanal. 2023; MDF 10.18126/E73H-3W6N, CC BY 4.0; audited
snapshot SHA-256 `1734e92c…`, 94 raw images after the starter's exclusions). Starter code MIT.
This repository: MIT. No external pretrained models were used.
