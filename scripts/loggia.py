# SPDX-License-Identifier: MIT
"""Paint the profile's loggia: source bytes in glass, repo counts in lit windows."""
import datetime as dt
import math
import re

from theme import FONT_DISPLAY, FONT_MONO, FONT_SERIF, esc, num, text

PAPER = "#fff0cf"
OCHRE = "#eec88e"
ICE = "#b8d1df"
MILK = "#e8f2ee"
GLASS = (
    ("HTML", "#fab57e"), ("TypeScript", "#8dd3ed"), ("JavaScript", "#f0d280"),
    ("CSS", "#7cd8bd"), ("Python", "#bad896"), ("Shell", "#c9bbf5"),
    ("Other languages", "#99adc7"),
)
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def date_label(iso, short=False):
    try:
        day = dt.date.fromisoformat(iso)
    except (ValueError, TypeError):
        return ""
    return f"{day.day:02d} {MON[day.month-1]}" + ("" if short else f" {day.year}")


def word(x, y, label, size=16, color=MILK, align="start", family=FONT_DISPLAY, weight=500):
    return text(x, y, label, color, size, align, str(weight), "", family)


def share(value, total):
    if not total:
        return "—"
    if 0 < 1000 * value < total:
        return "<0.1%"
    return f"{100 * value / total:.1f}%"


def panes(langs, source_bytes):
    counts = dict(langs)
    total = max(source_bytes or 0, sum(counts.values()))
    items = [(name, color, counts.get(name, 0)) for name, color in GLASS[:-1]]
    items.append((*GLASS[-1], total - sum(row[2] for row in items)))
    return total, items


