#!/usr/bin/env python3
"""Generate the light and dark SVGs for the profile README."""

# python3 -m venv "$TMPDIR/profile-v2-venv"
# "$TMPDIR/profile-v2-venv/bin/python" -m pip install fonttools brotli
# "$TMPDIR/profile-v2-venv/bin/python" assets/build.py
# /// script
# dependencies = ["fonttools", "brotli"]
# ///

from base64 import b64encode
from collections import defaultdict
from functools import cache
from html import escape
from io import BytesIO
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
        "ink": "#131a33", "graphite": "#5b6380", "hairline": "#d1d9e0", "accent": "#2d5bff",
        "pink": "#d3338a", "teal": "#00a38c", "orange": "#ff7a1a", "green": "#43a047", "violet": "#7b4dff",
    },
    "dark": {
        "ink": "#dde2ec", "graphite": "#8a93b0", "hairline": "#30363d", "accent": "#6486ff",
        "pink": "#f062ac", "teal": "#1ec4a6", "orange": "#ff8b3d", "green": "#5cbf60", "violet": "#a383ff",
    },
}

COMMON_CSS = """
text {
  fill: var(--ink);
  font-family: "Mona Sans", system-ui, sans-serif;
  font-weight: 400;
}
.muted { fill: var(--graphite); }
.accent { fill: var(--accent); }
.medium { font-weight: 500; }
.semibold { font-weight: 600; }
.tabular { font-variant-numeric: tabular-nums; }
"""

BANNER_CSS = """
.name {
  font-weight: 700;
  font-stretch: 125%;
  letter-spacing: -.035em;
}
.intro { animation: rise .85s cubic-bezier(.16,1,.3,1) both; }
.cloud { animation: fade 1s ease-out both; }
.lens-x { animation: drift-x 18s ease-in-out infinite; }
.lens-y { animation: drift-y 18s ease-in-out infinite; }

@keyframes rise { from { opacity: 0; transform: translateY(7px); } }
@keyframes fade { from { opacity: 0; } }
@keyframes drift-x {
  25% { transform: translateX(-82px); }
  75% { transform: translateX(92px); }
}
@keyframes drift-y {
  14% { transform: translateY(-17px); }
  62% { transform: translateY(23px); }
  89% { transform: translateY(-13px); }
}

@media (prefers-reduced-motion: reduce) {
  .intro, .cloud, .lens-x, .lens-y { animation: none; }
}
"""

IMPACT_CSS = """
.metric {
  font-weight: 600;
  font-stretch: 110%;
  letter-spacing: -.025em;
}
"""


@cache
def embedded_font(characters: str) -> str:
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


def svg_doc(title: str, width: int, height: int, theme: dict[str, str], body: str, css: str = "") -> str:
    document = ElementTree.fromstring(f"<g>{body}</g>")
    characters = {character for node in document.iter("text") for character in "".join(node.itertext())}
    face = embedded_font("".join(sorted(characters)))
    tokens = "\n".join(f"  --{key}: {value};" for key, value in theme.items())
    styles = (
        '@font-face {\n  font-family: "Mona Sans";\n'
        f'  src: url("data:font/woff2;base64,{face}") format("woff2");\n'
        '  font-weight: 200 900;\n  font-stretch: 75% 125%;\n}\n'
        f":root {{\n{tokens}\n}}\n"
        + COMMON_CSS + css
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
        f'<title id="title">{escape(title)}</title>\n'
        f"<style>\n{styles}</style>\n{body}\n</svg>\n"
    )


def label(
    x: float, y: float, value: str, size: float, classes: str = "", anchor: str = "start",
) -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" class="{classes}" text-anchor="{anchor}">'
        f'{escape(value)}</text>'
    )


def line(path: str, colour: str = "hairline", width: float = 1, opacity: float = 1) -> str:
    return (
        f'<path d="{path}" fill="none" stroke="var(--{colour})" stroke-width="{width:g}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:g}"/>'
    )


def arrow(x: int, y: int, length: int) -> str:
    tip = x + length
    return line(f"M {x} {y} H {tip} m -4 -4 l 4 4 -4 4", "graphite", 1.15)


# Gaussian components (point count, centre, spread, and tint).
CLUSTERS = (
    (620, 745, 146, 76, 33, "ink"),
    (145, 744, 148, 99, 47, "graphite"),
    (104, 650, 143, 34, 25, "pink"),
    (103, 712, 149, 37, 23, "teal"),
    (93, 774, 126, 34, 24, "orange"),
    (101, 833, 161, 36, 29, "green"),
    (25, 768, 174, 45, 28, "violet"),
)


