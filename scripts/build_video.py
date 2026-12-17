"""Assemble the presentation video: 1080p slides + AI voice-over, exactly 1 s between slides.

Two ways to provide the audio (e.g. from ElevenLabs, see docs/video_script.md):

  per-slide clips (recommended):
      python scripts/build_video.py --audio-dir path/to/clips
      clips named slide_01.mp3 ... slide_08.mp3 (any format ffmpeg reads). Leading/trailing
      silence is trimmed and exactly --gap seconds are inserted between slides.

  one file generated from docs/elevenlabs/full_with_breaks.txt:
      python scripts/build_video.py --audio narration.mp3
      the slide changes are placed in the middle of the 7 longest pauses.

The slide changes in the middle of each pause. Output: video/can-we-trust-the-atoms.mp4
(H.264 + AAC, 1920x1080, 30 fps). Requires ffmpeg on PATH.
"""

import argparse
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
LEAD_S, TAIL_S = 0.5, 1.5


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def frame_db(x, win=0.01):
    n = int(SR * win)
    m = len(x) // n
    rms = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(rms), n


def trim(x, rel_db=-40.0):
    db, n = frame_db(x)
    loud = np.nonzero(db > np.percentile(db, 95) + rel_db)[0]
    if len(loud) == 0:
        return x
    return x[max(0, loud[0] * n - int(0.03 * SR)): min(len(x), (loud[-1] + 1) * n + int(0.08 * SR))]


def pauses(x, k, rel_db=-35.0, min_s=0.35):
    """Centres (s) of the k longest pauses, excluding leading/trailing silence."""
    db, n = frame_db(x)
    quiet = db < np.percentile(db, 95) + rel_db
    runs, start = [], None
    for i, q in enumerate(np.append(quiet, False)):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if start > 0 and i < len(quiet) and (i - start) * n / SR >= min_s:
                runs.append((i - start, start, i))
            start = None
    if len(runs) < k:
        sys.exit(f"found only {len(runs)} pauses, need {k}: generate per-slide clips instead (--audio-dir)")
    best = sorted(sorted(runs, reverse=True)[:k], key=lambda r: r[1])
    return [(s + e) / 2 * n / SR for _, s, e in best]


def write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def render_slides(out_dir):
    sys.path.insert(0, str(ROOT / "scripts"))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import render_slides as rs

    slides = rs.parse((ROOT / "docs" / "slides.md").read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, sl in enumerate(slides, 1):
        fig = rs.draw(sl, i, len(slides))
        p = out_dir / f"slide_{i:02d}.png"
        fig.savefig(p, dpi=144)  # 13.333 x 7.5 in -> 1920 x 1080 px
        plt.close(fig)
        paths.append(p)
    return paths


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--audio-dir", type=Path, help="folder with slide_01.* ... slide_NN.* clips")
    g.add_argument("--audio", type=Path, help="single narration file with pauses between slides")
    ap.add_argument("--gap", type=float, default=1.0, help="seconds of silence between slides (per-slide mode)")
    ap.add_argument("--out", type=Path, default=ROOT / "video" / "can-we-trust-the-atoms.mp4")
    args = ap.parse_args()

    tmp = Path(tempfile.mkdtemp(prefix="trustvideo_"))
    slides = render_slides(tmp / "slides")
    n = len(slides)

    if args.audio_dir:
        clips = []
        for i in range(1, n + 1):
            found = sorted(args.audio_dir.glob(f"slide_{i:02d}.*"))
            if not found:
                sys.exit(f"missing clip for slide {i}: expected {args.audio_dir}/slide_{i:02d}.mp3")
            clips.append(trim(decode(found[0])))
        parts, t, switch = [np.zeros(int(LEAD_S * SR), np.float32)], LEAD_S, []
        for i, c in enumerate(clips):
            parts.append(c)
            t += len(c) / SR
            if i < n - 1:
                switch.append(t + args.gap / 2)
                parts.append(np.zeros(int(args.gap * SR), np.float32))
                t += args.gap
        parts.append(np.zeros(int(TAIL_S * SR), np.float32))
        audio = np.concatenate(parts)
    else:
        audio = trim(decode(args.audio))
        switch = [LEAD_S + s for s in pauses(audio, n - 1)]
        audio = np.concatenate([np.zeros(int(LEAD_S * SR), np.float32), audio, np.zeros(int(TAIL_S * SR), np.float32)])

    total = len(audio) / SR
    bounds = [0.0] + switch + [total]
    wav = tmp / "narration.wav"
    write_wav(wav, audio)
    lst = tmp / "slides.txt"
    with open(lst, "w", encoding="utf-8") as fh:
        for p, a, b in zip(slides, bounds[:-1], bounds[1:]):
            fh.write(f"file '{p.as_posix()}'\nduration {b - a:.3f}\n")
        fh.write(f"file '{slides[-1].as_posix()}'\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                    "-vf", "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    "-t", f"{total:.3f}", str(args.out)], check=True)
    print("slide timeline (s):")
    for i, (a, b) in enumerate(zip(bounds[:-1], bounds[1:]), 1):
        print(f"  slide {i}: {a:6.2f} - {b:6.2f}  ({b - a:5.2f} s)")
    m, s = divmod(total, 60)
    print(f"total {int(m)}:{s:05.2f} -> {args.out}")
    if total > 140:
        print("WARNING: longer than 2:20 - raise the ElevenLabs speed slightly (e.g. 1.05) and regenerate")


if __name__ == "__main__":
    main()
