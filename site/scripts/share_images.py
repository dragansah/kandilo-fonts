#!/usr/bin/env python3
"""Share images and the touch icon for the site, set in Kandilo.

    npm run images        # = ../.venv/bin/python scripts/share_images.py

HarfBuzz (hb-view) sets the text with the Macedonian language tag, so the wordmark shows the
Macedonian д even where the share card is seen. Needs hb-view and rsvg-convert (Homebrew).
Writes public/share-mk.png, public/share-en.png (1200 x 630) and public/apple-touch-icon.png.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parents[1]
TTF = SITE.parent / "fonts" / "ttf"
ROMAN = TTF / "Kandilo[opsz,wght].ttf"
ITALIC = TTF / "Kandilo-Italic[opsz,wght].ttf"
PUBLIC = SITE / "public"

W, H = 1200, 630
INK = (23, 18, 13)
FLAME = (242, 169, 59)
FLAME_SOFT = (255, 216, 138)

TEXT = {
    "mk": ("Серифен и безсерифен фонт со македонски курзив", "слободни фонтови · sil open font license"),
    "en": ("Serif and sans-serif typefaces with a Macedonian italic", "free under the sil open font license"),
}


def hb(font: Path, text: str, size: int, wght: int, color: str, features: str = "") -> Image.Image:
    """Text set by HarfBuzz on a transparent ground, cropped to its ink."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        out = Path(f.name)
    cmd = [
        "hb-view", f"--font-file={font}", f"--font-size={size}",
        f"--variations=wght={wght},opsz={min(60, size)}", "--language=mk",
        f"--foreground={color}FF", "--background=00000000", "--margin=0", "-O", "png", "-o", str(out),
    ]
    if features:
        cmd.append(f"--features={features}")
    subprocess.run([*cmd, text], check=True)
    img = Image.open(out).convert("RGBA")
    out.unlink()
    return img.crop(img.getbbox())


def glow(cx: int, cy: int, radius: int, color: tuple[int, int, int], strength: float) -> Image.Image:
    """A soft radial light, as a layer the size of the card."""
    ramp = Image.radial_gradient("L").resize((radius * 2, radius * 2))  # 0 in the middle, 255 at the edge
    ramp = ramp.point(lambda v: int(((255 - v) / 255) ** 2 * 255 * strength))
    alpha = Image.new("L", (W, H), 0)
    alpha.paste(ramp, (cx - radius, cy - radius))
    layer = Image.new("RGBA", (W, H), color + (0,))
    layer.putalpha(alpha)
    return layer


def card(lang: str) -> None:
    subtitle, footer = TEXT[lang]
    img = Image.new("RGBA", (W, H), INK + (255,))
    img.alpha_composite(glow(600, 250, 520, FLAME, 0.30))
    img.alpha_composite(glow(600, 240, 260, FLAME_SOFT, 0.20))

    word = hb(ITALIC, "кандило", 230, 430, "F4EAD6")
    img.alpha_composite(word, ((W - word.width) // 2, 112))

    sub = hb(ROMAN, subtitle, 40, 400, "D8C8AC")
    assert sub.width <= W - 120, f"subtitle {sub.width} px wide, more than the card allows"
    img.alpha_composite(sub, ((W - sub.width) // 2, 438))

    foot = hb(ROMAN, footer, 26, 600, "F2A93B", features="smcp,c2sc")
    img.alpha_composite(foot, ((W - foot.width) // 2, 528))

    img.convert("RGB").save(PUBLIC / f"share-{lang}.png", optimize=True)
    print(f"public/share-{lang}.png")


def touch_icon() -> None:
    subprocess.run(["rsvg-convert", "-w", "180", "-h", "180", "-o", str(PUBLIC / "apple-touch-icon.png"), str(PUBLIC / "icon.svg")], check=True)
    print("public/apple-touch-icon.png")


if __name__ == "__main__":
    for lang in TEXT:
        card(lang)
    touch_icon()
