#!/usr/bin/env python3
"""Refresh the GitHub profile README's living parts.

What it does
------------
1. Reads public data for the profile owner (repositories, original works,
   language breakdown, stars, the public contribution calendar and the blog RSS feed).
2. Re-renders ``assets/stats-light.svg`` and ``assets/stats-dark.svg``.
3. Refreshes the "最近更新" list in ``README.md`` (between the WRITING markers).

Only the Python standard library is required. Set ``GITHUB_TOKEN`` to raise the
GitHub API rate limit (the workflow does this automatically).
"""
from __future__ import annotations

import base64
import datetime as dt
import email.utils
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT_DIR = ROOT / "scripts" / "fonts"
README = ROOT / "README.md"

USER = "CandiceLuo123"
BLOG_URL = "https://candiceluo123.github.io/"
RSS_URL = BLOG_URL + "rss.xml"

TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
UA = f"{USER}-profile-readme/1.0 (+https://github.com/{USER})"

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

PALETTES = {
    "light": dict(
        bg_top="#fbf8f3",
        bg_bottom="#f3eee4",
        border="#1c1a1740",
        ink="#1c1a17",
        ink_soft="#423c34",
        muted="#756d61",
        faint="#a1988a",
        line="#1c1a1724",
        dot="#1c1a17",
        dot_op=".08",
        glow="#d9572b",
        glow_op=".08",
        accent="#d9572b",
        levels=["#e8e0d1", "#f2c4ae", "#e9966f", "#dd6a3e", "#b9421d"],
        bars=["#d9572b", "#223f35", "#dfa64a", "#5b8f7c", "#e2a184"],
        track="#e8e0d1",
    ),
    "dark": dict(
        bg_top="#1b1a17",
        bg_bottom="#141412",
        border="#efe8da40",
        ink="#efe8da",
        ink_soft="#d2cabc",
        muted="#9c9383",
        faint="#6f685d",
        line="#efe8da24",
        dot="#efe8da",
        dot_op=".06",
        glow="#e2673c",
        glow_op=".12",
        accent="#e2673c",
        levels=["#24211d", "#4b2c20", "#7d3c25", "#d9572b", "#f08a5d"],
        bars=["#e2673c", "#7fb39a", "#e3ad58", "#d98b6a", "#a99f90"],
        track="#24211d",
    ),
}


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def http_get(url: str, headers: dict | None = None, retries: int = 3, timeout: int = 30) -> bytes:
    h = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        h.update(headers)
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001 - retried below
            last = exc
            time.sleep(1.2 * (attempt + 1))
    # Fall back to the curl binary (some Windows setups need the system proxy).
    curl = shutil.which("curl") or shutil.which("curl.exe")
    if curl:
        cmd = [curl, "-s", "-L", "-m", str(timeout), "-A", UA]
        for k, v in h.items():
            if k.lower() != "user-agent":
                cmd += ["-H", f"{k}: {v}"]
        cmd.append(url)
        out = subprocess.run(cmd, capture_output=True, check=False)
        if out.returncode == 0 and out.stdout:
            return out.stdout
    raise RuntimeError(f"GET {url} failed: {last}")


def api_headers() -> dict:
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    return h


def api_json(url: str):
    return json.loads(http_get(url, api_headers()).decode("utf-8"))


# ---------------------------------------------------------------------------
# Data collection
# ---------------------------------------------------------------------------

def fetch_repos() -> list[dict]:
    repos: list[dict] = []
    for page in range(1, 6):
        batch = api_json(
            f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}&sort=updated"
        )
        repos.extend(batch)
        if len(batch) < 100:
            break
    return repos


