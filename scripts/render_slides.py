"""Render docs/slides.pdf (+ per-slide PNGs) from docs/slides.md with matplotlib only.

Supports the subset of Marp markdown used in docs/slides.md: '---' separators, '#'/'##'
headings, '*'/'1.' bullets, plain text and one '![w:...](path)' image per slide.
"""

import re
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

from trustatoms.data import ROOT  # noqa: E402
from trustatoms.viz import SERIES, TEXT, TEXT2  # noqa: E402

W, H = 13.333, 7.5


def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"(?<![\\\w])\*(\S[^*]*?)\*", r"\1", s)  # *emphasis*
    s = s.replace("\\*", "*")
    return s.strip()


def parse(md):
    body = md.split("---", 2)[2]  # drop front matter
    slides = []
    for chunk in body.split("\n---\n"):
        sl = {"title": None, "subtitle": None, "lines": [], "image": None}
        for line in chunk.strip().splitlines():
            if line.startswith("<!--") or not line.strip():
                continue
            m = re.match(r"!\[.*\]\((.+)\)", line.strip())
            if m:
                sl["image"] = (ROOT / "docs" / m.group(1)).resolve()
            elif line.startswith("# "):
                sl["title"] = clean(line[2:])
            elif line.startswith("## "):
                if sl["title"] is None:
                    sl["title"] = clean(line[3:])
                else:
                    sl["subtitle"] = clean(line[3:])
            else:
                sl["lines"].append(clean(line))
        slides.append(sl)
    return slides


def draw(sl, i, n):
    fig = plt.figure(figsize=(W, H))
    fig.patch.set_facecolor("white")
    fig.text(0.04, 0.92, sl["title"] or "", fontsize=26, weight="bold", color=TEXT, va="top")
    y = 0.84
    if sl["subtitle"]:
        fig.text(0.04, y, sl["subtitle"], fontsize=18, color=SERIES[0], va="top")
        y -= 0.07
    lines = [l for l in sl["lines"] if l]
    has_img = sl["image"] is not None and sl["image"].exists()
    width = 95 if not has_img else 120
    for l in lines:
        bullet = l.startswith("* ") or re.match(r"^\d+\. ", l)
        txt = re.sub(r"^\* ", "• ", l)
        wrapped = textwrap.fill(txt, width, subsequent_indent="   " if bullet else "")
        fs = 15 if has_img else 19
        fig.text(0.05, y, wrapped, fontsize=fs, color=TEXT if bullet or not has_img else TEXT2, va="top")
        y -= (0.045 if has_img else 0.06) * (wrapped.count("\n") + 1) + 0.01
    if has_img:
        img = mpimg.imread(sl["image"])
        top = y - 0.01
        ax = fig.add_axes([0.04, 0.05, 0.92, max(0.2, top - 0.05)])
        ax.imshow(img)
        ax.set_axis_off()
    fig.text(0.96, 0.02, f"{i}/{n}", fontsize=10, color=TEXT2, ha="right")
    return fig


def main():
    slides = parse((ROOT / "docs" / "slides.md").read_text(encoding="utf-8"))
    out = ROOT / "docs" / "slides"
    out.mkdir(exist_ok=True)
    with PdfPages(ROOT / "docs" / "slides.pdf") as pdf:
        for i, sl in enumerate(slides, 1):
            fig = draw(sl, i, len(slides))
            pdf.savefig(fig)
            fig.savefig(out / f"slide_{i:02d}.png", dpi=110)
            plt.close(fig)
    print("rendered", len(slides), "slides")


if __name__ == "__main__":
    main()
