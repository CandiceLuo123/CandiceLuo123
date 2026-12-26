"""Build the illustrated 'book shelf' of three selected works (transparent background)."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, font_face, screenshot_html

NOTO_700 = "有余个人志在代码与生活之间，留一点余地。慢慢来比较快雪落平安夜今夜最长冬至"
NOTO_500 = "愿所有温柔，都奔你而来。灯亮着，锅里有热的。"
FR_ITALIC = "leave a little room. Merry Christmas"
FR_NORMAL = "25"
MONO = "YOUYU JOURNAL VOL. 01 ISSUE 2026 A LITTLE CHRISTMAS KEEPSAKE DEC 25 SNOWFALL WINTER SOLSTICE"


def fonts_css():
    return "\n".join(
        [
            font_face("Fraunces:ital,opsz,wght@0,9..144,300..900", FR_NORMAL, style="normal"),
            font_face("Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900", FR_ITALIC, style="italic"),
            font_face("JetBrains Mono:wght@100..800", MONO, style="normal"),
            font_face("Noto Serif SC:wght@700", NOTO_700, style="normal"),
            font_face("Noto Serif SC:wght@500", NOTO_500, style="normal"),
        ]
    )


def star(x, y, s, fill, op=1.0):
    return (
        f'<path d="M0 -{s} Q{s*0.2} -{s*0.2} {s} 0 Q{s*0.2} {s*0.2} 0 {s} '
        f'Q-{s*0.2} {s*0.2} -{s} 0 Q-{s*0.2} -{s*0.2} 0 -{s} Z" fill="{fill}" opacity="{op}" transform="translate({x} {y})"/>'
    )


def cover_a() -> str:
    """有余 · YOUYU — cream cover, persimmon sun, pine hills."""
    return f"""
<g transform="translate(40 44) rotate(-2.2 160 220)">
  <rect x="0" y="0" width="320" height="440" rx="11" fill="#f3ede1" filter="url(#shelfShadow)"/>
  <g clip-path="url(#clipA)">
    <rect x="0" y="0" width="320" height="440" fill="url(#paperA)"/>
    <rect x="0" y="0" width="320" height="440" fill="url(#dotsA)"/>
    <rect x="0" y="0" width="10" height="440" fill="#1c1a17" opacity=".06"/>
    <line x1="10.6" y1="0" x2="10.6" y2="440" stroke="#1c1a17" stroke-opacity=".13" stroke-width="1"/>
    <line x1="13.2" y1="0" x2="13.2" y2="440" stroke="#ffffff" stroke-opacity=".5" stroke-width=".8"/>

    <circle cx="29" cy="42.5" r="3" fill="#d9572b"/>
    <text x="39" y="46" class="mono" font-weight="600" font-size="8.8" letter-spacing=".2em" fill="#d9572b">YOUYU JOURNAL</text>
    <text x="293" y="46" class="mono" font-weight="500" font-size="7.6" letter-spacing=".16em" fill="#756d61" text-anchor="end">VOL. 01</text>
    <text x="26" y="68" class="serif" font-weight="700" font-size="16" letter-spacing=".12em" fill="#d9572b">个人志<tspan class="mono" font-weight="500" font-size="8.4" letter-spacing=".16em" fill="#756d61" dx="9">· ISSUE 01 — 2026</tspan></text>
    <line x1="26" y1="82" x2="294" y2="82" stroke="#1c1a17" stroke-opacity=".14" stroke-width="1"/>

    <text x="20" y="196" class="serif" font-weight="700" font-size="118" letter-spacing=".015em" fill="#1c1a17">有余</text>
    <text x="26" y="232" class="italic" font-size="25" fill="#b9421d">leave a little room.</text>

    <circle cx="238" cy="322" r="106" fill="none" stroke="#1c1a17" stroke-opacity=".22" stroke-width="1.3" stroke-dasharray="2 6.2" stroke-linecap="round"/>
    <circle cx="238" cy="322" r="80" fill="url(#sunA)"/>
    <g fill="none" stroke="#3b352d" stroke-width="1.9" stroke-linecap="round" opacity=".8">
      <path d="M84 292 q5 -6 10 0 q5 -6 10 0"/>
      <path d="M116 272 q4.5 -5.5 9 0 q4.5 -5.5 9 0"/>
      <path d="M144 290 q4 -5 8 0 q4 -5 8 0"/>
    </g>

    <path d="M0 352 C 56 328, 124 346, 190 342 C 244 338, 286 326, 320 334 L320 440 L0 440 Z" fill="#2f5d4b"/>
    <path d="M0 384 C 64 362, 152 374, 222 368 C 264 364, 298 358, 320 362 L320 440 L0 440 Z" fill="#1c3b30"/>
    <text x="24" y="416" class="serif" font-weight="700" font-size="12" letter-spacing=".07em" fill="#f6f0e3">在代码与生活之间，留一点余地。</text>
    {star(281, 404, 5, "#e9c07c", 0.9)}
  </g>
  <rect x="0.6" y="0.6" width="318.8" height="438.8" rx="10.4" fill="none" stroke="#1c1a17" stroke-opacity=".18" stroke-width="1.2"/>
