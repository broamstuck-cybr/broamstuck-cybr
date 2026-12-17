# SPDX-License-Identifier: MIT
"""Tideglass + copper double meteor impression, painted as a static foil layer.

Derived from the self-contained Tideglass print. Place over the original dawn
and sky inside the existing upper dome clip; original weather remains active.
"""
PENS = {
    "teal": ("#3af2da", "#cefff1", "M0 0 Q-95 -8 -250 1 Q-102 1 0 6 M-25 -7 Q-115 -12 -183 -6 Q-110 -8 -25 -5"),
    "ember": ("#ff8749", "#ffefb0", "M0 0 L-95 -6 L-75 -3 L-212 0 L-57 4 L-65 6 L-17 5 M-81 -6 L-157 -10 L-111 -6 M-119 6 L-189 9 L-145 6"),
}

def _path(d, color, opacity=1):
    return f'<path d="{d}" fill="{color}" opacity="{opacity}"/>'


def _line(d, color, width=1, opacity=1):
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}" opacity="{opacity}" fill="none"/>'


def _group(x, y, children, scale=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{children}</g>'


def _stamp(key, x, y, scale=1, angle=0):
    return f'<use href="#{key}" transform="translate({x} {y}) rotate({angle}) scale({scale})"/>'


def _glyphs(points, color, size=11, alpha=.8):
    """Position every printing mark, not the text advance of a particular font."""
    xs = " ".join(str(int(x)) for x, _, _ in points)
    ys = " ".join(str(int(y)) for _, y, _ in points)
    inks = "".join(g for _, _, g in points)
    return (f'<text x="{xs}" y="{ys}" fill="{color}" opacity="{alpha}" '
            f'font-family="monospace" font-size="{size}" font-weight="700">{inks}</text>')


def _light(prefix, x, y, rx, ry, alpha=1):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" '
            f'fill="url(#{prefix}-bloom)" opacity="{alpha}"/>')


def _comet(p, kind, x, y, angle, size):
    hue, paper, d = PENS[kind]
    head = _path(d, f"url(#{p}-trail)")
    head += _line("M-179 0Q-114 0 0 1", paper, 1.3)
    head += _line("M-139 -4L-19 -2 M-153 5L-31 4", hue, 2, .53)
    head += _glyphs([(-55, -8, "'"), (-104, 13, ":"), (-172, 7, "."), (-89, -10, "+"), (-22, 12, ".")], paper, 10)
    head += _path("M-12 1Q0-8 8 0 2 8-12 1", hue) + _stamp(p+"-star", 0, 0, 1.6, -angle)
    head += _line("M-25 1L19 1", paper, 1.4)
    return _group(x, y, f'<g class="wx-comet">{head}</g>', size, angle)


def tideglass():
    """Inert: no script, URI, motion, filter, guessed location or request."""
    out = ['<g id="mat-tideglass" pointer-events="none" aria-hidden="true">']
    for p, material, x, y, angle, size in (
        ("mat-tide", "teal", 756, 78, 13, .76),
        ("mat-copper", "ember", 432, 139, 158, .47),
    ):
        pen, paper, _ = PENS[material]
        out.append(f"""<defs>
<linearGradient id="{p}-trail">
 <stop stop-color="{pen}" stop-opacity=".02"/><stop offset=".65" stop-color="{pen}"/><stop offset="1" stop-color="{paper}"/>
</linearGradient>
<radialGradient id="{p}-bloom">
 <stop stop-color="{paper}" stop-opacity=".85"/><stop offset=".23" stop-color="{pen}" stop-opacity=".6"/>
 <stop offset=".52" stop-color="{pen}" stop-opacity=".18"/><stop offset="1" stop-color="{pen}" stop-opacity="0"/>
</radialGradient>
<path id="{p}-star" fill="{paper}" d="M0-12C1-3 2-2 9 0 2 1 1 2 0 13-1 2-2 1-9 0-2-2-1-3 0-12"/>
</defs>""")
        out.append(_light(p, x, y, 37, 35, .82))
        out.append(_comet(p, material, x, y, angle, size))
    out.append('<path d="M571 50Q628 48 701 53T831 39 M582 53Q651 49 726 55T852 42" '
               'stroke="#8fd7c2" stroke-opacity=".56" fill="none"/>')
    out.append('</g>')
    return out