def glass_ribbon(x, y, width, height, total, items):
    """One continuous 100% scale. No gaps or minimum size for very small shares."""
    out = ['<g class="source-ribbon">']
    if not total:
        return out + [f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#425a74"/>', '</g>']
    for name, color, value in items:
        run = width * value / total
        if value:
            out.append(f'<rect x="{num(x, 6)}" y="{y}" width="{num(run, 6)}" height="{height}" fill="{color}">'
                       f'<title>{esc(name)} {esc(share(value, total))} · {value:,} B</title></rect>')
        x += run
    out.append(f'<path d="M{num(x-width)} {y+1}h{width}" stroke="#fff9d7" stroke-opacity=".55"/>'
               f'<path d="M{num(x-width)} {y+height-1}h{width}" stroke="#172f45" stroke-opacity=".32"/>')
    out.append("</g>")
    return out


def dome():
    """A tiny hand-engraved hill town, leaving the data below unobscured."""
    out = ['''<g aria-hidden="true" transform="translate(756 8)">
<path d="M5 67 Q35 53 58 55 T116 40 T190 47 V70 H5Z" fill="#1d3f57"/>
<path d="M2 69 Q43 63 67 56 T123 46 T186 52 L186 70Z" fill="#37606c"/>
<path d="M3 68 L43 65 77 56 100 56 181 55 186 70Z" fill="#122b40"/>
<path d="M19 64Q60 61 74 51 M149 45 Q164 42 188 50 M36 66 Q51 64 71 60"
 fill="none" stroke="#7ec6ba" stroke-opacity=".72"/>
<g fill="none" stroke="#a39879" stroke-opacity=".62">
<path d="M18 45 Q57 9 105 14 T184 37" stroke-dasharray="2 4"/>
<path d="M43 10 Q48 31 66 34 T112 33"/>
</g>
<path d="M65 6A15 15 0 1 0 83 25 Q58 30 65 6Z" fill="#f6d494"/>
<path d="M74 4 Q75 14 81 14 Q75 15 74 22 Q73 15 67 14 Q73 14 74 4Z" fill="#fcf1d7"/>
<path d="M89 51 A30 30 0 0 1 149 51Z" fill="#21506b" stroke="#9ebcbb"/>
<path d="M119 21 C108 27 106 42 106 51 H91 Q93 28 119 21Z" fill="#458084"/>
<path d="M119 21 C133 30 134 36 134 51 H146 Q145 28 119 21Z" fill="#14304d"/>
<path d="M106 51Q106 28 119 21 Q133 28 133 51 M119 51V6 M96 34Q117 44 142 34 M113 20H125 M114 18H124"
 stroke="#ebc081" stroke-width=".9" fill="none"/>
<path d="M120 8L135 10L120 14Z" fill="#edab74"/>
<path d="M88 53H150V69H88Z" fill="#21394d" stroke="#ca996c"/>
<path d="M86 51H152M85 54H153M81 69H157" stroke="#ffda91" stroke-width="1.6"/>
<path d="M67 69V61L76 54 85 61V69 M153 69V59L164 54 175 59V69"
 fill="#2b4254" stroke="#9cada1"/>
<path d="M68 61L76 54 85 61 M153 59L164 54 175 59" fill="none" stroke="#eb9d68" stroke-width="2"/>
<path d="M74 65h4 M161 64h4 M170 64h2" stroke="#f8d695" stroke-width="3"/>''']
    for i in range(7):
        x = 92 + i * 8
        out.append(f'<path d="M{x} 67v-7q2.5-6 5 0v7Z" fill="{("#f5ce86" if i % 3 else "#75bbb0")}"/>')
    for x, h in [(37, 19), (47, 28), (57, 17), (178, 32), (187, 22)]:
        out.append(f'<path transform="translate({x} 69) scale(1 {h/30:.2f})" '
                   'd="M0-30Q-5-13-4-4L0 0L4-6Q5-10 0-30" fill="#183b42" stroke="#6eab93"/>')
    for x, y, r in [(17, 34, 2), (52, 6, 1), (26, 26, 1), (87, 8, 2), (94, 20, 1),
                    (144, 17, 2.7), (151, 10, 1), (171, 27, 1.8), (166, 16, 1)]:
        out.append(f'<path transform="translate({x} {y}) scale({r})" '
                   'd="M0-2Q0 0 1.5 0Q0 0 0 2Q0 0-1.5 0Q0 0 0-2Z" fill="#f5daa5"/>')
    return "".join(out) + "</g>"


def arcade(y, count, step, color):
    # A single path per light level. Normally one illuminated window per repo.
    out = ['<g aria-hidden="true">']
    for i in range(10):
        x = 666 + i * 16
        value = max(0, min(1, count / step - i))
        out.append(f'<path d="M{x} {y}v-10q5.5-10 11 0v10Z" '
                   f'fill="{color if value == 1 else "#152e47"}" stroke="#547089" stroke-width=".7"/>')
        if 0 < value < 1:
            out.append(f'<path d="M{x} {y}h11v-{num(value*12)}h-11Z" fill="{color}"/>')
        if value:
            out.append(f'<path d="M{x+5.5} {y}v-11m-5 3h10" stroke="#2b3744" stroke-width="1"/>')
    return "".join(out) + "</g>"


def render_stack_crystal(langs, lang_repos, lang_stars, source_bytes=None, source_date=None):
    """Keep generator call compatibility; stars no longer distort the byte scale."""
    total, items = panes(langs, source_bytes)
    stamp = date_label(source_date)
    step = max(1, math.ceil(max(lang_repos.values(), default=0) / 10))
    out = [
        '<g class="loggia-stack">',
        dome(),
        word(510, 43, "Stack Architecture", 30, PAPER, family=FONT_SERIF),
        word(511, 66, "Source mix" + (" · " + stamp if stamp else ""), 15, ICE),
        *glass_ribbon(512, 81, 416, 12, total, items),
        word(511, 117, "Language", 14, ICE),
        word(665, 117, "Repos" + (f" · {step} per arch" if step > 1 else ""), 14, ICE),
        word(928, 117, "Byte share", 14, ICE, "end"),
    ]
    for i, (name, color, value) in enumerate(items):
        y = 141 + i * 26
        count = lang_repos.get(name)
        if i == 6:
            out.append('<path d="M511 280H928" stroke="#577187" stroke-width=".85"/>')
            y += 5
        out.append(f'<path d="M518 {y-13}l6 7-6 7-6-7Z" fill="{color}"/>')
        out.append(word(534, y, name, 17, MILK, weight=550))
        if i < 6 and count is not None:
            out.append(arcade(y, count, step, color))
            out.append(word(852, y, str(count), 17, ICE, "end", FONT_MONO))
        out.append(word(928, y, share(value, total), 17.3, color, "end", FONT_MONO, 650))
    return out + ['</g>']


def ledger(source, repository, commits, stars, contributions, catalog_date):
    out = ['<g class="loggia-ledger">',
           '<path d="M951 24V301" stroke="#456073"/>',
           word(974, 43, "Repository Ledger", 23, PAPER, family=FONT_SERIF),
           word(975, 65, "Est. size · incl. forks", 15, ICE),
           word(975, 98, repository, 25, OCHRE, family=FONT_MONO, weight=650),
           word(975, 122, date_label(catalog_date), 14, ICE),
           '<path d="M975 130H1172 M975 198H1172" stroke="#486175"/>',
           word(975, 150, "Source · no forks", 15, ICE),
           word(975, 183, source, 26, "#abd9e7", family=FONT_MONO, weight=650)]
    for i, (label, count) in enumerate((("Stars", stars), ("Commits", commits), ("Contributions", contributions))):
        y = 228 + i * 35
        out += [word(975, y, label, 15, ICE), word(1172, y, f"{count:,}", 19, PAPER, "end", FONT_MONO, 600)]
    return out + ['</g>']


def safe_rows(events, allowed):
    """Caller provides a fresh public-only catalog. No names from an unverified cache."""
    names = set(allowed or ())
    for e in events or ():
        if not isinstance(e, dict) or e.get("message") != "Public push":
            continue
        name, sha, clock = e.get("repo"), e.get("sha"), e.get("time")
        if not (isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_.-]{1,100}", name)
                and name in names and name not in (".", "..")
                and isinstance(sha, str) and re.fullmatch("[0-9a-f]{7}", sha)
                and isinstance(clock, str) and re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", clock)):
            continue
        yield date_label(e.get("day"), short=True), clock, name, sha


def console(rows, stamp):
    out = ['''<g class="loggia-console">
<rect x="510" y="380" width="662" height="160" rx="10" fill="#061322" stroke="#67828f"/>
<path d="M511 418H1171" stroke="#466477"/>
<path d="M524 380H643 M1038 540H1158" stroke="#dca86e" stroke-width="2"/>
<path d="M530 393L538 400 530 407M542 407H551" fill="none" stroke="#91d8c1" stroke-width="2.5"/>
<path d="M762 399H828M895 399H966" stroke="#775f48"/><path d="M844 399q13-11 23 0t16 0 M844 399q13 11 23 0t16 0" fill="none" stroke="#e6c18c"/>
<path d="M863 391l3 8-3 8-3-8Z M833 399l4-3 4 3-4 3Z M886 399l4-3 4 3-4 3Z" fill="#e6c18c"/>
</g>''', word(566, 407, "Public push log", 20, PAPER, family=FONT_SERIF),
           word(1152, 405, "UTC" + ("  ·  " + stamp if stamp else ""), 15, ICE, "end", FONT_MONO)]
    if not rows:
        out.append(word(841, 468, "No verified push records", 18, ICE, "middle"))
        return out
    if len(rows) > 1:
        out.append(f'<path d="M543 434v{27*(len(rows)-1)}" stroke="#76a39a" stroke-width="1.4"/>')
    for i, (day, clock, name, sha) in enumerate(rows[:4]):
        y = 440 + i * 27
        if len(name) > 31:
            name = name[:21] + "…" + name[-9:]
        out.extend([
            f'<path d="M543 {y-14}l7 8-7 8-7-8Z" stroke="#83c8b6" stroke-width="1.7" fill="{("#9be6cf" if not i else "#0a1b2c")}"/>',
            word(566, y, (day + "  " if day else "") + clock, 16, ICE, family=FONT_MONO),
            word(725, y, name, 16, MILK, family=FONT_MONO, weight=600),
            word(1152, y, sha, 16.5, OCHRE, "end", FONT_MONO),
        ])
    return out


def pocket(total, items, source, repository, source_date, catalog_date, rows):
    """GitHub img viewport: use two larger columns instead of scaling the ledger to 4 px."""
    out = ['<g class="loggia-pocket">',
           word(510, 58, "Stack Architecture", 48, PAPER, family=FONT_SERIF),
           '<g transform="translate(-120 0) scale(1.35 1.15)">' + dome() + '</g>',
           word(512, 104, f"Source · {source} · {date_label(source_date)}".rstrip(" ·"), 30, ICE),
           *glass_ribbon(512, 124, 660, 18, total, items)]
    for i, (name, color, value) in enumerate(items):
        x, y = (512 + 345 * (i // 4), 173 + 44 * (i % 4))
        name = "Other" if i == 6 else name
        out += [word(x, y, name, 30, MILK), word(x + 311, y, share(value, total), 30, color, "end", FONT_MONO, 650)]
    out.append(word(1168, 305, "No forks", 29, ICE, "end"))
    out.extend([
        '<rect x="505" y="379" width="677" height="165" rx="13" fill="#061322" stroke="#67828f"/>',
        word(524, 416, "Latest public push", 37, PAPER, family=FONT_SERIF),
        word(1160, 416, (rows[0][0] + " " if rows else "") + "UTC", 31, ICE, "end", FONT_MONO),
        '<path d="M525 432H1159" stroke="#4f768c" stroke-width="2"/>'])
    if not rows:
        out.append(word(841, 477, "No verified push records", 31, ICE, "middle"))
    if rows:
        day, clock, name, sha = rows[0]
        name = name if len(name) <= 19 else name[:13] + "…" + name[-5:]
        out += [word(524, 475, clock, 31, ICE, family=FONT_MONO),
                word(651, 475, name, 30, MILK, family=FONT_MONO),
                word(1160, 475, sha, 31, OCHRE, "end", FONT_MONO)]
    if repository != "—":
        out.append(word(524, 522, f"Est. {repository} incl. forks · {date_label(catalog_date, True)}".rstrip(" ·"), 30, ICE))
    return out + ['</g>']


def gallery_rail():
    """A low, static piece of scenery beneath the companions, never over data."""
    out = ['''<g aria-hidden="true" transform="translate(485 312)">
<path d="M0 1H710V68H0Z" fill="#0a1a2d"/>
<path d="M0 34L22 27 33 28 50 35 71 34 114 25 155 34 199 18 248 32 268 29 294 33 350 18
 390 28 425 22 464 33 500 27 522 34 563 20 605 30 678 22 710 32V62H0Z" fill="#142f43"/>
<path d="M0 38Q67 22 150 50 T290 39 T420 48 T551 41 T710 36 V62H0Z" fill="#194152"/>
<path d="M0 50Q68 45 144 52 T308 48 T472 52 T627 47 T710 54 V63H0Z" fill="#305a58"/>
<path d="M0 60H710V65H0Z" fill="#162b35"/>
<path d="M1 62Q142 60 355 62 T709 62" stroke="#987b4f" fill="none"/>
<path d="M0 29 Q33 25 57 33 T115 28 M159 34 L198 22 220 28 M311 31 L350 22 381 30 M545 29L563 24 589 31
 M628 30L678 26 699 32 M304 37 Q344 31 383 34" stroke="#689293" stroke-opacity=".6" fill="none"/>
<g fill="none" stroke="#78a499" stroke-width="1">''']
    for i in range(24):
        x = 9 + (i * 53) % 690
        y = 52 + i % 4
        out.append(f'<path d="M{x} {y}l-4-5 4 3 2-5 1 6 3-2"/>')
    return "".join(out) + "</g></g>"


def loggia(langs, counts, lang_stars, source_bytes, source, repository, commits, stars,
           contributions, events, allowed, source_date, catalog_date):
    total, items = panes(langs, source_bytes)
    rows = list(safe_rows(events, allowed))[:4]
    desc = (f"Source {source}, public non-forks, {date_label(source_date)}: "
            + "; ".join(f"{name} {share(value, total)}" for name, _, value in items)
            + f". Public repository size including forks, estimate {repository} {date_label(catalog_date)}. "
            + f"{stars:,} stars on non-forks. Contribution calendar: {contributions:,} contributions, "
            + f"{commits:,} commits. Push times in UTC.")
    return [
        f'<desc id="loggia-description">{esc(desc)}</desc>',
        '<style>.loggia-pocket{display:none}@media(max-width:700px){.loggia-pocket{display:inline}.loggia-wide{display:none}}</style>',
        '<defs><linearGradient id="loggia-ink" x2="0" y2="1">'
        '<stop stop-color="#10233c"/><stop offset="1" stop-color="#08172b"/>'
        '</linearGradient></defs>',
        '<path d="M485 3H1181Q1196 3 1196 17V314H485Z" fill="url(#loggia-ink)"/>',
        '<g class="loggia-wide">',
        *render_stack_crystal(langs, counts, lang_stars, source_bytes, source_date),
        *ledger(source, repository, commits, stars, contributions, catalog_date),
        *console(rows, date_label(catalog_date)),
        '</g>',
        *pocket(total, items, source, repository, source_date, catalog_date, rows),
    ]
