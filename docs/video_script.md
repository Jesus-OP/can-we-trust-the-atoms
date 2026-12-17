# Two-minute video script — "Can we trust the atoms?"

Target length 2:00 (≈ 280 spoken words). Slides: `docs/slides.md` (one slide per block).
Figures referenced are in `figures/`.

| Time | Slide | Voice-over | On screen |
|---|---|---|---|
| 0:00–0:15 | 1. Title | "Denoising makes STEM images look cleaner. But a cleaner image can still move, merge, invent or erase atomic columns. Our question: when can we trust a measurement made from an enhanced image?" | Raw vs denoised crop; title, team, challenge 1.18 |
| 0:15–0:35 | 2. Idea | "Our answer is a trust layer that always goes back to the raw counts. Every column reported after enhancement is re-tested with a likelihood-ratio test on the raw image, with the measured shot-noise model and conditional on its neighbours. A column invented between two real ones has no evidence of its own; a column a denoiser erased still has it." | Diagram: raw → candidates → joint fit `I = B + Σ A·PSF` → z, CRLB, χ² → P(true), σ |
| 0:35–0:55 | 3. Detection results | "With a physics-motivated finder and a U-Net ensemble trained only on the training archive, our frozen pipeline beats the starter on both synthetic and experimental data — more columns found **and** smaller position errors, not one at the expense of the other." | `fig_enhancers_synthetic.png` panel (a) + experimental table: starter 0.927 / 0.26 px → ours 0.963 / 0.19 px |
| 0:55–1:20 | 4. Erased atoms, real data | "Here is the failure the challenge warns about. A denoiser with a mis-specified noise level wipes out the weak columns of this nanoparticle. The trust layer flags them as supported by the raw data but missing: on the experimental images, about 91 % of these flags are real reference columns." | `fig_erasure_experimental.png` |
| 1:20–1:40 | 5. Calibrated uncertainty | "The same model gives each column a positional uncertainty from the Cramér–Rao bound. Calibrated on synthetic validation, it transfers: on the experimental images the 95 % circles contain 94 % of the errors. And when an enhancer shifts columns, coverage collapses — a second alarm." | `fig_audit.png` (b,c) |
| 1:40–1:52 | 6. Where it fails | "All our experimental false positives are columns cut by the image edge that the references do not annotate. Elongated support columns raise the local χ², marking regions for review." | `fig_overlay_experimental.png` |
| 1:52–2:00 | 7. Take-home | "Don't trust the prettier image — trust the evidence. Everything is frozen, hashed, and reproducible from one notebook." | Repo, notebook, QR |

## Notes for recording
* Speak the numbers exactly as in `outputs/RESULTS.md` (fill the synthetic-test numbers on slide 3).
* Keep each figure on screen ≥ 5 s; zoom into the erasure panel when saying "wipes out".
