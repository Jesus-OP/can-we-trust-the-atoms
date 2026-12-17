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

Microscopy Hackathon 3 · Challenge 1.18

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
* Experimental, 10 images: F1 0.927 → **0.963**, error 0.26 → **0.19 px** (all FPs are unannotated border columns)

![w:1100](../figures/fig_enhancers_synthetic.png)

---

## Erased atoms are caught on real data

* Misspecified NLM (σ = 1): 102 columns lost on 10 experimental images
* Trust layer flags 108 "raw-supported but missing" columns — **91 % are reference columns**
* Same for TV denoising: 74 flags, 91 % correct

![w:1050](../figures/fig_erasure_experimental.png)

---

## Calibrated uncertainty that transfers

![w:1150](../figures/fig_audit.png)

* Experimental: nominal 68 % / 95 % σ-circles contain 77 % / 94 % of errors
* Enhancers that bias positions lose coverage (95 % → 81 %): a second alarm

---

## Where it fails — and why

![w:1050](../figures/fig_overlay_experimental.png)

* All 52 experimental "false positives" are edge-cut columns the references do not annotate
* Elongated support columns raise the local χ² → flagged for review
* Wei (post-freeze): scale estimate failed on dumbbells (fused 0.767); post-hoc column-spacing fix, run once → 0.802, but some simple lattices get worse

---

## Take-home

* **Don't trust the prettier image — trust the evidence in the raw counts**
* Detection gains come from the learned detector; the trust layer supplies calibrated P(column), σ and invented/erased flags
* Frozen, hash-checked, validation-only tuning; synthetic and experimental reported separately
* One notebook reproduces everything: `notebooks/trustworthy_atoms.ipynb`
* Code, notebook and results: https://github.com/Jesus-OP/can-we-trust-the-atoms

![w:220](../figures/qr_repo.png)
