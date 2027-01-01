"""Build the toolbox card (light & dark): a warm, self-hosted alternative to icon walls.

Outputs ``assets/toolbox-light.svg`` and ``assets/toolbox-dark.svg``.
Icon path data lives in ``toolbox_icons.json`` so the build works offline.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, esc, font_face, screenshot_html

HERE = pathlib.Path(__file__).parent
ICONS = json.loads((HERE / "toolbox_icons.json").read_text(encoding="utf-8"))

ROWS = [
    (
        "语言",
        "LANGUAGES",
        "lang",
        [
            ("Python", "python"),
            ("TypeScript", "typescript"),
            ("JavaScript", "javascript"),
            ("HTML", "html5"),
            ("CSS", "css"),
            ("Astro", "astro"),
        ],
    ),
    (
        "后端与数据",
        "BACKEND & DATA",
        "backend",
        [
            ("FastAPI", "fastapi"),
            ("SQLite", "sqlite"),
            ("scikit-learn", "scikitlearn"),
            ("pandas", "pandas"),
            ("NumPy", "numpy"),
            ("Node.js", "node"),
        ],
    ),
    (
        "工具与方向",
        "TOOLS & FOCUS",
        "tools",
        [
            ("Git", "git"),
            ("GitHub Actions", "actions"),
            ("Vite", "vite"),
            ("Linux", "linux"),
            ("AI Agent", "sparkles"),
            ("Multi-Agent", "network"),
            ("RAG", "book-search"),
            ("LLM", "brain-circuit"),
            ("GLM", "cpu"),
        ],
    ),
]

PAL = {
    "light": dict(
        bg_top="#fbf8f3",
        bg_bottom="#f3eee4",
        border="#1c1a1740",
        dot="#1c1a17",
        dot_op=".08",
        glow="#d9572b",
        glow_op=".09",
        ink_soft="#423c34",
        muted="#756d61",
        line="#1c1a1724",
        accent="#d9572b",
        cats=dict(
            lang=dict(bg="#f9eadf", border="#e7b89f", text="#a63c18", icon="#d9572b"),
            backend=dict(bg="#eef4f0", border="#abc8ba", text="#223f35", icon="#3e7c62"),
            tools=dict(bg="#f9efd9", border="#e2c486", text="#7a5615", icon="#b57c1c"),
        ),
    ),
    "dark": dict(
        bg_top="#1b1a17",
        bg_bottom="#141412",
        border="#efe8da40",
        dot="#efe8da",
        dot_op=".06",
        glow="#e2673c",
        glow_op=".10",
        ink_soft="#d2cabc",
        muted="#9c9383",
        line="#efe8da24",
        accent="#e2673c",
        cats=dict(
            lang=dict(bg="#3a241b", border="#7a4129", text="#f5a37f", icon="#e2673c"),
            backend=dict(bg="#1a2d27", border="#365a4c", text="#a9d6c0", icon="#7fb39a"),
            tools=dict(bg="#322918", border="#6b5527", text="#f3cd83", icon="#e3ad58"),
        ),
    ),
}

MONO = "JetBrains Mono:wght@100..800"
CJK = "Noto Sans SC:wght@100..900"
KICKER = "TOOLBOX"
KICKER_CN = "· 技术栈"
STAMP = "LANGUAGES · BACKEND · DATA · AI · TOOLS"
CHIP_Y = [102, 156, 210]
CHIP_X0 = 250
CHIP_GAP = 9
CHIP_H = 34
ICON_SIZE = 14
ICON_SCALE = ICON_SIZE / 24
FONT_SIZE = 11.5
CHAR_W = FONT_SIZE * 0.62  # JetBrains Mono advance + tracking


def fonts_css() -> str:
    cjk_text = KICKER_CN + "".join(row[0] for row in ROWS)
    mono_text = (
        KICKER + STAMP
        + "".join(row[1] for row in ROWS)
        + "".join(label for row in ROWS for label, _icon in row[3])
    )
    return "\n".join([
        font_face(MONO, mono_text, style="normal"),
        font_face(CJK, cjk_text, style="normal"),
    ])


def chip_width(label: str) -> int:
    # 11 pad + 14 icon + 7 gap + text + 12 pad
    return round(11 + ICON_SIZE + 7 + len(label) * CHAR_W + 12)


def draw_icon(name: str, x: float, y: float, color: str) -> str:
    icon = ICONS[name]
    if icon["kind"] == "fill":
        return (
            f'<path d="{icon["d"]}" fill="{color}" '
            f'transform="translate({x} {y}) scale({ICON_SCALE:.4f})"/>'
        )
    return (
        f'<g transform="translate({x} {y}) scale({ICON_SCALE:.4f})" fill="none" stroke="{color}" '
        f'stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">{icon["inner"]}</g>'
    )


def build(variant: str) -> str:
    c = PAL[variant]
    style = f"""
{fonts_css()}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.kicker{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:12.5px;letter-spacing:.2em;fill:{c['accent']}}}
.kicker-cn{{font-family:'Noto Sans SC',sans-serif;font-weight:700;font-size:15px;letter-spacing:.06em;fill:{c['accent']}}}
.stamp{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:10.5px;letter-spacing:.16em;fill:{c['muted']}}}
.cat-cn{{font-family:'Noto Sans SC',sans-serif;font-weight:700;font-size:14.5px;letter-spacing:.04em;fill:{c['ink_soft']}}}
.cat-en{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:9px;letter-spacing:.13em;fill:{c['muted']}}}
.chip{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:{FONT_SIZE}px;letter-spacing:.02em}}
"""

    parts: list[str] = []
    parts.append(f'<circle cx="65" cy="51" r="4.5" fill="{c["accent"]}"/>')
    parts.append(
        f'<text x="80" y="56" class="kicker">{esc(KICKER)}<tspan class="kicker-cn" dx="9">{esc(KICKER_CN)}</tspan></text>'
    )
    parts.append(f'<text x="1136" y="56" class="stamp" text-anchor="end">{esc(STAMP)}</text>')
    parts.append(f'<line x1="60" y1="77" x2="1140" y2="77" stroke="{c["line"]}" stroke-width="1.2"/>')

    for (cn, en, cat, items), y in zip(ROWS, CHIP_Y):
        cp = c["cats"][cat]
        parts.append(f'<text x="60" y="{y + 14}" class="cat-cn">{esc(cn)}</text>')
        parts.append(f'<text x="60" y="{y + 31}" class="cat-en">{esc(en)}</text>')
        x = CHIP_X0
        for label, icon in items:
            w = chip_width(label)
            parts.append(f'<g transform="translate({x} {y})">')
            parts.append(
                f'<rect x="0" y="0" width="{w}" height="{CHIP_H}" rx="17" fill="{cp["bg"]}" '
                f'stroke="{cp["border"]}" stroke-width="1.2"/>'
            )
            parts.append(draw_icon(icon, 11, (CHIP_H - ICON_SIZE) / 2, cp["icon"]))
            parts.append(f'<text x="32" y="21.4" class="chip" fill="{cp["text"]}">{esc(label)}</text>')
            parts.append("</g>")
            x += w + CHIP_GAP
        if x - CHIP_GAP > 1140:
            raise SystemExit(f"row {en!r} overflows the card: ends at {x - CHIP_GAP}")

    body = "\n".join(parts)
    aria = (
        "技术栈：Python、TypeScript、JavaScript、HTML、CSS、Astro；"
        "FastAPI、SQLite、scikit-learn、pandas、NumPy、Node.js；"
        "Git、GitHub Actions、Vite、Linux、AI Agent、Multi-Agent、RAG、LLM、GLM。"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 268" width="1200" height="268" role="img" aria-label="{esc(aria)}">
<title>TOOLBOX · CandiceLuo</title>
<defs>
  <style><![CDATA[{style}]]></style>
  <linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="{c['bg_top']}"/>
    <stop offset="1" stop-color="{c['bg_bottom']}"/>
  </linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="11" cy="11" r="1.05" fill="{c['dot']}" fill-opacity="{c['dot_op']}"/>
  </pattern>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/>
    <stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="card"><rect x="0" y="0" width="1200" height="268" rx="28"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect x="0" y="0" width="1200" height="268" fill="url(#bg)"/>
  <rect x="0" y="0" width="1200" height="268" fill="url(#dots)"/>
  <ellipse cx="150" cy="10" rx="460" ry="280" fill="url(#glow)"/>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="266.5" rx="27.25" fill="none" stroke="{c['border']}" stroke-width="1.5"/>
{body}
</svg>
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    out = {}
    for variant in ("light", "dark"):
        svg = build(variant)
        path = ASSETS / f"toolbox-{variant}.svg"
        path.write_text(svg, encoding="utf-8", newline="\n")
        out[variant] = path
        print(path.name, len(svg.encode("utf-8")), "bytes")

    prev = ROOT / "preview"
    h = 20 * 2 + round(868 * 268 / 1200)
    for variant, page_bg in (("light", "#ffffff"), ("dark", "#0d1117")):
        screenshot_html(
            f"""<!doctype html><html><body style="margin:0;background:{page_bg};padding:20px;width:868px;box-sizing:border-box">
<img src="{out[variant].resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
            prev / f"toolbox-{variant}.png",
            868,
            h,
            2,
        )


if __name__ == "__main__":
    main()
