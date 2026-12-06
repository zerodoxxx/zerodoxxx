#!/usr/bin/env python3
"""Generate the light and dark SVGs for the profile README."""

# python3 -m venv "$TMPDIR/profile-svg-venv"
# "$TMPDIR/profile-svg-venv/bin/python" -m pip install fonttools brotli
# "$TMPDIR/profile-svg-venv/bin/python" assets/build.py
# /// script
# dependencies = ["fonttools", "brotli"]
# ///

from base64 import b64encode
from functools import cache
from html import escape
from io import BytesIO
from math import hypot
from pathlib import Path
from random import Random
from xml.etree import ElementTree

try:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.woff2 import haveBrotli
except ImportError:
    raise SystemExit("SVG build requires fonttools and brotli (see assets/build.py).") from None

if not haveBrotli:
    raise SystemExit("SVG build requires fonttools and brotli (see assets/build.py).")

OUT = Path(__file__).resolve().parent
FONT = OUT / "fonts" / "mona-sans-latin-wdth-normal-BMVx8nn_.woff2"

THEMES = {
    "light": {
        "fog": "#edf0f4", "fog-2": "#e2e6ed", "ink": "#131a33", "graphite": "#5b6380",
        "accent": "#2d5bff", "accent-soft": "#2d5bff1f", "hairline": "#131a3324",
        "cat-1": "#43a047", "cat-2": "#ff7a1a", "cat-3": "#00a38c",
        "cat-4": "#d3338a", "cat-5": "#e8a900", "cat-6": "#7b4dff",
    },
    "dark": {
        "fog": "#0c1020", "fog-2": "#171c2e", "ink": "#dde2ec", "graphite": "#8a93b0",
        "accent": "#6486ff", "accent-soft": "#6486ff29", "hairline": "#dde2ec24",
        "cat-1": "#5cbf60", "cat-2": "#ff8b3d", "cat-3": "#1ec4a6",
        "cat-4": "#f062ac", "cat-5": "#f2bc2e", "cat-6": "#a383ff",
    },
}

COMMON_CSS = """
:root {
  --ease-out: cubic-bezier(.16,1,.3,1);
  --ease-in-out: cubic-bezier(.65,0,.35,1);
}
text {
  fill: var(--ink);
  font-family: "Mona Sans", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  font-weight: 450;
}
.muted { fill: var(--graphite); }
.accent { fill: var(--accent); }
.medium { font-weight: 600; }
.eyebrow { font-weight: 625; letter-spacing: .08em; }
.display { font-weight: 750; font-stretch: 118%; letter-spacing: -.04em; }
.number { font-weight: 700; font-stretch: 115%; letter-spacing: -.035em; }
.tabular { font-variant-numeric: tabular-nums; }
.panel { fill: var(--fog); stroke: var(--hairline); }
.well { fill: var(--fog-2); }
.line {
  fill: none;
  stroke: var(--accent);
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.hairline { stroke: var(--hairline); }
.graphite-line { stroke: var(--graphite); }
.dot { fill: var(--accent); }
.rise { animation: rise .55s var(--ease-out) var(--delay, 0s) both; }
.fade { animation: fade .35s var(--ease-out) var(--delay, 0s) both; }
.draw {
  stroke-dasharray: 1;
  animation: draw .52s var(--ease-out) var(--delay, 0s) both;
}
@keyframes rise { from { opacity: 0; transform: translateY(6px); } }
@keyframes fade { from { opacity: 0; } }
@keyframes draw { from { stroke-dashoffset: 1; opacity: 0; } }
"""

BANNER_CSS = """
.field-dot { animation: fade .23s var(--ease-out) var(--delay) both; }
.halo-text {
  paint-order: stroke;
  stroke: var(--fog);
  stroke-width: 4;
  stroke-linejoin: round;
}
.query, .neighbor, .ripple {
  transform-box: fill-box;
  transform-origin: center;
}
.query { animation: scale-in .58s var(--ease-out) 1s both; }
.neighbor { animation: highlight .36s var(--ease-out) var(--delay) both; }
.ripple {
  fill: none;
  stroke: var(--accent-soft);
  stroke-width: 3;
  opacity: 0;
}
.first-ripple { animation: ripple 1s var(--ease-out) 1s both; }
.echo { animation: echo 7s var(--ease-in-out) 3.4s infinite; }
@keyframes scale-in { from { opacity: 0; transform: scale(.28); } }
@keyframes highlight { from { fill: var(--graphite); transform: scale(.55); } }
@keyframes ripple {
  0% { opacity: 0; transform: scale(.1); }
  12% { opacity: 1; }
  100% { opacity: 0; transform: scale(1); }
}
@keyframes echo {
  0%, 20% { opacity: 0; transform: scale(.1); }
  25% { opacity: 1; }
  52%, 100% { opacity: 0; transform: scale(1); }
}
"""

