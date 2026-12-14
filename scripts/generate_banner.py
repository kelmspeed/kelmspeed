"""
Generate the animated drifting Toyota Cresta JZX100 hero banner (assets/banner.gif):
- Bayer-dithered monochrome + selective color accents (headlights, amber marker, red taillight glow)
- Spinning 5-spoke front & rear wheels in true elliptical perspective (rear wheelspin 2x faster)
- Flowing/billowing dithered drift smoke & flying tire-dust specks
- Subtle suspension micro-tremor & pulsing optics
- Rock-steady wireframe terminal HUD (~/kelmspeed) on the left
"""

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

BG_RGB = (13, 17, 23)
RAW_IMAGE_PATH = (
    r"C:\Users\57962\.gemini\antigravity\brain\714ba006-aef9-460f-8d24-802b2a96320f"
    r"\cresta_jzx100_drift_1797265826197.jpg"
)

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


def prepare_base_canvas(width: int, height: int) -> tuple[Image.Image, int, int]:
    """Crop, resize, and contrast-tune the drifting Cresta source image onto 1040x320."""
    src = Image.open(RAW_IMAGE_PATH).convert("RGB")
    sw, sh = src.size

    crop_top = int(sh * 0.19)
    crop_bot = int(sh * 0.85)
    cropped = src.crop((0, crop_top, sw, crop_bot))

    target_h = height
    target_w = int(cropped.width * (target_h / cropped.height))
    resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (width, height), (0, 0, 0))
    offset_x = (width - target_w) // 2 + 55
    canvas.paste(resized, (offset_x, 0))

    canvas = ImageEnhance.Contrast(canvas).enhance(1.24)
    return canvas, offset_x, target_w


def spin_wheel_region(
    src_px,
    width: int,
    height: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle: float,
) -> dict[tuple[int, int], tuple[int, int, int]]:
    """
    Rotate pixels inside an elliptical wheel hub region around (cx, cy)
    using elliptical normalization so perspective foreshortening stays exact.
    """
    ca, sa = math.cos(angle), math.sin(angle)
    overrides = {}
    x_min = max(0, int(cx - rx - 2))
    x_max = min(width - 1, int(cx + rx + 2))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(height - 1, int(cy + ry + 2))

    for y in range(y_min, y_max + 1):
        dy = (y - cy) / ry
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            # Smooth feather near rim lip (0.82..1.0) so spokes blend seamlessly into lip
            ux = dx * ca - dy * sa
            uy = dx * sa + dy * ca
            sx = int(round(cx + ux * rx))
            sy = int(round(cy + uy * ry))
            if 0 <= sx < width and 0 <= sy < height:
                rot_col = src_px[sx, sy]
                if r2 > 0.78:
                    t = (1.0 - r2) / 0.22
                    orig_col = src_px[x, y]
                    rot_col = (
                        int(orig_col[0] * (1 - t) + rot_col[0] * t),
                        int(orig_col[1] * (1 - t) + rot_col[1] * t),
                        int(orig_col[2] * (1 - t) + rot_col[2] * t),
                    )
                overrides[(x, y)] = rot_col
    return overrides


