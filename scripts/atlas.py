"""Regenerate the public GitHub atlas: python3 scripts/atlas.py (no login needed).

Only the current set of public, owner-affiliated repositories is counted.
The curve groups today's catalog by creation month. It does not reconstruct
historical visibility, commits, unique stargazers or storage used on a machine.
GitHub's reported diskUsage (REST: size) is treated as KiB; 1 GB = 10**9 bytes.
"""
from collections import Counter
from datetime import datetime, timezone
from math import cos, sin, pi
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

OWNER = "broamstuck-cybr"
OUT = Path(__file__).resolve().parents[1] / "assets" / "observatory"
CATALOG_QUERY = (
    "catalog:repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC)"
    "{totalCount nodes{owner{login} visibility name createdAt isFork diskUsage stargazerCount}}"
)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
GOLD = "#f7ba53"
GLOW = "#ffdb89"
MIST = "#b8cfdd"
ICE = "#78c7bd"
CREAM = "#fff0c6"


def public_listing():
    """Standalone anonymous fetch. Construct every URL locally; no arbitrary origins."""
    nodes = []
    for page in range(1, 101):
        url = (f"https://api.github.com/users/{OWNER}/repos?type=owner"
               f"&sort=full_name&direction=asc&per_page=100&page={page}")
        with urllib.request.urlopen(url, timeout=15) as response:
            rows = json.load(response)
        if not isinstance(rows, list):
            raise ValueError("Not a public catalog")
        for row in rows:
            if row.get("private") is not False:
                raise ValueError("Nonpublic or missing privacy flag")
            nodes.append(dict(name=row["name"], visibility=row["visibility"].upper(),
                              owner=row["owner"], createdAt=row["created_at"],
                              isFork=row["fork"], diskUsage=row["size"],
                              stargazerCount=row["stargazers_count"]))
        if len(rows) < 100:
            return {"totalCount": len(nodes), "nodes": nodes}
    raise ValueError("Unfinished pagination")


def snapshot(catalog, today):
    """Fail closed: a failed, incomplete, partial or private query never rewrites assets."""
    rows = catalog["nodes"]
    if (not isinstance(rows, list) or not rows or type(catalog["totalCount"]) is not int
            or len(rows) != catalog["totalCount"]):
        raise ValueError("Missing or partial catalog")
    seen = set()
    size = stars = forks = 0
    births = Counter()
    for row in rows:
        key = row["name"].lower()
        if (not re.fullmatch(r"[a-z0-9_.-]+", key) or key in seen
                or row["visibility"] != "PUBLIC" or row["owner"]["login"].lower() != OWNER
                or type(row["isFork"]) is not bool
                or any(type(row[f]) is not int or row[f] < 0 for f in ("diskUsage", "stargazerCount"))):
            raise ValueError("Invalid, duplicate, private or foreign repository")
        seen.add(key)
        stamp = datetime.strptime(row["createdAt"], "%Y-%m-%dT%H:%M:%SZ").date()
        if stamp > today:
            raise ValueError("Future creation date")
        births[stamp.year * 12 + stamp.month - 1] += 1
        size += row["diskUsage"]
        stars += row["stargazerCount"]
        forks += int(row["isFork"])
    return {"count": len(rows), "stars": stars, "forks": forks,
            "kib": size, "births": births, "date": today}


def size_label(kib):
    gb = kib * 1024 / 1_000_000_000
    return ("&lt;0.01" if 0 < gb < 0.005 else f"{gb:,.2f}") + " GB"


def word(x, y, body, size, color=CREAM, anchor="middle", face="sans", tracking=0):
    font = {"serif": "Georgia, 'Times New Roman', serif",
            "sans": "Arial, Helvetica, sans-serif"}[face]
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" '
            f'font-family="{font}" text-anchor="{anchor}" letter-spacing="{tracking}">{body}</text>')


def star(x, y, size, color):
    return (f'<path transform="translate({x:.2f} {y:.2f}) scale({size})" fill="{color}" '
            'd="M0-1 Q.05-.07 .74 0 Q.05.07 0 1 Q-.05.07-.74 0 Q-.05-.07 0-1Z"/>')


def compass(x, y):
    s = [f'<g transform="translate({x} {y})">']
    for r, tint in [(24, ICE), (28, GOLD)]:
        s.append(f'<circle r="{r}" fill="none" stroke="{tint}" stroke-opacity=".7"/>')
    for n in range(8):
        s.append(f'<g transform="rotate({45*n}) scale({.61 if n%2 else 1})">'
                 '<path d="M0-34 L-5-5 0 0Z" fill="#ffdd90"/>'
                 '<path d="M0-34 L5-5 0 0Z" fill="#ad6b2b"/></g>')
    s.append('<circle r="4.5" fill="#0c243c" stroke="#ffdb89" stroke-width="1.6"/></g>')
    return "".join(s)