</g>"""


def pine(cx: int, base: int, h: int, w: float) -> str:
    """A small layered pine silhouette with snow caps. base = ground y, h = total height."""
    top = base - h
    # three tiers
    t = []
    caps = []
    tiers = [(0.0, 0.52, 0.70), (0.26, 0.42, 0.92), (0.52, 0.30, 1.0)]
    # tier tuples: (start fraction from top, height fraction, width fraction)
    for start, hh, ww in tiers:
        ty = top + h * start
        th = h * hh
        tw = w * ww
        t.append(f"M{cx:.1f} {ty:.1f} L{cx + tw/2:.1f} {ty + th:.1f} L{cx - tw/2:.1f} {ty + th:.1f} Z")
        # snow cap: jagged highlight on the upper part
        caps.append(
            f"M{cx:.1f} {ty:.1f} L{cx + tw*0.22:.1f} {ty + th*0.47:.1f} "
            f"L{cx + tw*0.11:.1f} {ty + th*0.41:.1f} L{cx + tw*0.04:.1f} {ty + th*0.52:.1f} "
            f"L{cx - tw*0.04:.1f} {ty + th*0.42:.1f} L{cx - tw*0.12:.1f} {ty + th*0.5:.1f} Z"
        )
    return (
        f'<path d="{" ".join(t)}" fill="#081c17"/>'
        f'<rect x="{cx - 2.6:.1f}" y="{base - 6:.1f}" width="5.2" height="10" rx="1" fill="#081c17"/>'
        f'<path d="{" ".join(caps)}" fill="#f1ecdb" opacity=".92"/>'
    )


def cover_b() -> str:
    """雪落平安夜 — deep pine night, golden moon, snowy pines and a 25 DEC tag."""
    stars = [
        (32, 92, 1.2, .7), (58, 66, 1.0, .55), (112, 78, 1.3, .7), (166, 48, 1.1, .6),
        (198, 84, .9, .5), (300, 148, 1.2, .6), (42, 148, 1.0, .55), (98, 182, .9, .45),
        (70, 232, 1.1, .4), (150, 162, .9, .45), (288, 238, 1.0, .42), (20, 180, .9, .4),
        (188, 230, .8, .38), (120, 118, .9, .4),
    ]
    star_dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f6efdd" opacity="{op}"/>' for x, y, r, op in stars
    )
    return f"""
