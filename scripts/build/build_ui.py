"""Build nav pill buttons and the '余' seal."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, font_face, screenshot_html

NOTO = "有余个人志精选作品最近写下封信余"


def icon(kind: str, color: str) -> str:
    s = f'fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "up-right":
        return f'<g {s}><path d="M-4 4 L4 -4"/><path d="M-1.8 -4 L4 -4 L4 1.8"/></g>'
    if kind == "down":
        return f'<g {s}><path d="M0 -4.5 L0 4.5"/><path d="M-3.8 1 L0 4.8 L3.8 1"/></g>'
    # mail
    return f'<g {s}><rect x="-6.6" y="-4.8" width="13.2" height="9.6" rx="1.8"/><path d="M-6 -3.8 L0 1.2 L6 -3.8"/></g>'


def button(width: int, label: str, kind: str, primary: bool = False) -> str:
    css = font_face("Noto Serif SC:wght@700", NOTO, style="normal")
    if primary:
        bg, border, fg, ic = "#d9572b", "#b9421d", "#fff8ef", "#fff8ef"
    else:
        bg, border, fg, ic = "#f3eee4", "#1c1a1745", "#1c1a17", "#d9572b"
    icon_x = width - 27
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 44" width="{width}" height="44" role="img" aria-label="{label}">
<defs><style><![CDATA[
{css}
.t{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:15px;letter-spacing:.08em;fill:{fg}}}
]]></style></defs>
<rect x="0.75" y="0.75" width="{width - 1.5}" height="42.5" rx="21.25" fill="{bg}" stroke="{border}" stroke-width="1.3"/>
<text x="22" y="27.6" class="t">{label}</text>
<g transform="translate({icon_x} 22)">{icon(kind if not primary else 'up-right', ic)}</g>
</svg>
"""


def seal() -> str:
    css = font_face("Noto Serif SC:wght@700", "余", style="normal")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96" role="img" aria-label="余">
<defs><style><![CDATA[
{css}
.yu{{font-family:'Noto Serif SC',serif;font-weight:700;font-size:38px;fill:#fff8ef}}
]]></style></defs>
<g transform="translate(48 48) rotate(-5)">
  <rect x="-31" y="-31" width="62" height="62" rx="13" fill="#d9572b"/>
  <rect x="-25" y="-25" width="50" height="50" rx="8" fill="none" stroke="#fff8ef" stroke-opacity=".66" stroke-width="1.15" stroke-dasharray="3 3.3"/>
  <text x="0" y="13.5" text-anchor="middle" class="yu">余</text>
</g>
</svg>
"""


BUTTONS = [
    ("btn-blog.svg", 152, "有余 · 个人志", "up-right", True),
    ("btn-works.svg", 126, "精选作品", "down", False),
    ("btn-writing.svg", 126, "最近写下", "down", False),
    ("btn-mail.svg", 112, "写封信", "mail", False),
]


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, width, label, kind, primary in BUTTONS:
        svg = button(width, label, kind, primary)
        (ASSETS / name).write_text(svg, encoding="utf-8")
        print(name, len(svg.encode("utf-8")), "bytes")
    (ASSETS / "seal.svg").write_text(seal(), encoding="utf-8")
    print("seal.svg")

    # montage preview (light & dark)
    prev = ROOT / "preview"
    for vname, bg in (("light", "#ffffff"), ("dark", "#0d1117")):
        imgs = "".join(
            f'<a href="#"><img src="{(ASSETS / n).resolve().as_uri()}" style="height:44px;margin-right:8px"></a>'
            for n, *_ in BUTTONS
        )
        seal_img = f'<img src="{(ASSETS / "seal.svg").resolve().as_uri()}" style="height:64px;margin-left:18px">'
        screenshot_html(
            f"""<!doctype html><html><body style="margin:0;background:{bg};width:760px;height:120px;display:flex;align-items:center;justify-content:center">
<div>{imgs}{seal_img}</div></body></html>""",
            prev / f"ui-{vname}.png",
            760,
            120,
            2,
        )


if __name__ == "__main__":
    main()
