#!/usr/bin/env python3
"""
Generate the contribution activity card (weekly bars, past year) as an SVG.

Served straight from the repo, so it does not depend on a third-party image host.

Usage:
    python scripts/gen_activity.py <github_user> <output_svg_path>

Data source:
    With GITHUB_TOKEN set (GitHub Actions), the GraphQL contribution calendar.
    Without a token (local runs), the public contributions page.
If the data cannot be read, the script exits with an error and the existing
card is left untouched.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

# Theme, must match scripts/gen_stats.py and the README (Amber Blueprint).
BG, GRID, FRAME = "#0E0D0B", "#1C1A15", "#3A3227"
AMBER, TEXT, MUTED = "#FF8A1F", "#F2EDE4", "#B8AE9C"
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',monospace"

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "profile-activity-card", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def from_graphql(user, token):
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    res = json.loads(fetch("https://api.github.com/graphql", body,
                           {"Authorization": f"Bearer {token}"}))
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {d["date"]: d["contributionCount"]
            for w in cal["weeks"] for d in w["contributionDays"]}


def from_page(user):
    html = fetch(f"https://github.com/users/{user}/contributions")
    dates = {}
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        dates[re.search(r'\bid="([^"]+)"', tag)[1]] = re.search(r'data-date="([^"]+)"', tag)[1]
    days = {}
    for cell, tip in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([^<]*)', html):
        m = re.match(r"(No|[\d,]+) contributions?\b", tip)
        if cell in dates and m:
            days[dates[cell]] = 0 if m[1] == "No" else int(m[1].replace(",", ""))
    if len(days) != len(dates):
        raise RuntimeError("the contributions page format has changed")
    return days


def weekly(days):
    """Return [(week start on Sunday, total)] in date order."""
    weeks = {}
    for iso, n in days.items():
        d = dt.date.fromisoformat(iso)
        start = d - dt.timedelta(days=(d.weekday() + 1) % 7)
        weeks[start] = weeks.get(start, 0) + n
    return sorted(weeks.items())


def axis(peak):
    """Return (top of axis, step) using whole numbers and at most 4 intervals."""
    step, scale = 1, 1
    while True:
        for m in (1, 2, 5):
            step = m * scale
            if step * 4 >= peak:
                return max(step * -(-peak // step), step), step
        scale *= 10


def build_svg(user, days):
    weeks = weekly(days)
    total, active = sum(days.values()), sum(1 for n in days.values() if n)
    peak = max(n for _, n in weeks)
    top, step = axis(peak)
    W, H, L, R, T, B = 900, 320, 72, 860, 128, 266
    slot = (R - L) / len(weeks)
    bar = slot - 3
    summary = f"{total:,} contribution{'' if total == 1 else 's'} in the past year"
    detail = f"{active} active day{'' if active == 1 else 's'} · weekly totals"
    out = [f'''<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Contribution activity for {user}: {summary}, {detail}">
  <defs>
    <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M20 0 L0 0 0 20" fill="none" stroke="{GRID}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="{W}" height="{H}" rx="4" fill="{BG}"/>
  <rect width="{W}" height="{H}" rx="4" fill="url(#grid)"/>
  <rect x="8" y="8" width="{W-16}" height="{H-16}" fill="none" stroke="{FRAME}" stroke-width="1.5"/>
  <g stroke="{AMBER}" stroke-width="2" opacity="0.6" fill="none">
    <path d="M18 50 V18 H50"/><path d="M{W-50} 18 H{W-18} V50"/>
    <path d="M18 {H-50} V{H-18} H50"/><path d="M{W-50} {H-18} H{W-18} V{H-50}"/>
  </g>
  <text x="40" y="52" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{AMBER}" font-weight="600">FIG. 13B · CONTRIBUTION ACTIVITY</text>
  <text x="40" y="82" font-family="{SANS}" font-size="22" font-weight="700" fill="{TEXT}">{summary}</text>
  <text x="{R}" y="82" text-anchor="end" font-family="{SANS}" font-size="14" fill="{MUTED}">{detail}</text>
''']
    for v in range(0, top + 1, step):
        y = B - (B - T) * v / top
        out.append(f'  <line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="{FRAME}"/>\n'
                   f'  <text x="{L-10}" y="{y+4:.1f}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{MUTED}">{v}</text>\n')
    labelled = False
    for i, (start, n) in enumerate(weeks):
        x = L + i * slot + 1.5
        # Month label under the week that contains the 1st of the month.
        end = start + dt.timedelta(days=6)
        if end.day <= 7 and i < len(weeks) - 1:
            out.append(f'  <text x="{x:.1f}" y="{B+22}" font-family="{SANS}" font-size="12" fill="{MUTED}">{end:%b}</text>\n')
        if not n:
            continue
        h = (B - T) * n / top
        r = min(4, bar / 2, h)
        out.append(f'  <path d="M{x:.1f} {B} V{B-h+r:.1f} q0 {-r:.1f} {r:.1f} {-r:.1f} H{x+bar-r:.1f} '
                   f'q{r:.1f} 0 {r:.1f} {r:.1f} V{B} Z" fill="{AMBER}"/>\n')
        if n == peak and not labelled:
            labelled = True
            out.append(f'  <text x="{x+bar/2:.1f}" y="{B-h-7:.1f}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{TEXT}">{n}</text>\n')
    out.append("</svg>\n")
    return "".join(out)


def main():
    user, path = sys.argv[1], sys.argv[2]
    token = os.environ.get("GITHUB_TOKEN")
    days = from_graphql(user, token) if token else from_page(user)
    if not days:
        raise RuntimeError("no contribution data returned")
    svg = build_svg(user, days)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"wrote {path}: {sum(days.values())} contributions over {len(days)} days "
          f"({'GraphQL' if token else 'public page'})")


if __name__ == "__main__":
    main()
