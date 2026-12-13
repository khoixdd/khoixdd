"""Render a time-of-day landscape and an animated pixel cat."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Sky, glow, sun, ridges, water, reflections, trees and clouds in dusk.svg.
BASE = "131331 47387d ef7896 ffbd89 ff945e ff6382 fff8bc ff8474 895083 513775 302556 936096 604d8a f59c9f ffd79f 211d43 10132b ffb3ad"
PALETTES = {
    "dawn": "504681 a87bbb ffad99 ffe7b5 ffd896 ff987c fffddb ffc577 b7769a 885f96 614875 d385a6 986da0 ffc58d fff1bb 40365f 211f41 ffdfcc",
    "day": "1463ad 429ed5 92e5e9 cafff2 fff4ac 98f3ff ffffe5 ffeaaa 62aac5 3885ae 25628b 47b6d4 2387b9 a5faff ffffe1 184767 102c4b ffffff",
    "dusk": BASE,
    "night": "060b26 151645 303977 475da2 8cdaff 5e8cff ffffff b6eaff 374580 232d64 1c2553 384e90 233471 75b3f4 c7f8ff 121738 080c23 7770b7",
}

CAT = """
..##.......##..
..#o#.....#o#..
..#po#####op#..
..#pooososoop#.
.#sooooosooos#.
.#ooooooooooo#.
.#oowwwwwwwoo#.
.#oowwwpwwwoo#.
.#ppwwwwwwwpp#.
..#wwwwwwwww#..
...#########...
...#mmmmmmm#...
...#oowwwwo#...
...#sowwwwos#..
..#ooowwwwoo#..
..#sowwwwwwos#.
..#ooww##wwoo#.
..############.
""".strip().splitlines()
COLORS = {"#":"16122f", "o":"ffae60", "p":"ff8284", "s":"db653f", "w":"fff0d7", "m":"57f4cd"}


def pet(sleeping):
    pixels = []
    for symbol, color in COLORS.items():
        d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(CAT)
                    for x, pixel in enumerate(row) if pixel == symbol)
        pixels.append(f'<path fill="#{color}" d="{d}"/>')
    eyes = 'M3 6h3v1H3zM10 6h3v1h-3z' if sleeping else 'M4 5h2v2H4zM10 5h2v2h-2z'
    dream = '<path class="dream" fill="#cbffff" d="M16 0h3v2h-2v1h2v1h-3V2h2V1h-2z"/>' if sleeping else ''
    return f"""
<style>
@media (prefers-reduced-motion:no-preference) {{
  .cat {{animation: hop 6s steps(6) infinite}}
  .tail {{animation: wag 2s steps(5) infinite alternate;transform-origin:13px 16px}}
  .eyes {{animation: blink 4s step-end infinite;transform-origin:8px 6px}}
  .dream {{animation: float 3s steps(7) infinite}}
}}
@keyframes hop {{0%,14%,26%,31%,41%,100%{{transform:translateY(0)}}20%{{transform:translateY(-6px)}}36%{{transform:translateY(-3px)}}}}
@keyframes wag {{to{{transform:rotate(25deg)}}}}
@keyframes blink {{94%{{transform:scaleY(.35)}}98%{{transform:scaleY(1)}}}}
@keyframes float {{to{{transform:translate(3px,-6px);opacity:0}}}}
</style>
<g transform="translate(222 50) scale(2)" shape-rendering="crispEdges">
<path fill="#080b21" d="M0 17h19v2H0z"/>
<g class="{'sleep' if sleeping else 'cat'}">
<g class="tail">
<path fill="#16122f" d="M12 14h4v-4h4v6h-2v2h-6z"/>
<path fill="#ffae60" d="M12 15h5v-4h2v4h-2v2h-5z"/>
<path fill="#fff0d7" d="M17 11h2v2h-2z"/>
</g>
{''.join(pixels)}
<path class="{'closed' if sleeping else 'eyes'}" fill="#16122f" d="{eyes}"/>
{dream}
</g></g>"""


def render(hour):
    phase = "dawn" if 5 <= hour < 8 else "day" if 8 <= hour < 17 else "dusk" if 17 <= hour < 19 else "night"
    svg = (Path(__file__).resolve().parents[1] / "assets/dusk.svg").read_text()
    svg = svg.replace("sunset in the mountains", f"{phase} in the mountains with a pixel cat")
    if phase in ("dawn", "day"):
        start = svg.index('<path fill="#837cbc"')
        svg = svg[:start] + svg[svg.index('<path fill="url(#sun)"'):]
    if phase in ("day", "night"):
        sky = ('<circle cx="334" cy="28" r="18" fill="url(#sun)"/>' if phase == "day" else
               '<path fill="url(#sun)" d="M338 10A19 19 0 1 0 352 37A18 18 0 0 1 338 10Z"/>')
        start = svg.index('<path fill="url(#sun)"')
        svg = svg[:start] + sky + svg[svg.index("\n", start):]
        svg = svg.replace('cy="57"', 'cy="28"')
    for old, new in zip(BASE.split(), PALETTES[phase].split(), strict=True):
        svg = svg.replace("#" + old, "#" + new)
    svg = svg.replace('<text x="25"', '<text stroke="#201d49" stroke-width="1.5" paint-order="stroke" x="25"')
    return svg.replace('</g></svg>', pet(phase == "night") + '</g></svg>')


if __name__ == "__main__":
    print(render(datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).hour))
