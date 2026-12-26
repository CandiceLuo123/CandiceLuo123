"""Build the NOW strip (light & dark) for the GitHub profile."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, font_face, screenshot_html

PAL = {
    "light": dict(
        bg="#faf7f1",
        border="#1c1a1729",
        dot="#1c1a17",
        ink="#1c1a17",
        ink_soft="#423c34",
        muted="#756d61",
        faint="#a1988a",
        line="#1c1a1726",
        accent="#d9572b",
        cols=[
            ("#f7e2d7", "#c24a22"),
            ("#f6ead4", "#b2761f"),
            ("#e2ece6", "#2c5a49"),
        ],
    ),
    "dark": dict(
        bg="#1b1a17",
        border="#efe8da26",
        dot="#efe8da",
        ink="#efe8da",
        ink_soft="#d2cabc",
        muted="#9c9383",
        faint="#6f685d",
        line="#efe8da24",
        accent="#e2673c",
        cols=[
            ("#2b211b", "#e8845e"),
            ("#2a251b", "#e3ad58"),
            ("#1e2b25", "#7fb39a"),
        ],
    ),
}

NOTO_700 = "正在做学读把这个博客慢慢写满如何想法成产品《设计中的设计》"
NOTO_500 = "有余个人志想法产品原研哉"
MONO = "DOING LEARNING READING · 0123456789"

ITEMS = [
    ("正在做", "DOING", "把这个博客慢慢写满", "有余 · 个人志", "pen"),
    ("正在学", "LEARNING", "如何把想法做成产品", "想法 → 产品", "spark"),
    ("正在读", "READING", "《设计中的设计》", "原研哉", "book"),
]


def fonts_css():
    return "\n".join(
        [
            font_face("JetBrains Mono:wght@100..800", MONO, style="normal"),
            font_face("Noto Serif SC:wght@700", NOTO_700, style="normal"),
            font_face("Noto Serif SC:wght@500", NOTO_500, style="normal"),
        ]
    )


def icon(kind: str, color: str) -> str:
    stroke = f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "pen":
        return f"""<g {stroke}>
  <path d="M-9 9 L-6.2 1.2 L4.6 -9.6 L9.6 -4.6 L-1.2 6.2 Z"/>
  <path d="M2.2 -7 L7.4 -1.8"/>
  <path d="M-6.2 1.2 L-1.2 6.2"/>
</g>"""
    if kind == "spark":
        return f"""<g {stroke}>
  <path d="M0 -11 Q1.8 -1.8 11 0 Q1.8 1.8 0 11 Q-1.8 1.8 -11 0 Q-1.8 -1.8 0 -11 Z"/>
  <path d="M7.5 -8.5 L7.5 -5.5 M6 -7 L9 -7" stroke-width="1.5"/>
</g>"""
    # book
    return f"""<g {stroke}>
  <path d="M0 -7.5 C-4 -10.5 -8.5 -10.5 -11.5 -8.5 L-11.5 7.5 C-8.5 5.5 -4 5.5 0 8 C4 5.5 8.5 5.5 11.5 7.5 L11.5 -8.5 C8.5 -10.5 4 -10.5 0 -7.5 Z"/>
  <path d="M0 -7.5 L0 8"/>
  <path d="M-8 -4.5 C-5.8 -5.5 -3.5 -5.4 -1.8 -4.4 M-8 -0.5 C-5.8 -1.5 -3.5 -1.4 -1.8 -0.4 M1.8 -4.4 C3.5 -5.4 5.8 -5.5 8 -4.5 M1.8 -0.4 C3.5 -1.4 5.8 -1.5 8 -0.5" stroke-width="1.4"/>
</g>"""


def build(variant: str) -> str:
    c = PAL[variant]
    style = f"""
{fonts_css()}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.serif{{font-family:'Noto Serif SC',serif}}
.label-en{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:9.6px;letter-spacing:.2em;fill:{c['muted']}}}
.label-cn{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:15px;letter-spacing:.06em;fill:{c['ink_soft']}}}
.value{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:26px;letter-spacing:.02em;fill:{c['ink']}}}
.sub{{font-family:'Noto Serif SC',serif;font-weight:500;font-size:13px;letter-spacing:.08em;fill:{c['muted']}}}
"""

    cols = []
    for i, ((cn, en, value, sub, kind), (circle, fg)) in enumerate(zip(ITEMS, c["cols"])):
        x0 = i * 400
        if i > 0:
            cols.append(
                f'<line x1="{x0}" y1="34" x2="{x0}" y2="156" stroke="{c["line"]}" stroke-width="1.3" stroke-dasharray="2 5" stroke-linecap="round"/>'
            )
        tx = x0 + 104
        cols.append(
            f"""
<g>
  <circle cx="{x0 + 82}" cy="64" r="22" fill="{circle}"/>
  <g transform="translate({x0 + 82} 64)">{icon(kind, fg)}</g>
  <text x="{tx}" y="66" class="label-cn">{cn}<tspan class="label-en" dx="10">/ {en}</tspan></text>
  <text x="{x0 + 56}" y="128" class="value">{value}</text>
  <line x1="{x0 + 56}" y1="152.5" x2="{x0 + 74}" y2="152.5" stroke="{c['accent']}" stroke-width="1.5" stroke-linecap="round"/>
  <text x="{x0 + 82}" y="157" class="sub">{sub}</text>
</g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 190" width="1200" height="190" role="img" aria-label="此刻：正在做——把有余慢慢写满；正在学——如何把想法做成产品；正在读——《设计中的设计》。">
<title>此刻 · NOW</title>
<defs>
  <style><![CDATA[{style}]]></style>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="11" cy="11" r="1.05" fill="{c['dot']}" fill-opacity="{'.09' if variant == 'light' else '.07'}"/>
  </pattern>
  <clipPath id="clip"><rect x="0" y="0" width="1200" height="190" rx="26"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect x="0" y="0" width="1200" height="190" fill="{c['bg']}"/>
  <rect x="0" y="0" width="1200" height="190" fill="url(#dots)"/>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="188.5" rx="25.25" fill="none" stroke="{c['border']}" stroke-width="1.5"/>
{''.join(cols)}
</svg>
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    previews = ROOT / "preview"
    for variant, page_bg in (("light", "#ffffff"), ("dark", "#0d1117")):
        path = ASSETS / f"now-{variant}.svg"
        svg = build(variant)
        path.write_text(svg, encoding="utf-8")
        print(path.name, len(svg.encode("utf-8")), "bytes")
        screenshot_html(
            f"""<!doctype html><html><body style="margin:0;background:{page_bg};padding:24px;width:944px;box-sizing:border-box">
<img src="{path.resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
            previews / f"now-{variant}.png",
            944,
            48 + 150,
            2,
        )


if __name__ == "__main__":
    main()