CARD_CSS = """
.card-title { font-weight: 650; font-stretch: 105%; letter-spacing: -.025em; }
.card-copy { font-stretch: 88%; }
.total { stroke-width: 3; }
.bar { stroke-width: 5; }
.usage-bar { stroke: var(--bar-color); }
"""

IMPACT_CSS = """
.impact-heading, .impact-detail { font-stretch: 92%; }
"""

REDUCED_MOTION = """
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; }
}
"""


def esc(value: object) -> str:
    return escape(str(value), quote=True)


@cache
def embedded_font(characters: str) -> str:
    # Keep the original names and both axes in these document-embedded subsets.
    options = subset.Options()
    options.layout_features = ["ccmp", "locl", "liga", "tnum"]
    # Preserve copyright, license, and the names used by the variation axes.
    options.name_IDs = ["*"]

    with TTFont(FONT, recalcTimestamp=False) as font:
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=characters)
        subsetter.subset(font)
        data = BytesIO()
        font.save(data)
    return b64encode(data.getvalue()).decode("ascii")


def svg_doc(title: str, width: int, height: int, theme: dict[str, str], css: str, body: str) -> str:
    # Derive the subset from what the figure actually draws, including nested tspans.
    document = ElementTree.fromstring(f"<g>{body}</g>")
    text = "".join("".join(node.itertext()) for node in document.iter("text"))
    face = embedded_font("".join(sorted(set(text))))
    tokens = "\n".join(f"  --{key}: {value};" for key, value in theme.items())
    styles = (
        '@font-face {\n  font-family: "Mona Sans";\n'
        f'  src: url("data:font/woff2;base64,{face}") format("woff2");\n'
        '  font-weight: 200 900;\n  font-stretch: 75% 125%;\n}\n'
        f":root {{\n{tokens}\n}}\n"
        + COMMON_CSS + css + REDUCED_MOTION
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
        f'<title id="title">{esc(title)}</title>\n'
        f"<style>\n{styles}</style>\n{body}\n</svg>\n"
    )


def label(x: int, y: int, value: str, size: int, classes: str = "") -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{classes}">{esc(value)}</text>'


def panel(width: int, height: int) -> str:
    return f'<rect class="panel" x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12"/>'


def appear(content: str, delay: float, motion: str = "fade") -> str:
    return f'<g class="{motion}" style="--delay:{delay:.2f}s">{content}</g>'


def draw(path: str, delay: float, classes: str = "", attrs: str = "") -> str:
    return (
        f'<path class="line draw {classes}" d="{path}" pathLength="1" '
        f'style="--delay:{delay:.2f}s" {attrs}/>'
    )


def dot(x: float, y: float, radius: float = 3, classes: str = "dot") -> str:
    return f'<circle class="{classes}" cx="{x:g}" cy="{y:g}" r="{radius:g}"/>'


QUERY = (720, 170)
NEIGHBOR_RADIUS = 124
# In rank order by distance. Labels point outward from each edge.
NEIGHBORS = (
    (751, 133, "retrieval", 763, 128, "start"),
    (657, 148, "multi-agent", 645, 143, "end"),
    (782, 219, "evals", 796, 225, "start"),
    (692, 262, "embeddings", 680, 277, "end"),
    (628, 206, "pipelines", 616, 212, "end"),
    (775, 64, "pricing", 788, 65, "start"),
)
CLUSTERS = (
    (849, 94, 49, 37, "cat-3"),
    (914, 214, 40, 47, "cat-6"),
    (791, 291, 60, 29, "cat-2"),
    (545, 105, 48, 43, "cat-1"),
)


