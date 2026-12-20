#!/usr/bin/env python3
"""Render proof sheets of the built fonts into proofs/ (needs hb-view from HarfBuzz).

    .venv/bin/python scripts/proof.py

forms.png   Kandilo and Kandilo Sans in Macedonian: the upright, then the italic
            three ways (the mk tag, the stylistic set, the MK edition)
axes.png    the Macedonian italic across weights (and the serif's optical sizes),
            to check ѓ's stack
"""

from __future__ import annotations

import subprocess
import tempfile
import tomllib
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CFG = tomllib.loads((ROOT / "font.toml").read_text(encoding="utf-8"))
FAMILY, PS = CFG["family"]["name"], CFG["family"]["ps_name"]
SANS, SANS_PS = CFG["sans"]["name"], CFG["sans"]["ps_name"]
SUFFIX = CFG["family"]["edition_suffix"]
TTF = ROOT / "fonts" / "ttf"
ROMAN = TTF / f"{PS}[opsz,wght].ttf"
ITALIC = TTF / f"{PS}-Italic[opsz,wght].ttf"
EDITION = TTF / f"{PS}{SUFFIX}-Italic[opsz,wght].ttf"
SANS_UPRIGHT = TTF / f"{SANS_PS}[wght].ttf"
SANS_ITALIC = TTF / f"{SANS_PS}-Italic[wght].ttf"
SANS_EDITION = TTF / f"{SANS_PS}{SUFFIX}-Italic[wght].ttf"
OUT = ROOT / "proofs"

LETTERS = "б г д п т ѓ ш"
WORDS = "граѓанин, меѓу, Ѓорѓи, пат, гад, отбор, што, уште, потпис"
GREY = "6B6B6B"
SERIF_VAR, SANS_VAR = "wght=400,opsz=20", "wght=400"


def render(font: Path, text: str, size: int, lang: str = "mk", features: str = "",
           variations: str = SERIF_VAR, colour: str = "111111") -> Image.Image:
    with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
        cmd = ["hb-view", f"--font-file={font}", f"--font-size={size}", f"--language={lang}",
               f"--variations={variations}", "--margin=6", f"--foreground={colour}",
               "--background=FFFFFF", "--output-format=png", f"--output-file={tmp.name}", f"--text={text}"]
        if features:
            cmd.append(f"--features={features}")
        subprocess.run(cmd, check=True)
        return Image.open(tmp.name).convert("RGB")


def sheet(rows: list[list[Image.Image]], gap: int = 28, pad: int = 40) -> Image.Image:
    """Rows of cells; every column is as wide as its widest cell."""
    columns = max(len(r) for r in rows)
    widths = [max(r[c].width for r in rows if c < len(r)) for c in range(columns)]
    heights = [max(cell.height for cell in r) for r in rows]
    out = Image.new("RGB", (sum(widths) + gap * (columns - 1) + 2 * pad, sum(heights) + 2 * pad), "white")
    y = pad
    for row, h in zip(rows, heights):
        x = pad
        for c, cell in enumerate(row):
            out.paste(cell, (x, y + (h - cell.height) // 2))
            x += widths[c] + gap
        y += h
    return out


def label(text: str) -> Image.Image:
    return render(ROMAN, text, 30, "en", colour=GREY)


def forms() -> Image.Image:
    # "und": text with no Macedonian tag, as in an app that cannot tag it
    cases = [
        (f"{FAMILY}, lang mk", ROMAN, "mk", "", SERIF_VAR),
        (f"{FAMILY} Italic, lang mk", ITALIC, "mk", "", SERIF_VAR),
        (f"{FAMILY} Italic, ss04, untagged", ITALIC, "und", "ss04", SERIF_VAR),
        (f"{FAMILY} {SUFFIX} Italic, untagged", EDITION, "und", "", SERIF_VAR),
        (f"{SANS}, lang mk", SANS_UPRIGHT, "mk", "", SANS_VAR),
        (f"{SANS} Italic, lang mk", SANS_ITALIC, "mk", "", SANS_VAR),
        (f"{SANS} Italic, ss11, untagged", SANS_ITALIC, "und", "ss11", SANS_VAR),
        (f"{SANS} {SUFFIX} Italic, untagged", SANS_EDITION, "und", "", SANS_VAR),
    ]
    rows = [[label(name), render(font, LETTERS, 64, lang, feats, var), render(font, WORDS, 44, lang, feats, var)]
            for name, font, lang, feats, var in cases]
    return sheet(rows)


def axes() -> Image.Image:
    text = "г ѓ Ѓ граѓанин меѓу „туѓ“ „Бог“ „пат“"
    rows = []
    for opsz in (8, 20, 60):
        for wght in (200, 400, 700, 900):
            rows.append([label(f"{FAMILY}  opsz {opsz}  wght {wght}"),
                         render(ITALIC, text, 56, variations=f"wght={wght},opsz={opsz}")])
    for wght in (200, 400, 700, 900):
        rows.append([label(f"{SANS}  wght {wght}"), render(SANS_ITALIC, text, 56, variations=f"wght={wght}")])
    return sheet(rows, gap=24)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, build in (("forms", forms), ("axes", axes)):
        image = build()
        image.save(OUT / f"{name}.png", optimize=True)
        print(f"proofs/{name}.png  {image.width}x{image.height}")


if __name__ == "__main__":
    main()