<g transform="translate(440 44) rotate(1.1 160 220)">
  <rect x="0" y="0" width="320" height="440" rx="11" fill="#0d2620" filter="url(#shelfShadow)"/>
  <g clip-path="url(#clipB)">
    <rect x="0" y="0" width="320" height="440" fill="url(#skyB)"/>
    {star_dots}
    {star(140, 62, 5.5, "#e9c07c", .85)}
    {star(298, 204, 4, "#e9c07c", .8)}
    {star(60, 198, 3.2, "#f6efdd", .55)}

    <circle cx="250" cy="92" r="94" fill="url(#moonGlowB)"/>
    <circle cx="250" cy="92" r="41" fill="url(#moonB)"/>
    <g fill="#cfa65f" opacity=".5">
      <circle cx="238" cy="81" r="8"/><circle cx="262" cy="103" r="6"/>
      <circle cx="258" cy="78" r="4"/><circle cx="240" cy="104" r="3.4"/>
    </g>

    <text x="26" y="40" class="mono" font-weight="600" font-size="7.4" letter-spacing=".19em" fill="#e5c185">A LITTLE CHRISTMAS KEEPSAKE</text>
    <text x="23" y="130" class="serif" font-weight="700" font-size="66" fill="#f6efdd">雪落</text>
    <text x="23" y="198" class="serif" font-weight="700" font-size="66" fill="#ecc27e">平安夜</text>

    <line x1="26" y1="218" x2="56" y2="218" stroke="#e5c185" stroke-opacity=".65" stroke-width="1.4"/>
    <text x="26" y="248" class="italic" font-size="27" fill="#ecc27e">Merry Christmas</text>
    <text x="27" y="274" class="serif" font-weight="500" font-size="12.6" letter-spacing=".07em" fill="#f6efdd" opacity=".88">愿所有温柔，都奔你而来。</text>

    <!-- snowy hills and pines -->
    <path d="M0 380 C 48 364, 104 368, 156 378 C 210 388, 268 368, 320 362 L320 440 L0 440 Z" fill="#1a4034"/>
    <path d="M0 398 C 60 388, 120 396, 180 398 C 240 400, 286 390, 320 392 L320 440 L0 440 Z" fill="#2b5a49" opacity=".8"/>
    {pine(46, 420, 96, 62)}
    {pine(80, 424, 72, 48)}
    {pine(114, 426, 54, 36)}
    {pine(292, 428, 64, 42)}

    <!-- front snow bank -->
    <path d="M0 416 C 52 402, 126 412, 198 408 C 250 405, 292 410, 320 404 L320 440 L0 440 Z" fill="#e4e7d6"/>
    <path d="M0 429 C 68 418, 148 425, 226 421 C 266 419, 298 422, 320 419 L320 440 L0 440 Z" fill="#f5f1e5" opacity=".85"/>

    <!-- 25 DEC tag -->
    <g transform="translate(248 392) rotate(6)">
      <rect x="-31" y="-25" width="62" height="50" rx="4.5" fill="#f6f0e3" filter="url(#tagShadow)"/>
      <rect x="-26.5" y="-20.5" width="53" height="41" rx="2.6" fill="none" stroke="#1c1a17" stroke-opacity=".28" stroke-width="1" stroke-dasharray="2 3"/>
      <text x="0" y="1" text-anchor="middle" class="fr" font-weight="640" font-size="22" fill="#d9572b">25</text>
      <text x="0" y="15" text-anchor="middle" class="mono" font-weight="600" font-size="6.4" letter-spacing=".2em" fill="#1c1a17">DEC</text>
      {star(-17, -12, 2.8, "#d9572b", .85)}
    </g>
  </g>
  <rect x="0.6" y="0.6" width="318.8" height="438.8" rx="10.4" fill="none" stroke="#f6efdd" stroke-opacity=".18" stroke-width="1.2"/>
</g>"""


def cover_c() -> str:
    """冬至 · 今夜最长 — navy winter night, lantern, warm arched window with a cat."""
    stars = [
        (30, 64, 1.1, .55), (136, 46, 1.0, .5), (176, 78, 1.2, .55), (286, 48, 1.2, .6),
        (304, 110, 1.0, .5), (24, 164, .9, .42), (150, 146, .9, .4), (196, 132, 1.0, .45),
        (300, 182, .9, .4), (40, 300, 1.0, .35), (18, 342, .9, .3), (122, 372, .9, .32),
        (286, 316, .9, .32), (146, 86, .9, .36),
    ]
    star_dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f6efdd" opacity="{op}"/>' for x, y, r, op in stars
    )
    return f"""