def point_field() -> str:
    """Place a seeded, minimum-distance field around the six highlighted points."""
    rng = Random(527)
    points = [(x, y) for x, y, *_ in NEIGHBORS]
    dots = []

    # Reserve the term labels and the caption, including space for their text halos.
    text_bounds = (
        (758, 111, 856, 133), (539, 126, 650, 148), (791, 208, 864, 230),
        (560, 260, 685, 282), (516, 195, 621, 217), (783, 48, 877, 70),
        (856, 309, 968, 331),
    )
    for count, cluster in [(28, cluster) for cluster in CLUSTERS] + [(64, None)]:
        for _ in range(count):
            for _ in range(2000):
                if cluster:
                    cx, cy, spread_x, spread_y, colour = cluster
                    x = round(rng.gauss(cx, spread_x), 1)
                    y = round(rng.gauss(cy, spread_y), 1)
                else:
                    x = round(rng.uniform(442, 972), 1)
                    y = round(rng.uniform(25, 334), 1)
                    colour = "ink"
                if not (442 <= x <= 972 and 25 <= y <= 334):
                    continue
                if hypot(x - QUERY[0], y - QUERY[1]) <= NEIGHBOR_RADIUS + 4:
                    continue
                if any(left <= x <= right and top <= y <= bottom for left, top, right, bottom in text_bounds):
                    continue
                if any(hypot(x - px, y - py) < 11 for px, py in points):
                    continue
                break
            else:
                raise RuntimeError("Could not fit the banner point field.")

            points.append((x, y))
            fade = min(1, (x - 430) / 145)
            opacity = rng.uniform(.25, .47) * fade if cluster else rng.uniform(.16, .33) * fade
            radius = rng.uniform(1.15, 2.6)
            delay = rng.uniform(0, .67)
            dots.append(
                f'<circle class="field-dot" cx="{x}" cy="{y}" r="{radius:.2f}" '
                f'fill="var(--{colour})" opacity="{opacity:.2f}" style="--delay:{delay:.2f}s"/>'
            )
    return "\n".join(dots)


def banner(theme: dict[str, str]) -> str:
    qx, qy = QUERY
    radius = NEIGHBOR_RADIUS
    boundary = (
        f'<circle cx="{qx}" cy="{qy}" r="{radius}" fill="none" stroke="var(--hairline)" '
        'stroke-dasharray="4 5" stroke-width="1.35"/>'
    )
    ripples = [
        f'<circle class="ripple {kind}" cx="{qx}" cy="{qy}" r="{radius}"/>'
        for kind in ("first-ripple", "echo")
    ]
    edges = []
    neighbors = []
    terms = []
    for index, (x, y, term, text_x, text_y, anchor) in enumerate(NEIGHBORS):
        delay = 1.30 + index * .12
        edges.append(draw(f"M {qx} {qy} L {x} {y}", delay, attrs='opacity=".68"'))
        neighbors.append(appear(
            f'<circle class="dot neighbor" cx="{x}" cy="{y}" r="4.5" '
            f'style="--delay:{delay + .24:.2f}s"/>',
            .32 + index * .07,
        ))
        terms.append(appear(
            f'<text x="{text_x}" y="{text_y}" text-anchor="{anchor}" font-size="15" class="halo-text medium">'
            f'<tspan class="muted tabular">{index + 1:02}</tspan><tspan dx="2"> {esc(term)}</tspan></text>',
            delay + .34,
        ))

    query = (
        f'<g class="query"><circle cx="{qx}" cy="{qy}" r="15" fill="var(--accent-soft)"/>'
        f'{dot(qx, qy, 6.5)}</g>'
    )
    intro = [
        appear(label(38, 62, "ML ENGINEER II · REVIONICS · BENGALURU", 14, "eyebrow muted"), .50, "rise"),
        appear(label(35, 141, "Nehul", 73, "display"), .59, "rise"),
        appear(label(35, 215, "Bhatnagar", 73, "display"), .68, "rise"),
        appear(label(38, 258, "LLM systems that hold up in production.", 21, "muted"), .77, "rise"),
        appear(label(38, 322, "nehul.pages.dev", 15, "accent medium"), .86, "rise"),
    ]
    caption = appear(
        '<text x="963" y="322" text-anchor="end" font-size="14" class="muted halo-text tabular">'
        'k = 6 · cosine</text>',
        1.66,
    )
    body = "\n".join([
        panel(1000, 360), point_field(), appear(boundary, 1.10), *ripples,
        *edges, *neighbors, query, *terms, caption, *intro,
    ])
    title = "Nehul Bhatnagar, ML Engineer II at Revionics, alongside a six-neighbor embedding plot"
    return svg_doc(title, 1000, 360, theme, BANNER_CSS, body)


