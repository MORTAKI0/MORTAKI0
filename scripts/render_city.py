"""Draw the last year of contributions as an animated isometric night city."""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "contributions.json"

TW, TH = 19, 5.6  # half-width and half-height of one tile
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


@dataclass(frozen=True)
class View:
    """One layout of the scene. Phones get a taller canvas and fewer weeks."""

    file: str
    width: int
    height: int
    weeks: int
    origin: tuple[int, int]
    name: tuple[int, int, int]  # right edge, top, cell size
    tagline: tuple[int, int]  # baseline, font size
    bug: tuple[int, int]
    stats: tuple[int, int]
    note: str
    drones: tuple[str, str]
    rockets: tuple[tuple[int, int], ...]


WIDE = View(
    "city.svg", 1200, 700, 53, (154, 300), (1156, 48, 17), (172, 22), (170, 62), (44, 566),
    "One tower per day. Longest streak: {longest} days.",
    ("M-40 250C240 90 520 330 760 300S1120 260 1250 380", "M1240 260C980 330 700 190 420 260S90 160-50 210"),
    ((420, 250), (640, 290), (860, 250)),
)
PHONE = View(
    "city-phone.svg", 640, 940, 24, (152, 580), (606, 44, 12), (138, 19), (70, 210), (36, 846),
    "One tower per day, last 24 weeks shown.",
    ("M-40 480C120 380 300 470 420 420S600 380 690 430", "M690 380C520 450 380 330 240 420S60 380-50 440"),
    ((300, 330), (430, 250), (560, 340)),
)


def iso(view: View, col: float, row: float) -> tuple[float, float]:
    return view.origin[0] + (col - row) * TW, view.origin[1] + (col + row) * TH


def mix(a: str, b: str, t: float) -> str:
    pa, pb = (tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def poly(points, fill: str, extra: str = "") -> str:
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}"{extra}/>'


def tower(view: View, col: int, row: int, count: int, peak: int, rng: random.Random) -> tuple[str, float]:
    x, y = iso(view, col, row)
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


BUG = [
    "00100000100",
    "10010001001",
    "10111111101",
    "11101110111",
    "11111111111",
    "01111111110",
    "00100000100",
    "01000000010",
]


def particles(cx: float, cy: float, colour: str, css: str, reach: int, size: int, style: str = "") -> str:
    """A ring of pixels that flies outwards."""
    out = []
    for i in range(18):
        angle = math.tau * i / 18
        far = reach * (1 if i % 2 else 0.6)
        out.append(
            f'<rect class="{css}" style="--x:{math.cos(angle) * far:.0f}px;--y:{math.sin(angle) * far:.0f}px;{style}" '
            f'x="{cx - size / 2:.0f}" y="{cy - size / 2:.0f}" width="{size}" height="{size}" fill="{colour}"/>'
        )
    return "".join(out)


def battle(view: View, bx: float, by: float, rng: random.Random) -> str:
    """The bug lands and shoots, the lights go out, the tallest tower answers, the city celebrates."""
    cell = 15
    left, top = view.bug
    cx, cy = left + 5.5 * cell, top + 4 * cell
    pixels = []
    for r, line in enumerate(BUG):
        for c, bit in enumerate(line):
            if bit == "1":
                dx = (c - 5) * 34 + rng.randint(-30, 30)
                dy = (r - 3.5) * 30 + rng.randint(-20, 40)
                pixels.append(
                    f'<rect class="x" style="--x:{dx:.0f}px;--y:{dy:.0f}px" x="{left + c * cell}" '
                    f'y="{top + r * cell}" width="{cell + 0.3}" height="{cell + 0.3}"/>'
                )
    shots = []
    for i, share in enumerate((0.2, 0.45, 0.7)):
        tx, ty = iso(view, view.weeks * share, 3)
        ty -= 30
        delay = f"animation-delay:{4 + i * 0.75:.2f}s"
        shots.append(
            f'<rect class="bolt" style="--x:{tx - cx:.0f}px;--y:{ty - cy - 40:.0f}px;{delay}" '
            f'x="{cx - 7:.0f}" y="{cy + 40:.0f}" width="14" height="14" fill="{CORAL}"/>'
            + particles(tx, ty, AMBER if i % 2 else CORAL, "hit", 60, 8, delay)
        )
    rockets = "".join(
        particles(x, y, colour, "boom", 95, 7, f"animation-delay:{4 + i * 0.6:.1f}s")
        + particles(x, y, PALE, "boom", 50, 5, f"animation-delay:{4.12 + i * 0.6:.2f}s")
        for i, ((x, y), colour) in enumerate(zip(view.rockets, (AMBER, CORAL, BLUE)))
    )
    beam = f"M{bx:.0f} {by - 5:.0f}L{cx:.0f} {cy:.0f}"
    return (
        f'<g class="bug"><g class="hover" fill="{CORAL}">{"".join(pixels)}</g>{"".join(shots)}'
        f'<circle class="charge" cx="{bx:.0f}" cy="{by - 5:.0f}" r="26" fill="{AMBER}"/>'
        f'<path class="laser" d="{beam}" stroke="{AMBER}" stroke-width="12"/>'
        f'<path class="laser" d="{beam}" stroke="#fff" stroke-width="4"/>'
        f'<rect class="flash" width="{view.width}" height="{view.height}" fill="{PALE}"/>{rockets}'
        f'<text class="found" x="{cx}" y="{top + 160}" text-anchor="middle" font-size="22">bug found</text>'
        f'<text class="fixed" x="{cx}" y="{cy + 8}" text-anchor="middle" font-size="32" font-weight="700">bug fixed</text></g>'
    )


