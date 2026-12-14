"""
Generate an unusual, holographic lidar-scan + wind-tunnel animated ASCII GIF
from the high-contrast Toyota Cresta JZX100 studio render (assets/cresta-ascii.gif).
No text labels — pure visual ASCII art on GitHub Dark #0d1117.
"""

import math
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

BG_RGB = (13, 17, 23)
RAW_IMAGE_PATH = (
    r"C:\Users\57962\.gemini\antigravity\brain\714ba006-aef9-460f-8d24-802b2a96320f"
    r"\cresta_raw_1797240630143.jpg"
)

ASCII_RAMP = [".", "=", "/", "1", "0"]


def load_mono_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\courbd.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def extract_ascii_grid(cols: int, rows: int):
    """Sample source Cresta image into luminance, color, Sobel edge angle & magnitude."""
    src = Image.open(RAW_IMAGE_PATH).convert("RGB")
    sw, sh = src.size
    # Tight crop around the car body
    cropped = src.crop((int(sw * 0.11), int(sh * 0.22), int(sw * 0.90), int(sh * 0.83)))
    cropped = ImageEnhance.Contrast(cropped).enhance(1.28)

    # Resize to grid dimensions accounting for font aspect (~0.6)
    small = cropped.resize((cols, rows), Image.Resampling.LANCZOS)
    px = small.load()

    lum = [[0.0] * cols for _ in range(rows)]
    rgb = [[(0, 0, 0)] * cols for _ in range(rows)]
    kind = [["bg"] * cols for _ in range(rows)]

    for y in range(rows):
        for x in range(cols):
            r, g, b = px[x, y]
            l = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            # Fade out bottom studio floor glow so car floats cleanly
            if y > rows - 5:
                l *= max(0.0, (rows - 1 - y) / 4.0)
            lum[y][x] = l
            rgb[y][x] = (r, g, b)

            is_amber = r > 125 and g > 65 and (r - b) > 55
            is_headlight = l > 0.62 and b > 155 and not is_amber
            if is_amber:
                kind[y][x] = "amber"
            elif is_headlight:
                kind[y][x] = "headlight"
            elif l >= 0.085:
                kind[y][x] = "body"

    # Compute Sobel gradient magnitude and direction for crisp structural glyphs
    edge_mag = [[0.0] * cols for _ in range(rows)]
    edge_char = [[""] * cols for _ in range(rows)]

    for y in range(1, rows - 1):
        for x in range(1, cols - 1):
            gx = (
                -lum[y - 1][x - 1] + lum[y - 1][x + 1]
                - 2 * lum[y][x - 1] + 2 * lum[y][x + 1]
                - lum[y + 1][x - 1] + lum[y + 1][x + 1]
            )
            gy = (
                -lum[y - 1][x - 1] - 2 * lum[y - 1][x] - lum[y - 1][x + 1]
                + lum[y + 1][x - 1] + 2 * lum[y + 1][x] + lum[y + 1][x + 1]
            )
            mag = math.sqrt(gx * gx + gy * gy)
            edge_mag[y][x] = mag
            if mag > 0.28:
                ang = (math.degrees(math.atan2(gy, gx)) + 180.0) % 180.0
                # Edge tangent is perpendicular to gradient
                if ang < 22.5 or ang >= 157.5:
                    edge_char[y][x] = "|"
                elif 22.5 <= ang < 67.5:
                    edge_char[y][x] = "/"
                elif 67.5 <= ang < 112.5:
                    edge_char[y][x] = "-"
                else:
                    edge_char[y][x] = "\\"

    return lum, rgb, kind, edge_mag, edge_char