@cache
def point_cloud() -> tuple[str, str]:
    rng = Random(527)
    quiet = defaultdict(list)
    lit = defaultdict(list)

    for count, cx, cy, spread_x, spread_y, colour in CLUSTERS:
        neutral = colour in ("ink", "graphite")
        opacities = (.22, .32, .44, .56) if neutral else (.28, .38, .50, .62)
        for _ in range(count):
            while True:
                x = rng.gauss(cx, spread_x)
                y = rng.gauss(cy, spread_y) + (x - cx) * .08
                if 492 < x < 978 and 25 < y < 274:
                    break
            opacity = rng.choice(opacities)
            if ((x - 745) / 187) ** 2 + ((y - 149) / 88) ** 2 > 1:
                opacity *= .68
            radius = rng.triangular(.6, 1.7, 1.06)
            position = f'<circle cx="{x:.1f}" cy="{y:.1f}"'
            quiet[colour, round(opacity, 2)].append(f'{position} r="{radius:.2f}"/>')
            lit["accent" if neutral else colour, 1].append(f'{position} r="{radius * 1.4:.2f}"/>')

    def layers(groups: dict[tuple[str, float], list[str]]) -> str:
        return "\n".join(
            f'<g fill="var(--{colour})" fill-opacity="{opacity:g}">\n' + "\n".join(dots) + "\n</g>"
            for (colour, opacity), dots in groups.items()
        )

    return layers(quiet), layers(lit)


def banner(theme: dict[str, str]) -> str:
    quiet, lit = point_cloud()
    mask = """
<defs>
  <filter id="lens-feather" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="11"/>
  </filter>
  <filter id="lens-glow" x="-250%" y="-250%" width="600%" height="600%">
    <feGaussianBlur stdDeviation="22"/>
  </filter>
  <mask id="lens" mask-type="alpha" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="300">
    <g class="lens-x"><g class="lens-y">
      <circle cx="745" cy="143" r="39" fill="white" filter="url(#lens-feather)"/>
    </g></g>
  </mask>
</defs>"""
    glow = """
<g class="lens-x"><g class="lens-y">
  <circle cx="745" cy="143" r="27" fill="var(--accent)" opacity=".09" filter="url(#lens-glow)"/>
</g></g>"""
    intro = "\n".join([
        '<g class="intro">',
        label(0, 108, "Nehul", 72, "name"),
        label(0, 179, "Bhatnagar", 72, "name"),
        "</g>",
        label(2, 225, "I build LLM systems that hold up in production.", 19, "muted"),
    ])
    body = "\n".join([
        mask, '<g class="cloud">', glow, quiet, f'<g mask="url(#lens)">{lit}</g>', "</g>", intro,
    ])
    return svg_doc("Nehul Bhatnagar. I build LLM systems that hold up in production.", 1000, 300, theme,
                   body, BANNER_CSS)


def impact(theme: dict[str, str]) -> str:
    metrics = (
        ("70%", "fewer how-to tickets", "RAG assistant"),
        ("$1.3M", "ARR across 3 clients", "product matching engine"),
        ("75%", "lower AI-tool spend", "agent orchestrator"),
        ("7×", "faster Kafka pipeline", "14 hours to under 2"),
    )
    pieces = []
    for index, (value, result, context) in enumerate(metrics):
        x = index * 250 + 2
        pieces.extend([
            label(x, 49, value, 40, "metric tabular"),
            label(x, 76, result, 15, "muted"),
            label(x, 96, context, 15, "muted"),
        ])
    return svg_doc("Impact across support, product matching, AI tool spend, and trade data", 1000, 120, theme,
                   "\n".join(pieces), IMPACT_CSS)


def groupbasket_figure() -> str:
    messages = (
        ("R", "atta and coke zero", "teal", 119, 181),
        ("A", "ek doodh bhi mangwa lena", "violet", 157, 236),
        ("N", "eggs too, shared", "orange", 195, 167),
    )
    pieces = []
    for initial, text, colour, y, end in messages:
        pieces.extend([
            f'<circle cx="34" cy="{y}" r="10" fill="none" stroke="var(--{colour})" stroke-opacity=".48"/>',
            label(34, y + 5, initial, 14.25, "muted medium", "middle"),
            label(48, y + 5, text, 14.5),
            f'<circle cx="{end}" cy="{y}" r="1.6" fill="var(--{colour})"/>',
            line(f"M {end} {y} C {end + 26} {y} 225 157 247 157", colour, 1.15, .7),
        ])
    pieces.extend([
        label(256, 162, "1 cart · 4 items", 14.5, "medium tabular"),
        line("M 360 157 C 373 157 372 128 383 128"),
        line("M 360 157 H 383", "teal", 1.15, .72),
        label(389, 133, "Instamart ₹471", 14.5, "muted tabular"),
        label(389, 162, "Zepto ₹438", 14.5, "medium tabular"),
        line("M 473 156 l 3 3 5 -6", "teal", 1.65),
        label(389, 197, "split", 14.5, "muted"),
        arrow(421, 192, 10),
        label(438, 197, "Splitwise", 14.5, "muted"),
    ])
    return "\n".join(pieces)


