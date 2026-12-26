"""Build the profile banner (light & dark): name, role, stack chips and a small terminal."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, esc, font_face, screenshot_html

PAL = {
    "light": dict(
        bg_top="#ffffff",
        bg_bottom="#f1f5f9",
        border="#e2e8f0",
        dot="#0f172a",
        dot_op=".07",
        glow="#2563eb",
        glow_op=".10",
        ink="#0f172a",
        body="#475569",
        muted="#64748b",
        accent="#2563eb",
        accent2="#d97706",
        term_bg="#0f172a",
        term_border="#1e293b",
        term_bar="#111c34",
        term_text="#e2e8f0",
        term_muted="#94a3b8",
        term_prompt="#60a5fa",
        term_key="#fbbf24",
        term_ok="#34d399",
        chips=[
            ("Python", "#eff6ff", "#bfdbfe", "#1d4ed8"),
            ("TypeScript", "#eff6ff", "#bfdbfe", "#1d4ed8"),
            ("FastAPI", "#f0fdfa", "#99f6e4", "#0f766e"),
            ("Astro", "#fffbeb", "#fde68a", "#b45309"),
            ("AI Agent", "#fffbeb", "#fde68a", "#b45309"),
        ],
    ),
    "dark": dict(
        bg_top="#0f172a",
        bg_bottom="#0b1220",
        border="#1e293b",
        dot="#e2e8f0",
        dot_op=".05",
        glow="#3b82f6",
        glow_op=".16",
        ink="#f1f5f9",
        body="#cbd5e1",
        muted="#94a3b8",
        accent="#60a5fa",
        accent2="#fbbf24",
        term_bg="#020617",
        term_border="#1e293b",
        term_bar="#0b1526",
        term_text="#e2e8f0",
        term_muted="#94a3b8",
        term_prompt="#60a5fa",
        term_key="#fbbf24",
        term_ok="#34d399",
        chips=[
            ("Python", "#172554", "#1e40af", "#93c5fd"),
            ("TypeScript", "#172554", "#1e40af", "#93c5fd"),
            ("FastAPI", "#042f2e", "#115e59", "#5eead4"),
            ("Astro", "#451a03", "#78350f", "#fcd34d"),
            ("AI Agent", "#451a03", "#78350f", "#fcd34d"),
        ],
    ),
}

NAME = "Chen Ranluo"
KICKER = "STATISTICS UNDERGRADUATE · SHANTOU UNIVERSITY"
TAGLINE_A = "Building "
TAGLINE_B = "AI agents"
TAGLINE_C = " & "
TAGLINE_D = "backend systems"
TAGLINE_E = "."
HANDLE = "github.com/CandiceLuo123"
TERM_TITLE = "ranluo@github: ~"
TERM_LINES = [
    ("prompt", "whoami"),
    ("out", "statistics undergrad · builder"),
    ("prompt", "cat focus.txt"),
    ("key", "ai-agents · backend · data"),
    ("prompt", "echo $MOTTO"),
    ("out", "Keep going, keep growing."),
]

DISP = "Space Grotesk:wght@300..700"
MONO = "JetBrains Mono:wght@100..800"


def fonts_css() -> str:
    disp_text = NAME + KICKER + TAGLINE_A + TAGLINE_B + TAGLINE_C + TAGLINE_D + TAGLINE_E + HANDLE
    mono_text = (
        KICKER + HANDLE + TERM_TITLE
        + "".join(t for _k, t in TERM_LINES)
        + "".join(name for name, *_ in PAL["light"]["chips"])
        + "$"
    )
    return "\n".join([
        font_face(DISP, disp_text, style="normal"),
        font_face(MONO, mono_text, style="normal"),
    ])


def chip(x: int, y: int, label: str, bg: str, border: str, fg: str) -> str:
    w = round(len(label) * 9.4 + 30)
    return (
        f'<g transform="translate({x} {y})">'
        f'<rect x="0" y="0" width="{w}" height="32" rx="16" fill="{bg}" stroke="{border}" stroke-width="1.2"/>'
        f'<text x="{w / 2:.1f}" y="21.3" text-anchor="middle" class="chip" fill="{fg}">{esc(label)}</text>'
        f"</g>"
    ), w


def terminal(c: dict, x: int, y: int, w: int, h: int) -> str:
    parts = [
        f'<g transform="translate({x} {y})">',
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="14" fill="{c["term_bg"]}" stroke="{c["term_border"]}" stroke-width="1.4"/>',
        f'<path d="M0 14 A14 14 0 0 1 14 0 H{w - 14} A14 14 0 0 1 {w} 14 V38 H0 Z" fill="{c["term_bar"]}"/>',
        f'<line x1="0" y1="38" x2="{w}" y2="38" stroke="{c["term_border"]}" stroke-width="1.2"/>',
        f'<circle cx="22" cy="19" r="5" fill="#f87171"/>',
        f'<circle cx="40" cy="19" r="5" fill="#fbbf24"/>',
        f'<circle cx="58" cy="19" r="5" fill="#34d399"/>',
        f'<text x="{w / 2 + 8:.1f}" y="23.4" text-anchor="middle" class="term-title" fill="{c["term_muted"]}">{esc(TERM_TITLE)}</text>',
    ]
    lx, ly, lh = 26, 70, 26
    for i, (kind, text) in enumerate(TERM_LINES):
        y0 = ly + i * lh
        if kind == "prompt":
            parts.append(f'<text x="{lx}" y="{y0}" class="term"><tspan fill="{c["term_prompt"]}">$</tspan><tspan fill="{c["term_text"]}" dx="9">{esc(text)}</tspan></text>')
        elif kind == "key":
            parts.append(f'<text x="{lx}" y="{y0}" class="term" fill="{c["term_key"]}">{esc(text)}</text>')
        else:
            parts.append(f'<text x="{lx}" y="{y0}" class="term" fill="{c["term_muted"]}">{esc(text)}</text>')
    # blinking caret after the last line
    last = TERM_LINES[-1][1]
    caret_x = lx + round(len(last) * 9.32) + 7
    parts.append(f'<rect class="caret" x="{caret_x}" y="{ly + (len(TERM_LINES) - 1) * lh - 14}" width="8" height="18" rx="1.5" fill="{c["term_ok"]}"/>')
    parts.append("</g>")
    return "\n".join(parts)


def build(variant: str) -> str:
    c = PAL[variant]
    style = f"""
{fonts_css()}
.disp{{font-family:'Space Grotesk','Segoe UI',system-ui,sans-serif}}
.mono{{font-family:'JetBrains Mono',ui-monospace,Consolas,monospace}}
.name{{font-family:'Space Grotesk','Segoe UI',system-ui,sans-serif;font-weight:700;font-size:80px;letter-spacing:-.03em;fill:{c['ink']}}}
.kicker{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:13px;letter-spacing:.18em;fill:{c['accent']}}}
.tagline{{font-family:'Space Grotesk','Segoe UI',system-ui,sans-serif;font-weight:500;font-size:25px;letter-spacing:-.005em;fill:{c['body']}}}
.chip{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:14px;letter-spacing:.01em}}
.handle{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:12.5px;letter-spacing:.04em;fill:{c['muted']}}}
.term-title{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:12px;letter-spacing:.03em}}
.term{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:15.5px}}
.caret{{animation:blink 1.15s steps(1) infinite}}
@keyframes blink{{0%,46%{{opacity:1}}50%,96%{{opacity:0}}100%{{opacity:1}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none !important}}}}
"""

    chips = []
    cx, cy = 64, 244
    for label, bg, border, fg in c["chips"]:
        svg_chip, w = chip(cx, cy, label, bg, border, fg)
        chips.append(svg_chip)
        cx += w + 10

    term = terminal(c, 722, 44, 414, 212)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-label="Chen Ranluo — Statistics undergraduate at Shantou University, building AI agents and backend systems.">
<title>Chen Ranluo · Statistics Undergraduate · AI Agents &amp; Backend</title>
<defs>
  <style><![CDATA[{style}]]></style>
  <linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="{c['bg_top']}"/>
    <stop offset="1" stop-color="{c['bg_bottom']}"/>
  </linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="11" cy="11" r="1.1" fill="{c['dot']}" fill-opacity="{c['dot_op']}"/>
  </pattern>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/>
    <stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/>
  </radialGradient>
  <filter id="termShadow" x="-15%" y="-15%" width="130%" height="150%">
    <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#020617" flood-opacity=".22"/>
  </filter>
  <clipPath id="card"><rect x="0" y="0" width="1200" height="300" rx="28"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect x="0" y="0" width="1200" height="300" fill="url(#bg)"/>
  <rect x="0" y="0" width="1200" height="300" fill="url(#dots)"/>
  <ellipse cx="1090" cy="10" rx="420" ry="260" fill="url(#glow)"/>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="298.5" rx="27.25" fill="none" stroke="{c['border']}" stroke-width="1.5"/>

<!-- left: identity -->
<circle cx="70" cy="77" r="4.5" fill="{c['accent']}"/>
<text x="85" y="81.5" class="kicker">{esc(KICKER)}</text>
<text x="61" y="166" class="name">{esc(NAME)}</text>
<text x="64" y="212" class="tagline">{esc(TAGLINE_A)}<tspan fill="{c['accent']}" font-weight="700">{esc(TAGLINE_B)}</tspan>{esc(TAGLINE_C)}<tspan fill="{c['ink']}" font-weight="600">{esc(TAGLINE_D)}</tspan>{esc(TAGLINE_E)}</text>
{''.join(chips)}

<!-- right: terminal -->
<g filter="url(#termShadow)">{term}</g>
</svg>
"""
    return svg


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    out = {}
    for variant in ("light", "dark"):
        svg = build(variant)
        path = ASSETS / f"banner-{variant}.svg"
        path.write_text(svg, encoding="utf-8")
        out[variant] = path
        print(path.name, len(svg.encode("utf-8")), "bytes")

    prev = ROOT / "preview"
    for variant, page_bg in (("light", "#ffffff"), ("dark", "#0d1117")):
        screenshot_html(
            f"""<!doctype html><html><body style="margin:0;background:{page_bg};padding:20px;width:868px;box-sizing:border-box">
<img src="{out[variant].resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
            prev / f"banner-{variant}.png",
            868,
            20 * 2 + 188,
            2,
        )


if __name__ == "__main__":
    main()