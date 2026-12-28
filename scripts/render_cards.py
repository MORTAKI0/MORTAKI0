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


def gym() -> str:
    """A loaded barbell goes up and down."""
    plates = "".join(
        f'<rect x="{x}" y="{136 - h / 2}" width="20" height="{h}" fill="{c}"/>'
        for x, h, c in ((158, 70, BLUE), (182, 104, AMBER), (206, 132, CORAL), (414, 132, CORAL), (438, 104, AMBER), (462, 70, BLUE))
    )
    return (f'<path d="M150 232H490" stroke="{DIM}" stroke-width="6"/>'
            f'<g class="lift"><rect x="130" y="131" width="380" height="10" fill="{PALE}"/>{plates}</g>')


def factory() -> str:
    """Issues ride the belt through the factory and leave as checked work."""
    out = [f'<rect x="60" y="188" width="520" height="12" fill="{DIM}"/>',
           f'<path d="M60 194H580" stroke="{BLUE}" stroke-width="4" stroke-dasharray="16 16" class="belt"/>']
    for i in range(4):
        delay = f'begin="-{i * 1.5}s"'
        out.append(f'<g><g><rect x="-14" y="-28" width="28" height="28" fill="{CORAL}"/>'
                   f'<animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="6s" {delay} repeatCount="indefinite"/></g>'
                   f'<g opacity="0"><rect x="-14" y="-28" width="28" height="28" fill="{AMBER}"/><path d="M-8-14L-2-8L8-20" stroke="#0b1925" stroke-width="4" fill="none"/>'
                   f'<animate attributeName="opacity" values="0;1" keyTimes="0;.5" calcMode="discrete" dur="6s" {delay} repeatCount="indefinite"/></g>'
                   f'<animateMotion dur="6s" {delay} repeatCount="indefinite" path="M74 188H566"/></g>')
    out.append(f'<path d="M236 214V96L284 66V96L332 66V96L380 66V96H404V214Z" fill="#1b3a52"/><rect x="376" y="38" width="22" height="60" fill="{BLUE}"/>')
    for i in range(3):
        out.append(f'<rect x="{258 + i * 46}" y="122" width="28" height="28" fill="{AMBER}" class="room" style="animation-delay:-{i * 2.3}s"/>')
    return "".join(out)


def moon() -> str:
    """Qamra sounds like the Arabic word for moon, so three sources orbit one."""
    out = [f'<circle cx="320" cy="130" r="52" fill="{PALE}"/><circle cx="342" cy="116" r="44" fill="#10273a"/>']
    for i, (rx, ry, dur) in enumerate(((104, 40, 5), (164, 66, 8), (224, 92, 12))):
        path = f"M{320 - rx} 130A{rx} {ry} 0 1 1 {320 + rx} 130A{rx} {ry} 0 1 1 {320 - rx} 130Z"
        out.append(f'<path d="{path}" fill="none" stroke="{DIM}" stroke-width="2"/>'
                   f'<rect x="-9" y="-9" width="18" height="18" fill="{(CORAL, AMBER, BLUE)[i]}"><animateMotion dur="{dur}s" begin="-{i * 2}s" repeatCount="indefinite" path="{path}"/></rect>')
    return "".join(out)


def bots() -> str:
    """Three bots blink while messages cross the bridge to them."""
    out = [f'<rect x="80" y="96" width="92" height="66" fill="none" stroke="{PALE}" stroke-width="4"/><path d="M100 162V186L126 162" fill="none" stroke="{PALE}" stroke-width="4"/>',
           f'<path d="M104 120H148M104 138H134" stroke="{BLUE}" stroke-width="5"/>']
    for i in range(3):
        y = 34 + i * 70
        out.insert(0, f'<path d="M172 129H300L420 {y + 24}H470" fill="none" stroke="{DIM}" stroke-width="4"/>')
        out.append(f'<rect x="-6" y="-6" width="12" height="12" fill="{AMBER}"><animateMotion dur="3s" begin="-{i}s" repeatCount="indefinite" path="M172 129H300L420 {y + 24}H470"/></rect>'
                   f'<path d="M504 {y}V{y - 12}" stroke="{BLUE}" stroke-width="4"/><rect x="470" y="{y}" width="68" height="48" fill="{BLUE}"/>'
                   f'<g fill="#0b1925" class="eyes" style="animation-delay:-{i * 1.3}s"><rect x="484" y="{y + 16}" width="12" height="14"/><rect x="512" y="{y + 16}" width="12" height="14"/></g>')
    return "".join(out)


CARDS = {
    "gymtrack": ("GymTrack", "A SaaS for gyms, shipping to production", gym),
    "software-factory": ("EGA Software Factory", "Agent skills from issue to verified PR", factory),
    "qamra": ("Qamra", "One dashboard for tasks, agents and bots", moon),
    "hermes-bot-hub": ("Hermes Bot Hub", "An MCP bridge from ChatGPT to my bots", bots),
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
.lift{{animation:lift 2.8s cubic-bezier(.45,0,.2,1) infinite alternate}}
.eyes{{animation:eyes 4s steps(1) infinite}}
@keyframes lift{{from{{transform:translateY(26px)}}to{{transform:translateY(-44px)}}}}
@keyframes eyes{{0%,100%{{opacity:1}}92%{{opacity:0}}}}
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