def draw(view: View, payload: dict) -> None:
    W, H = view.width, view.height
    days = {item["date"]: int(item["count"]) for item in payload["days"]}
    stats = payload["stats"]
    last = date.fromisoformat(max(days))
    first = last - timedelta(days=(last.weekday() + 1) % 7) - timedelta(weeks=view.weeks - 1)
    peak = max(1, max(days.values()))
    # The laser fires from the tallest tower that this layout shows.
    best_key = max((d for d in days if date.fromisoformat(d) >= first), key=lambda key: days[key])
    rng = random.Random(7)  # fixed seed keeps daily diffs small

    towers, labels, best = [], [], (0.0, 0.0)
    cells = [(c, r) for c in range(view.weeks) for r in range(7)]
    for col, row in sorted(cells, key=lambda cr: (cr[0] + cr[1], cr[1])):
        day = first + timedelta(days=col * 7 + row)
        if day.isoformat() not in days:
            continue
        svg, height = tower(view, col, row, days[day.isoformat()], peak, rng)
        towers.append(svg)
        if day.isoformat() == best_key:
            x, y = iso(view, col, row)
            best = (x, y - height)
    for col in range(1, view.weeks - 1):
        day = first + timedelta(weeks=col)
        if day.day <= 7:
            x, y = iso(view, col, 7.6)
            labels.append(f'<text x="{x:.0f}" y="{y + 20:.0f}" class="m">{day:%b}</text>')

    stars = "".join(
        f'<rect x="{rng.randrange(W)}" y="{rng.randrange(view.origin[1] + 30)}" width="2" height="2" fill="{BLUE}" '
        f'opacity="{rng.uniform(0.2, 0.8):.2f}"/>'
        for _ in range(90)
    )
    cars = []
    for lane, colour, count, forward in ((-1.3, CORAL, 5, True), (7.1, AMBER, 7, False)):
        a, b = iso(view, -1, lane), iso(view, view.weeks + 0.5, lane)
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
    right, name_top, cell = view.name
    tag_y, tag_size = view.tagline
    sx, sy = view.stats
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
.hover{{animation:arrive 16s 4s infinite backwards}}
.x{{transform-box:fill-box;transform-origin:center;animation:burst 16s 4s infinite backwards}}
.laser{{opacity:0;animation:laser 16s 4s infinite}}
.dark{{opacity:0;animation:dark 16s 4s infinite}}
.shake{{animation:shake 16s 4s infinite}}
.bolt{{opacity:0;animation:bolt 16s infinite}}
.hit{{opacity:0;animation:hit 16s infinite}}
.boom{{opacity:0;animation:boom 16s infinite}}
.charge{{opacity:0;transform-box:fill-box;transform-origin:center;animation:charge 16s 4s infinite}}
.flash{{opacity:0;animation:flash 16s 4s infinite}}
@keyframes dark{{0%,19%{{opacity:0}}20%{{opacity:.6}}21%{{opacity:.15}}23%,39%{{opacity:.66}}41%,100%{{opacity:0}}}}
@keyframes shake{{0%,19%{{transform:none}}19.6%{{transform:translate(-5px,4px)}}20.4%{{transform:translate(5px,-3px)}}21.5%{{transform:none}}24.3%{{transform:translate(5px,4px)}}25.2%{{transform:translate(-4px,-3px)}}26.2%{{transform:none}}29%{{transform:translate(-5px,3px)}}30%,39.8%{{transform:none}}40.4%{{transform:translate(7px,5px)}}43%,100%{{transform:none}}}}
@keyframes bolt{{0%,15%{{opacity:0;transform:none}}15.1%{{opacity:1;transform:none;animation-timing-function:ease-in}}19%{{opacity:1;transform:translate(var(--x),var(--y))}}19.1%,100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}
@keyframes hit{{0%,19%{{opacity:0;transform:none}}19.1%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}25%,100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}
@keyframes boom{{0%,50%{{opacity:0;transform:none}}50.1%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}58%{{opacity:1}}64%,100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}
@keyframes charge{{0%,31%{{opacity:0;transform:scale(0)}}39.5%{{opacity:.95;transform:scale(1)}}44%,100%{{opacity:0;transform:scale(.3)}}}}
@keyframes flash{{0%,43.6%{{opacity:0}}44%{{opacity:.3}}48%,100%{{opacity:0}}}}
.found{{opacity:0;animation:found 16s 4s infinite}}
.fixed{{opacity:0;animation:fixed 16s 4s infinite}}
@keyframes arrive{{0%{{transform:translateY(-260px)}}14%{{transform:none}}22%{{transform:translate(34px,10px)}}30%{{transform:translate(-30px,-4px)}}38%,100%{{transform:none}}}}
@keyframes burst{{0%,44%{{transform:none;opacity:1;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}58%,100%{{transform:translate(var(--x),var(--y)) rotate(90deg);opacity:0}}}}
@keyframes laser{{0%,39.9%{{opacity:0}}40%,45%{{opacity:1}}48%,100%{{opacity:0}}}}
@keyframes found{{0%,14%{{opacity:0}}16%,39%{{opacity:1}}40%,100%{{opacity:0}}}}
@keyframes fixed{{0%,48%{{opacity:0}}52%,72%{{opacity:1}}78%,100%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.bug,.fly{{display:none}}}}
</style>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{SKY}"/><stop offset=".75" stop-color="#12304a"/><stop offset="1" stop-color="#0c1d2c"/></linearGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{AMBER}" stop-opacity=".5"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
<g class="s"><polygon points="{bx:.0f},{by:.0f} {bx - 46:.0f},{by - 520:.0f} {bx + 46:.0f},{by - 520:.0f}" fill="url(#beam)"/></g>
<g class="shake">{"".join(towers)}
{"".join(cars)}</g>
{"".join(labels)}
<rect class="dark" width="{W}" height="{H}" fill="#040a11"/>
{wordmark("MORTAKI0", right, name_top, cell)}
<text x="{right}" y="{tag_y}" text-anchor="end" font-size="{tag_size}" class="i">Abdelilah Mortaki builds tools for coding agents</text>
<g class="i"><circle cx="{bx:.1f}" cy="{by - 5:.1f}" r="5" fill="{CORAL}"/>
<text x="{lx:.0f}" y="{by - 8:.0f}" text-anchor="{anchor}" font-size="19">{days[best_key]:,} on {best_day.day} {best_day:%B}</text></g>
{battle(view, bx, by, rng)}
{drone(view.drones[0], 19, 4, CORAL)}
{drone(view.drones[1], 26, 11, AMBER)}
<g class="i"><text x="{sx}" y="{sy}" font-size="68" font-weight="700">{total:,}</text>
<text x="{sx + 2}" y="{sy + 34}" font-size="22">contributions in one year</text>
<text x="{sx + 2}" y="{sy + 66}" font-size="19" style="fill:#a9c8d9">{view.note.format(longest=longest)}</text></g>
</svg>
'''
    output = ROOT / "assets" / view.file
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    print(f"wrote {output.name} ({len(svg) // 1024} KB)")


def main() -> None:
    payload = json.loads(INPUT.read_text(encoding="utf-8"))
    for view in (WIDE, PHONE):
        draw(view, payload)


if __name__ == "__main__":
    main()
