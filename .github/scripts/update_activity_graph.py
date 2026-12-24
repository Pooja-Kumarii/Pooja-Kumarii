import urllib.request, re, datetime, collections, pathlib

USER = "Pooja-Kumarii"
url = f"https://github.com/users/{USER}/contributions"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
days = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
tips = re.findall(r"(\d+|No) contributions? on ", html)
records = []
for (date, _level), count in zip(days, tips):
    records.append((datetime.date.fromisoformat(date), 0 if count == "No" else int(count)))
records.sort()
total = sum(c for _, c in records)
# Weekly sums, Sunday-start weeks
weeks = collections.OrderedDict()
for date, count in records:
    start = date - datetime.timedelta(days=(date.weekday() + 1) % 7)
    weeks[start] = weeks.get(start, 0) + count
points_data = list(weeks.items())
peak = max([v for _, v in points_data] + [1])

W, H = 880, 260
left, right, top, bottom = 46, 24, 54, 42
plot_w, plot_h = W - left - right, H - top - bottom
pts = []
for i, (_d, v) in enumerate(points_data):
    x = left + plot_w * i / max(len(points_data) - 1, 1)
    y = top + plot_h - (v / peak) * plot_h
    pts.append((x, y))
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
area = f"{left},{top+plot_h} " + line + f" {left+plot_w},{top+plot_h}"
grid = ""
for frac in (0, 0.25, 0.5, 0.75, 1):
    y = top + plot_h * frac
    val = round(peak * (1 - frac))
    grid += f'<line x1="{left}" y1="{y:.0f}" x2="{left+plot_w}" y2="{y:.0f}" stroke="#D7EEFA" stroke-width="1"/>'
    grid += f'<text x="{left-8}" y="{y+4:.0f}" text-anchor="end" font-size="11" fill="#5A6E82">{val}</text>'
months = ""
seen = set()
for i, (d, _v) in enumerate(points_data):
    key = (d.year, d.month)
    if key not in seen and d.day <= 7:
        seen.add(key)
        x = left + plot_w * i / max(len(points_data) - 1, 1)
        months += f'<text x="{x:.0f}" y="{H-14}" text-anchor="middle" font-size="11" fill="#5A6E82">{d.strftime("%b")}</text>'
circles = "".join(
    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#FFFFFF" stroke="#3896CD" stroke-width="2"/>'
    for x, y in pts[::4]
)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub activity graph">
<rect width="{W}" height="{H}" rx="14" fill="#F0F9FF"/>
<style>
  text {{ font-family: 'Segoe UI', Arial, sans-serif; }}
  .line {{ stroke-dasharray: 2400; stroke-dashoffset: 2400; animation: draw 2.4s ease forwards; }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
</style>
<text x="{left}" y="30" font-size="17" font-weight="600" fill="#12344E">Contribution Activity</text>
<text x="{W-right}" y="30" text-anchor="end" font-size="13" fill="#0369A1">{total} contributions in the last year</text>
{grid}
<polygon points="{area}" fill="#BAE6FD" opacity="0.55"/>
<polyline class="line" points="{line}" fill="none" stroke="#3896CD" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
{circles}
{months}
</svg>
'''
pathlib.Path("activity-graph.svg").write_text(svg)
print(f"Wrote activity-graph.svg: {total} contributions, {len(points_data)} weeks, peak {peak}")