def transit():
    """A pencil-fine sailing vignette separating the folio title and date."""
    marks = ['<g transform="translate(375 14)">',
             '<path d="M0 48 Q98 0 201 31T420 32" stroke="#7994ad" stroke-opacity=".38" '
             'stroke-dasharray="2 6" fill="none"/>',
             '<path d="M6 52Q102 41 197 49T402 53" fill="none" stroke="#b1d4d3" opacity=".25"/>',
             '<g transform="translate(207 41)">',
             '<path fill="#c4863e" d="M-29 6 Q-3 9 27 2 L17 10 H-19Z"/>',
             '<path fill="#ffdb89" d="M-23 3L-2-30 V1Z"/>',
             '<path fill="#e8a44b" d="M2-27L21-1 2 1Z"/>',
             '<path fill="#fcda8c" d="M-2-32L-16-30 -2-27Z"/>',
             '<path stroke="#ffdd9c" d="M-1-33V7" stroke-width="1.4"/>',
             '<path d="M-28 6 Q-3 9 27 2" fill="none" stroke="#ffe4aa"/></g>']
    for y in range(5):
        for i in range(16):
            x = 62 + (21 * i + 17 * y) % 280
            d = abs(208 - x)
            if y == 0 and d < 40:
                continue
            ink = "#f7ba53" if d < 23 else "#98d8c5"
            width = round(3 + 11 * abs(cos(x + 2 * y)))
            marks.append(f'<path d="M{x} {51 + 3*y + sin(x):.2f}h{width}" stroke="{ink}" '
                         f'stroke-width="1.3" opacity="{.16 + (i * 7 + y) % 4 * .08:.2f}"/>')
    for x, y, radius in [(12, 43, 5), (44, 27, 3), (91, 23, 10), (134, 26, 4),
                         (306, 44, 6), (353, 41, 3), (386, 37, 7), (418, 25, 3)]:
        marks.append(star(x, y, radius, GLOW))
    marks.append("</g>")
    return "".join(marks)


def sea(width, height):
    """Low-contrast contour engraving outside the data field."""
    strokes = []
    for n in range(13):
        points = []
        for i in range(81):
            x = width * i / 80
            y = height - 11 + n * 2.6 - (4 + 6 * (x / width)) * sin(4 * pi * x / width + n / 8)
            y -= (3.5 + 1.7 * cos(n / 2)) * sin(11 * pi * x / width - n / 17)
            points.append(f"{x:.1f} {y:.1f}")
        strokes.append('<path d="M' + ' '.join(points) + '" fill="none" stroke="#7ac9c3" stroke-opacity=".23"/>')
    return ''.join(strokes)


