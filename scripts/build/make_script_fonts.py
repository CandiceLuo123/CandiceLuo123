"""Create the small subset fonts committed to github-profile/scripts/fonts for update_stats.py."""
from __future__ import annotations

import json
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import svgkit

OUT = svgkit.REPO / "scripts" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

MASK_LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ·—.,:+/%()&@#-–'’"
CJK = (
    "数据概览年度贡献公开仓库原创项目获得日历一三五少多最近个月常用语言按代码量统计"
    "节奏当前连续最长活跃天度慢慢来比较快，。开源足迹"
)
DIGITS = "0123456789"

SPECS = [
    ("space-grotesk", "Space Grotesk:wght@300..700", DIGITS),
    ("jetbrains-mono", "JetBrains Mono:wght@100..800", MASK_LATIN),
    ("noto-sans-sc", "Noto Sans SC:wght@100..900", CJK),
]


def main():
    meta = {}
    for name, family, text in SPECS:
        q = urllib.parse.urlencode({"family": family, "text": "".join(sorted(set(text))), "display": "swap"})
        css = svgkit._cached_get("https://fonts.googleapis.com/css2?" + q, suffix=".css")
        src = re.search(r"url\((https://[^)]+)\)\s*format\('woff2'\)", css)
        weight = re.search(r"font-weight:\s*([^;]+);", css)
        style = re.search(r"font-style:\s*([^;]+);", css)
        if not src:
            raise SystemExit("no woff2 for " + name)
        data = svgkit._cached_get(src.group(1), binary=True, suffix=".woff2")
        fn = name + ".woff2"
        (OUT / fn).write_bytes(data)
        meta[name] = {
            "file": fn,
            "family": family.split(":")[0],
            "style": style.group(1).strip() if style else "normal",
            "weight": weight.group(1).strip() if weight else "400",
            "bytes": len(data),
        }
        print(fn, len(data), "bytes", meta[name]["weight"])
    (OUT / "fonts.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()