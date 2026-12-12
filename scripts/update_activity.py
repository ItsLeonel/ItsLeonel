"""Refresh the profile's two activity cards using public GitHub data."""

from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


OWNER = "ItsLeonel"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
PALETTE = ("#193331", "#155238", "#247c48", "#38a95a", "#79df89")


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.tips = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-date" in attrs and "data-level" in attrs:
            self.days[attrs["data-date"]] = (attrs["id"], int(attrs["data-level"]))
        if tag == "tool-tip":
            self.target = attrs.get("for")

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None

    def handle_data(self, data):
        if self.target:
            self.tips[self.target] = self.tips.get(self.target, "") + data

    def entries(self, end):
        current = end.replace(month=1, day=1)
        days = []
        while current <= end:
            key, level = self.days[current.isoformat()]
            count = re.match(r"(No|[\d,]+) contributions? on ", self.tips[key].strip())
            if not count or level not in range(5):
                raise ValueError(f"Unrecognized GitHub calendar entry for {current}")
            amount = 0 if count[1] == "No" else int(count[1].replace(",", ""))
            if bool(level) != bool(amount):
                raise ValueError(f"Inconsistent GitHub activity for {current}")
            days.append((current, level, amount))
            current += timedelta(days=1)
        return days


def fetch(url):
    request = Request(url, headers={"User-Agent": "ItsLeonel-profile", "Accept-Language": "en-US"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def draw(days, repos, mobile):
    start, end = days[0][0], days[-1][0]
    total = sum(count for _, _, count in days)
    active = sum(count > 0 for _, _, count in days)
    best = streak = 0
    for _, _, count in days:
        streak = streak + 1 if count else 0
        best = max(best, streak)
    width, height = (402, 184) if mobile else (960, 185)
    x, y, pitch = (17, 50, 6.9) if mobile else (22, 57, 12.7)
    line = 7 if mobile else 11
    labels, squares = [], []
    offset = (start.weekday() + 1) % 7
    for i, (day, level, _) in enumerate(days):
        column, row = divmod(i + offset, 7)
        left = x + column * pitch
        if day.day == 1:
            labels.append(f'<text x="{left:.1f}" y="{y-5}">{day:%b}</text>')
        squares.append(f'<rect x="{left:.1f}" y="{y+row*line}" width="{pitch-1.6:.1f}" height="{line-1.5}" rx="1.2" fill="{PALETTE[level]}"/>')
    stats = [(total, "Contributions"), (active, "Active days"), (repos, "Public repos"), (best, "Longest streak¹")]
    metrics = []
    for i, (number, name) in enumerate(stats):
        left = 17 + 95*i if mobile else 705 + 123*(i % 2)
        baseline = 127 if mobile else 64 + 57*(i // 2)
        metrics.append(f'<text x="{left}" y="{baseline}" fill="#eff7ff" font-size="24" font-weight="700">{number}</text>'
                       f'<text x="{left}" y="{baseline+16}" fill="#b5c7d7" font-size="11.5">{name}</text>')
    stamp = f"{start:%b} 1 – {end:%b} {end.day}, {end.year}"
    footer = "¹ Consecutive active days in the period shown"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">GitHub activity · {stamp}</title>
  <desc id="desc">{total} contributions on {active} days, {repos} public repositories. Longest streak in this period: {best} days.</desc>
  <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="14" fill="#0c1722" stroke="#30485b"/>
  <g font-family="Segoe UI,Arial,sans-serif">
    <text x="{x}" y="25" fill="#d6e8f5" font-size="14" font-weight="600">{stamp}</text>
    <g fill="#a4bbce" font-size="{9 if mobile else 11}">{''.join(labels)}</g>
    {''.join(metrics)}
    <text x="{x}" y="{height-12}" fill="#a4bbce" font-size="11">{footer}</text>
  </g>
  <g>{''.join(squares)}</g>
</svg>
'''


def main():
    end = datetime.now(timezone.utc).date()
    start = date(end.year, 1, 1)
    calendar = Calendar()
    calendar.feed(fetch(f"https://github.com/users/{OWNER}/contributions?from={start}&to={end}"))
    days = calendar.entries(end)
    repos = json.loads(fetch(f"https://api.github.com/users/{OWNER}"))["public_repos"]
    if type(repos) is not int or repos < 0:
        raise ValueError("Invalid public repository count")
    for name, mobile in (("activity.svg", False), ("activity-mobile.svg", True)):
        (ASSETS / name).write_text(draw(days, repos, mobile), encoding="utf-8")


if __name__ == "__main__":
    main()
