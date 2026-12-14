"""
Process the tall vertical night-rain rear-3/4 Cresta artwork into an animated
#0d1117-blended vertical sidebar GIF (assets/side-art.gif) with subtle falling rain
streaks and gentle crimson taillight shimmer for the 2-column Stats block.
"""

import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageEnhance

BG_RGB = (13, 17, 23)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python make_side_art.py <input_image_path>")

    in_path = sys.argv[1]
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    os.makedirs(out_dir, exist_ok=True)
    gif_path = os.path.join(out_dir, "side-art.gif")
    png_path = os.path.join(out_dir, "side-art.png")

    target_w, target_h = 280, 400
    src = Image.open(in_path).convert("RGB")
    src = src.resize((target_w, target_h), Image.Resampling.LANCZOS)
    src = ImageEnhance.Contrast(src).enhance(1.12)
    spx = src.load()

    # Smooth edge vignette blending into GitHub Dark #0d1117 (no hard threshold edge)
    base = Image.new("RGB", (target_w, target_h), BG_RGB)
    bpx = base.load()
    for y in range(target_h):
        vy = 1.0
        if y < 60:
            vy = y / 60.0
        elif y > target_h - 90:
            vy = (target_h - y) / 90.0
        for x in range(target_w):
            vx = 1.0
            if x < 42:
                vx = x / 42.0
            elif x > target_w - 42:
                vx = (target_w - x) / 42.0
            a = (vx * vy) ** 1.6
            r, g, b = spx[x, y]
            bpx[x, y] = (
                int(BG_RGB[0] * (1.0 - a) + r * a),
                int(BG_RGB[1] * (1.0 - a) + g * a),
                int(BG_RGB[2] * (1.0 - a) + b * a),
            )

    base.save(png_path, optimize=True)

    # Deterministic rain streaks
    rng = random.Random(100)
    drops = [
        (
            rng.randint(14, target_w - 14),
            rng.randint(0, target_h - 1),
            rng.randint(8, 18),
            rng.randint(1, 2),
        )
        for _ in range(34)
    ]

    total_frames = 16
    frames = []
    for i in range(total_frames):
        phase = i / float(total_frames)
        frame = base.copy()
        draw = ImageDraw.Draw(frame)
        # Subtle rain streaks falling diagonally
        for dx0, dy0, length, spd in drops:
            y_pos = int((dy0 + phase * target_h * spd) % (target_h + length)) - length
            x_pos = dx0 - int(y_pos * 0.08)
            y0_c = max(6, y_pos)
            y1_c = min(target_h - 6, y_pos + length)
            if y1_c > y0_c:
                # Fade near top/bottom edges
                edge_fade = min(1.0, min(y0_c, target_h - y1_c) / 40.0)
                c = int(95 + 55 * edge_fade)
                draw.line([(x_pos, y0_c), (x_pos - 1, y1_c)], fill=(c, c + 12, c + 28), width=1)
        frames.append(frame)

    pal_frames = [
        f.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames
    ]
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=75,
        loop=0,
        optimize=True,
    )
    print(f"Generated {gif_path} ({target_w}x{target_h}, {total_frames} frames, {os.path.getsize(gif_path)} bytes)")


if __name__ == "__main__":
    main()
