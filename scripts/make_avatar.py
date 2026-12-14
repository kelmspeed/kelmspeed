"""
Auto-center and tightly crop the Work Emotion T7R wheel into a 512x512 square
GitHub avatar (assets/avatar.png) so GitHub's circular mask hugs the outer rim lip.
"""

import os
import sys
from PIL import Image, ImageDraw


def find_wheel_bbox(img: Image.Image, threshold: int = 48) -> tuple[int, int, int, int]:
    """Find bounding box of non-background wheel pixels."""
    w, h = img.size
    px = img.load()
    min_x, min_y = w, h
    max_x, max_y = 0, 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if max(r, g, b) > threshold:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
    if max_x <= min_x or max_y <= min_y:
        return (0, 0, w, h)
    return (min_x, min_y, max_x + 1, max_y + 1)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python make_avatar.py <input_image_path>")

    in_path = sys.argv[1]
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "avatar.png")
    preview_path = os.path.join(out_dir, "_avatar_circle_preview.png")

    src = Image.open(in_path).convert("RGB")
    x0, y0, x1, y1 = find_wheel_bbox(src)

    # Make it an exact square around the detected wheel center
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    diam = max(x1 - x0, y1 - y0)
    # Slight 1% bleed so GitHub's circular mask sits cleanly on the outer rim lip
    half = diam * 0.495

    crop_box = (
        int(round(cx - half)),
        int(round(cy - half)),
        int(round(cx + half)),
        int(round(cy + half)),
    )

    # Pad source with #0d1117 in case crop_box extends slightly outside
    pad = max(0, -crop_box[0], -crop_box[1], crop_box[2] - src.width, crop_box[3] - src.height)
    if pad > 0:
        padded = Image.new("RGB", (src.width + pad * 2, src.height + pad * 2), (13, 17, 23))
        padded.paste(src, (pad, pad))
        crop_box = tuple(c + pad for c in crop_box)
        cropped = padded.crop(crop_box)
    else:
        cropped = src.crop(crop_box)

    avatar = cropped.resize((512, 512), Image.Resampling.LANCZOS)
    avatar.save(out_path, optimize=True)

    # Generate circular preview on GitHub dark background to verify crop
    mask = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 511, 511), fill=255)
    preview = Image.new("RGB", (512, 512), (13, 17, 23))
    preview.paste(avatar, (0, 0), mask)
    preview.save(preview_path)

    print(f"Detected wheel bbox: {(x0, y0, x1, y1)} -> saved {out_path} (512x512)")


if __name__ == "__main__":
    main()
