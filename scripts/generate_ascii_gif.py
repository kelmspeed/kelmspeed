"""
Generate a 3D rotating Toyota Cresta JZX100 Tourer V colored ASCII animation GIF
for the GitHub profile README (matching dark #0d1117 terminal aesthetic).
"""

import math
import os
from dataclasses import dataclass
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont

BG_RGB = (13, 17, 23)

# Material IDs
MAT_BODY = "body"
MAT_TRIM = "trim"
MAT_GLASS = "glass"
MAT_HEADLIGHT = "headlight"
MAT_AMBER = "amber"
MAT_TAILLIGHT = "taillight"
MAT_TIRE = "tire"
MAT_RIM = "rim"
MAT_CALIPER = "caliper"
MAT_GRILLE = "grille"
MAT_EXHAUST = "exhaust"

# ASCII character ramp matching terminal aesthetic (., =, /, 1, 0)
ASCII_RAMP = [".", "=", "/", "1", "0"]


@dataclass
class Triangle:
    v0: Tuple[float, float, float]
    v1: Tuple[float, float, float]
    v2: Tuple[float, float, float]
    mat: str


def add_quad(
    tris: List[Triangle],
    p0: Tuple[float, float, float],
    p1: Tuple[float, float, float],
    p2: Tuple[float, float, float],
    p3: Tuple[float, float, float],
    mat: str,
) -> None:
    """Append a CCW quad (p0-p1-p2-p3) as two triangles."""
    tris.append(Triangle(p0, p1, p2, mat))
    tris.append(Triangle(p0, p2, p3, mat))


def add_box(
    tris: List[Triangle],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mat: str,
    face_mats: dict = None,
) -> None:
    """Create an axis-aligned box with outward-pointing CCW faces."""
    fm = face_mats or {}
    p000 = (x0, y0, z0)
    p001 = (x0, y0, z1)
    p010 = (x0, y1, z0)
    p011 = (x0, y1, z1)
    p100 = (x1, y0, z0)
    p101 = (x1, y0, z1)
    p110 = (x1, y1, z0)
    p111 = (x1, y1, z1)

    add_quad(tris, p100, p110, p111, p101, fm.get("front", mat))   # +x
    add_quad(tris, p001, p011, p010, p000, fm.get("back", mat))    # -x
    add_quad(tris, p010, p011, p111, p110, fm.get("top", mat))     # +y
    add_quad(tris, p000, p100, p101, p001, fm.get("bottom", mat))  # -y
    add_quad(tris, p001, p101, p111, p011, fm.get("right", mat))   # +z
    add_quad(tris, p100, p000, p010, p110, fm.get("left", mat))    # -z


def add_cylinder_z(
    tris: List[Triangle],
    cx: float,
    cy: float,
    z0: float,
    z1: float,
    radius: float,
    segments: int,
    side_mat: str,
    cap_mat: str,
) -> None:
    """Create a cylinder along Z with outward-pointing normals."""
    ring0 = []
    ring1 = []
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        px = cx + radius * math.cos(ang)
        py = cy + radius * math.sin(ang)
        ring0.append((px, py, z0))
        ring1.append((px, py, z1))

    c0 = (cx, cy, z0)
    c1 = (cx, cy, z1)
    for i in range(segments):
        ni = (i + 1) % segments
        # Side quad outward
        add_quad(tris, ring0[i], ring0[ni], ring1[ni], ring1[i], side_mat)
        # Cap at z0 (-z outward)
        tris.append(Triangle(c0, ring0[i], ring0[ni], cap_mat))
        # Cap at z1 (+z outward)
        tris.append(Triangle(c1, ring1[ni], ring1[i], cap_mat))