def document_retrieval() -> str:
    lines = [
        draw(f"M 9 20 C 23 20 25 {y} 40 {y}", .16 + index * .08)
        for index, y in enumerate((6, 20, 34))
    ]
    docs = [
        appear(
            f'<rect x="41" y="{y - 5}" width="19" height="10" rx="3" fill="var(--accent-soft)"/>'
            f'<path d="M 46 {y} h 9" class="line" style="stroke-width:1"/>',
            .28 + index * .08,
        )
        for index, y in enumerate((6, 20, 34))
    ]
    return "".join([*lines, dot(7, 20, 4), *docs])


def cluster_hulls() -> str:
    hulls = (
        '<path d="M 3 21 Q 2 7 16 6 Q 29 3 34 16 Q 37 27 26 33 Q 8 39 3 21 Z" '
        'fill="var(--accent-soft)"/>'
        '<path d="M 38 16 Q 40 7 51 8 Q 65 7 64 20 Q 66 31 52 34 Q 39 35 37 24 Z" '
        'fill="var(--accent-soft)"/>'
    )
    coordinates = ((10, 18), (17, 11), (24, 15), (28, 24), (16, 27),
                   (43, 23), (48, 14), (55, 16), (59, 25), (50, 29))
    return appear(hulls, .14) + "".join(
        appear(dot(x, y, 2), .22 + index * .035) for index, (x, y) in enumerate(coordinates)
    )


def convergence() -> str:
    lines = [
        draw(f"M 6 {y} C 26 {y} 31 20 55 20", .13 + index * .07)
        for index, y in enumerate((4, 12, 20, 28, 36))
    ]
    return "".join(lines) + appear(dot(57, 20, 4.5), .48)


def parallel_lanes() -> str:
    segments = ((4, 19, 34, 49), (10, 25, 40, 55), (3, 18, 33, 48), (9, 24, 39, 54))
    return "".join(
        draw(f"M {x} {7 + row * 9} h 8", .12 + row * .07 + index * .049)
        for row, xs in enumerate(segments) for index, x in enumerate(xs)
    )


def impact(theme: dict[str, str]) -> str:
    columns = (
        (("DOCS THAT ANSWER BACK",), "70%", "fewer how-to support tickets",
         "client-facing RAG assistant", document_retrieval()),
        (("WHICH PRODUCTS", "BELONG TOGETHER?"), "$1.3M", "ARR secured across 3 clients",
         "Siamese network · FAISS · Leiden", cluster_hulls()),
        (("WHAT THE ORCHESTRATOR", "SAVED"), "75%", "lower AI-tool spend",
         "about $90K a year, projected", convergence()),
        (("TRADES AND TWEETS",), "7×", "faster Kafka trade-data job",
         "from 14 hours to under 2", parallel_lanes()),
    )
    pieces = [panel(1000, 260)]
    pieces.extend(f'<path d="M {x} 25 V 235" class="line hairline" style="stroke-width:1"/>'
                  for x in (250, 500, 750))
    for index, (heading, number, result, detail, diagram) in enumerate(columns):
        x = index * 250 + 22
        headings = [
            label(0, 100 + row * 18, line, 14, "muted eyebrow impact-heading")
            for row, line in enumerate(heading)
        ]
        detail_style = "muted impact-detail"
        column_body = "\n".join([
            f'<g transform="translate(0 29)">{diagram}</g>',
            *headings,
            label(-2, 180, number, 53, "number tabular"),
            label(0, 209, result, 15, "medium"),
            label(0, 232, detail, 14, detail_style),
        ])
        pieces.append(f'<g transform="translate({x} 0)">{appear(column_body, .14 + index * .13, "rise")}</g>')
    return svg_doc("Impact across support, product matching, AI tool spend, and trade data", 1000, 260,
                   theme, IMPACT_CSS, "\n".join(pieces))


