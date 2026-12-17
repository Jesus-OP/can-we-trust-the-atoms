# Can we trust the atoms? — a raw-data trust layer for enhanced STEM column measurements

*Microscopy Hackathon 3 · Challenge 1.18 · two-page summary. All numbers are produced by the
starter's official scorer (2 px one-to-one matching; image failure = F1 < 0.8) and listed in
`outputs/RESULTS.md`. Code and notebook: https://github.com/Jesus-OP/can-we-trust-the-atoms*

## Question and approach

Denoising makes atomic-resolution STEM images look cleaner, but it can shift, merge, invent or
erase apparent atomic columns. We built a workflow that (i) locates columns with the same fixed
finder on raw and enhanced images, (ii) **re-tests every reported column against the raw
counts**, and (iii) turns that test into calibrated per-column probabilities, positional
uncertainties, an image-level confidence and explicit *invented* / *erased* flags.

**Fixed finder F\*.** Label-free and physics-motivated: local shot-noise map (STEM noise is
signal-dependent), matched Gaussian filter, CFAR acceptance in local-noise units, disk
non-maximum suppression scaled by the lattice spacing estimated from each image, and
Gaussian-weighted centroid refinement. It fixes the two failure modes we found in the starter
(a fixed intensity threshold loses weak columns; a 9 × 9 square window suppresses columns
diagonally adjacent to brighter ones).

**Raw-data evidence.** With candidate positions fixed, the raw image is a *linear* model
`I(x) = B(x) + Σ_k A_k·G(x − p_k; s)` with smooth background B and column width s fitted per
image. Weighted least squares with a Poisson–Gaussian variance (gain estimated from the image)
gives, for every candidate, a conditional likelihood-ratio statistic `z_k = A_k/σ(A_k)`
(does the raw data need this column *given its neighbours*?), the Cramér–Rao bound of its
position and the local χ² of the residual. A column invented between two real ones has no
evidence of its own; a column erased by a denoiser keeps its evidence.

**Calibration (validation split only).** A gradient-boosted classifier with isotonic
recalibration maps evidence and geometry to `P(true column)`. The *enhancer-agnostic* model sees
only raw-evidence features and was trained on classical enhancers; it is applied unchanged to
learned enhancers it never saw. Image confidence = expected F1 from the column probabilities,
isotonic-mapped to observed F1. Positional σ = √((a·CRLB)² + b²) fitted by Rayleigh likelihood.

**Learned components.** A 3-seed U-Net ensemble predicting column heatmaps (trained only on the
10 000-image training archive) is our direct atom model; a U-Net denoiser (noise2clean) is one of
the compared enhancers. The **primary submission (`fused`)** pools heatmap, F\* and permissive raw
candidates and keeps those with `P > 0.5`.

**Rigour.** All choices were made on the synthetic validation split (96 base scenes; variants
never split; grouped CV). The method was frozen (SHA-256 of every artefact; the prediction script
refuses held-out data otherwise) before the synthetic test and experimental images were scored
once. CIs resample base scenes. Post-freeze analyses are labelled as such.

## Results

| Data | Method | F1 | Matched error (px) | Image failures | AURC (oracle) |
|---|---|---|---|---|---|
| Synthetic test, 4848 images | Starter, Gaussian | 0.956 | 0.461 | 126 | 0.064 (0.010) |
| | F\* (raw) | 0.980 | 0.383 | 46 | 0.0055 (0.0029) |
| | **Trust-fused** | **0.996** | **0.275** | 23 | **0.0002** (0.0001) |
| Experimental, 10 images | Starter, raw / Gaussian | 0.944 / 0.927 | 0.410 / 0.261 | 0 / 0 | — |
| | **Trust-fused** | **0.963** | **0.192** | 0 | — |
| Experimental dose ladder, 60 | Starter, Gaussian | 0.586 | 0.738 | 37 | 0.318 (0.170) |
| (post-freeze stress test) | **Trust-fused** | **0.784** | **0.474** | 24 | **0.089** (0.085) |
| Wei, 94 images / 64 groups | Starter, Gaussian | 0.583 | 0.762 | 53 | 0.246 (0.138) |
| (post-freeze transfer) | F\* / Trust-fused | **0.783** / 0.767 | 0.610 / 0.656 | 31 / 31 | 0.177 / **0.149** |

* **Detection and localisation improve together**, not one at the expense of the other: on the
  synthetic test FN fall from 22 454 to 1 884 and FP from 2 995 to 706; on experimental data FN fall
  from 51 to 2 while the matched error drops from 0.26 to 0.19 px.