def build_cresta_jzx100() -> List[Triangle]:
    """
    Build a proportional 3D Toyota Cresta JZX100 Tourer V mesh.
      X: -2.40 (rear) .. +2.40 (front)
      Y: -0.48 (tire bottom) .. +0.86 (roof)
      Z: -0.92 (left) .. +0.92 (right)
    """
    tris: List[Triangle] = []

    # 1. Main lower body (boxy X100 4-door sedan)
    add_box(tris, -2.32, 2.32, -0.16, 0.36, -0.88, 0.88, MAT_BODY)

    # Tourer V front lip, rear diffuser lip, side skirts
    add_box(tris, 2.18, 2.38, -0.25, -0.15, -0.90, 0.90, MAT_TRIM)
    add_box(tris, -2.36, -2.18, -0.24, -0.15, -0.89, 0.89, MAT_TRIM)
    add_box(tris, -1.65, 1.65, -0.24, -0.15, -0.90, -0.84, MAT_TRIM)
    add_box(tris, -1.65, 1.65, -0.24, -0.15, 0.84, 0.90, MAT_TRIM)

    # 2. Cabin / Greenhouse (classic X100 upright C-pillar silhouette)
    bx_f, bx_r = 0.76, -1.42
    tx_f, tx_r = 0.24, -1.04
    bz, tz = 0.84, 0.69
    by, ty = 0.36, 0.85

    # Roof (+y)
    add_quad(
        tris,
        (tx_r, ty, -tz),
        (tx_r, ty, tz),
        (tx_f, ty, tz),
        (tx_f, ty, -tz),
        MAT_BODY,
    )
    # Windshield (+x slope)
    add_quad(
        tris,
        (bx_f, by, -bz),
        (tx_f, ty, -tz),
        (tx_f, ty, tz),
        (bx_f, by, bz),
        MAT_GLASS,
    )
    # Rear window (-x slope)
    add_quad(
        tris,
        (bx_r, by, bz),
        (tx_r, ty, tz),
        (tx_r, ty, -tz),
        (bx_r, by, -bz),
        MAT_GLASS,
    )
    # Left window (-z)
    add_quad(
        tris,
        (bx_f, by, -bz),
        (bx_r, by, -bz),
        (tx_r, ty, -tz),
        (tx_f, ty, -tz),
        MAT_GLASS,
    )
    # Right window (+z)
    add_quad(
        tris,
        (bx_r, by, bz),
        (bx_f, by, bz),
        (tx_f, ty, tz),
        (tx_r, ty, tz),
        MAT_GLASS,
    )

    # B-pillars & thick X100 C-pillars
    for s in (-1.0, 1.0):
        z_in = s * 0.73 if s > 0 else s * 0.85
        z_out = s * 0.85 if s > 0 else s * 0.73
        add_box(tris, -0.32, -0.20, 0.36, 0.84, z_in, z_out, MAT_TRIM)
        z_c0 = min(s * 0.70, s * 0.86)
        z_c1 = max(s * 0.70, s * 0.86)
        add_box(tris, -1.43, -1.04, 0.36, 0.72, z_c0, z_c1, MAT_BODY)

    # Subtle Tourer V trunk lip spoiler
    add_box(tris, -2.33, -2.14, 0.36, 0.44, -0.84, 0.84, MAT_BODY)

    # 3. Front Fascia: Rectangular headlights, amber corners, horizontal mesh grille
    add_box(tris, 2.29, 2.36, 0.06, 0.27, -0.34, 0.34, MAT_GRILLE)
    add_box(tris, 2.28, 2.35, 0.07, 0.27, -0.73, -0.36, MAT_HEADLIGHT)
    add_box(tris, 2.28, 2.35, 0.07, 0.27, 0.36, 0.73, MAT_HEADLIGHT)
    add_box(tris, 2.16, 2.35, 0.07, 0.26, -0.90, -0.74, MAT_AMBER)
    add_box(tris, 2.16, 2.35, 0.07, 0.26, 0.74, 0.90, MAT_AMBER)
    # Front bumper intercooler cutout
    add_box(tris, 2.28, 2.36, -0.14, -0.02, -0.46, 0.46, MAT_GRILLE)

    # 4. Rear Fascia: Wide iconic Cresta JZX100 horizontal crimson tail lights
    add_box(tris, -2.35, -2.28, 0.11, 0.29, -0.87, -0.26, MAT_TAILLIGHT)
    add_box(tris, -2.35, -2.28, 0.11, 0.29, 0.26, 0.87, MAT_TAILLIGHT)
    add_box(tris, -2.34, -2.28, 0.16, 0.26, -0.26, 0.26, MAT_TAILLIGHT)
    add_box(tris, -2.35, -2.28, 0.04, 0.11, -0.87, -0.46, MAT_AMBER)
    add_box(tris, -2.35, -2.28, 0.04, 0.11, 0.46, 0.87, MAT_AMBER)
    # Dual exhaust tips (rear left)
    add_box(tris, -2.46, -2.24, -0.22, -0.13, -0.66, -0.54, MAT_EXHAUST)
    add_box(tris, -2.46, -2.24, -0.22, -0.13, -0.50, -0.38, MAT_EXHAUST)

    # 5. Four JDM Deep-Dish Wheels + red Tourer V calipers
    wheel_y = -0.16
    tire_r = 0.33
    rim_r = 0.23
    for wx in (-1.45, 1.45):
        # Left (-z)
        add_cylinder_z(tris, wx, wheel_y, -0.95, -0.66, tire_r, 16, MAT_TIRE, MAT_TIRE)
        add_cylinder_z(tris, wx, wheel_y, -0.96, -0.92, rim_r, 14, MAT_RIM, MAT_RIM)
        add_box(tris, wx - 0.12, wx + 0.02, wheel_y - 0.06, wheel_y + 0.10, -0.97, -0.93, MAT_CALIPER)
        # Right (+z)
        add_cylinder_z(tris, wx, wheel_y, 0.66, 0.95, tire_r, 16, MAT_TIRE, MAT_TIRE)
        add_cylinder_z(tris, wx, wheel_y, 0.92, 0.96, rim_r, 14, MAT_RIM, MAT_RIM)
        add_box(tris, wx - 0.12, wx + 0.02, wheel_y - 0.06, wheel_y + 0.10, 0.93, 0.97, MAT_CALIPER)

    return tris


