import math
import random
from pathlib import Path

CLUSTERS = [
    (160, 248, 217, -183, 52, 0.2, 'a'),
    (289, 111, 248, 63, 53, 1.8, 'b'),
    (358, 273, 259, -110, 70, 3.1, 'c'),
    (523, 122, 215, 129, 60, 4.4, 'd'),
    (563, 283, 215, -153, 55, 5.5, 'e'),
]
THEMES = {
    'dark': ('#090E20', '#F2F6FF', '#B2C4E1', ('#54E0ED', '#648CFF', '#B49AFD', '#FFAF68', '#FF719E', '#94AEDF')),
    'light': ('#F0F4FC', '#0A1736', '#384E72', ('#008D9F', '#235BEA', '#8144DE', '#D9620B', '#DB3163', '#516C99')),
}


def generate_cloud():
    rng = random.Random(42)
    points = []
    groups = []
    for cx, cy, length, rise, width, phase, color in CLUSTERS:
        group = []
        for _ in range(620):
            t = rng.betavariate(1.35, 1.35)
            bend = math.sin(t * math.pi * 2 + phase) * 17 + math.sin(t * math.pi * 3 + phase) * 5
            taper = 0.14 + 0.86 * math.sin(math.pi * t) ** 0.75
            offset = max(-2.0, min(2.0, rng.gauss(0, 0.63))) * width * taper
            x = cx + (t - 0.5) * length + offset * (-rise / length) * 0.42
            y = cy + (t - 0.5) * rise + bend + offset
            if x < 2 or x > 738 or y < -8 or y > 428:
                continue
            depth = rng.random()
            radius = 0.95 + 2.5 * depth ** 2.2
            opacity = 0.25 + 0.72 * depth
            group.append((x, y, radius, opacity, color))
        groups.append(group)
        points.extend(group)

    output = ['<style>@media (prefers-reduced-motion:no-preference){.focus-pulse{animation:nehul-pulse 3.8s ease-in-out infinite;transform-origin:430px 259px}}@keyframes nehul-pulse{0%,100%{opacity:.45;transform:scale(1)}50%{opacity:.12;transform:scale(1.28)}}</style>']
    for group in groups:
        anchors = rng.sample(group, min(130, len(group)))
        edges = set()
        segments = []
        for index, point in enumerate(anchors):
            nearest = sorted(
                ((point[0] - other[0]) ** 2 + (point[1] - other[1]) ** 2, other_index)
                for other_index, other in enumerate(anchors) if other_index != index
            )[:3]
            for distance, other_index in nearest:
                edge = tuple(sorted((index, other_index)))
                if edge in edges or distance > 1600:
                    continue
                edges.add(edge)
                other = anchors[other_index]
                segments.append(f'M{point[0]:.1f} {point[1]:.1f}L{other[0]:.1f} {other[1]:.1f}')
        output.append('<path d="' + ' '.join(segments) + '" fill="none" stroke="var(--edge)" stroke-width=".85" opacity=".54"/>')

    for first, second in [(0, 1), (1, 2), (2, 3), (3, 4)]:
        pairs = sorted(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2, p, q) for p in groups[first] for q in groups[second])
        for _, point, other in pairs[::max(1, len(pairs) // 3)][:2]:
            if math.dist(point[:2], other[:2]) < 115:
                output.append(f'<path d="M{point[0]:.1f} {point[1]:.1f}L{other[0]:.1f} {other[1]:.1f}" fill="none" stroke="var(--edge)" stroke-width=".55" opacity=".28"/>')

    for x, y, radius, opacity, color in sorted(points, key=lambda point: point[2]):
        output.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" fill="var(--{color})" opacity="{opacity:.2f}"/>')

    group = groups[2]
    center = min(group, key=lambda point: (point[0] - 430) ** 2 + (point[1] - 259) ** 2)
    x, y = center[:2]
    nearby = sorted((point for point in group if point is not center), key=lambda point: (point[0] - x) ** 2 + (point[1] - y) ** 2)[:7]
    output[0] = output[0].replace('430px 259px', f'{x:.1f}px {y:.1f}px')
    for point in nearby:
        output.append(f'<path d="M{x:.1f} {y:.1f}L{point[0]:.1f} {point[1]:.1f}" stroke="var(--c)" stroke-width=".85" opacity=".9"/>')
        output.append(f'<circle cx="{point[0]:.1f}" cy="{point[1]:.1f}" r="2.2" fill="var(--c)"/>')
    output.append(f'<circle class="focus-pulse" cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="var(--c)" stroke-width=".8" opacity=".45"/>')
    output.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="none" stroke="var(--c)" stroke-width="1.1"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="var(--c)"/>')
    return '\n'.join(output)


def main():
    cloud = generate_cloud()
    for theme, (background, title, supporting, colors) in THEMES.items():
        variables = ';'.join(f'--{key}:{value}' for key, value in zip(('a', 'b', 'c', 'd', 'e', 'edge'), colors))
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="420" viewBox="0 0 1320 420" role="img" aria-labelledby="title desc" style="{variables}">
<title id="title">Nehul Bhatnagar — Machine Learning Engineer II</title>
<desc id="desc">An illustrated embedding neighbourhood of colorful points and connections beside the name and role.</desc>
<rect width="1320" height="420" fill="{background}"/>
<g font-family="Helvetica Neue, Helvetica, Arial, sans-serif">
<text x="52" y="157" font-size="116" font-weight="700" letter-spacing="-5px" fill="{title}">Nehul</text>
<text x="52" y="268" font-size="116" font-weight="700" letter-spacing="-5px" fill="{title}">Bhatnagar</text>
<text x="58" y="344" font-size="36" font-weight="500" letter-spacing="-1.1px" fill="{supporting}">Machine Learning Engineer II</text>
</g>
<g transform="translate(594 0)">
{cloud}
</g>
</svg>
'''
        (Path(__file__).parent / f'embedding-{theme}.svg').write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    main()
