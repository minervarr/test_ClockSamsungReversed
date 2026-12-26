#!/usr/bin/env python3
"""Generate the simple static launcher icons.

The live time is drawn by LiveIconLoader at runtime; this is only the fallback
icon that launchers show when they do not implement Samsung's live-icon
contract.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# The reconstruction lives in the sibling src_ repository (override with CSR_RECONSTRUCTION).
ROOT = Path(os.environ.get(
    "CSR_RECONSTRUCTION",
    Path(__file__).resolve().parents[2] / "src_SamsungClockReversed" / "reconstruction"))
RES = ROOT / "app" / "src" / "main" / "res"
FONT = "/usr/share/fonts/liberation/LiberationMono-Bold.ttf"
SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}

BG = (11, 18, 32, 255)
TEXT = (255, 255, 255, 255)
ACCENT = (96, 165, 250, 255)
SCALE = 4


def draw_icon(size: int, round_icon: bool) -> Image.Image:
    s = size * SCALE
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    if round_icon:
        draw.ellipse((0, 0, s - 1, s - 1), fill=BG)
    else:
        radius = int(s * 0.22)
        draw.rounded_rectangle((0, 0, s - 1, s - 1), radius=radius, fill=BG)

    time_font = ImageFont.truetype(FONT, int(s * 0.29))
    label_font = ImageFont.truetype(FONT, int(s * 0.105))

    draw.text((s / 2, s * 0.46), "12:00", font=time_font, fill=TEXT, anchor="mm")
    draw.text((s / 2, s * 0.80), "UTC", font=label_font, fill=ACCENT, anchor="mm")

    return image.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    for density, size in SIZES.items():
        out = RES / f"mipmap-{density}"
        out.mkdir(parents=True, exist_ok=True)
        draw_icon(size, round_icon=False).save(out / "ic_launcher.png", optimize=True)
        draw_icon(size, round_icon=True).save(out / "ic_launcher_round.png", optimize=True)


if __name__ == "__main__":
    main()
