import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import ASSETS, ROOT, screenshot_html

prev = ROOT / "preview"
for v, bg in (("light", "#ffffff"), ("dark", "#0d1117")):
    p = ASSETS / f"stats-{v}.svg"
    screenshot_html(
        f"""<!doctype html><html><body style="margin:0;background:{bg};padding:24px;width:944px;box-sizing:border-box">
<img src="{p.resolve().as_uri()}" style="width:100%;display:block">
</body></html>""",
        prev / f"stats-{v}.png",
        944,
        48 + 378,
        2,
    )
    print("ok", v)
