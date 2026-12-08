#!/usr/bin/env python3
"""Crop the two 4:3 slides on each handout PDF page and export WebP images.

The source PDFs are 2-up handouts: every letter-sized page contains two slides,
stacked vertically.  Each slide occupies a fixed region on the template, so a
straight crop works for every deck.  A nearly empty lower half (the final page
of some decks) is skipped automatically.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = Path(r"C:\Users\leogu\Downloads")
OUT_DIR = ROOT / "assets" / "slides"
MANIFEST = ROOT / "assets" / "slides-manifest.json"

# Coordinates in PDF points, verified against every deck's 2-up template.
TOP_CLIP = pymupdf.Rect(125.5, 103.0, 487.0, 377.0)
BOTTOM_CLIP = pymupdf.Rect(125.5, 417.5, 487.0, 691.5)
ZOOM = 2.8
QUALITY = 86


def render(page: pymupdf.Page, clip: pymupdf.Rect) -> Image.Image | None:
    """Render one slide crop, or return None when that half is blank."""
    pix = page.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), clip=clip, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    # Ignore the thin printed border when deciding whether the half is blank.
    probe = img.convert("L").crop((14, 14, img.width - 14, img.height - 14))
    if (np.asarray(probe) < 240).mean() < 0.004:
        return None
    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict[str, object]] = {}
    pdfs = sorted(PDF_DIR.glob("ES1022y_Lecture_*.pdf"))
    for pdf in pdfs:
        number = int(pdf.stem.rsplit("_", 1)[1])
        lecture = f"l{number:02d}"
        for stale in OUT_DIR.glob(f"{lecture}-*.webp"):
            stale.unlink()
        doc = pymupdf.open(pdf)
        slide_no = 0
        for page in doc:
            for clip in (TOP_CLIP, BOTTOM_CLIP):
                img = render(page, clip)
                if img is None:
                    continue
                slide_no += 1
                img.save(
                    OUT_DIR / f"{lecture}-{slide_no:02d}.webp",
                    "WEBP",
                    quality=QUALITY,
                    method=6,
                )
        manifest[lecture] = {
            "number": number,
            "count": slide_no,
            "pattern": f"assets/slides/{lecture}-{{n:02d}}.webp",
        }
        print(f"{lecture}: {slide_no} slides")
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {MANIFEST}")


if __name__ == "__main__":
    main()
