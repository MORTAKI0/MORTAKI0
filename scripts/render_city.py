"""Draw the last year of contributions as an animated isometric night city."""
from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "contributions.json"
OUTPUT = ROOT / "assets" / "city.svg"

W, H = 1200, 700
TW, TH = 19, 5.6  # half-width and half-height of one tile
OX, OY = 154, 300
MAX_TOWER = 235
SKY, BLUE, PALE, AMBER, CORAL = "#08121d", "#6aacd0", "#e2f3fc", "#ffb84d", "#ff6b4a"

# Five-cell letters. The M continues the shape of the account's GitHub identicon.
GLYPHS = {
    "M": ["11011", "10101", "10001", "10001", "10001"],
    "O": ["1111", "1001", "1001", "1001", "1111"],
    "R": ["1111", "1001", "1111", "1010", "1001"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    "A": ["1111", "1001", "1111", "1001", "1001"],
    "K": ["1001", "1010", "1100", "1010", "1001"],
    "I": ["1", "1", "1", "1", "1"],
    "0": ["0110", "1001", "1001", "1001", "0110"],
}


def iso(col: float, row: float) -> tuple[float, float]:
    return OX + (col - row) * TW, OY + (col + row) * TH


def mix(a: str, b: str, t: float) -> str:
    pa, pb = (tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def poly(points, fill: str, extra: str = "") -> str:
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}"{extra}/>'


def tower(col: int, row: int, count: int, peak: int, rng: random.Random) -> tuple[str, float]:
    x, y = iso(col, row)
    hw, hh = TW * 0.84, TH * 0.84
    if count == 0:
        pts = [(x, y - hh), (x + hw, y), (x, y + hh), (x - hw, y)]
        return poly(pts, "#10202f"), 0

    ratio = (count / peak) ** 0.5
    height = 7 + ratio * (MAX_TOWER - 7)
    top = y - height
    tone = min(1.0, ratio * 1.7)
    out = [
        poly([(x - hw, top), (x, top + hh), (x, y + hh), (x - hw, y)], mix("#1b3a52", "#3f7fa6", tone)),
        poly([(x + hw, top), (x, top + hh), (x, y + hh), (x + hw, y)], mix("#122a3d", "#26577a", tone)),
    ]
    # Lit windows, skewed to follow each wall.
    slope = hh / hw
    for level in range(int((height - 6) // 9)):
        wy = top + 6 + level * 9
        for side in (-1, 1):
            for slot in (0.24, 0.62):
                if rng.random() > 0.55:
                    continue
                near = side * hw * slot
                far = side * hw * (slot + 0.2)
                ya, yb = wy + hh - abs(near) * slope, wy + hh - abs(far) * slope
                blink = ""
                if rng.random() < 0.14:
                    blink = f' class="w" style="animation-delay:-{rng.random() * 9:.1f}s"'
                out.append(poly([(x + near, ya), (x + far, yb), (x + far, yb + 4), (x + near, ya + 4)], AMBER, blink))
    roof = [(x, top - hh), (x + hw, top), (x, top + hh), (x - hw, top)]
    out.append(poly(roof, mix("#3d7295", "#a5d8f2", tone)))
    out.append(poly(roof, PALE, f' class="p" style="animation-delay:{3 + col * 0.055 + row * 0.03:.2f}s"'))
    delay = 0.2 + col * 0.028 + row * 0.03
    return f'<g class="b" style="animation-delay:{delay:.2f}s">{"".join(out)}</g>', height


def wordmark(text: str, right: float, top: float, cell: float) -> str:
    cols = sum(len(GLYPHS[c][0]) + 1 for c in text) - 1
    x = right - cols * cell
    out = []
    for index, char in enumerate(text):
        glyph = GLYPHS[char]
        fill = BLUE if index == 0 else PALE
        for r, line in enumerate(glyph):
            for c, bit in enumerate(line):
                if bit == "1":
                    delay = 0.1 + index * 0.1 + (4 - r) * 0.07 + c * 0.02
                    out.append(
                        f'<rect class="d" style="animation-delay:{delay:.2f}s" x="{x + c * cell:.1f}" '
                        f'y="{top + r * cell:.1f}" width="{cell + 0.4}" height="{cell + 0.4}" fill="{fill}"/>'
                    )
        x += (len(glyph[0]) + 1) * cell
    return "".join(out)


def drone(path: str, seconds: float, offset: float, parcel: str) -> str:
    return (
        f'<g class="fly"><path d="M-13 0H13M-13-4V0M13-4V0" stroke="{PALE}" stroke-width="2.5" fill="none"/>'
        '<path d="M-20-5H-6M6-5H20" stroke="#8fb4c8" stroke-width="1.5"/>'
        f'<rect x="-6" y="2" width="12" height="10" fill="{parcel}"/>'
        f'<animateMotion dur="{seconds}s" begin="-{offset}s" repeatCount="indefinite" path="{path}"/></g>'
    )


def main() -> None:
    payload = json.loads(INPUT.read_text(encoding="utf-8"))
    days = {item["date"]: int(item["count"]) for item in payload["days"]}
    stats = payload["stats"]
    last = date.fromisoformat(max(days))
    first = last - timedelta(days=(last.weekday() + 1) % 7) - timedelta(weeks=52)
    peak = max(1, max(days.values()))
    best_key = max(days, key=lambda key: days[key])
    rng = random.Random(7)  # fixed seed keeps daily diffs small

    towers, labels, best = [], [], (0.0, 0.0)
    cells = [(c, r) for c in range(53) for r in range(7)]
    for col, row in sorted(cells, key=lambda cr: (cr[0] + cr[1], cr[1])):
        day = first + timedelta(days=col * 7 + row)
        if day.isoformat() not in days:
            continue
        svg, height = tower(col, row, days[day.isoformat()], peak, rng)
        towers.append(svg)
        if day.isoformat() == best_key:
            x, y = iso(col, row)
            best = (x, y - height)
    for col in range(1, 52):
        day = first + timedelta(weeks=col)
        if day.day <= 7:
            x, y = iso(col, 7.6)
            labels.append(f'<text x="{x:.0f}" y="{y + 20:.0f}" class="m">{day:%b}</text>')

    stars = "".join(
        f'<rect x="{rng.randrange(W)}" y="{rng.randrange(330)}" width="2" height="2" fill="{BLUE}" '
        f'opacity="{rng.uniform(0.2, 0.8):.2f}"/>'
        for _ in range(90)
    )
    cars = []
    for lane, colour, count, forward in ((-1.3, CORAL, 5, True), (7.1, AMBER, 7, False)):
        a, b = iso(-1, lane), iso(53.5, lane)
        if not forward:
            a, b = b, a
        for i in range(count):
            dur = 13 + i * 1.7
            cars.append(
                f'<rect x="-5" y="-1.5" width="10" height="3" fill="{colour}">'
                f'<animateMotion dur="{dur:.1f}s" begin="-{i * 3.1:.1f}s" repeatCount="indefinite" rotate="auto" '
                f'path="M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}"/></rect>'
            )

    bx, by = best
    total, longest = int(stats["total"]), int(stats["longest_streak"])
    best_day = date.fromisoformat(best_key)
    # Keep the tallest-tower label inside the canvas.
    flip = bx > W - 330
    lx, anchor = (bx - 16, "end") if flip else (bx + 16, "start")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">MORTAKI0: a city built from a year of commits</title>
<desc id="d">{total:,} contributions in the last year. Every tower is one day, and its height is that day's contribution count.</desc>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{PALE}}}
.m{{font-size:15px;fill:#7fa3b8}}
.b{{transform-box:fill-box;transform-origin:50% 100%;animation:rise .9s cubic-bezier(.16,1,.3,1) backwards}}
.d{{animation:drop .55s cubic-bezier(.16,1,.3,1) backwards}}
.p{{opacity:0;animation:pulse 7s linear infinite}}
.w{{animation:blink 9s steps(1) infinite}}
.s{{transform-origin:{bx:.1f}px {by:.1f}px;animation:sweep 11s ease-in-out infinite alternate}}
.i{{animation:fade .8s 2.4s backwards}}
@keyframes rise{{from{{transform:scaleY(0)}}}}
@keyframes drop{{from{{transform:translateY(-190px);opacity:0}}}}
@keyframes pulse{{0%,9%,100%{{opacity:0}}3%{{opacity:.95}}}}
@keyframes blink{{0%,100%{{opacity:1}}40%{{opacity:.12}}62%{{opacity:1}}}}
@keyframes sweep{{from{{transform:rotate(-38deg)}}to{{transform:rotate(34deg)}}}}
@keyframes fade{{from{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.fly{{display:none}}}}
</style>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{SKY}"/><stop offset=".75" stop-color="#12304a"/><stop offset="1" stop-color="#0c1d2c"/></linearGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{AMBER}" stop-opacity=".5"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
<g class="s"><polygon points="{bx:.0f},{by:.0f} {bx - 46:.0f},{by - 520:.0f} {bx + 46:.0f},{by - 520:.0f}" fill="url(#beam)"/></g>
{wordmark("MORTAKI0", 1156, 48, 17)}
<text x="1156" y="172" text-anchor="end" font-size="22" class="i">Abdelilah Mortaki builds tools for coding agents</text>
{"".join(towers)}
{"".join(labels)}
{"".join(cars)}
<g class="i"><circle cx="{bx:.1f}" cy="{by - 5:.1f}" r="5" fill="{CORAL}"/>
<text x="{lx:.0f}" y="{by - 8:.0f}" text-anchor="{anchor}" font-size="19">{days[best_key]:,} on {best_day.day} {best_day:%B}</text></g>
{drone("M-40 250C240 90 520 330 760 300S1120 260 1250 380", 19, 4, CORAL)}
{drone("M1240 260C980 330 700 190 420 260S90 160-50 210", 26, 11, AMBER)}
<g class="i"><text x="44" y="566" font-size="68" font-weight="700">{total:,}</text>
<text x="46" y="600" font-size="22">contributions in one year</text>
<text x="46" y="646" font-size="18" style="fill:#a9c8d9">One tower per day. Longest streak: {longest} days.</text></g>
</svg>
'''
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUTPUT} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
