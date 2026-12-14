"""
Generate the top hero banner (assets/banner.gif) from the studio Cresta JZX100 artwork:
- Crisp halftone/Bayer dithered monochrome aesthetic inspired by retro CRT / terminal art
- Selective vivid color preservation on headlights (icy white/cyan) and corner markers (JDM amber)
- Minimalist wireframe HUD window overlay matching the reference profile aesthetic
- Seamless #0d1117 GitHub Dark background fade
"""

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

BG_RGB = (13, 17, 23)
RAW_IMAGE_PATH = (
    r"C:\Users\57962\.gemini\antigravity\brain\714ba006-aef9-460f-8d24-802b2a96320f"
    r"\cresta_raw_1797240630143.jpg"
)

# 4x4 Bayer threshold matrix normalized to [0..1)
BAYER_4X4 = [
    [0 / 16, 8 / 16, 2 / 16, 10 / 16],
    [12 / 16, 4 / 16, 14 / 16, 6 / 16],
    [3 / 16, 11 / 16, 1 / 16, 9 / 16],
    [15 / 16, 7 / 16, 13 / 16, 5 / 16],
]


def load_mono_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_dithered_cresta(width: int, height: int) -> tuple[Image.Image, list[tuple[int, int, tuple[int, int, int]]]]:
    """Crop, contrast-boost, and Bayer-dither the Cresta image with selective light colors."""
    src = Image.open(RAW_IMAGE_PATH).convert("RGB")
    sw, sh = src.size

    # Crop vertically to a sleek wide frame focusing tightly on the Cresta
    # Car sits roughly in vertical band 22%..84% of the 16:9 image
    crop_top = int(sh * 0.21)
    crop_bot = int(sh * 0.85)
    cropped = src.crop((0, crop_top, sw, crop_bot))

    # Resize to fit banner slightly shifted right/centered so left HUD text reads cleanly
    target_h = height
    target_w = int(cropped.width * (target_h / cropped.height))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (width, height), (0, 0, 0))
    offset_x = (width - target_w) // 2 + 70
    canvas.paste(resized, (offset_x, 0))

    # Boost contrast slightly for crisp stipple highlights
    canvas = ImageEnhance.Contrast(canvas).enhance(1.22)
    px = canvas.load()

    out = Image.new("RGB", (width, height), BG_RGB)
    opx = out.load()
    glow_pixels = []

    # 2x2 pixel-block Bayer dither gives authentic crisp retro halftone dots on HiDPI screens
    step = 2
    for y in range(0, height, step):
        by = (y // step) % 4
        # Smooth top/bottom & left/right vignette so edges melt into #0d1117
        vy = 1.0
        if y < 22:
            vy = y / 22.0
        elif y > height - 44:
            vy = max(0.0, (height - 10 - y) / 34.0)

        for x in range(0, width, step):
            bx = (x // step) % 4
            vx = 1.0
            if x < 40:
                vx = x / 40.0
            elif x > width - 40:
                vx = (width - x) / 40.0

            r, g, b = px[x, y]
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            lum *= vy * vx

            # Detect selective warm amber corner lights vs icy xenon headlights
            is_amber = (r > 135 and g > 70 and r - b > 65)
            is_headlight = (lum > 0.72 and b > 175 and not is_amber)

            thresh = BAYER_4X4[by][bx]
            # Suppress subtle studio floor bounce away from the car
            if lum < 0.075:
                continue

            if is_amber:
                col = (255, min(255, int(g * 1.15 + 35)), max(16, int(b * 0.7)))
                for dy in range(step):
                    for dx in range(step):
                        if x + dx < width and y + dy < height:
                            opx[x + dx, y + dy] = col
                glow_pixels.append((x, y, col))
            elif is_headlight:
                col = (225, 248, 255)
                for dy in range(step):
                    for dx in range(step):
                        if x + dx < width and y + dy < height:
                            opx[x + dx, y + dy] = col
                glow_pixels.append((x, y, col))
            elif lum > thresh * 0.92:
                # Two-tone crisp stipple white/silver on #0d1117
                shade = 235 if lum > 0.55 else (175 if lum > 0.30 else 115)
                col = (shade, shade + 4, min(255, shade + 10))
                for dy in range(step):
                    for dx in range(step):
                        if x + dx < width and y + dy < height:
                            opx[x + dx, y + dy] = col

    return out, glow_pixels


def main():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(out_dir, exist_ok=True)
    gif_path = os.path.abspath(os.path.join(out_dir, "banner.gif"))
    png_path = os.path.abspath(os.path.join(out_dir, "banner.png"))

    width, height = 1040, 320
    base, _ = build_dithered_cresta(width, height)

    font_title = load_mono_font(13)
    font_sub = load_mono_font(12)
    font_tag = load_mono_font(11)

    total_frames = 16
    frames = []

    # Wireframe UI terminal box positioned on the left-center (mirroring screenshot 1's window frame)
    box_x0, box_y0 = 48, 56
    box_x1, box_y1 = 380, 232

    for i in range(total_frames):
        frame = base.copy()
        draw = ImageDraw.Draw(frame)

        # Subtle semi-opaque backing inside the wireframe terminal box for legibility
        for yy in range(box_y0, box_y1):
            for xx in range(box_x0, box_x1):
                r, g, b = frame.getpixel((xx, yy))
                frame.putpixel(
                    (xx, yy),
                    (
                        int(r * 0.30 + BG_RGB[0] * 0.70),
                        int(g * 0.30 + BG_RGB[1] * 0.70),
                        int(b * 0.30 + BG_RGB[2] * 0.70),
                    ),
                )

        # Crisp wireframe window frame (like screenshot 1's overlay)
        draw.rectangle([box_x0, box_y0, box_x1, box_y1], outline=(210, 218, 226), width=1)
        draw.line([(box_x0, box_y0 + 24), (box_x1, box_y0 + 24)], fill=(139, 148, 158), width=1)

        # Window dots (red / amber / cyan JDM accents)
        draw.ellipse([box_x0 + 10, box_y0 + 8, box_x0 + 17, box_y0 + 15], fill=(255, 58, 86))
        draw.ellipse([box_x0 + 23, box_y0 + 8, box_x0 + 30, box_y0 + 15], fill=(255, 166, 43))
        draw.ellipse([box_x0 + 36, box_y0 + 8, box_x0 + 43, box_y0 + 15], fill=(56, 189, 248))

        draw.text((box_x0 + 56, box_y0 + 5), "jzx100-cresta.sh", font=font_tag, fill=(175, 184, 194))

        # Terminal contents
        cursor = "_" if (i // 4) % 2 == 0 else " "
        draw.text((box_x0 + 16, box_y0 + 40), "$ whoami", font=font_sub, fill=(139, 148, 158))
        draw.text((box_x0 + 16, box_y0 + 58), "kelmspeed // 1C & BSA", font=font_title, fill=(240, 246, 252))

        draw.text((box_x0 + 16, box_y0 + 88), "$ cat chassis.spec", font=font_sub, fill=(139, 148, 158))
        draw.text((box_x0 + 16, box_y0 + 106), "TOYOTA CRESTA JZX100", font=font_sub, fill=(255, 166, 43))
        draw.text((box_x0 + 16, box_y0 + 124), "1JZ-GTE  |  TOURER V", font=font_sub, fill=(56, 189, 248))

        draw.text((box_x0 + 16, box_y0 + 150), f"> ready to build{cursor}", font=font_sub, fill=(230, 237, 243))

        # Subtle moving CRT scanline pulse along bottom edge of frame
        scan_x = int((i / total_frames) * width)
        draw.line([(scan_x, height - 3), (min(width - 1, scan_x + 90), height - 3)], fill=(56, 189, 248), width=1)
        draw.line([(0, height - 1), (width, height - 1)], fill=(33, 38, 45), width=1)

        # Tiny corner crosshair marks on right side (over car area, minimal)
        draw.line([(width - 42, 22), (width - 24, 22)], fill=(110, 118, 129), width=1)
        draw.line([(width - 24, 22), (width - 24, 40)], fill=(110, 118, 129), width=1)
        draw.text((width - 148, 26), "CHASSIS // X100", font=font_tag, fill=(110, 118, 129))

        frames.append(frame)

    # Save static PNG (first frame with cursor) + animated GIF
    frames[0].save(png_path, optimize=True)
    pal_frames = [
        f.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames
    ]
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=110,
        loop=0,
        optimize=True,
    )
    print(f"Generated {gif_path} ({width}x{height}, {total_frames} frames, {os.path.getsize(gif_path)} bytes)")
    print(f"Generated {png_path} ({os.path.getsize(png_path)} bytes)")


if __name__ == "__main__":
    main()