def render_dithered_frame(
    canvas: Image.Image,
    offset_x: int,
    target_w: int,
    frame_idx: int,
    total_frames: int,
    font_title: ImageFont.FreeTypeFont,
    font_sub: ImageFont.FreeTypeFont,
    font_tag: ImageFont.FreeTypeFont,
) -> Image.Image:
    width, height = canvas.size
    src_px = canvas.load()
    phase = frame_idx / float(total_frames)

    # 1. Compute spinning wheel overrides
    # 5-spoke rotational symmetry = 2*pi/5 = 72 deg -> 100% seamless loop!
    front_angle = phase * (2.0 * math.pi / 5.0) * 1.0
    rear_angle = phase * (2.0 * math.pi / 5.0) * 2.0  # rear spins 2x faster (wheelspin!)

    wheel_ov = {}
    wheel_ov.update(spin_wheel_region(src_px, width, height, 664.0, 229.0, 25.0, 32.0, front_angle))
    wheel_ov.update(spin_wheel_region(src_px, width, height, 453.0, 211.0, 12.0, 25.0, rear_angle))

    # 2. Subtle chassis suspension/rev micro-bounce (0 or -1 px on upper body)
    car_dy = -1 if math.sin(2.0 * math.pi * phase * 3.0) > 0.45 else 0

    # 3. Optics animation envelopes
    head_pulse = 0.90 + 0.14 * math.sin(2.0 * math.pi * phase * 2.0)
    tail_pulse = 0.78 + 0.38 * (0.5 + 0.5 * math.sin(2.0 * math.pi * phase))
    blink_t = (phase * 2.0) % 1.0
    amber_on = (0.08 < blink_t < 0.28) or (0.36 < blink_t < 0.56)
    amber_scale = 1.18 if amber_on else 0.72

    out = Image.new("RGB", (width, height), BG_RGB)
    opx = out.load()

    step = 2
    front_zone_x = offset_x + target_w * 0.56
    left_fade_start = offset_x + 4
    left_fade_end = offset_x + 125

    for y in range(0, height, step):
        by = (y // step) % 4
        vy = 1.0
        if y < 22:
            vy = y / 22.0
        elif y > height - 42:
            vy = max(0.0, (height - 8 - y) / 34.0)

        for x in range(0, width, step):
            bx = (x // step) % 4

            # Smoothly fade left boundary of cropped smoke into #0d1117 so no vertical seam shows
            vx = 1.0
            if x < left_fade_end:
                vx = max(0.0, (x - left_fade_start) / float(left_fade_end - left_fade_start))
            elif x > width - 40:
                vx = (width - x) / 40.0
            if vx <= 0.0:
                continue

            # Sample with subtle suspension bounce on car body (x >= 385, y < 252)
            sy = y
            if x >= 385 and y < 252:
                sy = max(0, min(height - 1, y - car_dy))

            rgb_val = wheel_ov.get((x, sy), src_px[x, sy])
            r, g, b = rgb_val

            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            lum *= vy * vx

            # Identify drift smoke plume behind & beneath rear wheels for flowing turbulence
            in_smoke = (x < 435 and y > 25) or (x < 610 and y > 245)
            if in_smoke and lum > 0.04:
                # Multi-frequency traveling waves drifting left + slightly up
                w1 = math.sin(x * 0.045 + phase * 2.0 * math.pi + y * 0.025)
                w2 = math.sin(x * 0.085 + phase * 4.0 * math.pi - y * 0.055)
                turb = 0.22 * w1 + 0.14 * w2
                lum = max(0.0, lum * (1.0 + turb))

            is_amber = (r > 135 and g > 70 and r - b > 65)
            is_crimson = (r > 110 and r - g > 48 and r - b > 45 and not is_amber)
            is_headlight = (x > front_zone_x and lum > 0.72 and b > 175 and not is_amber and not is_crimson)

            thresh = BAYER_4X4[by][bx]
            if lum < 0.065 and not is_crimson:
                continue

            if is_amber:
                col = (
                    min(255, int(245 * amber_scale)),
                    min(255, int((g * 1.15 + 35) * amber_scale)),
                    max(14, int(b * 0.7 * amber_scale)),
                )
            elif is_crimson and lum > thresh * 0.62:
                col = (
                    min(255, int((r * 1.15 + 45) * tail_pulse)),
                    max(28, int(g * 0.65)),
                    max(44, int(b * 0.75)),
                )
            elif is_headlight:
                col = (
                    min(255, int(220 * head_pulse)),
                    min(255, int(246 * head_pulse)),
                    255,
                )
            elif lum > thresh * 0.92:
                shade = 235 if lum > 0.55 else (175 if lum > 0.30 else 115)
                col = (shade, shade + 4, min(255, shade + 10))
            else:
                continue

            for dy in range(step):
                for dx in range(step):
                    if x + dx < width and y + dy < height:
                        opx[x + dx, y + dy] = col

    # 4. Add sparse flying tire-dust / wind streaks behind rear wheel
    draw = ImageDraw.Draw(out)
    streak_specs = [
        (252, 420, 120, 1.0, 22),
        (264, 435, 110, 1.5, 16),
        (238, 405, 140, 2.0, 14),
        (178, 390, 150, 1.0, 12),
    ]
    for sy_line, x_start, x_end, spd, slen in streak_specs:
        span = x_start - x_end
        hx = x_start - int(((phase * spd) % 1.0) * span)
        for k in range(0, slen, 4):
            sx_pt = hx - k
            if x_end < sx_pt < x_start:
                fade = 1.0 - (k / float(slen))
                c = int(105 + 115 * fade)
                draw.rectangle([sx_pt, sy_line, sx_pt + 2, sy_line + 1], fill=(c, c + 5, c + 12))

    # 5. Wireframe terminal box on the left (steady over moving drift smoke)
    box_x0, box_y0 = 48, 56
    box_x1, box_y1 = 380, 232

    for yy in range(box_y0, box_y1):
        for xx in range(box_x0, box_x1):
            r, g, b = out.getpixel((xx, yy))
            out.putpixel(
                (xx, yy),
                (
                    int(r * 0.16 + BG_RGB[0] * 0.84),
                    int(g * 0.16 + BG_RGB[1] * 0.84),
                    int(b * 0.16 + BG_RGB[2] * 0.84),
                ),
            )

    draw.rectangle([box_x0, box_y0, box_x1, box_y1], outline=(210, 218, 226), width=1)
    draw.line([(box_x0, box_y0 + 24), (box_x1, box_y0 + 24)], fill=(139, 148, 158), width=1)

    draw.ellipse([box_x0 + 10, box_y0 + 8, box_x0 + 17, box_y0 + 15], fill=(255, 58, 86))
    draw.ellipse([box_x0 + 23, box_y0 + 8, box_x0 + 30, box_y0 + 15], fill=(255, 166, 43))
    draw.ellipse([box_x0 + 36, box_y0 + 8, box_x0 + 43, box_y0 + 15], fill=(56, 189, 248))

    draw.text((box_x0 + 56, box_y0 + 5), "~/kelmspeed", font=font_tag, fill=(175, 184, 194))

    cursor = "_" if (frame_idx // 4) % 2 == 0 else " "
    draw.text((box_x0 + 16, box_y0 + 38), "$ whoami", font=font_sub, fill=(139, 148, 158))
    draw.text((box_x0 + 16, box_y0 + 56), "kelmspeed", font=font_title, fill=(240, 246, 252))

    draw.text((box_x0 + 16, box_y0 + 84), "$ cat stack.txt", font=font_sub, fill=(139, 148, 158))
    draw.text((box_x0 + 16, box_y0 + 102), "1C Developer  |  BSA", font=font_sub, fill=(56, 189, 248))
    draw.text((box_x0 + 16, box_y0 + 120), "Python • SQL • DevOps • Web • ML", font=font_tag, fill=(255, 166, 43))

    draw.text((box_x0 + 16, box_y0 + 148), f"> building{cursor}", font=font_sub, fill=(230, 237, 243))

    scan_x = int(phase * width)
    draw.line([(scan_x, height - 3), (min(width - 1, scan_x + 90), height - 3)], fill=(56, 189, 248), width=1)
    draw.line([(0, height - 1), (width, height - 1)], fill=(33, 38, 45), width=1)

    draw.line([(width - 38, 22), (width - 22, 22)], fill=(88, 96, 105), width=1)
    draw.line([(width - 22, 22), (width - 22, 38)], fill=(88, 96, 105), width=1)

    return out


def main():
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    os.makedirs(out_dir, exist_ok=True)
    gif_path = os.path.join(out_dir, "banner-drift.gif")
    png_path = os.path.join(out_dir, "banner-drift.png")
    preview_path = os.path.join(out_dir, "_banner_anim_preview.png")

    width, height = 1040, 320
    canvas, offset_x, target_w = prepare_base_canvas(width, height)

    font_title = load_mono_font(13)
    font_sub = load_mono_font(12)
    font_tag = load_mono_font(11)

    total_frames = 24
    frames = [
        render_dithered_frame(
            canvas, offset_x, target_w, i, total_frames, font_title, font_sub, font_tag
        )
        for i in range(total_frames)
    ]

    frames[0].save(png_path, optimize=True)
    pal_frames = [
        f.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames
    ]
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=70,
        loop=0,
        optimize=True,
    )

    # Save 2x2 preview sheet zoomed around car & smoke to inspect wheel spin + smoke waves
    sheet = Image.new("RGB", (width, height * 2), BG_RGB)
    for k, idx in enumerate([0, 6, 12, 18]):
        crop_right = frames[idx].crop((260, 0, width, height))
        # Paste side by side (780px wide -> scale or crop 520px)
        crop_focus = frames[idx].crop((340, 0, 860, height))
        sheet.paste(crop_focus, ((k % 2) * 520, (k // 2) * height))
    sheet.save(preview_path)

    print(f"Generated {gif_path} ({width}x{height}, {total_frames} frames, {os.path.getsize(gif_path)} bytes)")
    print(f"Generated {png_path} ({os.path.getsize(png_path)} bytes)")


if __name__ == "__main__":
    main()
