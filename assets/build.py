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
        "cloud-pink": "#c32b80", "cloud-teal": "#008c78", "cloud-orange": "#d65400",
        "cloud-green": "#2b8732", "cloud-violet": "#7040ec", "orange-text": "#ad4300",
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
.medium { font-weight: 500; }
.semibold { font-weight: 600; }
.secondary { fill-opacity: .8; }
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
  25% { transform: translateX(-124px); }
  75% { transform: translateX(133px); }
}
@keyframes drift-y {
  14% { transform: translateY(-30px); }
  62% { transform: translateY(36px); }
  89% { transform: translateY(-25px); }
}

@media (prefers-reduced-motion: reduce) {
  .intro, .cloud, .lens-x, .lens-y { animation: none; }
}
"""

IMPACT_CSS = """
.metric {
  font-weight: 700;
  font-stretch: 120%;
  letter-spacing: -.025em;
}
.teal { fill: var(--cloud-teal, var(--teal)); }
.pink { fill: var(--pink); }
.orange { fill: var(--cloud-orange, var(--orange)); }
.violet { fill: var(--violet); }
"""

CARD_CSS = """
.card-title, .card-description { font-stretch: 92%; }
.early-access { fill: var(--orange-text, var(--orange)); }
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


# Gaussian components (point count, centre, spread, and tint).
CLUSTERS = (
    (198, 734, 161, 94, 60, "ink"),
    (151, 757, 170, 118, 67, "graphite"),
    (155, 600, 158, 41, 35, "pink"),
    (165, 672, 194, 43, 41, "teal"),
    (145, 758, 119, 43, 39, "orange"),
    (118, 829, 191, 49, 41, "green"),
    (118, 890, 165, 38, 40, "violet"),
    (112, 726, 162, 64, 42, "accent"),
)


@cache
def point_cloud() -> tuple[str, str]:
    rng = Random(527)
    quiet = defaultdict(list)
    lit = defaultdict(list)

    for count, cx, cy, spread_x, spread_y, colour in CLUSTERS:
        neutral = colour in ("ink", "graphite")
        tint = f"var(--{colour})"
        cloud_tint = tint if neutral or colour == "accent" else f"var(--cloud-{colour}, {tint})"
        opacities = (.22, .30, .38, .46) if neutral else (.61, .73, .84, .95)
        for _ in range(count):
            while True:
                x = rng.gauss(cx, spread_x)
                y = rng.gauss(cy, spread_y) + (x - cx) * .08
                if 473 < x < 996 and 20 < y < 300:
                    break
            is_outlier = ((x - 748) / 221) ** 2 + ((y - 161) / 105) ** 2 > 1
            opacity = rng.choice(opacities)
            if is_outlier:
                opacity = opacity * .72 if neutral else max(.55, opacity * .86)
            radius = rng.triangular(.8, 1.85, 1.05) if is_outlier else rng.triangular(.8, 2.6, 1.52)
            position = f'<circle cx="{x:.1f}" cy="{y:.1f}"'
            quiet[cloud_tint, round(opacity, 2)].append(f'{position} r="{radius:.2f}"/>')
            lit["var(--accent)" if neutral else cloud_tint, 1].append(f'{position} r="{radius * 1.65:.2f}"/>')

    def layers(groups: dict[tuple[str, float], list[str]]) -> str:
        return "\n".join(
            f'<g fill="{tint}" fill-opacity="{opacity:g}">\n' + "\n".join(dots) + "\n</g>"
            for (tint, opacity), dots in groups.items()
        )

    return layers(quiet), layers(lit)


