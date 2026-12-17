# Two-minute video script — "Can we trust the atoms?"

**Repository:** https://github.com/Jesus-OP/can-we-trust-the-atoms

Target length 2:00 (≈ 290 spoken words, ~145 words/min). One block per slide of
`docs/slides.pdf` (8 slides; PNGs in `docs/slides/`). Numbers match `outputs/RESULTS.md`
(frozen method, official scorer).

| Time | Slide | Voice-over | On screen |
|---|---|---|---|
| 0:00–0:12 | 1. Title | "Denoising makes atomic-resolution STEM images look cleaner. But look: on the right, weak columns of this nanoparticle are gone. Can we trust the atoms we measure?" | Title slide: raw vs misspecified-denoised experimental image |
| 0:12–0:27 | 2. Cleaner ≠ more correct | "Enhancement can shift, merge, invent or erase columns, and image-quality scores can't tell which measurements survived. Our rule: every reported column must be supported by the raw counts." | Three bullet points (text only) |
| 0:27–0:45 | 3. Trust layer | "So we go back to the raw image. We fit all candidate columns jointly with the measured shot-noise model. Each column gets a likelihood-ratio test conditional on its neighbours, a Cramér–Rao position bound and a residual check — calibrated once on synthetic validation data." | Five-step list |
| 0:45–1:02 | 4. Results | "On 4848 held-out synthetic images, F1 rises from 0.956 for the starter to 0.996, position error falls from 0.46 to 0.28 pixels, and failed images from 126 to 23. On the experimental images: 0.927 to 0.963, and 0.26 to 0.19 pixels. Most of that detection gain comes from our learned detector." | Enhancer comparison figure |
| 1:02–1:22 | 5. Erased atoms | "Here is the danger the challenge warns about. A denoiser with the wrong noise level wipes out weak columns of this nanoparticle. The trust layer flags them as supported by the raw data but missing: 96 % of the lost columns are recovered, with 91 % of the flags correct." | Erasure figure, zoom on flagged columns |
| 1:22–1:38 | 6. Calibrated uncertainty | "Invented columns are caught with AUROC above 0.97, even for U-Nets the model never saw. On real images the 95 % uncertainty circles contain 94 % of the errors — and when an enhancer shifts columns, coverage drops: a second alarm." | Audit figure (a, b, c) |
| 1:38–1:52 | 7. Where it fails | "All experimental false positives are edge columns the references don't annotate. On the Wei benchmark our scale estimate failed on dumbbell lattices; a post-hoc fix lifts F1 from 0.77 to 0.80 but hurts some simple crystals — reported, not hidden." | Overlay figure |
| 1:52–2:00 | 8. Take-home | "Don't trust the prettier image. Trust the evidence in the raw counts. Everything is frozen, hashed and reproducible from one notebook." | Take-home + QR code to the repository |

## Recording checklist
* Open `docs/slides.pdf` full screen (16:9), record screen + voice at 1080p (e.g. OBS, or
  PowerPoint "record slide show" after importing the PNGs from `docs/slides/`).
* Rehearse once with a timer; if over 2:00, shorten block 3 (drop "and a residual check").
* Keep each figure on screen ≥ 5 s; on slide 5 point at the blue diamonds (erased flags).
* Say "pixels", not nanometres: the data have no per-image calibration.
* Export as MP4 (H.264), e.g. `can-we-trust-the-atoms_2min.mp4`.
