"""Small SVG authoring kit for the profile artwork (fonts, helpers, previews)."""
from __future__ import annotations

import base64
import hashlib
import html
import os
import pathlib
import re
import shutil
import subprocess
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / "fonts" / "cache"
CACHE.mkdir(parents=True, exist_ok=True)

REPO = ROOT.parent.parent  # repo root: <repo>/scripts/build/svgkit.py
ASSETS = REPO / "assets"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
CURL = shutil.which("curl") or shutil.which("curl.exe") or "curl"


def _curl(url: str, binary: bool = False):
    out = subprocess.run(
        [CURL, "-s", "-L", "-m", "60", "-A", UA, url], capture_output=True, check=False
    )
    if out.returncode != 0 or not out.stdout:
        raise RuntimeError(f"curl failed for {url[:80]}: rc={out.returncode}")
    return out.stdout if binary else out.stdout.decode("utf-8")


def _cached_get(url: str, binary: bool = False, suffix: str = ".bin"):
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:20]
    path = CACHE / f"{key}{suffix}"
    if path.exists():
        return path.read_bytes() if binary else path.read_text(encoding="utf-8")
    import time

    last = None
    for attempt in range(4):
        try:
            data = _curl(url, binary=binary)
            break
        except Exception as exc:  # network flakiness
            last = exc
            time.sleep(1.5 * (attempt + 1))
    else:
        raise last
    if binary:
        path.write_bytes(data)
    else:
        path.write_text(data, encoding="utf-8")
    return data


def font_face(family: str, text: str, *, style: str = "normal", weight_axis: str = "", weight: str = "400"):
    """Return @font-face CSS (with a woff2 data URI) for the exact glyphs in `text`.

    family is the full Google Fonts family query, e.g. 'Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900'.
    """
    text = "".join(sorted(set(text)))
    q = urllib.parse.urlencode({"family": family, "text": text, "display": "swap"})
    url = "https://fonts.googleapis.com/css2?" + q
    css = _cached_get(url, suffix=".css")
    blocks = re.findall(r"@font-face\s*{[^}]+}", css)
    result = []
    for block in blocks:
        b_style = re.search(r"font-style:\s*([^;]+);", block)
        b_weight = re.search(r"font-weight:\s*([^;]+);", block)
        src = re.search(r"url\((https://[^)]+)\)\s*format\('woff2'\)", block)
        if not src:
            continue
        st = (b_style.group(1).strip() if b_style else "normal")
        if st != style:
            continue
        data = _cached_get(src.group(1), binary=True, suffix=".woff2")
        b64 = base64.b64encode(data).decode("ascii")
        result.append(
            "@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:block;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}"
            % (
                family.split(":")[0],
                st,
                b_weight.group(1).strip() if b_weight else "400",
                b64,
            )
        )
    if not result:
        raise RuntimeError("no font face for " + family)
    return "\n".join(result)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def text(x, y, content, cls="", fill=None, anchor=None, extra=""):
    attrs = [f'x="{x}"', f'y="{y}"']
    if cls:
        attrs.append(f'class="{cls}"')
    if fill:
        attrs.append(f'fill="{fill}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if extra:
        attrs.append(extra)
    return f"<text {' '.join(attrs)}>{content}</text>"


# ---------------------------------------------------------------------------
# preview helpers
# ---------------------------------------------------------------------------

CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def screenshot_html(html_text: str, out_png: pathlib.Path, width: int, height: int, scale: int = 1):
    """Render an HTML string with headless Chrome and write a PNG (window size in CSS px)."""
    out_png = pathlib.Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    html_path = out_png.with_suffix(".html")
    html_path.write_text(html_text, encoding="utf-8")
    _run_chrome(html_path, out_png, width, height, scale)


def _run_chrome(html_path: pathlib.Path, out_png: pathlib.Path, width: int, height: int, scale: int):
    url = html_path.resolve().as_uri()
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--allow-file-access-from-files",
        "--force-device-scale-factor=%d" % scale,
        f"--window-size={width},{height}",
        f"--screenshot={str(out_png.resolve())}",
        "--virtual-time-budget=3000",
        url,
    ]
    subprocess.run(cmd, check=True, capture_output=True, timeout=60)


def preview_svg(svg_path: pathlib.Path, out_png: pathlib.Path, w: int, h: int, bg: str, scale: int = 1):
    svg_path = pathlib.Path(svg_path)
    html_text = f"""<!doctype html><html><body style="margin:0;background:{bg};display:flex;align-items:center;justify-content:center;width:{w}px;height:{h}px;overflow:hidden">
<img src="{svg_path.resolve().as_uri()}" style="width:{w - 0}px;height:auto;display:block">
</body></html>"""
    screenshot_html(html_text, out_png, w, h, scale)