def series(data, limit):
    """Select evenly spaced month ends, always including the latest partial month."""
    first = min(data["births"])
    last = data["date"].year * 12 + data["date"].month - 1
    span = last - first + 1
    count = min(span, limit)
    totals, points = 0, []
    for i in range(count):
        stop = first + ((i + 1) * span + count - 1) // count - 1
        totals = sum(v for k, v in data['births'].items() if k <= stop)
        label = MONTHS[stop % 12]
        if first // 12 != last // 12:
            label += " ’%02d" % ((stop // 12) % 100)
        points.append((stop, totals, label))
    return points


def graph(data, x0, y0, width, height, pocket):
    samples = series(data, 4 if pocket else 6)
    lo, hi = samples[0][0], samples[-1][0]
    points = []
    for key, n, label in samples:
        x = x0 + width * ((key - lo) / (hi - lo) if hi > lo else .5)
        y = y0 - n / data["count"] * height
        points.append((x, y, n, label))
    out = []
    for i in (0, 1, 2):
        y = y0 - height * i / 2
        out.append(f'<path d="M{x0 - 22} {y:.1f}h{width + 44}" stroke="#96c2d8" '
                   f'stroke-opacity="{.34 if i == 0 else .17}" stroke-dasharray="{0 if not i else 3} {0 if not i else 6}"/>')
    coords = " ".join(f"{x:.1f} {y:.1f}" for x, y, _, _ in points)
    if hi > lo:
        out.append(f'<path d="M{coords}V{y0}H{x0}Z" fill="url(#tide)"/>')
        out.append(f'<path d="M{coords}" fill="none" stroke="#98d8c5" stroke-width="3.5" stroke-linejoin="round"/>')
    for idx, (x, y, n, label) in enumerate(points):
        last = idx == len(points) - 1
        out += [f'<path d="M{x:.1f} {y:.1f}V{y0}" stroke="#93cabf" stroke-width="1.4" stroke-opacity=".55" stroke-dasharray="3 5"/>',
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="23" fill="url(#halo)"/>',
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{14 if last else 10}" fill="#0c233b" stroke="{GOLD if last else ICE}" stroke-width="1.75"/>',
                star(x,y,21 if last else 13,GLOW if last else CREAM),
                word(x, y - 24, f"{n:,}", 29 if pocket else 31, GLOW if last else CREAM, face="serif"),
                word(x, y0 + 33, label, 22 if "’" in label else 25, MIST)]
    return "".join(out)


def render(data, pocket=False):
    width, height = (580, 628) if pocket else (1000, 480)
    date = data["date"]
    stamp = f"{date.day:02d} {MONTHS[date.month - 1]} {date.year}"
    count, stars, fork = data["count"], data["stars"], data["forks"]
    breakdown = f"{count - fork:,} non-fork" + ("s" if count-fork != 1 else "") + f" + {fork:,} fork" + ("s" if fork != 1 else "")
    volume = size_label(data["kib"])
    alt = (f"{stamp}. {count:,} public repositories ({breakdown}), {stars:,} stars, "
           f"estimated GitHub repository size {volume}. "
           "Cumulative count of today's public catalog by creation month: "
           + "; ".join(f"{label}: {n}" for _, n, label in series(data, 4 if pocket else 6)) + ".")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
           '<title id="title">BroAmStuck • Public archive</title>', f'<desc id="description">{alt}</desc>',
           '''<defs>
<linearGradient id="night" x2=".75" y2="1"><stop stop-color="#08172b"/><stop offset="1" stop-color="#102941"/></linearGradient>
<linearGradient id="tide" x2="0" y2="1"><stop stop-color="#78c7bd" stop-opacity=".24"/><stop offset="1" stop-color="#78c7bd" stop-opacity=".015"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#f7ba53" stop-opacity=".6"/><stop offset="1" stop-color="#f7ba53" stop-opacity="0"/></radialGradient>
</defs>''',
           f'<rect width="{width}" height="{height}" rx="20" fill="url(#night)"/>',
           f'<clipPath id="edge"><rect width="{width}" height="{height}" rx="20"/></clipPath>',
           '<g clip-path="url(#edge)">' + sea(width,height) + '</g>',
           f'<rect x="7" y="7" width="{width-14}" height="{height-14}" rx="15" fill="none" stroke="#ebc481" opacity=".31"/>',
           compass(57,53), ("" if pocket else transit()),
           word(103,65,"Public archive",36 if pocket else 40,CREAM,"start","serif"),
           word(width-34,62,stamp,23 if pocket else 25,MIST,"end"),
           f'<path d="M32 101H{width-32}" stroke="{GOLD}" stroke-opacity=".45"/>']
    if not pocket:
        out += [f'<path d="M352 128v74m264-74v74" stroke="{GOLD}" opacity=".38"/>',
                word(184,163,str(count),58,CREAM,face="serif"),
                word(184,202,"Public repos",26,ICE),
                word(483,163,f"{stars:,}",58,CREAM,face="serif"),
                word(483,202,"Stars received",26,ICE),
                word(793,163,volume,52 if len(volume) < 10 else 42,GLOW,face="serif"),
                word(793,202,"Est. size on GitHub",26,ICE),
                f'<path d="M32 232H{width-32}" stroke="{GOLD}" stroke-opacity=".29"/>',
                word(48,281,"Catalog growth",30,CREAM,"start","serif"),
                word(48,315,"By creation month",24,MIST,"start"),
                word(48,384,breakdown,22,MIST,"start"),
                graph(data,370,403,555,109,False)]
    else:
        out += [word(151,169,str(count),58,CREAM,face="serif"),
                word(151,210,"Public repos",26,ICE),
                word(425,169,f"{stars:,}",58,CREAM,face="serif"),
                word(425,210,"Stars received",26,ICE),
                f'<path d="M290 130v74 M32 232H548" stroke="{GOLD}" opacity=".35"/>',
                word(43,295,volume,46 if len(volume) < 10 else 36,GLOW,"start","serif"),
                word(543,291,"Est. size on GitHub",24,ICE,"end"),
                word(290,345,breakdown,24,MIST),
                f'<path d="M32 371H548" stroke="{GOLD}" stroke-opacity=".35"/>',
                word(290,416,"Cumulative by creation month",28,CREAM,face="serif"),
                graph(data,84,548,412,76,True)]
    out.append("</svg>")
    svg = "\n".join(out) + "\n"
    ET.fromstring(svg)
    return svg


def refresh_atlas(catalog, target=OUT):
    """Validate and render both files before replacing any last-good chart."""
    data = snapshot(catalog, datetime.now(timezone.utc).date())
    files = {"atlas.svg": render(data), "atlas-pocket.svg": render(data, True)}
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target) as folder:
        for name, svg in files.items():
            (Path(folder) / name).write_text(svg, encoding="utf-8")
        for name in files:
            (Path(folder) / name).replace(target / name)


def refresh_safely(catalog=None, target=OUT):
    try:
        refresh_atlas(public_listing() if catalog is None else catalog, target)
    except (ValueError, KeyError, OSError, TypeError, AttributeError, ET.ParseError):
        print("Atlas update unavailable; keeping previous charts.", file=sys.stderr)
        return False
    return True


if __name__ == "__main__":
    raise SystemExit(0 if refresh_safely() else 1)
