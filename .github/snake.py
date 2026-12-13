"""Render the public contribution calendar as a self-contained animated SVG."""
import json
import sys
from datetime import date, timedelta

COLORS = ["#292746", "#955597", "#d46d99", "#ff927f", "#ffda8f"]
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
STEP = 16
LENGTH = 6


def stats(days):
    counts = [d["contributionCount"] for d in days]
    active = sum(n > 0 for n in counts)
    # Today can still be in progress. Allow a run ending yesterday.
    if counts[-1] == 0:
        counts.pop()
    streak = 0
    for n in reversed(counts):
        if not n:
            break
        streak += 1
    return active, streak


def route(food, width):
    # Alternate vertical directions. Extend a sweep just far enough to enter
    # the next column outside its occupied interval, avoiding any U-turn.
    rows = [[y for y in range(7) if (x, y) in food] for x in range(width)] + [[]]
    y = min(rows[0], default=3)
    path = [(-1, y)]
    down = True
    for x in range(width):
        path.append((x, y))
        if rows[x]:
            target = (max if down else min)(rows[x] + rows[x + 1])
            down = not down
        else:
            target = (min if down else max)(rows[x + 1], default=3)
        while y != target:
            y += 1 if y < target else -1
            path.append((x, y))
    path.extend((x, y) for x in range(width, width + LENGTH + 1))
    return path


def render(calendar):
    total = int(calendar["totalContributions"])
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    dates = [date.fromisoformat(d["date"]) for d in days]
    if not 365 <= len(days) <= 372 or any(b - a != timedelta(days=1) for a, b in zip(dates, dates[1:])):
        raise ValueError("Expected a complete year in calendar order")
    offset = (dates[0].weekday() + 1) % 7
    cells = {(i // 7, i % 7): LEVELS.index(d["contributionLevel"])
             for i, d in enumerate(days, offset)}
    width = max(x for x, y in cells) + 1
    food = {p for p, level in cells.items() if level}
    path = route(food, width)
    arrival = {p: i for i, p in enumerate(path)}
    frames = len(path) + LENGTH + 6
    tick = min(.125, 27 / frames)
    active, streak = stats(days)
    left = (912 - STEP * width) // 2
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="912" height="208" viewBox="0 0 912 208">
<title>{total} contributions · {active} active days · {streak}-day streak</title>
<desc>GitHub activity from {dates[0]} through {dates[-1]}. Each column is one week.</desc>
<defs><clipPath id="board"><rect x="-2" y="-2" width="{width * STEP + 4}" height="116" rx="4"/></clipPath></defs>
<style>
text {{font: bold 19px monospace; fill: #f7ecff}}
@media (prefers-reduced-motion: no-preference) {{
.body {{animation: move {frames*tick:.5f}s linear infinite backwards}}
.dot {{animation-duration:{frames*tick:.5f}s; animation-delay:{-10*tick:.5f}s; animation-timing-function:step-end; animation-iteration-count:infinite}}
@keyframes move {{''']
    for i, (x, y) in enumerate(path):
        out.append(f'{100*i/frames:.4f}%{{transform:translate({x*STEP}px,{y*STEP}px)}}')
    out.append(f'''100%{{transform:translate({path[-1][0]*STEP}px,{path[-1][1]*STEP}px)}}
}}
}}
</style>
<rect width="912" height="208" rx="14" fill="#14152f"/>
<g transform="translate(47 29) scale(2)" fill="#cf9eff">
<path d="M0 0h5v5H0zM7 0h5v5H7zM0 7h5v5H0zM7 7h5v5H7z"/></g>
<text x="86" y="48">{total} contributions</text>
<g transform="translate(356 28) scale(2)" fill="#68f5d6">
<path d="M2 0h2v2h5V0h2v2h2v11H0V2h2zM2 5v6h9V5zM4 7h2v2H4zM7 7h2v2H7z" fill-rule="evenodd"/></g>
<text x="396" y="48">{active} active days</text>
<g transform="translate(652 26) scale(2)">
<path fill="#ff877e" d="M5 0h2v2h2v3h2V4h1v3h1v5h-2v2H2v-2H0V7h2V5h1v2h1V4h1z"/>
<path fill="#ffdf91" d="M6 7h1v2h2v2h1v2H9v1H4v-1H3v-2h2V9h1z"/></g>
<text x="691" y="48">{streak}-day streak</text>
<g transform="translate({left} 73)" clip-path="url(#board)">''')
    for (x, y), level in cells.items():
        rect = f'<rect x="{x*STEP+2}" y="{y*STEP+2}" width="12" height="12" rx="3"'
        out.append(f'{rect} fill="{COLORS[0]}"/>')
        if level:
            i = arrival[x, y]
            out.append(f'{rect} fill="{COLORS[level]}" class="dot" style="animation-name:d{i}"/>')
            out.append(f'<style>@keyframes d{i}{{0%{{opacity:1}}{100*i/frames:.4f}%,100%{{opacity:0}}}}</style>')
    for i, color in reversed(list(enumerate(["#bcffe3", "#72ffd7", "#4fe6c7", "#31c4b8", "#2da6aa", "#358794"]))):
        pad = i // 2
        out.append(f'<g transform="translate({(LENGTH-i)*STEP} 48)" class="body" style="animation-delay:{(i-10)*tick:.5f}s">')
        out.append(f'<rect x="{pad}" y="{pad}" width="{16-2*pad}" height="{16-2*pad}" rx="4" fill="{color}"/>')
        if i == 0:
            out.append('<path fill="#14152f" d="M10 3h3v3h-3zM10 10h3v3h-3z"/>')
        out.append('</g>')
    return '\n'.join(out) + '\n</g></svg>'


if __name__ == "__main__":
    print(render(json.load(sys.stdin)))