def groupbasket_figure() -> str:
    pieces = []
    for index, y in enumerate((24, 51, 78)):
        delay = .25 + index * .09
        bubble = (
            f'<path d="M 28 {y - 8} h 23 a 4 4 0 0 1 4 4 v 8 a 4 4 0 0 1 -4 4 H 33 '
            f'l -5 4 v -4 a 4 4 0 0 1 -4 -4 v -8 a 4 4 0 0 1 4 -4 Z" '
            'fill="var(--fog)" stroke="var(--hairline)"/>'
            f'<path d="M 31 {y} h 16" class="line graphite-line" opacity=".65"/>'
        )
        pieces.extend([
            appear(bubble, delay),
            draw(f"M 62 {y} C 85 {y} 89 51 113 51", delay + .16, "graphite-line", 'opacity=".62"'),
        ])
    pieces.append(appear(
        '<circle cx="137" cy="51" r="20" fill="var(--accent-soft)"/>'
        '<path d="M 126 48 H 148 L 145 59 H 129 Z M 131 48 L 135 42 M 139 42 L 143 48 '
        'M 134 52 v 3 M 140 52 v 3" class="line"/>',
        .59,
    ))
    pieces.extend([
        draw("M 158 51 C 177 51 175 37 195 37", .62, "graphite-line", 'opacity=".62"'),
        draw("M 158 51 C 177 51 175 75 195 75", .70),
        appear(label(204, 29, "Instamart", 15, "muted"), .72),
        appear(label(204, 67, "Zepto", 15, "accent medium"), .80),
        draw("M 204 37 H 356", .73, "graphite-line", 'opacity=".65"'),
        draw("M 204 75 H 324", .81, "total"),
        draw("M 334 75 C 370 75 378 51 407 51 H 421 M 421 51 L 439 37 M 421 51 L 439 65",
             .95),
        appear(dot(440, 37) + dot(440, 65), 1.15),
    ])
    return "\n".join(pieces)


def focusnotes_figure() -> str:
    selected = appear(
        '<rect x="20" y="40" width="143" height="21" rx="5" fill="var(--accent-soft)"/>'
        '<path d="M 29 51 H 152" class="line"/>',
        .37,
    )
    source = [
        draw(f"M 29 {y} h {width}", .22 + index * .08, "graphite-line", 'opacity=".55"')
        for index, (y, width) in enumerate(((24, 148), (33, 114), (69, 135), (79, 88)))
    ]
    flow = draw("M 186 51 H 261 M 253 45 L 261 51 L 253 57", .55)
    note = appear(
        '<rect x="281.5" y="13.5" width="166" height="75" rx="8" fill="var(--fog)" stroke="var(--hairline)"/>',
        .65,
    )
    heading = appear(label(296, 43, "#", 19, "accent medium"), .78)
    lines = [
        draw("M 315 37 H 398", .79),
        draw("M 297 55 H 429", .90, "graphite-line", 'opacity=".58"'),
        draw("M 297 65 H 415", .97, "graphite-line", 'opacity=".58"'),
        draw("M 297 75 H 379", 1.04, "graphite-line", 'opacity=".58"'),
    ]
    return "\n".join([selected, *source, flow, note, heading, *lines])


def dashboard_figure() -> str:
    rows = (("Claude Code", 149, "cat-3"), ("Codex", 110, "cat-6"), ("Antigravity", 78, "cat-2"))
    pieces = []
    for index, (name, width, colour) in enumerate(rows):
        y = 24 + index * 27
        delay = .26 + index * .11
        pieces.extend([
            appear(label(22, y + 5, name, 15, "muted"), delay),
            f'<path d="M 132 {y} h 151" class="line hairline bar"/>',
            f'<g style="--bar-color:var(--{colour})">'
            f'{draw(f"M 132 {y} h {width}", delay + .10, "bar usage-bar")}</g>',
        ])
    pieces.extend([
        '<path d="M 313 21 V 81 M 328 77 H 449" class="line hairline"/>',
        draw("M 328 69 L 342 57 L 356 62 L 371 43 L 385 52 L 400 37 L 414 42 L 428 29 L 445 32", .65),
        appear(dot(445, 32), 1.05),
    ])
    return "\n".join(pieces)


