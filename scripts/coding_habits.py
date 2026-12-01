#!/usr/bin/env python3
"""Render commit activity by hour of day and day of week as a dark SVG.

Data: GitHub commit search API (public, non-fork repositories), up to the
1,000 most recent commits authored by USER. Author timestamps keep the
author's own UTC offset when GitHub provides it; otherwise they are converted
to TZ. No third-party dependencies.

Replaces the lowlighter/metrics habits plugin, which crashes since GitHub
removed the commit list from PushEvent payloads in the Events API.

Usage: GITHUB_TOKEN=... python3 scripts/coding_habits.py USER OUTPUT.svg [TZ]
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape
from zoneinfo import ZoneInfo

API = "https://api.github.com/search/commits"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def fetch_dates(user, token):
    dates = []
    for page in range(1, 11):  # search API returns at most 1,000 results
        url = f"{API}?q=author:{user}&sort=author-date&order=desc&per_page=100&page={page}"
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "profile-coding-habits",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        })
        with urllib.request.urlopen(req, timeout=30) as resp:
            items = json.load(resp).get("items", [])
        dates += [i["commit"]["author"]["date"] for i in items]
        if len(items) < 100:
            break
    return dates


def bucket(dates, tz):
    hours, days = [0] * 24, [0] * 7
    for d in dates:
        dt = datetime.fromisoformat(d.replace("Z", "+00:00"))
        if d.endswith("Z") or dt.utcoffset().total_seconds() == 0:
            dt = dt.astimezone(tz)  # no author offset available: use configured TZ
        hours[dt.hour] += 1
        days[dt.weekday()] += 1
    return hours, days


def bars(values, labels, x0, y0, width, height, color):
    out, n, peak = [], len(values), max(values) or 1
    slot = width / n
    bw = slot * 0.66
    for i, v in enumerate(values):
        h = 0 if v == 0 else max(2.0, v / peak * height)
        x = x0 + i * slot + (slot - bw) / 2
        out.append(f'<rect x="{x:.1f}" y="{y0 + height - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="2" '
                   f'fill="{color}" opacity="{0.45 + 0.55 * v / peak:.2f}"><title>{labels[i]}: {v}</title></rect>')
        if labels[i]:
            out.append(f'<text x="{x + bw / 2:.1f}" y="{y0 + height + 14}" class="axis">{labels[i]}</text>')
    out.append(f'<line x1="{x0}" y1="{y0 + height + 0.5}" x2="{x0 + width}" y2="{y0 + height + 0.5}" stroke="#30363d"/>')
    return out


def render(hours, days, total, oldest):
    W, H = 960, 250
    peak_h = max(range(24), key=lambda h: hours[h]) if total else None
    peak_d = DAYS[max(range(7), key=lambda d: days[d])] if total else None
    hour_labels = [f"{h:02d}" if h % 3 == 0 else "" for h in range(24)]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Commit activity by hour of day and day of week">',
         '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;fill:#8b949e;font-size:12px}'
         '.h{fill:#58a6ff;font-size:16px}.v{fill:#c9d1d9}.axis{text-anchor:middle;font-size:11px}</style>',
         f'<rect width="{W}" height="{H}" rx="10" fill="#0d1117"/>',
         '<text x="16" y="30" class="h">Coding habits</text>']
    if not total:
        s.append('<text x="16" y="70" class="v">No public commits found yet.</text>')
    else:
        s.append(f'<text x="16" y="52">Peak hour <tspan class="v">{peak_h:02d}:00</tspan>  ·  '
                 f'Most active day <tspan class="v">{peak_d}</tspan></text>')
        s.append('<text x="16" y="82" class="v">Commits by hour of day</text>')
        s += bars(hours, hour_labels, 16, 92, 560, 110, "#39d353")
        s.append('<text x="612" y="82" class="v">Commits by day of week</text>')
        s += bars(days, DAYS, 612, 92, 332, 110, "#2dd4bf")
    s.append(f'<text x="16" y="{H - 12}" font-size="11">Based on {total} public commits'
             f'{" since " + escape(oldest) if oldest else ""} · author local time where recorded · updated {datetime.now(timezone.utc):%Y-%m-%d} UTC</text>')
    s.append('</svg>')
    return "\n".join(s) + "\n"


def main():
    user, out = sys.argv[1], sys.argv[2]
    tz = ZoneInfo(sys.argv[3] if len(sys.argv) > 3 else "UTC")
    if os.environ.get("HABITS_FIXTURE"):  # local preview only
        with open(os.environ["HABITS_FIXTURE"]) as f:
            dates = json.load(f)
    else:
        dates = fetch_dates(user, os.environ.get("GITHUB_TOKEN", ""))
    hours, days = bucket(dates, tz)
    oldest = min(dates)[:10] if dates else ""
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render(hours, days, len(dates), oldest))
    print(f"{len(dates)} commits -> {out}")


if __name__ == "__main__":
    main()