<g transform="translate(840 44) rotate(2.4 160 220)">
  <rect x="0" y="0" width="320" height="440" rx="11" fill="#0f1b2d" filter="url(#shelfShadow)"/>
  <g clip-path="url(#clipC)">
    <rect x="0" y="0" width="320" height="440" fill="url(#skyC)"/>
    {star_dots}
    <circle cx="86" cy="98" r="104" fill="url(#warmC)" opacity=".52"/>
    <circle cx="250" cy="264" r="180" fill="url(#warmC)" opacity=".5"/>

    <text x="26" y="38" class="mono" font-weight="600" font-size="7.4" letter-spacing=".2em" fill="#e9c07c">WINTER SOLSTICE<tspan class="serif" font-weight="700" font-size="12.5" letter-spacing=".1em" dx="8">冬至</tspan></text>
    <text x="294" y="38" class="mono" font-weight="500" font-size="7" letter-spacing=".16em" fill="#f6efdd" opacity=".55" text-anchor="end">2026</text>

    <!-- lantern -->
    <line x1="86" y1="0" x2="86" y2="58" stroke="#e9c07c" stroke-opacity=".4" stroke-width="1.2"/>
    <rect x="76" y="56" width="20" height="7" rx="2" fill="#3a2a14" stroke="#e9c07c" stroke-opacity=".65" stroke-width="1"/>
    <ellipse cx="86" cy="94" rx="25" ry="31" fill="url(#lanternC)" stroke="#f6d38f" stroke-opacity=".55" stroke-width="1"/>
    <g fill="none" stroke="#a5431c" stroke-opacity=".5" stroke-width="1.1">
      <path d="M77 69 C 65 86 65 102 77 119"/>
      <path d="M95 69 C 107 86 107 102 95 119"/>
      <line x1="86" y1="64" x2="86" y2="124"/>
    </g>
    <rect x="77" y="121" width="18" height="6" rx="2" fill="#3a2a14" stroke="#e9c07c" stroke-opacity=".65" stroke-width="1"/>
    <line x1="86" y1="127" x2="86" y2="144" stroke="#e9c07c" stroke-opacity=".85" stroke-width="1.3"/>
    <circle cx="86" cy="134" r="2.2" fill="#e2602b"/>
    <g stroke="#e2602b" stroke-width="1.1" stroke-linecap="round" opacity=".85">
      <line x1="82" y1="142" x2="81" y2="156"/><line x1="86" y1="144" x2="86" y2="159"/><line x1="90" y1="142" x2="91" y2="156"/>
    </g>

    <!-- title -->
    <text x="22" y="222" class="serif" font-weight="700" font-size="68" fill="#f3ead7">今夜</text>
    <text x="22" y="292" class="serif" font-weight="700" font-size="68" fill="#f3ead7">最长</text>
    <line x1="26" y1="324" x2="52" y2="324" stroke="#e9c07c" stroke-width="1.5"/>
    <text x="60" y="328.5" class="serif" font-weight="500" font-size="11.2" letter-spacing=".05em" fill="#f3ead7" opacity=".86">灯亮着，锅里有热的。</text>

    <!-- arched window -->
    <clipPath id="winClipC">
      <path d="M194 340 L194 246 A56 56 0 0 1 306 246 L306 340 Z"/>
    </clipPath>
    <path d="M194 340 L194 246 A56 56 0 0 1 306 246 L306 340 Z" fill="url(#paneC)"/>
    <g clip-path="url(#winClipC)">
      <circle cx="240" cy="214" r="74" fill="#fde7b3" opacity=".35"/>
      <!-- cat on the sill -->
      <g fill="#2a180f" transform="translate(10 0)">
        <path d="M231 340 C 223 329 223 313 231 306 C 230 300 229 296 227.5 291 L 236 297.2 C 239.5 296 243.5 296 247 297.2 L 255.5 291 C 254 296 253 300 252 306 C 260 313 260 329 252 340 Z"/>
        <path d="M252 340 C 263 340 269 333 266.5 323 C 265.2 318.5 260.8 319.2 262 324.2 C 263.4 331.5 258 336 249 336.5 Z"/>
      </g>
      <!-- bowl with steam -->
      <g transform="translate(6 0)">
        <path d="M196 328 h27 a13.5 13.5 0 0 1 -27 0 Z" fill="#3a2014"/>
        <path d="M197 329.2 h25" stroke="#f6d38f" stroke-opacity=".5" stroke-width="1" fill="none"/>
        <g fill="none" stroke="#fff3d6" stroke-opacity=".62" stroke-width="1.3" stroke-linecap="round">
          <path d="M203 321 c -3 -4 3 -6.5 0 -11"/>
          <path d="M210 321 c -3 -4 3 -6.5 0 -11"/>
          <path d="M217 321 c -3 -4 3 -6.5 0 -11"/>
        </g>
      </g>
      <!-- mullions -->
      <g fill="none" stroke="#1b130e" stroke-linejoin="round">
        <path d="M250 188 L250 340" stroke-width="5"/>
        <path d="M194 246 L306 246" stroke-width="6.5"/>
        <path d="M194 298 L306 298" stroke-width="4.5"/>
        <path d="M250 246 L291 205" stroke-width="3.6"/>
        <path d="M250 246 L209 205" stroke-width="3.6"/>
        <path d="M194 340 L306 340" stroke-width="6"/>
      </g>
    </g>
    <path d="M194 340 L194 246 A56 56 0 0 1 306 246 L306 340" fill="none" stroke="#1b130e" stroke-width="8" stroke-linejoin="round"/>
    <!-- snow on sill + frame highlight -->
    <rect x="186" y="333" width="128" height="10" rx="5" fill="#eef0e6"/>
    <path d="M211 201 A50 50 0 0 1 271 193" fill="none" stroke="#eef0e6" stroke-opacity=".85" stroke-width="5" stroke-linecap="round" stroke-dasharray="18 10 8 9"/>

    <!-- grounded snow -->
    <path d="M0 394 C 56 382, 132 394, 204 390 C 256 387, 296 392, 320 388 L320 440 L0 440 Z" fill="#e7e8db"/>
    <path d="M0 412 C 68 402, 146 410, 226 406 C 268 404, 300 407, 320 404 L320 440 L0 440 Z" fill="#f4f1e6" opacity=".8"/>
    <text x="24" y="426" class="serif" font-weight="700" font-size="11.5" letter-spacing=".12em" fill="#1c2536" opacity=".8">今夜最长，此后渐长。</text>
  </g>
  <rect x="0.6" y="0.6" width="318.8" height="438.8" rx="10.4" fill="none" stroke="#f6efdd" stroke-opacity=".18" stroke-width="1.2"/>