def rotate_point(
    p: Tuple[float, float, float], yaw: float, pitch: float
) -> Tuple[float, float, float]:
    x, y, z = p
    cy, sy = math.cos(yaw), math.sin(yaw)
    x1 = x * cy + z * sy
    z1 = -x * sy + z * cy
    y1 = y
    cp, sp = math.cos(pitch), math.sin(pitch)
    y2 = y1 * cp - z1 * sp
    z2 = y1 * sp + z1 * cp
    return (x1, y2, z2)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def normalize(v):
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if l < 1e-8:
        return (0.0, 0.0, 1.0)
    return (v[0] / l, v[1] / l, v[2] / l)


def shade_material(mat: str, ndotl: float, view_dot: float) -> Tuple[float, Tuple[int, int, int]]:
    if mat == MAT_TAILLIGHT:
        b = 0.85 + 0.15 * max(0.0, view_dot)
        return b, (255, int(40 + 40 * view_dot), int(72 + 35 * view_dot))
    if mat == MAT_HEADLIGHT:
        b = 0.90 + 0.10 * max(0.0, view_dot)
        return b, (220, 248, 255)
    if mat == MAT_AMBER:
        b = 0.80 + 0.20 * max(0.0, view_dot)
        return b, (255, int(152 + 45 * view_dot), 24)
    if mat == MAT_CALIPER:
        return 0.78, (235, 52, 74)
    if mat == MAT_RIM:
        b = 0.55 + 0.45 * ndotl
        v = int(170 + 85 * b)
        return b, (v, min(255, v + 5), min(255, v + 14))
    if mat == MAT_EXHAUST:
        b = 0.55 + 0.45 * ndotl
        return b, (int(140 + 85 * b), int(165 + 75 * b), int(210 + 45 * b))
    if mat == MAT_TIRE:
        b = 0.22 + 0.28 * ndotl
        v = int(68 + 65 * b)
        return b, (v, v + 5, v + 12)
    if mat == MAT_GRILLE:
        b = 0.18 + 0.28 * ndotl
        v = int(68 + 80 * b)
        return b, (v, v + 5, v + 12)
    if mat == MAT_TRIM:
        b = 0.20 + 0.38 * ndotl
        v = int(80 + 95 * b)
        return b, (v, v + 6, v + 14)
    if mat == MAT_GLASS:
        spec = max(0.0, view_dot) ** 2.5
        b = 0.16 + 0.25 * ndotl + 0.42 * spec
        return min(1.0, b), (
            int(52 + 100 * b),
            int(88 + 135 * b),
            int(130 + 125 * b),
        )
    # MAT_BODY: crisp pearl-silver JZX100 body
    b = 0.28 + 0.72 * ndotl
    return b, (
        int(135 + 120 * b),
        int(142 + 113 * b),
        int(154 + 101 * b),
    )