def quorum_figure() -> str:
    links = []
    models = []
    for index, y in enumerate((19, 35, 51, 67, 83)):
        delay = .31 + index * .07
        links.extend([
            draw(f"M 76 51 C 116 51 119 {y} 168 {y}", delay, "graphite-line", 'opacity=".62"'),
            draw(f"M 178 {y} C 224 {y} 226 51 271 51", delay + .24, attrs='opacity=".68"'),
        ])
        models.append(appear(dot(173, y, 3.8), delay + .14))
    prompt = appear(
        '<rect x="38.5" y="35.5" width="38" height="31" rx="6" fill="var(--fog)" stroke="var(--hairline)"/>'
        '<path d="M 48 47 h 18 M 48 55 h 12" class="line graphite-line"/>', .24,
    )
    answer = appear(
        '<rect x="270" y="35.5" width="39" height="31" rx="6" fill="var(--fog)" stroke="var(--accent)"/>'
        '<path d="M 281 47 h 17 M 281 55 h 12" class="line"/>', .75,
    )
    agreement = (
        '<path d="M 346 51 H 445" class="line hairline bar"/>'
        + draw("M 346 51 H 420", .88, "bar")
        + appear('<path d="M 428 44 V 58" stroke="var(--cat-2)" stroke-width="2.3" stroke-linecap="round"/>',
                 1.18)
    )
    return "\n".join([*links, *models, prompt, answer, agreement])


def status_pill(status: str) -> str:
    width = {"early access": 106, "open source": 108, "private": 73}[status]
    early = status == "early access"
    fill = "var(--accent-soft)" if early else "none"
    stroke = "none" if early else "var(--hairline)"
    text_class = "accent medium" if early else "muted medium"
    return (
        f'<rect x="{496 - width}" y="22" width="{width}" height="27" rx="13.5" fill="{fill}" stroke="{stroke}"/>'
        f'<text x="{496 - width / 2:g}" y="40" text-anchor="middle" font-size="15" class="{text_class}">'
        f'{esc(status)}</text>'
    )


def card(theme: dict[str, str], title: str, status: str, lead: str, detail: tuple[str, str],
         footer: str, illustration: str, description: str) -> str:
    copy = [
        label(24, 45, title, 27, "card-title"),
        status_pill(status),
        '<text x="24" y="83" font-size="16" class="card-copy">'
        f'<tspan class="medium">{esc(lead)}</tspan> {esc(detail[0])}\n'
        f'<tspan x="24" y="105">{esc(detail[1])}</tspan></text>',
    ]
    body = "\n".join([
        panel(520, 300),
        appear("\n".join(copy), .13, "rise"),
        '<rect x="24" y="133" width="472" height="114" rx="8" class="well"/>',
        f'<g transform="translate(24 139)">{illustration}</g>',
        appear(label(24, 281, footer, 15, "muted"), .40, "rise"),
    ])
    return svg_doc(f"{title} — {description}", 520, 300, theme, CARD_CSS, body)


def main() -> None:
    cards = (
        ("groupbasket", "GroupBasket", "early access", "One grocery order for the whole flat.",
         ("Collects requests on WhatsApp,",
          "compares Instamart and Zepto carts with fees, posts the split to Splitwise."),
         "groupbasket.in", groupbasket_figure(), "shared orders, cart comparison, and a split"),
        ("focusnotes", "focusnotes", "open source", "Take notes without breaking focus.",
         ("Captures selected text, a screen area",
          "or a quick note into plain Markdown, with on-device OCR and search."),
         "Swift · C# · macOS and Windows", focusnotes_figure(), "a selection becomes a Markdown note"),
        ("dashboard", "ai-usage-dashboard", "open source", "Where my AI coding tokens and dollars go.",
         ("Reads Claude Code,", "Codex and Antigravity logs locally, with no provider API keys."),
         "Python · local-only", dashboard_figure(), "local AI usage by tool"),
        ("quorum", "Quorum", "private", "One prompt, five models, one answer.",
         ("Scores how much the models", "agree, flags contradictions, and writes one consolidated answer."),
         "Python · built for me and my friends", quorum_figure(),
         "five responses merge into one answer with an agreement indicator"),
    )
    for name, theme in THEMES.items():
        figures = {"banner": banner(theme), "impact": impact(theme)}
        figures.update({f"card-{key}": card(theme, *content) for key, *content in cards})
        for asset, value in figures.items():
            (OUT / f"{asset}-{name}.svg").write_text(value, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
