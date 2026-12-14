"""
Generate a self-hosted animated SMIL SVG typing banner (assets/typing.svg)
so GitHub README never depends on external third-party typing-svg uptime.
"""

import os


def build_typing_svg() -> str:
    width = 680
    height = 42
    lines = [
        ("1C Developer  •  BSA  •  Python & SQL", "#38bdf8"),
        ("Exploring Backend, Frontend, DevOps & ML", "#e6edf3"),
        ("JZX100 Cresta Mindset — Clean Logic & Boost", "#ffa62b"),
    ]

    # Each line gets an equal slice of total_dur
    total_dur = 12.0  # seconds for all 3 lines
    slice_dur = total_dur / len(lines)

    char_w = 10.8  # approximate width per char at 18px bold monospace
    elements = []

    for idx, (text, color) in enumerate(lines):
        t_start = idx * slice_dur
        # Within slice: type in (0..0.45), hold (0.45..0.78), erase (0.78..0.95), gap (0.95..1.0)
        n = len(text)
        text_w = n * char_w
        start_x = (width - text_w) / 2.0

        # Build discrete keyTimes and values for clip rect width & cursor X
        key_times = [0.0]
        clip_vals = [0.0]
        cursor_vals = [start_x]
        vis_times = [0.0]
        vis_vals = ["hidden"]

        slice_start_frac = t_start / total_dur
        slice_end_frac = (t_start + slice_dur) / total_dur

        if slice_start_frac > 0.0:
            key_times.append(max(0.0001, slice_start_frac - 0.0001))
            clip_vals.append(0.0)
            cursor_vals.append(start_x)
            vis_times.append(max(0.0001, slice_start_frac - 0.0001))
            vis_vals.append("hidden")

        # Line becomes visible
        vis_times.append(slice_start_frac)
        vis_vals.append("visible")

        # Type forward character by character
        type_span = (slice_dur * 0.42) / total_dur
        for step in range(n + 1):
            kt = slice_start_frac + (step / n) * type_span
            w = step * char_w
            key_times.append(round(kt, 5))
            clip_vals.append(round(w, 2))
            cursor_vals.append(round(start_x + w + 2, 2))

        # Hold typed line
        hold_end = slice_start_frac + (slice_dur * 0.78) / total_dur
        key_times.append(round(hold_end, 5))
        clip_vals.append(round(text_w, 2))
        cursor_vals.append(round(start_x + text_w + 2, 2))

        # Erase backward
        erase_span = (slice_dur * 0.16) / total_dur
        for step in range(n - 1, -1, -1):
            kt = hold_end + ((n - step) / n) * erase_span
            w = step * char_w
            key_times.append(round(kt, 5))
            clip_vals.append(round(w, 2))
            cursor_vals.append(round(start_x + w + 2, 2))

        # Hide before next line
        if slice_end_frac < 1.0:
            vis_times.append(round(slice_end_frac - 0.0001, 5))
            vis_vals.append("hidden")
            key_times.append(1.0)
            clip_vals.append(0.0)
            cursor_vals.append(start_x)
            vis_times.append(1.0)
            vis_vals.append("hidden")
        else:
            key_times.append(1.0)
            clip_vals.append(0.0)
            cursor_vals.append(start_x)
            vis_times.append(1.0)
            vis_vals.append("hidden")

        kt_str = ";".join(str(x) for x in key_times)
        cw_str = ";".join(str(x) for x in clip_vals)
        cx_str = ";".join(str(x) for x in cursor_vals)
        vt_str = ";".join(str(x) for x in vis_times)
        vv_str = ";".join(vis_vals)

        escaped = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        elements.append(
            f"""  <defs>
    <clipPath id="clip-{idx}">
      <rect x="{start_x:.2f}" y="4" width="0" height="{height - 8}">
        <animate attributeName="width" calcMode="discrete" dur="{total_dur}s" repeatCount="indefinite"
                 keyTimes="{kt_str}" values="{cw_str}" />
      </rect>
    </clipPath>
  </defs>
  <g visibility="hidden">
    <animate attributeName="visibility" calcMode="discrete" dur="{total_dur}s" repeatCount="indefinite"
             keyTimes="{vt_str}" values="{vv_str}" />
    <text x="{start_x:.2f}" y="27" fill="{color}" clip-path="url(#clip-{idx})"
          font-family="'JetBrains Mono', 'Fira Code', 'Consolas', monospace"
          font-size="18" font-weight="600" letter-spacing="0.2">{escaped}</text>
    <rect x="{start_x:.2f}" y="11" width="2.5" height="20" fill="{color}">
      <animate attributeName="x" calcMode="discrete" dur="{total_dur}s" repeatCount="indefinite"
               keyTimes="{kt_str}" values="{cx_str}" />
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.49;0.5;1"
               dur="0.7s" repeatCount="indefinite" />
    </rect>
  </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <rect width="{width}" height="{height}" fill="transparent" />
{chr(10).join(elements)}
</svg>
"""
    return svg


def main():
    out_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "assets", "typing.svg")
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(build_typing_svg())
    print(f"Generated {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == "__main__":
    main()