def edge_fn(ax, ay, bx, by, px, py):
    return (px - ax) * (by - ay) - (py - ay) * (bx - ax)


def render_ascii_frame(
    tris: List[Triangle],
    yaw: float,
    pitch: float,
    cols: int,
    rows: int,
    font: ImageFont.FreeTypeFont,
    cell_w: int,
    cell_h: int,
    frame_idx: int,
    total_frames: int,
) -> Image.Image:
    cam_dist = 6.2
    fov_scale = 2.72
    light_dir = normalize((0.40, 0.88, 0.55))

    zbuf = [[-1e9 for _ in range(cols)] for _ in range(rows)]
    cbuf = [[None for _ in range(cols)] for _ in range(rows)]

    char_aspect = cell_w / float(cell_h)
    half_w = cols * 0.5
    half_h = rows * 0.46

    for tri in tris:
        p0 = rotate_point(tri.v0, yaw, pitch)
        p1 = rotate_point(tri.v1, yaw, pitch)
        p2 = rotate_point(tri.v2, yaw, pitch)

        e1 = sub(p1, p0)
        e2 = sub(p2, p0)
        n = normalize(cross(e1, e2))

        center = (
            (p0[0] + p1[0] + p2[0]) / 3.0,
            (p0[1] + p1[1] + p2[1]) / 3.0,
            (p0[2] + p1[2] + p2[2]) / 3.0,
        )
        to_cam = normalize((0.0 - center[0], 0.0 - center[1], cam_dist - center[2]))
        view_dot = dot(n, to_cam)
        if view_dot <= 0.0:
            continue

        ndotl = max(0.0, dot(n, light_dir))
        brightness, color = shade_material(tri.mat, ndotl, view_dot)

        pts_2d = []
        pts_z = []
        valid = True
        for p in (p0, p1, p2):
            dz = cam_dist - p[2]
            if dz <= 0.3:
                valid = False
                break
            sx = half_w + (p[0] / dz) * fov_scale * (rows * 0.5) / char_aspect
            sy = half_h - (p[1] / dz) * fov_scale * (rows * 0.5)
            pts_2d.append((sx, sy))
            pts_z.append(p[2])
        if not valid:
            continue

        (x0, y0), (x1, y1), (x2, y2) = pts_2d
        area = edge_fn(x0, y0, x1, y1, x2, y2)
        if abs(area) < 1e-5:
            continue

        min_x = max(0, int(math.floor(min(x0, x1, x2))))
        max_x = min(cols - 1, int(math.ceil(max(x0, x1, x2))))
        min_y = max(0, int(math.floor(min(y0, y1, y2))))
        max_y = min(rows - 3, int(math.ceil(max(y0, y1, y2))))

        ramp_idx = min(
            len(ASCII_RAMP) - 1, max(0, int(brightness * (len(ASCII_RAMP) - 0.01)))
        )
        ch = ASCII_RAMP[ramp_idx]
        if tri.mat == MAT_HEADLIGHT:
            ch = "#"
        elif tri.mat in (MAT_TAILLIGHT, MAT_AMBER):
            ch = "0"

        for py in range(min_y, max_y + 1):
            cy = py + 0.5
            for px in range(min_x, max_x + 1):
                cx = px + 0.5
                w0 = edge_fn(x1, y1, x2, y2, cx, cy)
                w1 = edge_fn(x2, y2, x0, y0, cx, cy)
                w2 = edge_fn(x0, y0, x1, y1, cx, cy)
                if area > 0:
                    inside = w0 >= 0 and w1 >= 0 and w2 >= 0
                else:
                    inside = w0 <= 0 and w1 <= 0 and w2 <= 0
                if not inside:
                    continue
                b0 = w0 / area
                b1 = w1 / area
                b2 = w2 / area
                depth = b0 * pts_z[0] + b1 * pts_z[1] + b2 * pts_z[2]
                if depth > zbuf[py][px]:
                    zbuf[py][px] = depth
                    cbuf[py][px] = (ch, color, tri.mat)

    # Subtle ground shadow dots under the chassis
    for gx in range(-22, 23, 2):
        for gz in range(-9, 10, 3):
            gp = rotate_point((gx * 0.1, -0.50, gz * 0.1), yaw, pitch)
            dz = cam_dist - gp[2]
            if dz > 0.3:
                sx = int(round(half_w + (gp[0] / dz) * fov_scale * (rows * 0.5) / char_aspect))
                sy = int(round(half_h - (gp[1] / dz) * fov_scale * (rows * 0.5)))
                if 0 <= sx < cols and 0 <= sy < rows - 2 and cbuf[sy][sx] is None:
                    cbuf[sy][sx] = (".", (42, 48, 58), "ground")

    # Emissive glow halo around headlights/taillights/amber markers
    glow_buf = {}
    for py in range(rows - 2):
        for px in range(cols):
            cell = cbuf[py][px]
            if cell and cell[2] in (MAT_TAILLIGHT, MAT_HEADLIGHT, MAT_AMBER):
                _, col, _ = cell
                glow_col = (
                    max(BG_RGB[0], int(col[0] * 0.45)),
                    max(BG_RGB[1], int(col[1] * 0.45)),
                    max(BG_RGB[2], int(col[2] * 0.45)),
                )
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = py + dy, px + dx
                    if 0 <= ny < rows - 2 and 0 <= nx < cols and cbuf[ny][nx] is None:
                        glow_buf[(ny, nx)] = (".", glow_col)

    pad_x = 12
    pad_y = 10
    img_w = cols * cell_w + pad_x * 2
    img_h = rows * cell_h + pad_y * 2
    img = Image.new("RGB", (img_w, img_h), BG_RGB)
    draw = ImageDraw.Draw(img)

    for py in range(rows - 2):
        for px in range(cols):
            cell = cbuf[py][px]
            if cell is not None:
                ch, col, _ = cell
            elif (py, px) in glow_buf:
                ch, col = glow_buf[(py, px)]
            else:
                continue
            draw.text((pad_x + px * cell_w, pad_y + py * cell_h), ch, font=font, fill=col)

    # Bottom telemetry line
    rpm_phase = 0.5 + 0.5 * math.sin(2.0 * math.pi * frame_idx / total_frames)
    bars = int(4 + round(rpm_phase * 8))
    rpm_bar = "=" * bars + "." * (12 - bars)
    hud_y = pad_y + (rows - 1) * cell_h - 2
    hud_left = "TOYOTA CRESTA // JZX100"
    hud_right = f"1JZ [{rpm_bar}]"
    draw.text((pad_x, hud_y), hud_left, font=font, fill=(139, 148, 158))
    right_x = pad_x + (cols - len(hud_right)) * cell_w
    bar_col = (255, 58, 86) if bars >= 10 else (56, 189, 248)
    draw.text((right_x, hud_y), hud_right, font=font, fill=bar_col)

    return img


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