def fetch_languages(original_repos: list[dict]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for repo in original_repos:
        name = repo["name"]
        try:
            langs = api_json(f"https://api.github.com/repos/{USER}/{name}/languages")
        except Exception as exc:  # noqa: BLE001
            print(f"  ! languages for {name}: {exc}", file=sys.stderr)
            continue
        for lang, size in langs.items():
            totals[lang] = totals.get(lang, 0) + int(size)
    return totals


def fetch_contributions():
    """Parse GitHub's public contribution calendar (last 12 months).

    Returns (grid, days) where grid[col][row] = (date, count, level) with
    row 0 = Sunday, and days is a chronological list of (date, count).
    """
    raw = http_get(
        f"https://github.com/users/{USER}/contributions",
        {"Accept": "text/html,application/xhtml+xml"},
        timeout=40,
    ).decode("utf-8", "ignore")
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', raw, re.S))
    cells = re.findall(
        r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="contribution-day-component-(\d+)-(\d+)"[^>]*data-level="(\d)"',
        raw,
    )
    if not cells:
        raise RuntimeError("could not parse the contribution calendar")
    weeks: dict[int, dict[int, tuple[str, int, int]]] = {}
    days: list[tuple[dt.date, int]] = []
    for date, row_s, col_s, level_s in cells:
        rid = f"contribution-day-component-{row_s}-{col_s}"
        tip = html.unescape(tips.get(rid, ""))
        mobj = re.search(r"([\d,]+)\s+contribution", tip)
        if tip.startswith("No contributions"):
            count = 0
        elif mobj:
            count = int(mobj.group(1).replace(",", ""))
        else:
            count = 0
        row, col, level = int(row_s), int(col_s), max(0, min(4, int(level_s)))
        weeks.setdefault(col, {})[row] = (date, count, level)
        days.append((dt.date.fromisoformat(date), count))
    days.sort()
    cols = sorted(weeks)
    grid = [[weeks[c].get(r) for r in range(7)] for c in cols]
    return grid, days


def streak_stats(days: list[tuple[dt.date, int]]) -> tuple[int, int]:
    best = current = 0
    prev: dt.date | None = None
    for day, count in days:
        if count > 0:
            current = current + 1 if prev == day - dt.timedelta(days=1) else 1
            best = max(best, current)
        else:
            current = 0
        prev = day
    return best, current


def fetch_writing(limit: int = 4) -> list[dict]:
    root = ET.fromstring(http_get(RSS_URL, {"Accept": "application/rss+xml,application/xml"}))
    items: list[dict] = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pub = (it.findtext("pubDate") or "").strip()
        if not title or not link:
            continue
        try:
            when = email.utils.parsedate_to_datetime(pub).date()
        except Exception:  # noqa: BLE001
            when = dt.date.today()
        cats: list[str] = []
        for c in it.findall("category"):
            name = (c.text or "").strip()
            if name and name not in cats:
                cats.append(name)
        items.append({"title": title, "link": link, "date": when, "category": " / ".join(cats[:2])})
    items.sort(key=lambda x: x["date"], reverse=True)
    return items[:limit]


# ---------------------------------------------------------------------------
# SVG rendering
# ---------------------------------------------------------------------------

def fonts_css() -> str:
    meta = json.loads((FONT_DIR / "fonts.json").read_text(encoding="utf-8"))
    rules = []
    for info in meta.values():
        data = base64.b64encode((FONT_DIR / info["file"]).read_bytes()).decode("ascii")
        rules.append(
            "@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:block;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}"
            % (info["family"], info["style"], info["weight"], data)
        )
    return "".join(rules)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_stats(data: dict, variant: str) -> str:
    c = PALETTES[variant]
    grid: list = data["grid"]
    cols = len(grid)
    cell, gap, pitch = 10, 3, 13
    gx0, gy0 = 92, 296
    grid_right = gx0 + cols * pitch - gap
    lx0, lx1 = 838, 1140
    lw = lx1 - lx0

    css = fonts_css() + f"""
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.num{{font-family:'Space Grotesk',Georgia,sans-serif;font-weight:700;font-size:66px;letter-spacing:-.025em}}
.kicker{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:12.5px;letter-spacing:.2em;fill:{c['accent']}}}
.kicker-cn{{font-family:'Noto Sans SC',sans-serif;font-weight:700;font-size:15px;letter-spacing:.06em;fill:{c['accent']}}}
.stamp{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:10.5px;letter-spacing:.16em;fill:{c['muted']}}}
.stat-cn{{font-family:'Noto Sans SC',sans-serif;font-weight:700;font-size:15.5px;letter-spacing:.03em;fill:{c['ink_soft']}}}
.stat-en{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:10px;letter-spacing:.14em;fill:{c['muted']}}}
.sec-cn{{font-family:'Noto Sans SC',sans-serif;font-weight:700;font-size:16px;letter-spacing:.03em;fill:{c['ink']}}}
.sec-en{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:10px;letter-spacing:.16em;fill:{c['muted']}}}
.month{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:9.5px;letter-spacing:.08em;fill:{c['muted']}}}
.wd{{font-family:'Noto Sans SC',sans-serif;font-weight:500;font-size:10px;fill:{c['muted']}}}
.note{{font-family:'Noto Sans SC',sans-serif;font-weight:500;font-size:11.5px;letter-spacing:.04em;fill:{c['muted']}}}
.legend{{font-family:'Noto Sans SC',sans-serif;font-weight:500;font-size:10px;fill:{c['muted']}}}
.lang{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:600;font-size:11.5px;letter-spacing:.05em;fill:{c['ink_soft']}}}
.pct{{font-family:'JetBrains Mono',ui-monospace,monospace;font-weight:500;font-size:10.5px;fill:{c['muted']}}}
"""

    parts: list[str] = []

    # --- header -----------------------------------------------------------
    parts.append(f'<circle cx="65" cy="51" r="4.5" fill="{c["accent"]}"/>')
    parts.append(
        f'<text x="80" y="56" class="kicker">GITHUB STATS<tspan class="kicker-cn" dx="8">· 数据概览</tspan></text>'
    )
    parts.append(f'<text x="1136" y="56" class="stamp" text-anchor="end">UPDATED {data["updated"]}</text>')
    parts.append(f'<line x1="60" y1="77" x2="1140" y2="77" stroke="{c["line"]}" stroke-width="1.2"/>')

    # --- big numbers ------------------------------------------------------
    stats = [
        ("年度贡献", "CONTRIBUTIONS", data["total"], c["accent"]),
        ("公开仓库", "PUBLIC REPOS", data["public_repos"], c["ink"]),
        ("原创项目", "ORIGINAL PROJECTS", data["original_repos"], c["ink"]),
        ("获得 Star", "TOTAL STARS", data["stars"], c["ink"]),
    ]
    for i, (cn, en, value, color) in enumerate(stats):
        x = 60 + i * 270
        if i:
            parts.append(
                f'<line x1="{60 + i * 270 - 34}" y1="110" x2="{60 + i * 270 - 34}" y2="196" '
                f'stroke="{c["line"]}" stroke-width="1.3" stroke-dasharray="2 5" stroke-linecap="round"/>'
            )
        parts.append(f'<text x="{x}" y="166" class="num" fill="{color}">{esc(value)}</text>')
        parts.append(
            f'<text x="{x}" y="201"><tspan class="stat-cn">{cn}</tspan>'
            f'<tspan class="stat-en" dx="10">{en}</tspan></text>'
        )
    parts.append(f'<line x1="60" y1="223" x2="1140" y2="223" stroke="{c["line"]}" stroke-width="1.2"/>')

    # --- heatmap ----------------------------------------------------------
    parts.append(f'<text x="60" y="259" class="sec-cn">贡献日历<tspan class="sec-en" dx="10">CONTRIBUTIONS</tspan></text>')
    for col, week_days in enumerate(grid):
        month_starts = [d for d, _count, _lvl in (x for x in week_days if x) if d[8:10] == "01"]
        if month_starts:
            mon = dt.date.fromisoformat(sorted(month_starts)[0]).month
            parts.append(
                f'<text x="{gx0 + col * pitch + 1}" y="286" class="month">{MONTHS[mon - 1]}</text>'
            )
    for row, label in ((1, "一"), (3, "三"), (5, "五")):
        parts.append(
            f'<text x="{gx0 - 10}" y="{gy0 + row * pitch + 8.4}" class="wd" text-anchor="end">{label}</text>'
        )
    for col, week_days in enumerate(grid):
        for row, cell_data in enumerate(week_days):
            if not cell_data:
                continue
            _date, _count, level = cell_data
            parts.append(
                f'<rect x="{gx0 + col * pitch}" y="{gy0 + row * pitch}" width="{cell}" height="{cell}" '
                f'rx="2.6" fill="{c["levels"][level]}"/>'
            )

    # note + legend
    ly = 411
    parts.append(f'<text x="60" y="{ly}" class="note">最近 12 个月</text>')
    sq, sq_gap = 9, 3
    sq_total = 5 * sq + 4 * sq_gap
    legend_start = grid_right - 10 - 6 - sq_total - 6 - 10
    parts.append(f'<text x="{legend_start}" y="{ly}" class="legend">少</text>')
    for k in range(5):
        sx = legend_start + 10 + 6 + k * (sq + sq_gap)
        parts.append(f'<rect x="{sx}" y="{ly - 9}" width="{sq}" height="{sq}" rx="2.4" fill="{c["levels"][k]}"/>')
    parts.append(f'<text x="{legend_start + 10 + 6 + sq_total + 6}" y="{ly}" class="legend">多</text>')

    # --- languages --------------------------------------------------------
    parts.append(f'<text x="{lx0}" y="259" class="sec-cn">常用语言<tspan class="sec-en" dx="10">TOP LANGUAGES</tspan></text>')
    for i, lang in enumerate(data["langs"][:5]):
        y = 288 + i * 30
        pct = lang["pct"]
        bar_w = max(6, round(lw * pct / 100))
        parts.append(f'<text x="{lx0}" y="{y}" class="lang">{esc(lang["name"])}</text>')
        parts.append(f'<text x="{lx1}" y="{y}" class="pct" text-anchor="end">{pct}%</text>')
        parts.append(f'<rect x="{lx0}" y="{y + 6}" width="{lw}" height="6" rx="3" fill="{c["track"]}"/>')
        parts.append(f'<rect x="{lx0}" y="{y + 6}" width="{bar_w}" height="6" rx="3" fill="{c["bars"][i % len(c["bars"])]}"/>')
    parts.append(f'<text x="{lx0}" y="443" class="note">按原创仓库代码量统计</text>')

    body = "\n".join(parts)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-label="GitHub 数据：{data['total']} 次年度贡献，{data['public_repos']} 个公开仓库，{data['original_repos']} 个原创项目，获得 {data['stars']} 个 Star。">
<title>GITHUB STATS · {USER}</title>
<defs>
  <style><![CDATA[{css}]]></style>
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
  <clipPath id="card"><rect x="0" y="0" width="1200" height="480" rx="28"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect x="0" y="0" width="1200" height="480" fill="url(#bg)"/>
  <rect x="0" y="0" width="1200" height="480" fill="url(#dots)"/>
  <ellipse cx="150" cy="10" rx="460" ry="300" fill="url(#glow)"/>
</g>
<rect x="0.75" y="0.75" width="1198.5" height="478.5" rx="27.25" fill="none" stroke="{c['border']}" stroke-width="1.5"/>
{body}
</svg>
"""


# ---------------------------------------------------------------------------
# README writing block
# ---------------------------------------------------------------------------

def render_writing(items: list[dict]) -> str:
    lines = []
    for it in items:
        title = it["title"].replace("[", r"\[").replace("]", r"\]")
        line = f'- `{it["date"].strftime("%Y.%m.%d")}` · [{title}]({it["link"]})'
        if it.get("category"):
            line += f' · {it["category"]}'
        lines.append(line)
    return "\n".join(lines)


def update_readme(items: list[dict]) -> bool:
    if not README.exists():
        print("  ! README.md not found, skipping writing block", file=sys.stderr)
        return False
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(r"(<!-- WRITING:START -->)(.*?)(<!-- WRITING:END -->)", re.S)
    m = pattern.search(text)
    if not m:
        print("  ! WRITING markers not found in README.md", file=sys.stderr)
        return False
    block = render_writing(items)
    new_text = text[: m.start(2)] + "\n" + block + "\n" + text[m.end(2) :]
    if new_text == text:
        return False
    README.write_text(new_text, encoding="utf-8", newline="\n")
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    today = dt.date.today()
    print(f"==> Refreshing profile data for {USER} ({today.isoformat()})")

    print("  - repositories ...")
    repos = fetch_repos()
    # The profile repo itself (USER/USER) is not counted as a project.
    originals = [r for r in repos if not r.get("fork") and r.get("name", "").lower() != USER.lower()]
    print(f"    {len(repos)} public repos, {len(originals)} original")

    print("  - languages ...")
    lang_bytes = fetch_languages(originals)
    total_bytes = sum(lang_bytes.values()) or 1
    ranked = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    langs = [
        {"name": name, "bytes": size, "pct": max(1, round(size * 100 / total_bytes))}
        for name, size in ranked[:5]
    ]
    print("    " + ", ".join(f"{l['name']} {l['pct']}%" for l in langs))

    print("  - contribution calendar ...")
    grid, days = fetch_contributions()
    total_contrib = sum(c for _d, c in days)
    longest, current = streak_stats(days)
    print(f"    {total_contrib} contributions in {len(days)} days, best streak {longest}, current {current}")

    data = dict(
        updated=today.strftime("%Y.%m.%d"),
        total=total_contrib,
        public_repos=len(repos),
        original_repos=len(originals),
        stars=sum(int(r.get("stargazers_count") or 0) for r in originals),
        longest_streak=longest,
        langs=langs,
        grid=grid,
    )

    ASSETS.mkdir(parents=True, exist_ok=True)
    for variant in ("light", "dark"):
        svg = render_stats(data, variant)
        out = ASSETS / f"stats-{variant}.svg"
        out.write_text(svg, encoding="utf-8", newline="\n")
        print(f"  - wrote assets/{out.name} ({len(svg.encode('utf-8'))} bytes)")

    print("  - recent writing from RSS ...")
    try:
        items = fetch_writing()
        changed = update_readme(items)
        print(f"    {len(items)} posts; README {'updated' if changed else 'already up to date'}")
    except Exception as exc:  # noqa: BLE001 - the stats card should still refresh
        print(f"  ! could not refresh recent writing: {exc}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
