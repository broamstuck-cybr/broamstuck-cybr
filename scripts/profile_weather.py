# SPDX-License-Identifier: MIT
"""Ten woodcuts for one night sky. Offline, deterministic, no location or fetch.

Generate only the selected impression. On the README use weather_layer("mat")
in place of the old meteor group, inside the dome clip. On the Observatory
load one weather_plate(key) as a transparent, pointer-transparent <img> above
the panorama. All views use the same 1168 × 236 coordinate system.
"""
from math import sin
from random import Random
from typing import NamedTuple


class Print(NamedTuple):
    title: str
    note: str
    shadow: str
    mid: str
    light: str
    paper: str
    meteor: str


# Descriptive titles rather than forecasts; each view owns exactly one palette.
MOODS = {
    "tideglass": Print("Tideglass", "Sea-glass curtains over a solitary beacon.", "#041830", "#114c62", "#42e7ce", "#ebfff0", "teal"),
    "redwake": Print("Red Wake", "A copper eclipse behind the drowned cathedral.", "#170e21", "#6c2141", "#ff624a", "#ffdfae", "ember"),
    "bellstorm": Print("Before the Bell", "A lilac fracture above the cliff temple.", "#0b1028", "#393962", "#af9aff", "#fdf5ff", "ink"),
    "floating_lights": Print("Paper Harbor", "Apricot lanterns climb through blue drizzle.", "#10132d", "#50405e", "#ff9b49", "#fff7c5", "ember"),
    "foxsnow": Print("Fox Snow", "Silver frost settles on a gate between peaks.", "#0d223e", "#42749a", "#92ddff", "#f7ffff", "teal"),
    "orchard": Print("The Last Orchard", "Blush petals on a plum-colored footbridge.", "#24152f", "#6f365b", "#ffa0ae", "#fff1df", "ember"),
    "sunbreak": Print("Break in the Squall", "Honey sun shafts catch the sails of the bay.", "#082638", "#335167", "#ffc066", "#fff8cd", "ember"),
    "maple": Print("The Turning Mill", "Burnt sienna leaves race a distant windmill.", "#1c1427", "#734032", "#ffa34e", "#ffedb9", "ember"),
    "inkfall": Print("Inkfall", "Amethyst cascades spill from islands in the air.", "#121232", "#423471", "#c093ff", "#f8eaff", "ink"),
    "fireflies": Print("After the Ferry", "Firefly gold drifts through jade reeds and a sleeping skiff.", "#041f2c", "#175155", "#c4e977", "#fff9c0", "teal"),
}

# CSS object-position X for narrow Observatory crops with object-fit: cover.
FOCUS = {
    "tideglass":93, "redwake":23, "bellstorm":11, "floating_lights":74, "foxsnow":96,
    "orchard":72, "sunbreak":82, "maple":16, "inkfall":82, "fireflies":75,
}

# A common value script (cool dark / raised foil / cream) but different pen cuts.
PENS = {
    "teal": ("#3af2da", "#cefff1", "M0 0 Q-95 -8 -250 1 Q-102 1 0 6 M-25 -7 Q-115 -12 -183 -6 Q-110 -8 -25 -5"),
    "ink": ("#bf92ff", "#fbecff", "M0 0 Q-70 -11 -265 -3 Q-95 -4 -30 1 L-195 9 Q-83 10 0 3 M-48 -10 L-103 -13 L-73 -10"),
    "ember": ("#ff8749", "#ffefb0", "M0 0 L-95 -6 L-75 -3 L-212 0 L-57 4 L-65 6 L-17 5 M-81 -6 L-157 -10 L-111 -6 M-119 6 L-189 9 L-145 6"),
}

# Animation is opt-in: the printed keyframe is also the fallback for SVG
# readers without CSS, CSS-disabled GitHub clients, and reduced motion.
_MOTION = """<style>
@media (prefers-reduced-motion:no-preference){
 @keyframes wx-run{0%{transform:translateX(-370px);opacity:0}4%{opacity:1}22%{opacity:1}29%,100%{transform:translateX(490px);opacity:0}}
 @keyframes wx-drift{from{transform:translate(0,0)}to{transform:translate(15px,-9px)}}
 @keyframes wx-light{from{opacity:.67}to{opacity:1}}
 .wx-comet{animation:wx-run 12s -1.54s linear infinite}
 .wx-wind{animation:wx-drift 7s ease-in-out infinite alternate}
 .wx-lit{animation:wx-light 4s ease-in-out infinite alternate}
}
</style>"""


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


