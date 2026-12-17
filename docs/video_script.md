# Video script — "Can we trust the atoms?" (≈ 2:15; the form allows 2–3 min)

**Repository:** https://github.com/Jesus-OP/can-we-trust-the-atoms

≈ 300 spoken words at a calm ~135 words/min. One block per slide of `docs/slides.pdf`
(8 slides; PNGs in `docs/slides/`). Numbers match `outputs/RESULTS.md` (frozen method, official
scorer).

| Time | Slide | Voice-over | On screen |
|---|---|---|---|
| 0:00–0:13 | 1. Title | "Denoising makes atomic-resolution STEM images look cleaner. But look: on the right, weak columns of this nanoparticle are gone. Can we trust the atoms we measure?" | Raw vs misspecified-denoised experimental image |
| 0:13–0:28 | 2. Cleaner ≠ more correct | "Enhancement can shift, merge, invent or erase columns, and image-quality scores can't tell which measurements survived. Our rule: every reported column must be supported by the raw counts." | Three bullet points |
| 0:28–0:48 | 3. Trust layer | "So we always go back to the raw image. We fit all candidate columns together, using the real noise of the detector. For each column we ask: does the raw data need it? And how precisely can we locate it? We calibrate those answers once, on synthetic validation data." | Five-step list |
| 0:48–1:10 | 4. Results | "On 4848 held-out synthetic images, F1 rises from 0.956 for the starter to 0.996, the position error falls from 0.46 to 0.28 pixels, and failed images from 126 to 23. On the ten experimental images, F1 goes from 0.944 for the best starter to 0.963, and the error from 0.26 to 0.19 pixels. Most of that detection gain comes from our learned detector." | Enhancer comparison figure |
| 1:10–1:32 | 5. Erased atoms | "Here is the danger the challenge warns about. A deliberately misconfigured denoiser wipes out weak columns of this nanoparticle. The trust layer flags them as supported by the raw data but missing: 96 % of the lost columns are recovered, and 91 % of the flags are right. At very low dose the flags are much weaker." | Erasure figure, point at the blue diamonds |
| 1:32–1:52 | 6. Invented columns, uncertainty | "On synthetic data, invented columns are caught with AUROC above 0.97. On other materials it drops to about 0.73, so there the flag is a hint, not a verdict. On the experimental images, the 95 % circles contain 94 % of the errors." | Audit figure (a, b, c) |
| 1:52–2:07 | 7. Where it fails | "All experimental false positives are edge columns the references don't annotate. On the Wei benchmark our scale estimate failed on dumbbell lattices; a post-hoc fix lifts F1 from 0.77 to 0.80 but hurts some simple crystals." | Single overlay row |
| 2:07–2:15 | 8. Take-home | "Don't trust the prettier image. Trust the evidence in the raw counts. Everything is frozen, hashed and in one notebook." | Take-home + QR code |

## Recording checklist
* Open `docs/slides.pdf` full screen (16:9), record screen + voice at 1080p (e.g. OBS, or
  PowerPoint "record slide show" after importing the PNGs from `docs/slides/`).
* Rehearse once with a timer; stay under 3:00 — there is no need to rush.
* Keep each figure on screen ≥ 5 s; on slide 5 point at the blue diamonds (erased flags).
* Say "pixels", not nanometres: the data have no per-image calibration.
* Export as MP4 (H.264), e.g. `can-we-trust-the-atoms_video.mp4`.
