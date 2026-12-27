#!/usr/bin/env python3
"""Draws the profile's figures into assets/ and refreshes the blog links in README.md. Stdlib only.

    GH_TOKEN=$(gh auth token) python3 build.py

sea     the last year of contributions as an ASCII sea, one swell per week, with the
        whale from zichuanxu.me below it and the cat sailing over it
neck    ToolBottleneckBench: many tools, one narrow opening
memory  MemShift: 48 remembered items, some noticed as changed, fewer of them repaired
loop    Closing the loop: a thought that circles, then gets out

Each figure is written twice, for GitHub's light and dark themes.
"""
import datetime
import html
import json
import math
import os
import random
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "assets"
LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "zichuanxu")
FEED = "https://zichuanxu.me/feed.xml"

# The palette of zichuanxu.me. `paper` is GitHub's own page colour, so the figures sit on the page without a card.
THEMES = {
    "light": dict(ink="#1F201E", mute="#5E615F", faint="#A9ACA8", blue="#1834D4", whale="#1E3E8A", cat="#1F201E", paper="#FFFFFF"),
    "dark": dict(ink="#ECECE7", mute="#A3A6A4", faint="#565A60", blue="#93A3FF", whale="#8AA8FF", cat="#1B1D21", paper="#0D1117"),
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
SERIF = "'Instrument Serif',Georgia,'Times New Roman',serif"

WHALE = r"""
           %#
        888M
 &&%   &8WW
 M#&#8 %8&                 &&         #M%WMMM
  &%%&M8%                W&&W8#W%#&%M&#%8W#8%W&8W#8
    %W#MW%MM%8W8W8M&%%%%M8&888M8W%%88WW8W#&8#&W&M88W&
          &#W%%%&M##&%#MM8M&WMW%888WM#W   &##W%W%&MM%8%M
               8W&#%##M%#%&#W#MM#8M8%W& O %M%M%88MM8#8#
                   o··%WM%&%Mxxxoxo%##W88M########%&··W
                        ~;:rrxox+r#W#W&%WM%8888~~·;·+
                           ++SSSr;::~;~·;:·~;:~;::o
                          xSrxx  %~:::;~;~·::::
                        oSoxox      Sx
                       xSox        S
                     r+
""".strip("\n").split("\n")

# A black cat in blue headphones, sitting in a paper boat. (0, 0) is the waterline amidships.
SAILOR = """<path d="M2 -14L21 -46L36 -14Z" fill="{paper}" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round"/><path d="M21 -46L23 -14" stroke="{ink}" stroke-width="1.2"/>
<path d="M-17 -8C-19 -24 -14 -31 -13 -34C-17 -38 -19 -43 -18 -48L-19 -61L-9 -55Q-4 -57 1 -55L11 -61L10 -48C11 -42 8 -37 4 -34C10 -28 12 -18 12 -8Z" fill="{cat}" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M-17 -46C-16 -62 8 -62 9 -46" fill="none" stroke="{blue}" stroke-width="3"/>
<rect x="-21" y="-49" width="6" height="12" rx="3" fill="{blue}"/><rect x="7" y="-49" width="6" height="12" rx="3" fill="{blue}"/>
<path d="M-10 -45q2.5 -3 5 0q-2.5 2.5 -5 0zM-1 -45q2.5 -3 5 0q-2.5 2.5 -5 0z" fill="#C9F2DC"/>
<path d="M-44 -20L4 -13L52 -20L33 9H-25Z" fill="{paper}" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round"/>
<path d="M-25 9L4 -13L33 9" fill="none" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round"/>"""


def mono(x, y, s, size=10, step=6):
    """A line of ASCII pinned to a grid of `step`-wide cells, whatever monospace font the reader has."""
    lead = len(s) - len(s.lstrip(" "))
    s = s.strip(" ")
    if not s:
        return ""
    width = f' textLength="{len(s) * step:g}"' if len(s) > 1 else ""
    s = html.escape(s.replace(" ", "\u00a0"))  # no-break spaces: plain runs of them would collapse
    return f'<text x="{x + lead * step:g}" y="{y:g}" font-size="{size}"{width}>{s}</text>'


def svg(w, h, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{MONO}">\n<style>{css}\n'
            '.still{display:none}\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none}.still{display:inline}}</style>\n'
            f'{body}\n</svg>\n')


def smooth(v, r=1):
    """Moving average, so weeks read as swells instead of steps."""
    return [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]


def swell(totals, n):
    """Weekly totals as n heights in 0..1, eased between weeks. Log scale: one huge week must not flatten the rest."""
    top = math.log1p(max(max(totals), 1))
    v = smooth([math.log1p(t) / top for t in totals])
    out = []
    for i in range(n):
        p = i / (n - 1) * (len(v) - 1)
        k = min(int(p), len(v) - 2)
        e = (1 - math.cos((p - k) * math.pi)) / 2
        out.append(v[k] * (1 - e) + v[k + 1] * e)
    return out


assert smooth([3, 3, 3]) == [3, 3, 3] and all(0 <= h <= 1 for h in swell([0, 5, 900, 0], 40)) and swell([0, 0], 5) == [0] * 5


def sea(days, c):
    w, h, step, row = 860, 462, 6, 11
    cols, rows = w // step + 1, h // row
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    level = [288 - 100 * v for v in swell([sum(d["contributionCount"] for d in wk) for wk in weeks], cols)]
    calm = smooth(level, 4)  # what the boat follows
    rnd = random.Random(5)  # fixed seed: the water keeps its texture between daily rebuilds

    # Sky: the name, then the crescent and satellite of the site's mark.
    b = [f'<g font-family="{SERIF}" fill="{c["ink"]}"><text class="name" x="2" y="72" font-size="78" letter-spacing="-1.5">Zichuan Xu<tspan fill="{c["blue"]}">.</tspan></text>'
         f'<text class="tag" x="4" y="114" font-size="27" font-style="italic">Building <tspan fill="{c["blue"]}">agents</tspan> that hold up outside the demo.</text></g>']
    moon = ""
    for r in range(11):
        line = ""
        for k in range(19):
            x, y = (k - 9) / 9.3, (r - 5) / 5.4
            lit = x * x + y * y < 1 and (x + .52) ** 2 + (y + .12) ** 2 > .82
            line += rnd.choice("%&8#W" if x > .55 else "xo+S") if lit else " "
        moon += mono(-57, (r - 5) * 10 + 4, line, 9)
    b.append(f'<g transform="translate(772 74)"><g fill="{c["ink"]}">{moon}</g>'
             f'<g transform="rotate(-20)"><ellipse rx="80" ry="24" fill="none" stroke="{c["faint"]}" stroke-dasharray="1 5" stroke-linecap="round"/>'
             f'<circle class="still" cx="-74" cy="9" r="4.5" fill="{c["blue"]}"/><circle class="moving" r="4.5" fill="{c["blue"]}">'
             '<animateMotion dur="24s" begin="-9s" repeatCount="indefinite" path="M80 0A80 24 0 1 1 -80 0A80 24 0 1 1 80 0"/></circle></g></g>')

    # Deep water: sparse, thinning toward the sea floor.
    deep = ""
    for r in range(rows - 2):
        line = ""
        for k in range(cols):
            under = r * row - level[k]
            line += rnd.choice("··:~°") if under > 34 and rnd.random() < .17 * math.exp(-under / 90) else " "
        deep += mono(0, r * row, line)
    b.append(f'<g class="drift" fill="{c["whale"]}" opacity=".5">{deep}</g>')

    # The whale, cut into strips so that the beat travels down its body to the tail.
    strips, wide = "", max(map(len, WHALE))
    for s in range(0, wide, 3):
        flex = (1 - s / wide) ** 2
        strips += (f'<g class="fin" style="--b:{1 + 11 * flex:.1f}px;animation-delay:-{4 * s / wide:.2f}s">'
                   + "".join(mono(s * 5.4, r * 8.8, line[s:s + 3], 9, 5.4) for r, line in enumerate(WHALE)) + "</g>")
    b.append(f'<g class="whale" fill="{c["whale"]}"><g class="dive">{strips}</g></g>')

    # The cat sails the year from its first week to this one.
    course = f"M-50 {calm[0] + 4:.0f}" + "".join(f"L{k * step} {calm[k] + 4:.0f}" for k in range(0, cols, 4)) + f"L{w + 50} {calm[-1] + 4:.0f}"
    sailor, at = SAILOR.format(**c), round(cols * .58)
    b.append(f'<g class="moving"><animateMotion dur="96s" begin="-52s" repeatCount="indefinite" rotate="auto" path="{course}"/><g class="bob">{sailor}</g></g>'
             f'<g class="still" transform="translate({at * step} {calm[at] + 4:.0f})">{sailor}</g>')

    # The surface: a few frames of ripple riding on the year's swell.
    frames = 10
    for f in range(frames):
        crest, wash = ([[" "] * cols for _ in range(rows)] for _ in range(2))
        ys = [level[k] + 3.2 * math.sin(2 * math.pi * (k / 11 - f / frames)) + 1.6 * math.sin(2 * math.pi * (k / 5 + f / frames)) for k in range(cols)]
        for k, y in enumerate(ys):
            r, slope = int(y // row), ys[min(k + 1, cols - 1)] - ys[max(k - 1, 0)]
            crest[r][k] = "/" if slope < -9 else "\\" if slope > 9 else "\"~-._"[int(y % row / row * 5)]
            for d, marks in ((1, "~≈~≈~"), (2, "≈~~ ~"), (3, "~ · ~ "), (4, " ·  ~  ")):
                wash[r + d][k] = marks[(k * 7 + d * 3 + (k + f * (d % 2 * 2 - 1)) // 5) % len(marks)]
        body, line = ("".join(mono(0, r * row + 9, "".join(cells)) for r, cells in enumerate(grid)) for grid in (wash, crest))
        b.append(f'<g class="f{" f0" if not f else ""}" style="animation-delay:{f * .24 - 2.4:.2f}s"><g opacity=".5">{body}</g><g font-weight="700">{line}</g></g>')

    # Months along the sea floor.
    marks, seen = "", None
    for i, wk in enumerate(weeks):
        month = datetime.date.fromisoformat(wk[0]["date"]).strftime("%b").lower()
        if month != seen and 0 < i < len(weeks) - 2:
            marks += f'<text x="{i / (len(weeks) - 1) * w:.0f}" y="{h - 6}">{month}</text>'
        seen = month
    b.append(f'<g class="months" font-size="11" fill="{c["mute"]}">{marks}</g>')
    css = f""".f{{visibility:hidden;fill:{c["blue"]};animation:f 2.4s step-end infinite}}.f0{{visibility:visible}}
@keyframes f{{0%{{visibility:visible}}10%,100%{{visibility:hidden}}}}
.whale{{transform:translate(330px,310px);animation:swim 88s linear -42s infinite}}
@keyframes swim{{from{{transform:translate(-320px,316px)}}to{{transform:translate(880px,304px)}}}}
.dive{{animation:dive 13s ease-in-out infinite}}@keyframes dive{{50%{{transform:translateY(-13px)}}}}
.fin{{animation:fin 4s ease-in-out infinite}}@keyframes fin{{0%,100%{{transform:translateY(calc(var(--b)*-1))}}50%{{transform:translateY(var(--b))}}}}
.drift{{animation:drift 17s ease-in-out infinite alternate}}@keyframes drift{{from{{transform:translateX(-7px)}}to{{transform:translateX(7px)}}}}
.bob{{animation:bob 2.4s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(2.5px)}}}}
@media (max-width:520px){{.months{{display:none}}.name{{font-size:96px}}.tag{{font-size:33px}}}}"""
    return svg(w, h, "\n".join(b), css)


def neck(c):
    """Glyphs crowd into a funnel and leave it one at a time, in blue."""
    w, h, rnd = 270, 150, random.Random(2)
    b = [f'<g fill="none" stroke="{c["ink"]}" stroke-width="1.5" stroke-linecap="round"><path d="M12 16C92 16 112 66 150 66H258"/><path d="M12 134C92 134 112 84 150 84H258"/></g>']
    for i in range(30):
        y, at, dur, glyph = rnd.uniform(28, 122), i / 30, 11, rnd.choice("oxS+%#&8")
        clock = f'dur="{dur}s" begin="-{at * dur:.1f}s" repeatCount="indefinite"'
        # held up at the mouth, then quick through the opening
        b.append(f'<g class="moving"><animateMotion {clock} calcMode="linear" keyPoints="0;.44;1" keyTimes="0;.86;1" path="M6 {y:.0f}C70 {y:.0f} 96 {75 + (y - 75) * .5:.0f} 134 75H262"/>'
                 f'<text y="4" font-size="12" text-anchor="middle" fill="{c["mute"]}">{html.escape(glyph)}<animate attributeName="fill" calcMode="discrete" values="{c["mute"]};{c["blue"]}" keyTimes="0;.87" {clock}/></text></g>')
        x = 14 + at * 100
        b.append(f'<text class="still" x="{x:.0f}" y="{79 + (y - 75) * (1 - x / 170):.0f}" font-size="12" fill="{c["mute"]}">{html.escape(glyph)}</text>')
    b += [f'<text class="still" x="{x}" y="79" font-size="12" fill="{c["blue"]}">{g}</text>' for x, g in ((168, "x"), (204, "o"), (244, "8"))]
    return svg(w, h, "\n".join(b))


def memory(c):
    """48 items. A shift passes; a ring marks each change that was noticed, solid blue the ones also put right."""
    w, h = 270, 150
    changed = random.Random(9).sample(range(48), 17)
    b = []
    for i in range(48):
        x, y = 25 + i % 12 * 20, 45 + i // 12 * 20
        b.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{c["faint"]}"/>')
        if i in changed:
            delay = f'style="animation-delay:{(i % 12) * .09:.2f}s"'
            b.append(f'<circle class="saw" cx="{x}" cy="{y}" r="7" fill="{c["paper"]}" stroke="{c["blue"]}" stroke-width="1.5" {delay}/>')
            b.append(f'<circle class="fix" cx="{x}" cy="{y}" r="7" fill="{c["blue"]}" {delay}/>' if i in changed[:8] else
                     f'<path class="fix" d="M{x - 2.5} {y - 2.5}l5 5m0 -5l-5 5" stroke="{c["ink"]}" stroke-width="1.5" stroke-linecap="round" {delay}/>')
    b.append(f'<path class="shift" d="M14 28V122" stroke="{c["ink"]}" stroke-width="1.5" stroke-linecap="round"/>')
    css = """.saw{animation:saw 9s infinite backwards}@keyframes saw{0%,6%{opacity:0}10%,92%{opacity:1}98%,100%{opacity:0}}
.fix{animation:fix 9s infinite backwards}@keyframes fix{0%,34%{opacity:0}40%,92%{opacity:1}98%,100%{opacity:0}}
.shift{opacity:0;animation:shift 9s linear infinite}@keyframes shift{0%,5%{opacity:0;transform:none}6%{opacity:1}18%{opacity:1;transform:translateX(242px)}19%,100%{opacity:0;transform:translateX(242px)}}"""
    return svg(w, h, "\n".join(b), css)


def loop(c):
    """A thought goes round and round; then a way out is drawn."""
    w, h, n = 270, 150, 34
    cx, cy, rx, ry = 108, 75, 82, 50
    ring = f"M{cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}"
    out = f"M{cx} {cy - ry}C{cx + 60} {cy - ry} {cx + 100} {cy - ry - 2} {w - 14} {cy - ry - 11}"  # off at a tangent
    b = [f'<path d="{ring}" fill="none" stroke="{c["faint"]}" stroke-dasharray="1 5" stroke-linecap="round"/>']
    for i, ch in enumerate("wait, let me check that again. "):
        if ch == " ":
            continue
        a = 2 * math.pi * i / n
        glyph = f'font-size="12" text-anchor="middle" fill="{c["mute"]}">{ch}</text>'
        b.append(f'<g class="moving"><animateMotion dur="20s" begin="-{20 * i / n:.2f}s" repeatCount="indefinite" rotate="auto" path="{ring}"/><text y="4" {glyph}</g>'
                 f'<text class="still" x="{cx + rx * math.cos(a):.0f}" y="{cy + ry * math.sin(a) + 4:.0f}" {glyph}')
    b.append(f'<path class="out" pathLength="1" d="{out}" fill="none" stroke="{c["blue"]}" stroke-width="2" stroke-linecap="round"/>'
             f'<circle class="end" cx="{w - 14}" cy="{cy - ry - 11}" r="4.5" fill="{c["blue"]}"/>')
    css = """.out{stroke-dasharray:1;animation:out 10s ease-in-out infinite}@keyframes out{0%,20%{stroke-dashoffset:1}45%,92%{stroke-dashoffset:0;opacity:1}98%,100%{stroke-dashoffset:0;opacity:0}}
.end{animation:end 10s infinite}@keyframes end{0%,43%{opacity:0}46%,92%{opacity:1}98%,100%{opacity:0}}"""
    return svg(w, h, "\n".join(b), css)


def posts(feed, n=3):
    """The newest n entries of an Atom feed, as a Markdown list."""
    ns = {"a": "http://www.w3.org/2005/Atom"}
    items = []
    for e in ET.fromstring(feed).findall("a:entry", ns)[:n]:
        title = re.sub(r"([\\\[\]<>*_`])", r"\\\1", " ".join(e.findtext("a:title", "", ns).split()))
        date = datetime.date.fromisoformat(e.findtext("a:published", "", ns)[:10])
        url = urllib.parse.quote(e.find("a:link", ns).get("href"), safe=":/?#=&%+,;@~")
        items.append(f"- [{title}]({url}) <sub>{date:%b %Y}</sub>")
    return "\n".join(items)


assert posts('<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>A [b]</title><link href="https://x.y/z"/>'
             '<published>2026-11-20T00:00:00Z</published></entry></feed>') == r"- [A \[b\]](https://x.y/z) <sub>Nov 2026</sub>"


def fetch():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("No token. Run: GH_TOKEN=$(gh auth token) python3 build.py")
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": query, "variables": {"u": LOGIN}}).encode(),
                                 {"Authorization": f"bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        weeks = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [d for wk in weeks for d in wk["contributionDays"]]


def main():
    days = fetch()
    OUT.mkdir(exist_ok=True)
    for theme, c in THEMES.items():
        for name, art in (("sea", sea(days, c)), ("neck", neck(c)), ("memory", memory(c)), ("loop", loop(c))):
            (OUT / f"{name}-{theme}.svg").write_text(art, encoding="utf-8")
    try:
        with urllib.request.urlopen(FEED, timeout=30) as r:
            latest = posts(r.read())
    except Exception as e:  # whatever is wrong with the feed, the figures above still ship
        print(f"Blog feed unusable, keeping the current links: {e!r}", file=sys.stderr)
        return
    if not latest:
        return
    readme = ROOT / "README.md"
    readme.write_text(re.sub(r"(<!-- posts -->\n).*?(\n<!-- /posts -->)", lambda m: m[1] + latest + m[2], readme.read_text(), flags=re.S))


if __name__ == "__main__":
    main()