def _defs(p, ink):
    pen, _, _ = PENS[ink.meteor]
    return f"""<defs>
<linearGradient id="{p}-wash" x1="0" y1="0" x2="0" y2="1">
 <stop stop-color="{ink.shadow}" stop-opacity=".55"/><stop offset=".52" stop-color="{ink.mid}" stop-opacity=".30"/>
 <stop offset=".83" stop-color="{ink.shadow}" stop-opacity=".42"/><stop offset="1" stop-color="{ink.shadow}" stop-opacity=".12"/>
</linearGradient>
<radialGradient id="{p}-bloom">
 <stop stop-color="{ink.paper}"/><stop offset=".16" stop-color="{ink.light}" stop-opacity=".87"/>
 <stop offset=".48" stop-color="{ink.light}" stop-opacity=".34"/><stop offset="1" stop-color="{ink.light}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="{p}-trail">
 <stop stop-color="{pen}" stop-opacity=".02"/><stop offset=".65" stop-color="{pen}"/><stop offset="1" stop-color="#fffee9"/>
</linearGradient>
<linearGradient id="{p}-silk" x1="0" y1="0" x2=".09" y2="1">
 <stop stop-color="{ink.light}" stop-opacity="0"/><stop offset=".65" stop-color="{ink.light}" stop-opacity=".52"/>
 <stop offset="1" stop-color="{ink.paper}" stop-opacity=".85"/>
</linearGradient>
<pattern id="{p}-hatch" width="54" height="17" patternUnits="userSpaceOnUse" patternTransform="skewX(-12)">
 <text font-family="monospace" font-size="8.5" fill="{ink.light}" opacity=".44"><tspan x="0" y="7">/|::  =- .</tspan><tspan x="0" y="15">. ' //.:,</tspan></text>
</pattern>
<g id="{p}-pine">
 <path fill="{ink.shadow}" d="M-2 0V-17l-13 4 7-10-6 1 7-8-4 1 6-11-3 1 6-13-2 1 4-13 6 19-3-1 6 13-4-1 9 12-6-1 8 11-14-4V0Z"/>
 <path fill="{ink.mid}" d="M1-53l4 10-4-1 7 12-5-2 5 9-7-6 2 9-5-6 3-4-3-5 3 1Z"/>
</g>
<g id="{p}-star">
 <path fill="{ink.paper}" d="M0-12C1-3 2-2 9 0 2 1 1 2 0 13-1 2-2 1-9 0-2-2-1-3 0-12"/>
</g>
</defs>"""


def _comet(p, kind, x, y, angle, size):
    hue, paper, d = PENS[kind]
    head = _path(d, f"url(#{p}-trail)")
    head += _line("M-179 0Q-114 0 0 1", paper, 1.3)
    head += _line("M-139 -4L-19 -2 M-153 5L-31 4", hue, 2, .53)
    head += _glyphs([(-55, -8, "'"), (-104, 13, ":"), (-172, 7, "."), (-89, -10, "+"), (-22, 12, ".")], paper, 10)
    head += _path("M-12 1Q0-8 8 0 2 8-12 1", hue) + _stamp(p+"-star", 0, 0, 1.6, -angle)
    head += _line("M-25 1L19 1", paper, 1.4)
    return _group(x, y, f'<g class="wx-comet">{head}</g>', size, angle)


def _shores(p, ink, d):
    return _path(d, ink.shadow) + _path(d, f"url(#{p}-hatch)", .61)


def _water(p, ink, x, rng):
    # Broken typographic highlights, interrupted by horizontal ink skips.
    points, flecks = [], []
    for i in range(21):
        dx = rng.randint(-12-i*3, 12+i*3)
        y = 192+i*2
        points.append((x+dx, y, rng.choice("=~_:")))
        flecks.append(f"M{x+dx-6} {y}h{rng.randint(7,37)}")
    return (_light(p, x, 203, 144, 19, .53) + _glyphs(points, ink.light, 11) +
            _line("".join(flecks), ink.paper, 1.2, .78))


def _trees(p, x, y, scale, n, rng):
    return "".join(_stamp(p+"-pine", x+i*17, y+rng.randrange(10),
                          round(scale*rng.uniform(.5, 1.6), 2)) for i in range(n))