def banner(theme: dict[str, str]) -> str:
    quiet, lit = point_cloud()
    mask = """
<defs>
  <filter id="lens-feather" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="12"/>
  </filter>
  <filter id="lens-glow" x="-250%" y="-250%" width="600%" height="600%">
    <feGaussianBlur stdDeviation="22"/>
  </filter>
  <mask id="lens" mask-type="alpha" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="320">
    <g class="lens-x"><g class="lens-y">
      <circle cx="748" cy="158" r="52" fill="white" filter="url(#lens-feather)"/>
    </g></g>
  </mask>
</defs>"""
    glow = """
<g class="lens-x"><g class="lens-y">
  <circle cx="748" cy="158" r="37" fill="var(--accent)" opacity=".19" filter="url(#lens-glow)"/>
</g></g>"""
    intro = "\n".join([
        '<g class="intro">',
        label(0, 115, "Nehul", 72, "name"),
        label(0, 186, "Bhatnagar", 72, "name"),
        label(2, 233, "I build LLM systems that hold up in production.", 20, "secondary"),
        "</g>",
    ])
    body = "\n".join([
        mask, '<g class="cloud">', glow, quiet, f'<g mask="url(#lens)">{lit}</g>', "</g>", intro,
    ])
    return svg_doc("Nehul Bhatnagar. I build LLM systems that hold up in production.", 1000, 320, theme,
                   body, BANNER_CSS)


def impact(theme: dict[str, str]) -> str:
    metrics = (
        ("70%", "fewer how-to tickets", "teal"),
        ("$1.3M", "ARR across 3 clients", "pink"),
        ("75%", "lower AI-tool spend", "orange"),
        ("7×", "faster Kafka pipeline", "violet"),
    )
    pieces = []
    for index, (value, result, colour) in enumerate(metrics):
        x = index * 250 + 2
        pieces.extend([
            label(x, 61, value, 54, f"metric tabular {colour}"),
            label(x, 90, result, 16, "medium"),
        ])
    return svg_doc("Impact across support, product matching, AI tool spend, and trade data", 1000, 110, theme,
                   "\n".join(pieces), IMPACT_CSS)


def groupbasket_figure() -> str:
    return """
<g fill="var(--orange)">
  <path d="M 13 19 H 38 Q 44 19 44 25 V 38 Q 44 44 38 44 H 33 L 34 51 L 24 44 H 13 Q 7 44 7 38 V 25 Q 7 19 13 19 Z"
        opacity=".55"/>
  <path d="M 58 8 H 79 Q 86 8 86 15 V 29 Q 86 36 79 36 H 74 L 69 44 L 65 36 H 58 Q 51 36 51 29 V 15 Q 51 8 58 8 Z"
        opacity=".9"/>
  <path d="M 99 21 H 125 Q 132 21 132 28 V 40 Q 132 47 125 47 H 114 L 104 54 L 106 47 H 99 Q 93 47 93 40 V 28 Q 93 21 99 21 Z"
        opacity=".55"/>
  <path d="M 36 57 Q 47 68 64 73 M 69 51 V 71 M 102 59 Q 89 69 74 73"
        fill="none" stroke="var(--orange)" stroke-width="3.5" stroke-linecap="round" opacity=".55"/>
  <path d="M 24 90 H 114 L 106 120 Q 104 130 94 130 H 44 Q 34 130 32 120 Z
           M 50 99 a 3 3 0 0 0 -3 4 l 3 14 a 3 3 0 0 0 6 -1 l -3 -14 a 3 3 0 0 0 -3 -3 Z
           M 69 99 a 3 3 0 0 0 -3 3 v 14 a 3 3 0 0 0 6 0 v -14 a 3 3 0 0 0 -3 -3 Z
           M 88 99 a 3 3 0 0 0 -3 3 l -3 14 a 3 3 0 0 0 6 1 l 3 -14 a 3 3 0 0 0 -3 -4 Z"
        fill-rule="evenodd" opacity=".9"/>
  <rect x="20" y="81" width="98" height="9" rx="4.5"/>
</g>"""