* **What drives which gain (attribution).** The detection and localisation gains over F\* come
  from the *learned detector* (U-Net heatmap: 0.9955 / 0.276 px); the trust filter on top adds
  almost nothing to F1 (fused 0.9956; experimental 0.963 vs 0.964). The trust layer's contribution
  is everything else: calibrated column probabilities, image confidence (AURC 0.0635 for the
  starter → 0.0055 for F\* → 0.0002), positional σ, and the invented/erased flags. We do not
  credit denoising or the trust layer for detector gains.
* **Same-finder enhancer comparison (synthetic test).** With F\* fixed, NLM (0.978), U-Net
  denoising (0.983, error 0.327 px) and Gaussian (0.974) do not beat F\* on raw by much in detection;
  TV and wavelet lose columns (FN +9–10 k relative to F\* on raw). A denoiser with a **misspecified noise level** (σ = 1 in
  the Anscombe domain, a common default) erases the lattice at low dose (F1 0.751, FN 96 774).
  On the experimental images the data-adaptive denoisers change the image by < 2 % of its standard
  deviation and leave detections unchanged.
* **Invented columns are detected.** The raw-evidence probability separates false from true
  columns reported after every enhancer with AUROC 0.977–0.997, including the two U-Nets never
  seen by the trust model (0.985, 0.986).
* **Erased columns are detected — on real data.** For the misspecified NLM on the 10 experimental
  images, 108 "raw-supported but missing" flags are raised and **91 %** coincide with reference
  columns (TV: 74 flags, 91 %). On the synthetic test the flags recover 89 % of the columns misspecified NLM loses (precision 0.97; TV: 54 %, 0.93). For our own fused output they recover only 8 % of its few misses — most columns a good detector misses have no raw evidence either.
* **Calibrated uncertainty.** Column probabilities, fitted on validation, stay calibrated on the synthetic test. The
  positional σ covers 70.6 % / 94.9 % of errors at nominal 68 % / 95 % (synthetic) and 77 % / 94 %
  on experimental data; enhancers that bias positions lose coverage (95 % → 65–88 %), a second alarm.
* **Selective use.** The starter's heuristic confidence is anti-informative at low coverage (6.9 %
  failures among its top 25 % vs 2.6 % overall). Ours accepts 0 failures up to 75 % coverage on the
  synthetic test and 0 failures up to 50 % coverage on the experimental dose ladder (starter: 40 %). *Post hoc*, breaking ties of
  the (step-function) isotonic confidence by the predicted σ — rule chosen on validation — lowers
  the matched error of the top 25 % synthetic test images from 0.209 to 0.164 px; on Wei it lowers
  the error but admits one more failed image at 25 % coverage.

## Failures and what the data do not establish

* **Experimental false positives are an annotation convention.** All 52 lie within 4 px of the image
  edge and ≥ 9 px from any reference: edge-cut columns are not annotated in the experimental
  references (they are in the synthetic ones). The raw data support them (1 flagged). Excluding a
  3 px border for everybody (post hoc): fused 0.998, starter Gaussian 0.961.
* **Model mismatch is visible, not hidden.** Elongated support columns (image 7) raise the local χ²
  of the isotropic-Gaussian model and are marked for review.
* **Transfer limits (Wei).** Gains are large on most materials (e.g. SiC, Al₂O₃, Ru, GZO, NiMgO,
  SrTiO₃) but GaN[110] dumbbells, WS₂[0001] and Cr₂O₃[11-20] fail. In 71 % of failed images the
  label-free scale estimate disagrees with the reference spacing (sub-lattice or dumbbell periods);
  the U-Net transfers worse than the physics-based F\* there, and σ coverage degrades (95 % → 80 %). *Post hoc*, a nearest-column scale
  estimator built on our own procedural lattices (not on Wei) and run once raises fused to F1 0.802
  (failures 31 → 26; GaN dumbbells 0.22 → 0.76) but over-magnifies some simple lattices
  (Al₂O₃ 0.88 → 0.35): robust scale estimation remains open.
* Scores measure agreement with references — procedural Gaussian lattices and approximate manual
  annotations — not physical accuracy in pm. Ten experimental images of similar particles are a
  transfer demonstration, not a robustness guarantee.

**Take-home:** don't trust the prettier image — trust the evidence in the raw counts. The
likelihood-ratio and Cramér–Rao quantities of a simple joint model, calibrated once on synthetic
validation data, flag invented and erased columns and give honest uncertainties on real images.
