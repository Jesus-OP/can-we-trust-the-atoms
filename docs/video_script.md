# Video script — "Can we trust the atoms?" (target ≈ 2:10, hard limit 2:20)

**Repository:** https://github.com/Jesus-OP/can-we-trust-the-atoms

The voice-over is generated with a text-to-speech voice (ElevenLabs). The narration text, one
section per slide, lives in `docs/narration.md`. It is written for TTS: numbers appear the way
they should be read, and there are no symbols such as "%" or "→". The video is assembled
automatically from the slides (`docs/slides.md`) and the audio by `scripts/build_video.py`, with
exactly 1 s of silence between slides. Numbers match `outputs/RESULTS.md` (frozen method,
official scorer).

| Approx. time | Slide | On screen |
|---|---|---|
| 0:00–0:13 | 1. Title | Raw vs misspecified-denoised experimental image |
| 0:13–0:27 | 2. Cleaner ≠ more correct | Three bullet points |
| 0:27–0:44 | 3. Trust layer | Five-step list |
| 0:44–1:07 | 4. Results | Enhancer comparison figure |
| 1:07–1:29 | 5. Erased atoms | Erasure figure (blue diamonds = erased flags) |
| 1:29–1:47 | 6. Invented columns, uncertainty | Audit figure (a, b, c) |
| 1:47–2:02 | 7. Where it fails | Single overlay row |
| 2:02–2:12 | 8. Take-home | Take-home + QR code |

The timings come from a dry run with a local TTS voice (306 spoken words, 2:12 including the
gaps). ElevenLabs voices usually speak at 140–160 words/min, which gives 2:05–2:20.

## Step 1 — generate the text files

```
python scripts/make_narration.py
```

This writes:
* `docs/elevenlabs/slide_01.txt` … `slide_08.txt`: one clip per slide (option A);
* `docs/elevenlabs/full_with_breaks.txt`: the whole narration with
  `<break time="1.0s" />` between slides (option B).

## Step 2 — generate the voice in ElevenLabs

* **Model:** *Eleven Multilingual v2*. The `<break>` tags only work in Multilingual v2 and
  Flash v2/v2.5, not in Eleven v3. Option A needs no tags, so any model works there.
* **Voice:** a calm English narrator. Speed 1.0. If the final video is longer than 2:20, use
  speed 1.05–1.10 and regenerate.
* **Option A (recommended):** paste each `slide_NN.txt` separately and download the clips as
  `slide_01.mp3` … `slide_08.mp3` into one folder (e.g. `audio/`). This is the most robust option,
  and a single slide can be regenerated without redoing the rest.
* **Option B:** paste `full_with_breaks.txt` in one go and download a single file
  (e.g. `audio/full.mp3`).

## Step 3 — build the video

```
# option A: per-slide clips, exactly 1.0 s of silence between slides
python scripts/build_video.py --audio-dir audio

# option B: a single file; slides switch at the 7 longest pauses
python scripts/build_video.py --audio audio/full.mp3
```

The output is `video/can-we-trust-the-atoms.mp4` (1920×1080, H.264 + AAC, 30 fps). The script
prints the slide timeline and warns if the video is longer than 2:20. Each slide changes in the
middle of the pause before its narration starts. In option B, check the printed timeline: each
slide should last 10–24 s.

## Checks before uploading
* Watch the whole video once: does each slide change when its sentence starts?
* Total length ≤ 2:20.
* The voice says "pixels", never nanometres: the data have no per-image calibration.