def render_frame(
    lum,
    rgb,
    kind,
    edge_mag,
    edge_char,
    cols: int,
    rows: int,
    font: ImageFont.FreeTypeFont,
    cell_w: int,
    cell_h: int,
    frame_idx: int,
    total_frames: int,
) -> Image.Image:
    phase = frame_idx / float(total_frames)
    # Lidar scan wave sweeps smoothly across diagonal coordinate (x + 0.55*y)
    scan_pos = -14.0 + phase * (cols + rows * 0.55 + 28.0)

    # Hazard double-blink envelope for amber corner lights
    blink_t = (phase * 2.0) % 1.0
    amber_on = (0.05 < blink_t < 0.22) or (0.30 < blink_t < 0.47)
    amber_boost = 1.25 if amber_on else 0.45

    # Soft xenon headlight breathing
    head_pulse = 0.85 + 0.15 * math.sin(2.0 * math.pi * phase * 2.0)

    pad_x = 10
    pad_y = 10
    img_w = cols * cell_w + pad_x * 2
    img_h = rows * cell_h + pad_y * 2
    img = Image.new("RGB", (img_w, img_h), BG_RGB)
    draw = ImageDraw.Draw(img)

    # Subtle animated wind-tunnel / road speed lines in background rows
    wind_lanes = [
        (rows - 3, 0.9, 14),
        (rows - 4, 1.3, 9),
        (int(rows * 0.55), 0.7, 7),
        (int(rows * 0.30), 1.1, 6),
    ]
    wind_cells = {}
    for wy, spd, length in wind_lanes:
        head_x = int((cols + length) - ((phase * spd * 1.0) % 1.0) * (cols + length * 2))
        for k in range(length):
            wx = head_x + k
            if 0 <= wx < cols and kind[wy][wx] == "bg":
                fade = 1.0 - (k / float(length))
                c_val = int(24 + 42 * fade)
                wind_cells[(wy, wx)] = (
                    "-" if k % 2 == 0 else ".",
                    (c_val, c_val + 8, c_val + 22),
                )

    for y in range(rows):
        for x in range(cols):
            k = kind[y][x]
            l = lum[y][x]
            em = edge_mag[y][x]

            # Distance to holographic lidar scan wave
            diag_coord = x + 0.55 * y
            dist_scan = abs(diag_coord - scan_pos)
            in_wave = max(0.0, 1.0 - dist_scan / 6.5)

            if k == "bg":
                # Subtle cyan lidar grid flash on edges/empty space near scan wave
                if in_wave > 0.55 and ((x + y + frame_idx) % 7 == 0):
                    col = (
                        int(18 + 38 * in_wave),
                        int(45 + 110 * in_wave),
                        int(70 + 140 * in_wave),
                    )
                    draw.text((pad_x + x * cell_w, pad_y + y * cell_h), ".", font=font, fill=col)
                elif (y, x) in wind_cells:
                    wch, wcol = wind_cells[(y, x)]
                    draw.text((pad_x + x * cell_w, pad_y + y * cell_h), wch, font=font, fill=wcol)
                continue

            # Choose ASCII glyph
            if em > 0.36 and edge_char[y][x]:
                ch = edge_char[y][x]
            else:
                idx = min(len(ASCII_RAMP) - 1, max(0, int(l * (len(ASCII_RAMP) - 0.01))))
                ch = ASCII_RAMP[idx]

            # Holographic binary flicker inside the scan wave
            if in_wave > 0.35:
                if (x * 7 + y * 13 + frame_idx) % 3 == 0:
                    ch = "1" if ((x + y + frame_idx) % 2 == 0) else "0"

            # Colorize
            if k == "amber":
                if amber_on:
                    ch = "#" if (frame_idx % 2 == 0) else "0"
                col = (
                    min(255, int(245 * amber_boost)),
                    min(255, int(152 * amber_boost)),
                    int(24 if amber_on else 15),
                )
            elif k == "headlight":
                ch = "#" if l > 0.78 else "0"
                col = (
                    min(255, int(215 * head_pulse)),
                    min(255, int(245 * head_pulse)),
                    255,
                )
            else:
                # Monochrome silver-white body blended with cyan lidar scan highlight
                base_v = int(85 + 170 * min(1.0, l * 1.15))
                if in_wave > 0.05:
                    r_c = int(base_v * (1.0 - in_wave * 0.72) + 56 * (in_wave * 0.72))
                    g_c = int(base_v * (1.0 - in_wave * 0.25) + 210 * (in_wave * 0.25))
                    b_c = min(255, int(base_v + 90 * in_wave))
                    col = (r_c, g_c, b_c)
                else:
                    col = (base_v, min(255, base_v + 4), min(255, base_v + 11))

            draw.text((pad_x + x * cell_w, pad_y + y * cell_h), ch, font=font, fill=col)

            # Soft glow spill around active amber blinker & headlights onto adjacent empty cells
            if (k == "amber" and amber_on) or k == "headlight":
                glow_col = (140, 75, 16) if k == "amber" else (55, 130, 175)
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < rows and 0 <= nx < cols and kind[ny][nx] == "bg":
                        draw.text(
                            (pad_x + nx * cell_w, pad_y + ny * cell_h),
                            ".",
                            font=font,
                            fill=glow_col,
                        )

    return img


def main():
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    os.makedirs(out_dir, exist_ok=True)
    gif_path = os.path.join(out_dir, "cresta-ascii.gif")
    preview_path = os.path.join(out_dir, "_cresta_preview_grid.png")

    font = load_mono_font(10)
    bbox = font.getbbox("0")
    cell_w = max(6, bbox[2] - bbox[0] + 1)
    cell_h = 10

    cols, rows = 74, 34
    lum, rgb, kind, edge_mag, edge_char = extract_ascii_grid(cols, rows)

    total_frames = 48
    frames = [
        render_frame(
            lum, rgb, kind, edge_mag, edge_char, cols, rows, font, cell_w, cell_h, i, total_frames
        )
        for i in range(total_frames)
    ]

    pal_frames = [
        f.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames
    ]
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )

    idxs = [6, 16, 26, 36]
    fw, fh = frames[0].size
    sheet = Image.new("RGB", (fw * 2, fh * 2), BG_RGB)
    for k, idx in enumerate(idxs):
        sheet.paste(frames[idx], ((k % 2) * fw, (k // 2) * fh))
    sheet.save(preview_path)

    print(f"Generated {gif_path} ({fw}x{fh}, {total_frames} frames, {os.path.getsize(gif_path)} bytes)")


if __name__ == "__main__":
    main()