def _scene(key, p, ink, rng):
    """Foreground and sky cut separately to preserve the original glyph painting."""
    dark, mid, light, paper = ink.shadow, ink.mid, ink.light, ink.paper
    sky, land, wind = "", "", ""
    silk = f"url(#{p}-silk)"
    # A meteor's frozen proof sits in each print's negative space.
    shot = (668, 93, 16, .94)
    if key == "tideglass":
        sky = _light(p, 350, 84, 403, 138, .49)
        sky += _path("M-30-35H1008L970 104C828 21 681 81 534 32S363 135 183 94Q85 74-30 159Z", silk, .75)
        sky += _path("M55-25H671L626 58C462 0 314 154 211 92Q159 62 52 143Z", silk, .49)
        wind += _line("M-23 157C132 14 198 180 376 79S582 84 716 62M62 126Q153 78 218 116T437 67", light, 1.4, .78)
        wind += _glyphs([(i, 79+28*sin(i/44)+23*sin(i/123), rng.choice(":;|!/.")) for i in range(37, 730, 9)], paper, 13, .65)
        land = _shores(p, ink, "M0 160l72 4 50 20 93 9 67 18-78 6 40 7 94 12H0ZM1168 155l-85 16-30 9-100-5-44 9-43 21 109-6 44 11-25 9 51 17h123Z")
        land += _trees(p, 12, 176, .95, 8, rng)
        land += _path("M914 188l9-60h-5v-5h5v-14l-4-1 12-9 13 9-4 1v14h5v5h-5l8 60Z", dark)
        land += _path("M920 177l6-47h6l-1 44M925 121v-10h13v10", paper, .96)
        land += _path("M931 115L585 86v60Z", light, .22) + _light(p, 931, 116, 51, 38)
        land += _line("M921 133l21 8M920 144l23 8M918 155l26 8M933 99V88", mid, 2.4)
        land += _glyphs([(i,187+rng.randrange(8),rng.choice("=~:")) for i in range(276,910,17)],light,9,.6)
        land += _water(p, ink, 800, rng)
        shot = (665, 95, 15, .84)
    elif key == "redwake":
        sky = _light(p, 361, 84, 230, 190)
        sky += _line("M292 84a69 69 0 1 0 138 0 69 69 0 1 0-138 0", light, 1.5, .8)
        sky += _path("M302 84a59 59 0 1 0 118 0 59 59 0 1 0-118 0", paper)
        sky += _path("M302 80a57 57 0 1 0 114 0 57 57 0 1 0-114 0", dark)
        sky += _path("M195 101l155-3-69 5 222-1-210 9 36-4M385 121l132 3-163 6Z", mid, .86)
        sky += _stamp(p+"-star", 399, 127, 1.4)
        land = _shores(p, ink, "M0 206l64-18 98-10 54 13 70 4 41 12-86 22 51 7H0ZM1168 140l-154 21-85-5-100 23-85 5-90 19 85 6-52 27h481Z")
        land += _path("M805 180v-32l64-29 54 14 80 45Z", dark)
        land += _line("M814 143l37-15M885 125l27 9M938 145l44 11",light,1.3,.63)
        land += _glyphs([(x,162,"|") for x in (829,836,842,894,901,948,956,964)],light,14,.9)
        for x,y,s in [(808,180,.85),(870,174,1.24),(922,167,.96),(996,171,.66)]:
            land += _group(x,y, _path("M-16 9V-43l4-6 2-22 3 13 7-60 6 54 4-11 2 26 4 7V9Z",dark)+_path("M-5-34q4-15 7 0v14h-7M6-34v13H4v-12",light),s)
        land += _line("M863 107a7 7 0 1 0 14 0 7 7 0 0 0-14 0 M863 107h14m-7-7v14m-5-12l10 10m0-10l-10 10",light,1.25,.8)
        land += _water(p, ink, 360, rng)
        wind += _path("M498 74q16-9 22 1 6-13 20-10-12 3-17 17ZM541 95q13-7 17-1 5-9 16-9l-15 16ZM573 56q6-5 12-1l10-5-10 10Z",dark)
        shot = (631, 115, 162, .66)
    elif key == "bellstorm":
        sky = _light(p, 700, 62, 360, 142, .77)
        branch = "M811-5L742 38l7 6-42 17 11 4-81 34 36-4-41 35 9-1-66 51M713 65l30 4-1 8 33 8-4 6 38 17M644 124l-56 4 10 3-58 9M750 32l-39-8 6 3-55-2"
        sky += _line(branch, light, 10, .22) + _line(branch, paper, 1.7)
        sky += _path("M811 0L706 61l13 3-86 37 32-10-23 30 36-28-29 2 79-33-12-2Z",paper)
        land = _shores(p, ink, "M0 136l68 15 100-12 31 8 68-2 78 6 70 14-34 12 9 8-92 51H0ZM1168 162l-51-17-198 91h249Z")
        land += _trees(p, 14, 154, .81, 8, rng)
        land += _path("M221 158h83l-20-78-22-30-23 30Zm39-93V31h4v34Z",dark)
        for j in range(3):
            land += _group(262,87+j*28,_path("M-56-8Q-48 0-35-3L0-29 34-4Q47 1 56-8L47 4H-46Z", dark)+_line("M-53-5Q-51 4 0 0T53-5",light,1.4)+_glyphs([(i,18,"|") for i in range(-17,19,6)],paper,16), .76+j*.17)
        land += _line("M218 83q31-4 44-18 20 17 43 18M220 110q28-3 42-21 17 20 42 21M209 139q32-2 53-24 15 19 54 24",light,1.2,.64)
        land += _glyphs([(i,y,"|") for i in range(251,276,7) for y in (98,125)],paper,9,.87)
        wind += _line("".join(f"M{rng.randrange(1220)} {rng.randrange(210)}l-15 22" for _ in range(72)),paper,1.35,.53)
        shot = (412, 69, 162, .48)
    elif key == "floating_lights":
        sky = _light(p, 676, 115, 366, 130, .41)
        lantern = _light(p, 0, 0, 50, 50) + _path("M-10-17Q-19-12-10 15H10Q19-11 10-17Z", light)
        lantern += _path("M-9-14L-6 11H6L10-14Z",paper,.8) + _line("M-10-17H10M-10 15H10M0 17v9",dark,2)
        lantern += _glyphs([(-4,5,"#")],mid,11)
        wind += f'<defs><g id="{p}-lamp">{lantern}</g></defs>'
        for x,y,s in [(175,84,.6),(232,135,.33),(420,159,.24),(657,120,.52),(726,52,1.46),(782,106,.46),(896,37,.71),(1014,133,.94)]:
            wind += _stamp(p+"-lamp", x, y, s, rng.randrange(-15,16))
        land = _shores(p, ink, "M0 149l54 6 38-28 43 25-19 1v20h36v-11l31-22 31 24h-8v16l60 3 65 16-112 8 41 14 55 15H0ZM1168 120l-58 41-45-5-133 26-89 11 168 13-44 30h201Z")
        land += _water(p,ink,725,rng)
        sky += _glyphs([(rng.randrange(1168),rng.randrange(186),"|") for _ in range(82)],paper,13,.37)
        shot = (471, 80, 13, .74)
    elif key == "foxsnow":
        sky = _light(p, 701, 125, 395, 140, .62)
        land = _path("M0 196L220 49l58 62 46-22 75 59 88 26 99-66 68 50 95-87 31 32 68-52 70 48 27-21 223 122v38H0Z",mid,.72)
        land += _path("M120 117L220 49l58 62-59-39 17 28-25-14-18 28 9-27-40 26 9-19M646 165L749 71l31 32 68-52 65 46-59-25 13 20-32-9-70 44 10-17-30-16 14 22-24-6Z",paper,.92)
        land += _path("M218 70l42 46 90 70-71-27-20-24 9 23-44-52 7 32-17-29-14 18 8-26ZM846 70l36 84-27-35-25 13 13-27-33 20 10-22ZM749 91l8 30-17-5 10 21-17-9-30 25Z",dark,.56)
        land += _line("M220 65l-53 54-41 15-29 28M751 83l-25 20-13 16-30 18 M836 85l-30 34-27 15-25 27M855 77l20 21 41 19",paper,1.6,.73)
        land += _glyphs([(x, 89+abs(219-x)*.67+rng.randrange(-4,18),rng.choice("/:.|")) for x in range(122,321,6)],paper,10,.64)
        land += _shores(p,ink,"M0 143q151 55 286 61t257 32H0ZM1168 150q-209 4-295 28t-217 58h512Z")
        land += _trees(p, 6, 178, .83, 12,rng)
        land += _group(968,173,_path("M-43 17l7-103h9l-5 103M43 17l-7-103h-9l5 103M-57-91Q0-80 57-91l-5 9q-50 6-104 0ZM-45-68h90v7h-90ZM-4-84h8v18h-8Z",dark)+_line("M-57-91Q0-80 57-91",paper,3))
        wind += _glyphs([(rng.randrange(1168),rng.randrange(205),rng.choice("*+:.·")) for _ in range(100)],paper,15)
        shot = (520, 75, 158, .7)
    elif key == "orchard":
        sky = _light(p, 243, 52, 310, 195, .78)
        bough = _path("M0-3H298L171 23l91 23 128-11-142 23-108-13-79 28 46 39-65-27-42 50Z",dark)
        bough += _line("M70 49Q199 36 289 8T432 18M152 23l69 55 110 13M68 51l75 59",mid,3)
        blossom = _path("M0-3C-15-10-12 7-3 2-6 13 6 12 3 3 14 7 14-9 3-3 9-14-7-16 0-3",light)
        blossom += _glyphs([(-3,2,"*")],paper,11,1)
        sky += f'<defs><g id="{p}-blossom">{blossom}</g></defs>{bough}'
        for x,y in [(57,84),(110,47),(164,104),(232,61),(355,43),(296,5),(343,93)]:
            for _ in range(7):
                sky += _stamp(p+"-blossom",x+rng.randrange(-26,27),y+rng.randrange(-20,20),rng.choice([.58,.82,1,1.4]),rng.randrange(91))
        land = _shores(p,ink,"M0 180l155-10 121 19 114 47H0ZM1168 128l-152 13-54 22-43 18-63 55h312Z")
        land += _path("M596 202Q773 61 962 173l-12 16Q787 84 607 224Z",dark)
        land += _line("M592 184Q765 37 967 155M604 199Q770 61 957 170",light,3)
        land += _line("M632 153v33m58-65v32m63-52v31m68-35v30m67-19v28m56-6v24",dark,5)
        wind += _glyphs([(i, 90+36*sin(i/90)+rng.randrange(-23,35),rng.choice("':·,")) for i in range(165,1040,15)],paper,17)
        land += _line("M596 213Q756 63 958 182",light,2,.47)
        land += _glyphs([(i,157+rng.randrange(8),rng.choice(",.‘")) for i in range(512,660,13)],paper,13,.63)
        shot = (764, 70, 164, .54)
    elif key == "sunbreak":
        sky = _light(p, 425, 55, 406, 166, .73)
        sky += _path("M313 14L160 173 347 21M379 32L271 182 415 24M474 32L365 218 520 33M542 36L543 163 563 43M586 21L611 198 656 15Z",paper,.25)
        sky += _path("M129 0H703Q667 41 566 29T361 46Q268 26 129 0",mid,.7)
        sky += _line("M241 29Q349 61 460 33T645 22",paper,2.3)
        land = _shores(p,ink,"M1168 116l-178 49-75 18 107 12 63 41h83ZM0 178l121-38 53 37-85 11 32 15-121 16Z")
        for x,y,s in [(252,179,.44),(366,195,.67),(850,193,1.39)]:
            land += _group(x,y,_path("M-38-5l78 1-12 8h-57ZM-3-95h2v92h-2Z",dark)+_path("M-5-87Q-14-48-42-10L-6-15ZM1-75L3-14 31-9Z",paper,.98)+_line("M-9-63l-10 38",light,3),s)
        land += _line("M845 82l-53 94 111-1-56-98",paper,1,.78)
        land += _glyphs([(i,189+rng.randrange(14),rng.choice("_~=-")) for i in range(173,979,14)],paper,11,.79)
        land += _water(p,ink,462,rng)
        wind += _glyphs([(rng.randrange(310,917),rng.randrange(52,196),rng.choice(":+.'")) for _ in range(48)],paper,12)
        shot = (680, 82, 160, .74)
    elif key == "maple":
        sky = _light(p, 933, 123, 406, 167, .64)
        land = _shores(p,ink,"M0 132Q209 95 397 186T700 236H0ZM1168 152Q934 106 792 176T427 236H1168Z")
        land += _trees(p, 8, 150, .83, 9, rng)
        mill = _path("M-28 2L-17-74 0-92 16-74 28 3Z",dark)
        mill += _path("M-5-25q6-13 12 0v25H-5Z",light)
        for angle in (21,111,201,291):
            mill += _group(0,-74,_path("M1 0v-65h-15v39h11V0Z",dark)+_line("M-11-61h11v31h-11Z M-11-51h11M-11-41h11",light,.85),1,angle)
        mill += _line("M-22-27l4-34M22-21l-5-43",light,1.3,.64)
        mill += _path("M-6-54h8v9h-8Z",paper,.9)
        land += _group(258,165,mill)
        land += _glyphs([(i,163+rng.randrange(14),rng.choice(";./")) for i in range(92,392,7)],light,9,.62)
        wind += _line("M366 121Q512 136 635 82T863 83 1190 52M442 135Q483 136 520 131M834 94Q951 123 1090 72",light,1.2,.71)
        leaf = _path("M-9 3l-7-10 8 3-1-6 7 6 3-12 4 12 7-5-2 8 9-1-10 7 2 3-12-2-2 8-2-8Z",light)+_line("M2-10L-3 9",dark)
        wind += f'<defs><g id="{p}-leaf">{leaf}</g></defs>'
        for i in range(16):
            wind += _stamp(p+"-leaf",389+i*47,90+int(26*sin(i*.71))+rng.randrange(-32,32),rng.choice([.34,.52,.85,1.12]),rng.randrange(270))
        shot = (607, 63, 160, .58)
    elif key == "inkfall":
        sky = _light(p, 876, 99, 338, 152, .81)
        rock = _shores(p,ink,"M-97 2L-65-5l91 1 70 6-25 11-9 27-32-8-18 34-20-9-8 14-29-41-18 9Z")
        rock += _line("M-66-4L10-6 68-2M-40 17l29 30 20-2 14-19",light,1.5)
        rock += _trees(p,-55,1,.56,6,rng)
        falls = _path("M-20 0Q-34 65-15 159L-6 170Q-2 52 10 0 M16 0Q7 68 11 125l11-126Z",light,.68)
        falls += _glyphs([(rng.randrange(-21,15),i,rng.choice(":.'|")) for i in range(4,145,4)],paper,12)
        sky += f'<defs><g id="{p}-isle">{rock+falls}</g></defs>'
        for x,y,s in [(229,109,.66),(394,147,.32),(841,80,1.24),(1048,121,.47)]:
            sky += _stamp(p+"-isle",x,y,s)
        wind += _line("M636 141c36 36 322 22 366-17s-60-51-165-50M642 175q145 48 416-33M104 129q60 22 223-3",paper,1.3,.8)
        land = _path("M0 167Q85 211 306 180T648 208 1168 148v88H0Z",silk,.33)
        shot = (571,95,162,.77)
    else:  # fireflies
        sky = _light(p, 290, 95, 256, 167, .68)
        sky += _path("M283 44a44 44 0 1 0 40 71 43 43 0 0 1-40-71",paper)
        land = _shores(p,ink,"M0 167q102 27 366 40l-95 16 94 13H0ZM1168 142l-124 49-81 14 24 31h181Z")
        land += _water(p,ink,303,rng)
        land += _path("M635 182Q738 203 853 174L826 198H674ZM704 188q6-51 69-36l40 39ZM742 133l-5 62h3l4-62Z",dark)
        land += _path("M746 169v17h24v-17Z",light)+_light(p,763,179,47,31)
        reed = _path("M0 0Q1-70-31-95-5-86 0-40q2-59 18-73Q5-84 4-13Q11-55 35-61 3-45 3 0Z",dark)
        land += f'<defs><g id="{p}-reed">{reed}</g></defs>'
        for i in range(10):
            land += _stamp(p+"-reed",i*20 if i<6 else 1213-i*16,240,rng.choice([.71,.94,1.1,1.26]))
        for i in range(16):
            x,y = rng.randrange(40,1138), rng.randrange(95,211)
            wind += _light(p,x,y,18,18,.97) + _stamp(p+"-star",x,y,rng.choice([.36,.53,.76]))
        shot = (636, 83, 13, .89)
    return (f'<g class="wx-lit">{sky}</g><g class="wx-wind">{wind}</g>'
            + _comet(p, ink.meteor, *shot) + land)