</g>"""


def build() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 540" width="1200" height="540" role="img" aria-label="三本作品封面：有余 · 个人志、雪落平安夜、冬至 · 今夜最长">
<title>精选作品 · 有余 / 雪落平安夜 / 冬至</title>
<defs>
  <style><![CDATA[
{fonts_css()}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.serif{{font-family:'Noto Serif SC',serif}}
.italic{{font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:480}}
.fr{{font-family:'Fraunces',Georgia,serif}}
  ]]></style>
  <filter id="shelfShadow" x="-30%" y="-20%" width="160%" height="160%">
    <feDropShadow dx="0" dy="16" stdDeviation="15" flood-color="#1c1a17" flood-opacity=".26"/>
  </filter>
  <filter id="tagShadow" x="-40%" y="-40%" width="180%" height="190%">
    <feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#071712" flood-opacity=".45"/>
  </filter>

  <clipPath id="clipA"><rect x="0" y="0" width="320" height="440" rx="11"/></clipPath>
  <clipPath id="clipB"><rect x="0" y="0" width="320" height="440" rx="11"/></clipPath>
  <clipPath id="clipC"><rect x="0" y="0" width="320" height="440" rx="11"/></clipPath>

  <pattern id="dotsA" width="20" height="20" patternUnits="userSpaceOnUse">
    <circle cx="10" cy="10" r=".95" fill="#1c1a17" fill-opacity=".13"/>
  </pattern>
  <linearGradient id="paperA" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f7f2e8"/><stop offset="1" stop-color="#eee5d3"/>
  </linearGradient>
  <linearGradient id="sunA" x1="0.1" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="#f9c673"/><stop offset=".5" stop-color="#ef8d40"/><stop offset="1" stop-color="#dd5126"/>
  </linearGradient>

  <linearGradient id="skyB" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1b4035"/><stop offset=".55" stop-color="#0e2a23"/><stop offset="1" stop-color="#071915"/>
  </linearGradient>
  <radialGradient id="moonGlowB" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#f6dd9f" stop-opacity=".38"/><stop offset="1" stop-color="#f6dd9f" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonB" cx="38%" cy="34%" r="75%">
    <stop offset="0" stop-color="#fdf3d6"/><stop offset=".6" stop-color="#f2d28e"/><stop offset="1" stop-color="#e2b96b"/>
  </radialGradient>

  <linearGradient id="skyC" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#182a44"/><stop offset=".55" stop-color="#101d32"/><stop offset="1" stop-color="#0a1525"/>
  </linearGradient>
  <radialGradient id="warmC" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#f5b463" stop-opacity=".5"/><stop offset="1" stop-color="#f5b463" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lanternC" cx="42%" cy="38%" r="70%">
    <stop offset="0" stop-color="#ffe2a1"/><stop offset=".55" stop-color="#f4a64c"/><stop offset="1" stop-color="#d95a26"/>
  </radialGradient>
  <linearGradient id="paneC" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f8d28b"/><stop offset=".55" stop-color="#f1b061"/><stop offset="1" stop-color="#e39245"/>
  </linearGradient>
</defs>
{cover_a()}
{cover_b()}
{cover_c()}
</svg>
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    svg = build()
    path = ASSETS / "works-shelf.svg"
    path.write_text(svg, encoding="utf-8")
    print(path.name, len(svg.encode("utf-8")), "bytes")
    prev = ROOT / "preview"
    for name, bg in (("light", "#ffffff"), ("dark", "#0d1117")):
        screenshot_html(
            f"""<!doctype html><html><body style="margin:0;background:{bg};padding:24px;width:944px;box-sizing:border-box">
<img src="{path.resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
            prev / f"shelf-{name}.png",
            944,
            48 + 425,
            2,
        )


if __name__ == "__main__":
    main()
