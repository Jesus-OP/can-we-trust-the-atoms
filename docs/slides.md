---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section { font-family: "Segoe UI", Arial, sans-serif; font-size: 26px; color: #191919; }
  h1 { color: #191919; font-size: 40px; }
  h2 { color: #257de0; font-size: 34px; }
  .small { font-size: 18px; color: #666666; }
  table { font-size: 20px; }
---

# Can we trust the atoms?
## A raw-data trust layer for enhanced STEM column measurements

Microscopy Hackathon 3 · Challenge 1.18 · Team MicroSapiens

Jorge Reig Calatayud · Miguel Baeza Sánchez · Luis Álvarez Mira

José Francisco Cánovas Cerezo · Carmen Vidal Amorós · Jesús Ortiz Perona

https://github.com/Jesus-OP/can-we-trust-the-atoms

<span class="small">ParticleLocSeg (Zenodo 10887716) · Wei benchmark (MDF 10.18126/E73H-3W6N)</span>

![w:800](../figures/fig_hero.png)

---

## Cleaner ≠ more correct

* Enhancement can **shift, merge, invent or erase** apparent columns
* Image quality metrics cannot tell which measurements survived
* Our rule: **every reported column must be supported by the raw counts**


---

## The trust layer: go back to the raw data

1. Candidates = enhanced / learned output ∪ F\* on raw ∪ permissive raw finder
2. Joint weighted fit of the **raw** image: `I = B + Σ A_k · PSF(x − p_k)`, Poisson–Gaussian weights
3. Per column: conditional likelihood-ratio `z_k`, **Cramér–Rao** position bound, local χ²
4. Calibrated `P(true column)` (isotonic, validation only) → *unsupported* / *erased* flags
5. Image confidence = calibrated predicted F1; positional σ = calibrated CRLB

<span class="small">Enhancer-agnostic: trained on classical denoisers, applied unchanged to unseen U-Nets.</span>

---

## Better detection *and* better positions

* Synthetic test, 4848 images: F1 0.956 → 0.980 (F\*) → **0.996** (trust-fused); error 0.46 → 0.38 → **0.28 px**; failures 126 → 46 → **23**
* Experimental, 10 images: F1 0.944 (best starter) → **0.963**; error 0.26 px (best starter) → **0.19 px**
* Most of the detection gain comes from the learned U-Net detector

![w:1100](../figures/fig_enhancers_synthetic.png)

---

## Erased atoms are caught on real data

* Deliberately misspecified NLM (σ = 1): 102 columns lost on 10 experimental images
* Trust layer flags 108 "raw-supported but missing" columns — **91 % are reference columns**
* At low dose the flags are much weaker (39 % correct): a hint, not a verdict

![w:1050](../figures/fig_erasure_experimental.png)

---

## Invented columns and calibrated uncertainty

![w:1150](../figures/fig_audit.png)

* Invented columns: AUROC ≥ 0.977 on synthetic data, but ≈ 0.73 on Wei and low dose
* Experimental: 95 % σ-circles contain 94 % of errors (68 % → 77 %)

---

## Where it fails — and why

![w:1100](../figures/fig_overlay_one.png)

* All 52 experimental "false positives" are edge-cut columns the references do not annotate
* Elongated support columns raise the local χ² → flagged for review
* Wei (post-freeze): scale estimate failed on dumbbells (fused 0.767); post-hoc column-spacing fix, run once → 0.802, but some simple lattices get worse

---

## Take-home

* **Don't trust the prettier image — trust the evidence in the raw counts**
* Detection gains come from the learned detector; the trust layer supplies calibrated P(column), σ and invented/erased flags
* Frozen, hash-checked, validation-only tuning; synthetic and experimental reported separately
* One notebook shows every result and re-runs the frozen pipeline live (`RUN_FULL` recomputes all)
* Developed with an AI coding assistant (Claude Code), directed and reviewed by the team
* Code, notebook and results: https://github.com/Jesus-OP/can-we-trust-the-atoms

![w:220](../figures/qr_repo.png)