def _mini(prefix, ink, rng):
    # Small margins never animate; the portrait itself and card art are drawn
    # later in the generator. The labels and contribution grid are not touched.
    core = prefix == "core"
    width, height = (482, 446) if core else (364, 142)
    x, y = (1, 1) if core else (14, 14)
    coast = "".join(_stamp(prefix+"-wx-star",i,8+int(18*sin(i/66)**2),.26 if i%3 else .5)
                    for i in range(24, width-20, 47))
    coast += _glyphs([(i,rng.randrange(9,25),rng.choice(".:'")) for i in range(15,width-8,11)],ink.paper,9,.72)
    return (f'<svg x="{x}" y="{y}" width="{width}" height="{height}" overflow="hidden">'
            f'<defs><radialGradient id="{prefix}-wx-bloom"><stop stop-color="{ink.light}" stop-opacity=".48"/>'
            f'<stop offset="1" stop-color="{ink.light}" stop-opacity="0"/></radialGradient>'
            f'<path id="{prefix}-wx-star" fill="{ink.paper}" d="M0-12 2-2 10 0 2 2 0 12-2 2-10 0-2-2Z"/></defs>'
            + _light(prefix+"-wx", int(.68*width), 0, int(.48*width), 72)
            + coast + "</svg>")


def _afterglow(p, ink, rng):
    # No second horizon in the lower panel: the flower field stays unbroken.
    trail = [(x, 95 + 38*sin(x/112) + 17*sin(x/39), rng.choice(".:·+")) for x in range(79,1140,17)]
    dots = []
    for i in range(11):
        x,y,_ = trail[i*5+4]
        y = int(y + rng.randrange(-18,19))
        dots.extend((_light(p,x,y,18,18,.88), _stamp(p+"-star",x,y,.46)))
    return (_defs(p,ink) + _light(p, 291, 89, 258, 129, .48) + _light(p, 841, 135, 241, 105, .41)
            + _glyphs(trail,ink.paper,13) + "".join(dots)
            + _comet(p, "ink", 724, 93, 164, .74))