def main():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "assets")
    os.makedirs(out_dir, exist_ok=True)
    gif_path = os.path.abspath(os.path.join(out_dir, "cresta-ascii.gif"))
    preview_path = os.path.abspath(os.path.join(out_dir, "_cresta_preview_grid.png"))

    font = load_mono_font(10)
    bbox = font.getbbox("0")
    cell_w = max(6, bbox[2] - bbox[0] + 1)
    cell_h = 10

    cols, rows = 72, 36
    tris = build_cresta_jzx100()

    total_frames = 60
    frames: List[Image.Image] = []
    start_yaw = -0.62
    pitch = 0.28

    for i in range(total_frames):
        yaw = start_yaw + (2.0 * math.pi * i) / total_frames
        frame = render_ascii_frame(
            tris, yaw, pitch, cols, rows, font, cell_w, cell_h, i, total_frames
        )
        frames.append(frame)

    pal_frames = [
        f.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for f in frames
    ]
    pal_frames[0].save(
        gif_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=55,
        loop=0,
        optimize=True,
    )

    idxs = [0, 14, 29, 44]
    fw, fh = frames[0].size
    sheet = Image.new("RGB", (fw * 2, fh * 2), BG_RGB)
    for k, idx in enumerate(idxs):
        sheet.paste(frames[idx], ((k % 2) * fw, (k // 2) * fh))
    sheet.save(preview_path)

    print(f"Generated {gif_path} ({fw}x{fh}, {total_frames} frames, {os.path.getsize(gif_path)} bytes)")
    print(f"Preview sheet saved to {preview_path}")


if __name__ == "__main__":
    main()