def focusnotes_figure() -> str:
    return """
<g fill="var(--teal)">
  <path d="M 13 37 H 60 M 13 52 H 55 M 13 90 H 60 M 13 105 H 45"
        fill="none" stroke="var(--teal)" stroke-width="5" stroke-linecap="round" opacity=".42"/>
  <rect x="5" y="62" width="61" height="18" rx="4" opacity=".28"/>
  <rect x="11" y="68" width="46" height="6" rx="3" opacity=".92"/>
  <path d="M 63 71 C 77 71 73 45 89 45 M 82 40 L 89 45 L 83 51"
        fill="none" stroke="var(--teal)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 100 22 H 121 L 137 38 V 113 Q 137 119 131 119 H 100 Q 94 119 94 113 V 28 Q 94 22 100 22 Z"
        opacity=".55"/>
  <path d="M 121 22 L 137 38 H 125 Q 121 38 121 34 Z" opacity=".9"/>
</g>"""


def dashboard_figure() -> str:
    return """
<g fill="var(--violet)">
  <rect x="12" y="94" width="26" height="29" rx="5" opacity=".32"/>
  <rect x="55" y="82" width="26" height="41" rx="5" opacity=".55"/>
  <rect x="98" y="59" width="26" height="64" rx="5" opacity=".74"/>
  <path d="M 14 79 L 52 62 L 74 66 L 122 22 M 108 23 L 122 22 L 121 36"
        fill="none" stroke="var(--violet)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""


def quorum_figure() -> str:
    return """
<g fill="var(--pink)">
  <path d="M 41 20 Q 62 24 86 70 M 23 45 Q 52 48 86 70 M 15 70 H 86
           M 23 95 Q 52 92 86 70 M 41 120 Q 62 116 86 70"
        fill="none" stroke="var(--pink)" stroke-width="3.5" opacity=".32"/>
  <g opacity=".74">
    <circle cx="41" cy="20" r="7"/>
    <circle cx="23" cy="45" r="7"/>
    <circle cx="15" cy="70" r="7"/>
    <circle cx="23" cy="95" r="7"/>
    <circle cx="41" cy="120" r="7"/>
  </g>
  <circle cx="96" cy="70" r="15"/>
  <path d="M 87 38 A 33 33 0 1 1 87 102"
        fill="none" stroke="var(--pink)" stroke-width="7" stroke-linecap="round"/>
</g>"""


def status_pill(status: str, x: int) -> str:
    width = 66 if status == "private" else 102
    early = status == "early access"
    stroke = "var(--orange-text, var(--orange))" if early else "var(--hairline)"
    return (
        f'<rect x="{x}" y="27" width="{width}" height="26" rx="13" fill="none" stroke="{stroke}"/>'
        + label(x + width / 2, 45, status, 14.25, "early-access medium" if early else "muted medium", "middle")
    )


def card(theme: dict[str, str], title: str, status: str, pill_x: int, description: tuple[str, str],
         illustration: str, stack: str) -> str:
    first_line, second_line = description
    body = "\n".join([
        '<rect x=".5" y=".5" width="519" height="219" rx="6" fill="none" stroke="var(--hairline)"/>',
        label(24, 49, title, 26, "card-title semibold"),
        status_pill(status, pill_x),
        label(24, 91, first_line, 17, "card-description secondary"),
        label(24, 115, second_line, 17, "card-description secondary"),
        f'<g transform="translate(352 40)">{illustration}\n</g>',
        label(24, 191, stack, 14.5, "muted"),
    ])
    return svg_doc(f"{title}, {status}. {first_line} {second_line}", 520, 220, theme, body, CARD_CSS)


def main() -> None:
    projects = (
        ("groupbasket", "GroupBasket", "early access", 185,
         ("One grocery order for the whole flat:", "WhatsApp in, cheapest cart out."),
         groupbasket_figure(), "TypeScript"),
        ("focusnotes", "focusnotes", "open source", 161,
         ("Take notes without breaking focus.", "Text, screenshots and OCR into Markdown."),
         focusnotes_figure(), "Swift · C#"),
        ("dashboard", "ai-usage-dashboard", "open source", 268,
         ("Where my AI coding tokens and dollars go,", "read locally from agent logs."),
         dashboard_figure(), "Python"),
        ("quorum", "Quorum", "private", 130,
         ("One prompt, five models, one answer,", "with an agreement score."),
         quorum_figure(), "Python"),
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