def _print(key, p, ink, rng, animate):
    css = _MOTION.replace("wx-", p+"-") if animate else ""
    scene = _scene(key,p,ink,rng).replace('class="wx-', f'class="{p}-')
    return (f'<title>{ink.title}</title><desc>{ink.note}</desc>' + _defs(p, ink) + css +
            f'<path fill="url(#{p}-wash)" d="M0 0H1168V236H0Z"/>' + scene)


def weather_layer(prefix, mood=None, *, animate=True):
    """Return one frame fragment, inside its original clipping group."""
    default = {"mat":"tideglass","core":"inkfall","vg3":"fireflies",
               "ff3":"tideglass","ff2":"bellstorm","ff1":"sunbreak"}
    if prefix not in default:
        raise ValueError("unknown profile frame")
    key = mood or default[prefix]
    ink = MOODS[key]
    p = prefix+"-wx"
    rng = Random("paper-moon/"+key)
    outer = f'<g id="{p}" pointer-events="none" aria-hidden="true">'
    if prefix == "vg3":
        return [outer, _afterglow(p, ink, rng), "</g>"]
    if prefix != "mat":
        return [outer, _mini(prefix, ink, rng), "</g>"]
    return [outer, '<g transform="translate(16 16)">',
            _print(key, p, ink, rng, animate), "</g></g>"]


def weather_plate(mood, *, animate=True):
    """Produce an external, transparent layer for a single Observatory view."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1168 236" '
            'width="1168" height="236" overflow="hidden">'
            + _print(mood, "mat-wx", MOODS[mood], Random("paper-moon/"+mood), animate)
            + "</svg>\n")


def observatory_catalog():
    """A generated local-only allowlist for the weather selector."""
    import json
    rows = [
        dict(id=key, title=ink.title, note=ink.note, focus=FOCUS[key],
             src=f"./assets/weather/{key}.svg")
        for key, ink in MOODS.items()
    ]
    return ("// Generated by python3 scripts/profile_weather.py\n"
            "export const PRINTS = " + json.dumps(rows, ensure_ascii=False, indent=2) + ";\n")


def write_observatory(docs):
    folder = docs / "assets" / "weather"
    folder.mkdir(parents=True, exist_ok=True)
    for key in MOODS:
        (folder / (key + ".svg")).write_text(weather_plate(key, animate=False), encoding="utf-8")
    (docs / "weather-catalog.js").write_text(observatory_catalog(), encoding="utf-8")


if __name__ == "__main__":
    from pathlib import Path
    write_observatory(Path(__file__).resolve().parent.parent / "docs")
