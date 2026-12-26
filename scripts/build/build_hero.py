"""Build the hero banner (light & dark) for the GitHub profile."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, esc, font_face, preview_svg, screenshot_html

PAL = {
    "light": dict(
        paper="#f3eee4",
        paper_deep="#e8e0d1",
        surface="#fbf8f3",
        ink="#1c1a17",
        ink_soft="#423c34",
        muted="#756d61",
        faint="#a1988a",
        line="#1c1a1724",
        line_strong="#1c1a1740",
        accent="#d9572b",
        accent_deep="#b9421d",
        accent_soft="#f3d2c3",
        dot="#1c1a17",
        dot_op=".11",
        card_shadow="#1c1a17",
        card_shadow_op=".22",
        badge="#dc5a2d",
        badge_text="#fff8ef",
    ),
    "dark": dict(
        paper="#141412",
        paper_deep="#22201c",
        surface="#1b1a17",
        ink="#efe8da",
        ink_soft="#d2cabc",
        muted="#9c9383",
        faint="#6f685d",
        line="#efe8da26",
        line_strong="#efe8da47",
        accent="#e2673c",
        accent_deep="#f08a5d",
        accent_soft="#5a2f21",
        dot="#efe8da",
        dot_op=".085",
        card_shadow="#000000",
        card_shadow_op=".55",
        badge="#dc5a2d",
        badge_text="#fff8ef",
    ),
}

NOTO_700 = "有余在代码与生活之间，留一点。个人志慢慢来，比较快"
NOTO_500 = "个人志一本关于设计、代码与日常慢慢来比较快"
MONO = "YOUYU JOURNAL · PERSONAL PROFILE — VOL. 01 HELLO, I'M KEEP GOING, GROWING SINCE 2026 KEEP 0123456789"
FR_NAME = "Ranluo"
FR_ITALIC = "leave a little room."


def fonts_css():
    parts = [
        font_face("Fraunces:ital,opsz,wght@0,9..144,300..900", FR_NAME, style="normal"),
        font_face("Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900", FR_ITALIC, style="italic"),
        font_face("JetBrains Mono:wght@100..800", MONO, style="normal"),
        font_face("Noto Serif SC:wght@700", NOTO_700, style="normal"),
        font_face("Noto Serif SC:wght@500", NOTO_500, style="normal"),
    ]
    return "\n".join(parts)


def sparkle(x, y, s, fill, cls="spark", delay=""):
    # NOTE: the CSS animation sets `transform` on the path (scale), which would override a
    # `transform` attribute on the same element and render the spark at the SVG origin.
    # Keep the translate on a wrapper <g> instead.
    return (
        f'<g transform="translate({x} {y})"><path class="{cls}" {delay} '
        f'd="M0 -{s} Q{s*0.18} -{s*0.18} {s} 0 Q{s*0.18} {s*0.18} 0 {s} '
        f'Q-{s*0.18} {s*0.18} -{s} 0 Q-{s*0.18} -{s*0.18} 0 -{s} Z" fill="{fill}"/></g>'
    )


def build(variant: str) -> str:
    c = PAL[variant]
    css_fonts = fonts_css()
    accent = c["accent"]
    badge_circle = 812, 104, 45  # cx, cy, r

    caret_x = 104 + 24 * 9.0  # approximate; tuned visually

    style = f"""
{css_fonts}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.serif{{font-family:'Noto Serif SC',serif}}
.fr{{font-family:'Fraunces',Georgia,'Times New Roman',serif}}
.name{{font-family:'Fraunces',Georgia,'Times New Roman',serif;font-weight:560;font-size:132px;letter-spacing:-.025em;fill:{c['ink']}}}
.kicker{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:12px;letter-spacing:.24em;fill:{accent}}}
.tiny{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:11px;letter-spacing:.2em;fill:{c['muted']}}}
.headline{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:34px;letter-spacing:.025em;fill:{c['ink']}}}
.tagline{{font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:480;font-size:31px;letter-spacing:.005em;fill:{c['accent_deep']}}}
.bio{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:11px;letter-spacing:.2em;fill:{c['ink_soft']}}}
.caption{{font-family:'Noto Serif SC',serif;font-weight:500;font-size:14px;letter-spacing:.09em;fill:{c['ink_soft']}}}
.badge-s{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:8.6px;letter-spacing:.18em;fill:{c['badge_text']}}}
.badge-cn{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:18px;letter-spacing:.06em;fill:{c['badge_text']}}}
.badge-xs{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:6.4px;letter-spacing:.14em;fill:{c['badge_text']}}}
.art-cap{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:14.5px;letter-spacing:.32em;fill:#f6f0e3}}
.art-yu{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:68px;fill:#f6f0e3}}
.caret{{animation:blink 1.15s steps(1) infinite;fill:{accent}}}
.sun-wrap{{animation:float 9s ease-in-out infinite}}
.birds{{animation:drift 13s ease-in-out infinite}}
.glow{{animation:breathe 8s ease-in-out infinite}}
.badge-ring{{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}}
.spark{{transform-box:fill-box;transform-origin:center;animation:twinkle 4.2s ease-in-out infinite}}
.spark.s2{{animation-delay:1.4s}} .spark.s3{{animation-delay:2.6s}}
@keyframes blink{{0%,46%{{opacity:1}}50%,96%{{opacity:0}}100%{{opacity:1}}}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate(9px,-4px)}}}}
@keyframes breathe{{0%,100%{{opacity:.72}}50%{{opacity:1}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes twinkle{{0%,100%{{opacity:.3;transform:scale(.82)}}50%{{opacity:1;transform:scale(1)}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none !important}}}}
"""

    badge_cx, badge_cy, badge_r = badge_circle
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-label="Ranluo — 在代码与生活之间，留一点有余。">
<title>Ranluo · 有余 YOUYU</title>
<defs>
  <style><![CDATA[{style}]]></style>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="11" cy="11" r="1.05" fill="{c['dot']}" fill-opacity="{c['dot_op']}"/>
  </pattern>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="{accent}" stop-opacity=".2"/>
    <stop offset="1" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#f6b45c" stop-opacity=".62"/>
    <stop offset="1" stop-color="#f6b45c" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="sun" x1="0.1" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="#f9c673"/>
    <stop offset=".5" stop-color="#ef8d40"/>
    <stop offset="1" stop-color="#dd5126"/>
  </linearGradient>
  <linearGradient id="artSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f8eedb"/>
    <stop offset="1" stop-color="#f0dfc2"/>
  </linearGradient>
  <filter id="cardShadow" x="-25%" y="-25%" width="150%" height="160%">
    <feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="{c['card_shadow']}" flood-opacity="{c['card_shadow_op']}"/>
  </filter>
  <clipPath id="artClip"><rect x="14" y="14" width="312" height="252" rx="12"/></clipPath>
  <clipPath id="cardClip"><rect x="0" y="0" width="1200" height="480" rx="30"/></clipPath>
</defs>

<g clip-path="url(#cardClip)">
  <rect x="0" y="0" width="1200" height="480" fill="{c['paper']}"/>
  <rect x="0" y="0" width="1200" height="480" fill="url(#dots)"/>
  <ellipse class="glow" cx="1010" cy="70" rx="420" ry="320" fill="url(#glow)"/>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="478.5" rx="29.25" fill="none" stroke="{c['line_strong']}" stroke-width="1.5"/>

<!-- masthead -->
<circle cx="65" cy="51" r="4.5" fill="{accent}"/>
<text x="80" y="56" class="kicker">YOUYU JOURNAL<tspan fill="{c['faint']}" font-weight="500"> · </tspan><tspan class="serif" font-size="14" letter-spacing=".08em">个人志</tspan></text>
<text x="1136" y="56" class="tiny" text-anchor="end">PERSONAL PROFILE — VOL. 01</text>
<line x1="64" y1="77" x2="1136" y2="77" stroke="{c['line']}" stroke-width="1.2"/>

<!-- left column -->
<line x1="64" y1="136" x2="92" y2="136" stroke="{accent}" stroke-width="1.6"/>
<text x="103" y="140.5" class="kicker">HELLO, I'M</text>
<text x="58" y="274" class="name">Ranluo</text>

<!-- seal -->
<g transform="translate(486 190) rotate(-6)">
  <rect x="0" y="0" width="60" height="60" rx="13" fill="{c['badge']}"/>
  <rect x="6" y="6" width="48" height="48" rx="8" fill="none" stroke="{c['badge_text']}" stroke-opacity=".62" stroke-width="1.1" stroke-dasharray="3 3.4"/>
  <text x="30" y="42.5" text-anchor="middle" class="serif" font-weight="700" font-size="34" fill="{c['badge_text']}">余</text>
</g>

<text x="64" y="340" class="headline">在代码与生活之间，留一点<tspan fill="{accent}">有余</tspan>。</text>
<text x="64" y="391" class="tagline">leave a little room.</text>

<line x1="64" y1="426" x2="88" y2="426" stroke="{accent}" stroke-width="1.6"/>
<text x="101" y="430.5" class="bio">KEEP GOING, KEEP GROWING</text>
<rect class="caret" x="{caret_x}" y="420" width="7" height="12" rx="1"/>

<!-- sparkles in the quiet gap -->
{sparkle(710, 148, 9, "#dfa64a", "spark", 'style="animation-delay:.4s"')}
{sparkle(672, 398, 7, accent, "spark s2")}
{sparkle(748, 344, 5, c["faint"], "spark s3")}

<!-- postcard -->
<g transform="translate(812 86) rotate(-2.6 170 168)">
  <rect x="0" y="0" width="340" height="336" rx="20" fill="#fbf8f3" filter="url(#cardShadow)"/>
  <rect x="0.6" y="0.6" width="338.8" height="334.8" rx="19.4" fill="#fbf8f3" stroke="#1c1a17" stroke-opacity=".14" stroke-width="1.2"/>
  <g clip-path="url(#artClip)">
    <rect x="14" y="14" width="312" height="252" fill="url(#artSky)"/>
    <circle cx="238" cy="140" r="120" fill="none" stroke="#1c1a17" stroke-opacity=".24" stroke-width="1.4" stroke-dasharray="2 6.5" stroke-linecap="round"/>
    <g class="sun-wrap">
      <circle cx="246" cy="134" r="148" fill="url(#sunGlow)"/>
      <circle cx="246" cy="134" r="94" fill="url(#sun)"/>
    </g>
    <g class="birds" fill="none" stroke="#3b352d" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" opacity=".82">
      <path d="M92 96 q6 -7 12 0 q6 -7 12 0"/>
      <path d="M128 78 q5 -6 10 0 q5 -6 10 0"/>
      <path d="M158 66 q4.5 -5 9 0 q4.5 -5 9 0"/>
    </g>
    <!-- pine hills -->
    <path d="M14 214 C 72 182, 138 206, 196 202 C 250 198, 288 184, 326 192 L326 266 L14 266 Z" fill="#2f5d4b"/>
    <path d="M14 240 C 78 216, 162 228, 224 224 C 266 221, 302 212, 326 218 L326 266 L14 266 Z" fill="#1c3b30"/>
    <text x="170" y="227" text-anchor="middle" class="art-yu">余</text>
    <text x="172" y="253" text-anchor="middle" class="art-cap">慢慢来，比较快</text>
  </g>
  <!-- curl / caption -->
  <text x="170" y="316" text-anchor="middle" class="caption">一本关于设计、代码与日常的个人志</text>
  <circle cx="316" cy="311" r="3.4" fill="{accent}"/>
</g>

<!-- round sticker badge -->
<g transform="translate({badge_cx} {badge_cy}) rotate(-7)">
  <circle cx="0" cy="0" r="{badge_r}" fill="{c['badge']}"/>
  <circle class="badge-ring" cx="0" cy="0" r="{badge_r - 8.5}" fill="none" stroke="{c['badge_text']}" stroke-opacity=".72" stroke-width="1.15" stroke-dasharray="2.4 4.4" stroke-linecap="round"/>
  <text x="0" y="-9" text-anchor="middle" class="badge-s">KEEP</text>
  <text x="0" y="10.5" text-anchor="middle" class="badge-cn">好奇</text>
  <text x="0" y="23" text-anchor="middle" class="badge-xs">SINCE 2026</text>
</g>
</svg>
"""
    return svg


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    out = {}
    for variant in ("light", "dark"):
        svg = build(variant)
        path = ASSETS / f"hero-{variant}.svg"
        path.write_text(svg, encoding="utf-8")
        out[variant] = path
        print(path.name, len(svg.encode("utf-8")), "bytes")

    # preview on GitHub-ish backgrounds
    prev = ROOT / "preview"
    screenshot_html(
        f"""<!doctype html><html><body style="margin:0;background:#ffffff;padding:24px;width:944px;box-sizing:border-box">
<img src="{out['light'].resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
        prev / "hero-light.png",
        944,
        24 * 2 + 420,
        2,
    )
    screenshot_html(
        f"""<!doctype html><html><body style="margin:0;background:#0d1117;padding:24px;width:944px;box-sizing:border-box">
<img src="{out['dark'].resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
        prev / "hero-dark.png",
        944,
        24 * 2 + 420,
        2,
    )


if __name__ == "__main__":
    main()
