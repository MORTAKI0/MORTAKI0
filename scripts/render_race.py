"""Race the featured projects, with distance set by commits this year."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALE, BLUE, AMBER, CORAL = "#e2f3fc", "#6aacd0", "#ffb84d", "#ff6b4a"
LANE, TOP = 58, 96
CAR = ["0011100", "0111110", "1111111", "0100010"]


def draw(projects: list[dict], file: str, WIDTH: int, START: int, TRACK: int) -> None:
    peak = max(1, projects[0]["commits"])
    height = TOP + LANE * len(projects) + 18
    out = []
    for i, item in enumerate(projects):
        y = TOP + i * LANE
        length = max(3, item["commits"] / peak * TRACK)
        colour = (CORAL, AMBER, BLUE)[min(i, 2)]
        car = "".join(
            f'<rect x="{c * 7}" y="{r * 7 - 14}" width="7.3" height="7.3"/>'
            for r, line in enumerate(CAR) for c, bit in enumerate(line) if bit == "1"
        )
        flame = f'<path d="M-4-6L-34 0L-4 8Z" fill="{AMBER}" class="f"/>'
        out.append(
            f'<path d="M{START - 30} {y + LANE // 2}H{WIDTH - 30}" stroke="#4b7089" stroke-width="2" stroke-dasharray="22 18" class="road"/>'
            f'<text x="{START - 58}" y="{y + 7}" text-anchor="end" font-size="21">{item["name"]}</text>'
            f'<rect x="{START}" y="{y - 9}" width="{length:.1f}" height="20" fill="{colour}" opacity=".45" class="t"/>'
            f'<g class="c" style="--back:{-length:.1f}px"><g transform="translate({START + length:.1f} {y})" fill="{colour}">'
            f'{flame}{car}<text x="62" y="7" font-size="21" class="n">{item["commits"]:,}</text></g></g>'
        )
    names = ", ".join(f'{p["name"]} {p["commits"]:,}' for p in projects)
    flag = "".join(
        f'<rect x="{START - 50 + col * 7}" y="{TOP - 30 + row * 7.25:.2f}" width="7" height="7.25" fill="{PALE if (row + col) % 2 else "#0b1925"}"/>'
        for row in range(LANE * len(projects) * 4 // 29) for col in range(2)
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" aria-labelledby="t d">
<title id="t">Commits this year, as a race</title><desc id="d">{names}</desc>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{PALE}}}
.t{{transform-box:fill-box;transform-origin:0 50%;animation:go 14s infinite}}
.c{{animation:drive 14s infinite}}
.n{{animation:show 14s infinite}}
.road{{animation:road .7s linear 2}}
@keyframes road{{to{{stroke-dashoffset:40}}}}
.f{{animation:burn .22s steps(2) infinite}}
@keyframes go{{0%,4%{{transform:scaleX(0);animation-timing-function:cubic-bezier(.3,0,.1,1)}}32%,100%{{transform:none}}}}
@keyframes drive{{0%,4%{{transform:translateX(var(--back));animation-timing-function:cubic-bezier(.3,0,.1,1)}}32%,100%{{transform:none}}}}
@keyframes show{{0%,28%{{opacity:0}}34%,100%{{opacity:1}}}}
@keyframes burn{{50%{{opacity:.25}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{WIDTH}" height="{height}" fill="#0c1d2c"/>
<rect x="{START - 50}" y="{TOP - 30}" width="{WIDTH - START + 20}" height="{LANE * len(projects)}" fill="#13283a"/>
<text x="24" y="42" font-size="26" font-weight="700">Commits this year</text>
{flag}
{"".join(out)}
</svg>
'''
    (ROOT / "assets" / file).write_text(svg, encoding="utf-8")
    print(f"wrote {file}")


def main() -> None:
    projects = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
    draw(projects, "race.svg", 1200, 320, 710)
    draw(projects, "race-phone.svg", 640, 298, 184)


if __name__ == "__main__":
    main()