def focusnotes_figure() -> str:
    source = (
        (117, 150, "hairline", .85),
        (138, 173, "accent", .38),
        (156, 118, "accent", .38),
        (177, 156, "hairline", .85),
        (198, 91, "hairline", .85),
    )
    pieces = [
        line(f"M 34 {y} h {width}", colour, 4.5, opacity)
        for y, width, colour, opacity in source
    ]
    pieces.extend([
        line("M 25 132 v 30", "accent", 1.65, .78),
        arrow(229, 149, 31),
        label(291, 122, "inbox.md", 16, "medium"),
        label(291, 152, "- selected quote", 14.5),
        label(291, 175, "- OCR", 14.5),
        arrow(339, 170, 11),
        label(357, 175, "text", 14.5),
        label(291, 199, "#reading", 14.5, "accent"),
    ])
    return "\n".join(pieces)


def dashboard_figure() -> str:
    heights = (18, 27, 22, 34, 29, 41, 35, 47, 40, 49, 44, 55, 48, 59)
    pieces = [
        label(24, 130, "Tokens", 14.5, "muted"),
        label(24, 169, "12,847,391", 30, "medium tabular"),
        label(24, 195, "this month", 14.5, "muted"),
        line("M 280 185.5 H 496"),
        label(280, 208, "cache hit 91%", 14.5, "muted tabular"),
    ]
    for index, height in enumerate(heights):
        x = 284 + index * 16
        pieces.append(line(f"M {x} 183 v {-height * 1.15:.2f}", "accent", 5.5, .64))
    return "\n".join(pieces)


def quorum_figure() -> str:
    pieces = []
    # The original final bars range from 154 to 166 on a 204-unit track.
    for index, agreement in enumerate((160, 166, 154, 164, 158)):
        y = 110 + index * 23
        pieces.extend([
            label(24, y + 5, f"m{index + 1}", 14.5, "muted tabular"),
            line(f"M 58 {y} h 152", width=4.5),
            line(f"M 58 {y} h {152 * agreement / 204:.2f}", "violet", 4.5, .69),
        ])
    pieces.extend([
        '<circle cx="221" cy="179" r="2.75" fill="var(--pink)"/>',
        label(231, 184, "contradiction", 14.5, "muted"),
        '<circle cx="437" cy="152" r="34" fill="none" stroke="var(--hairline)" stroke-width="4"/>',
        '<circle cx="437" cy="152" r="34" pathLength="100" fill="none" stroke="var(--accent)" '
        'stroke-width="4" stroke-linecap="round" stroke-dasharray="87 13" transform="rotate(-90 437 152)"/>',
        label(437, 159, "0.87", 22, "medium tabular", "middle"),
        label(437, 211, "unity score", 14.5, "muted", "middle"),
    ])
    return "\n".join(pieces)


def status_pill(status: str) -> str:
    width = {"early access": 105, "open source": 106, "private": 70}[status]
    early = status == "early access"
    x = 496 - width
    middle = width - 25
    path = f"M {x + 12.5:g} 22 h {middle} a 12.5 12.5 0 0 1 0 25 h -{middle} a 12.5 12.5 0 0 1 0 -25 Z"
    colours = 'fill="var(--accent)" fill-opacity=".075"' if early else 'fill="none" stroke="var(--hairline)"'
    return (
        f'<path d="{path}" {colours}/>'
        + label(496 - width / 2, 39.5, status, 14.25, "accent medium" if early else "muted", "middle")
    )


def card(theme: dict[str, str], title: str, status: str, description: str, illustration: str,
         stack: str, link: str) -> str:
    body = "\n".join([
        '<rect x=".5" y=".5" width="519" height="279" rx="6" fill="none" stroke="var(--hairline)"/>',
        label(24, 43, title, 23, "semibold"),
        status_pill(status),
        label(24, 72, description, 16, "muted"),
        illustration,
        label(24, 255, stack, 14.25, "muted"),
        label(496, 255, link, 14.25, "accent", "end"),
    ])
    return svg_doc(f"{title}, {status}. {description}", 520, 280, theme, body)


def main() -> None:
    projects = (
        ("groupbasket", "GroupBasket", "early access", "One grocery order for the whole flat.",
         groupbasket_figure(), "TypeScript · WhatsApp · Splitwise", "groupbasket.in"),
        ("focusnotes", "focusnotes", "open source", "Take notes without breaking focus.",
         focusnotes_figure(), "Swift · C# · on-device OCR", "focusnotes.pages.dev"),
        ("dashboard", "ai-usage-dashboard", "open source", "Where my AI coding tokens and dollars go.",
         dashboard_figure(), "Python · local-only", "repo"),
        ("quorum", "Quorum", "private", "One prompt, five models, one answer.",
         quorum_figure(), "Python", "friends only"),
    )
    for name, theme in THEMES.items():
        figures = {
            "banner": banner(theme),
            "impact": impact(theme),
            **{f"card-{slug}": card(theme, *project) for slug, *project in projects},
        }
        for slug, document in figures.items():
            (OUT / f"{slug}-{name}.svg").write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
