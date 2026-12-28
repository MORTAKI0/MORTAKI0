"""Draw one animated scene per featured project."""
from __future__ import annotations

import math
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BLUE, PALE, AMBER, CORAL, DIM = "#6aacd0", "#e2f3fc", "#ffb84d", "#ff6b4a", "#2a4b63"


def house() -> str:
    """Rooms light up one by one while the clock on the roof runs."""
    out = [f'<path d="M190 104L320 34L450 104Z" fill="{DIM}"/><rect x="206" y="104" width="228" height="126" fill="#1b3a52"/>']
    for i in range(8):
        x, y = 222 + (i % 4) * 52, 120 + (i // 4) * 54
        out.append(f'<rect x="{x}" y="{y}" width="40" height="40" fill="{AMBER}" class="room" style="animation-delay:{i * 0.55:.2f}s"/>')
    out.append(f'<circle cx="320" cy="78" r="19" fill="#0b1925" stroke="{PALE}" stroke-width="3"/>'
               f'<path d="M320 78V65" stroke="{CORAL}" stroke-width="3" class="hand"/>')
    return "".join(out)


def skills() -> str:
    """Many skills reach the router and only a few get through."""
    out = []
    for i in range(40):
        x, y = 70 + (i % 8) * 25, 50 + (i // 8) * 40
        picked = i in (11, 21, 30)
        out.append(f'<rect x="{x}" y="{y}" width="13" height="13" fill="{AMBER if picked else DIM}"/>')
        if picked:
            slot = (11, 21, 30).index(i)
            out.append(
                f'<rect width="13" height="13" fill="{AMBER}"><animateMotion dur="4s" begin="-{slot * 0.5}s" repeatCount="indefinite" '
                f'keyPoints="0;1;1" keyTimes="0;.6;1" calcMode="linear" path="M{x} {y}L344 130L520 {76 + slot * 48}"/></rect>')
    out.append(f'<path d="M350 74L396 136L350 198L304 136Z" fill="#0b1925" stroke="{BLUE}" stroke-width="4"/>')
    for slot in range(3):
        out.append(f'<rect x="512" y="{68 + slot * 48}" width="29" height="29" fill="none" stroke="{PALE}" stroke-width="3"/>')
    return "".join(out)


def loop() -> str:
    """A parcel laps the delivery loop past its four stations."""
    ring = "M320 50A150 82 0 1 1 319.9 50Z"
    out = [f'<path d="{ring}" fill="none" stroke="{DIM}" stroke-width="14"/>',
           f'<path d="{ring}" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="16 16" class="belt"/>']
    for i, name in enumerate(("idea", "plan", "build", "verify")):
        a = math.radians(-90 + i * 90)
        x, y = 320 + 150 * math.cos(a), 132 + 82 * math.sin(a)
        out.append(f'<rect x="{x - 48:.0f}" y="{y - 17:.0f}" width="96" height="34" fill="#0b1925" stroke="{PALE}" stroke-width="2"/>'
                   f'<text x="{x:.0f}" y="{y + 7:.0f}" text-anchor="middle" font-size="20">{name}</text>')
    out.append(f'<rect x="-11" y="-11" width="22" height="22" fill="{CORAL}"><animateMotion dur="6s" repeatCount="indefinite" path="{ring}"/></rect>')
    return "".join(out)


def tokens() -> str:
    """Several machines feed one chart, and the duplicate is dropped."""
    out = []
    for i in range(3):
        y = 50 + i * 64
        dup = i == 1
        out.append(f'<rect x="80" y="{y}" width="62" height="40" fill="#0b1925" stroke="{BLUE}" stroke-width="3"/><path d="M96 {y + 48}H126" stroke="{BLUE}" stroke-width="4"/>')
        path = f"M142 {y + 20}H270V320" if dup else f"M142 {y + 20}H270L340 136"
        out.append(f'<rect x="-6" y="-6" width="12" height="12" fill="{CORAL if dup else AMBER}"><animateMotion dur="2.6s" begin="-{i * 0.4}s" repeatCount="indefinite" path="{path}"/></rect>')
    for i, h in enumerate((44, 78, 60, 112, 92, 146, 168)):
        out.append(f'<rect x="{352 + i * 31}" y="{222 - h}" width="22" height="{h}" fill="{BLUE}" class="bar" style="animation-delay:{0.3 + i * 0.12:.2f}s"/>')
    out.append(f'<path d="M340 224H574" stroke="{PALE}" stroke-width="3"/>')
    return "".join(out)


CARDS = {
    "ega-house": ("EGA House", "Tasks, goals and a timer, with an agent API", house),
    "ega-skills": ("EGA Skills", "Picks the few skills an agent needs", skills),
    "shiploop": ("ShipLoop", "Idea to approved delivery. Early foundation", loop),
    "token-observatory": ("Token Observatory", "Token use across machines, counted once", tokens),
}

STYLE = f"""text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:{PALE}}}
.room{{animation:room 8s steps(1) infinite}}
.hand{{transform-origin:320px 78px;animation:turn 6s linear infinite}}
.belt{{animation:belt 1.2s linear infinite}}
.bar{{transform-box:fill-box;transform-origin:50% 100%;animation:grow 1s cubic-bezier(.16,1,.3,1) backwards}}
@keyframes room{{0%{{opacity:.15}}12%{{opacity:1}}88%{{opacity:.15}}}}
@keyframes turn{{to{{transform:rotate(360deg)}}}}
@keyframes belt{{to{{stroke-dashoffset:-32}}}}
@keyframes grow{{from{{transform:scaleY(0)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for slug, (name, line, scene) in CARDS.items():
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360" role="img" aria-labelledby="t">
<title id="t">{name}: {line}</title>
<style>{STYLE}</style>
<rect width="640" height="360" fill="#10273a"/>
{scene()}
<rect y="256" width="640" height="104" fill="#0b1925"/>
<text x="28" y="300" font-size="32" font-weight="700">{name}</text>
<text x="28" y="334" font-size="21" style="fill:#a9c8d9">{line}</text>
</svg>
'''
        (ASSETS / f"{slug}.svg").write_text(svg, encoding="utf-8")
        print(f"wrote {slug}.svg")


if __name__ == "__main__":
    main()
