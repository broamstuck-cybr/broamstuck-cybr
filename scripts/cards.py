# SPDX-License-Identifier: MIT
import json
import math
import os

from theme import (
    BG_WELL,
    BORDER_SUBTLE,
    BORDER_WARM,
    CADMIUM,
    CREAM,
    EMERALD_MID,
    FIREFLY_GOLD,
    FONT_DISPLAY,
    FONT_SERIF,
    INK_MUTED,
    INK_PRIMARY,
    INK_SECOND,
    IVORY_WARM,
    LANG_PALETTE,
    REDUCED_MOTION_STYLE,
    SKY_SOFT,
    esc,
    nocturne_card,
    nocturne_defs,
    num,
    shade_hex,
    star_path,
    text,
    van_gogh_starry_backdrop,
)

try:
    from ecosystem_defs import render_ecosystem_defs, render_ecosystem_stage
    HAS_ECOSYSTEM = True
except ImportError:
    render_ecosystem_defs = None
    render_ecosystem_stage = None
    HAS_ECOSYSTEM = False

CARD_W = 392
CARD_H = 264


def _load_blender_models():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "assets", "models_3d.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def _cam_project(vx, vy, vz, cx=196.0, cy=100.0, yaw_deg=28.0, pitch_deg=21.0, fov=268.0, cam_dist=218.0):
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    x1 = vx * math.cos(yaw) + vz * math.sin(yaw)
    z1 = -vx * math.sin(yaw) + vz * math.cos(yaw)
    y2 = vy * math.cos(pitch) - z1 * math.sin(pitch)
    z2 = vy * math.sin(pitch) + z1 * math.cos(pitch)
    scale = fov / max(62.0, cam_dist - z2)
    return cx + x1 * scale, cy - y2 * scale, z2


def _face_normal_cam(pts, yaw_deg, pitch_deg):
    if len(pts) < 3:
        return 0.0, 1.0, 0.0
    ax, ay, az = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]
    bx, by, bz = pts[2][0] - pts[0][0], pts[2][1] - pts[0][1], pts[2][2] - pts[0][2]
    nx = ay * bz - az * by
    ny = az * bx - ax * bz
    nz = ax * by - ay * bx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    x1 = nx * math.cos(yaw) + nz * math.sin(yaw)
    z1 = -nx * math.sin(yaw) + nz * math.cos(yaw)
    y2 = ny * math.cos(pitch) - z1 * math.sin(pitch)
    z2 = ny * math.sin(pitch) + z1 * math.cos(pitch)
    if z2 < 0.0:
        x1, y2, z2 = -x1, -y2, -z2
    return x1, y2, z2


def _render_blender_model(model_data, yaw_deg=28.0, pitch_deg=21.0, fov=262.0, cy=102.0):
    # WHY: View-space key + cerulean rim + Blinn-Phong specular lighting gives facets crisp architectural 3D depth.
    kx, ky, kz = 0.44, 0.72, 0.54
    rx, ry, rz = -0.68, 0.32, 0.66
    hx, hy, hz = 0.24, 0.47, 0.85
    coords = [_cam_project(*pt, 0, 0, yaw_deg, pitch_deg, fov)
              for face in model_data.get("faces", []) for pt in face["pts"]]
    cx = 196.0
    if coords:
        xs, ys = zip(*((p[0], p[1]) for p in coords))
        ratio = min(308/max(1, max(xs)-min(xs)), 126/max(1, max(ys)-min(ys)))
        cx = 196.0 - (max(xs)+min(xs)) * .5 * ratio
        cy = 83.0 - (max(ys)+min(ys)) * .5 * ratio
        fov *= ratio
    drawable = []

    for f in model_data.get("faces") or []:
        pts3d = f["pts"]
        proj = [_cam_project(px, py, pz, cx, cy, yaw_deg, pitch_deg, fov) for px, py, pz in pts3d]
        avg_z = sum(p[2] for p in proj) / float(len(proj))
        nx, ny, nz = _face_normal_cam(pts3d, yaw_deg, pitch_deg)
        ndotk = max(0.0, nx * kx + ny * ky + nz * kz)
        ndotr = max(0.0, nx * rx + ny * ry + nz * rz)
        spec = max(0.0, nx * hx + ny * hy + nz * hz) ** 12

        cx_f = sum(p[0] for p in pts3d) / float(len(pts3d))
        cy_f = sum(p[1] for p in pts3d) / float(len(pts3d))
        cz_f = sum(p[2] for p in pts3d) / float(len(pts3d))
        hearth = math.exp(-(cx_f * cx_f + (cy_f - 2.0) ** 2 + cz_f * cz_f) / 1450.0)
        emissive = bool(f.get("emissive"))

        shade = 0.68 + 0.40 * ndotk + 0.14 * ndotr + (0.24 if emissive else 0.13 * spec)
        warm = hearth * (0.34 if emissive else 0.08) + spec * 0.14
        lit_col = shade_hex(f["fill"], shade, warm)

        depth_norm = min(1.0, max(0.0, (avg_z + 48.0) / 96.0))
        sw = 0.30 + 0.18 * depth_norm + (0.06 if spec > 0.42 or emissive else 0.0)
        sop = 0.52 + 0.21 * depth_norm + (0.08 if spec > 0.42 else 0.0)
        stroke_col = shade_hex(f["stroke"], 1.06 + 0.16 * spec, 0.12 * spec)

        pts_attr = " ".join("%s,%s" % (num(p[0], 1), num(p[1], 1)) for p in proj)
        alpha = min(0.97, float(f.get("alpha", 0.92)) + 0.04 * spec)
        svg = (
            '<polygon points="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s" stroke-opacity="%s" stroke-linejoin="round"/>'
            % (pts_attr, lit_col, num(alpha, 2), stroke_col, num(sw, 2), num(min(0.96, sop), 2))
        )
        drawable.append((avg_z, svg))

    for ln in model_data.get("lines") or []:
        p0, p1 = ln["p0"], ln["p1"]
        a = _cam_project(p0[0], p0[1], p0[2], cx, cy, yaw_deg, pitch_deg, fov)
        b = _cam_project(p1[0], p1[1], p1[2], cx, cy, yaw_deg, pitch_deg, fov)
        avg_z = (a[2] + b[2]) * 0.5 + 0.55
        raw_w = float(ln.get("width", 1.0))
        fine_w = max(0.45, raw_w * 0.80)
        lcol = shade_hex(ln["stroke"], 1.06, 0.028)
        seg = '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
            num(a[0], 1), num(a[1], 1), num(b[0], 1), num(b[1], 1), lcol, num(fine_w, 2)
        )
        if raw_w >= 1.34:
            hi_col = shade_hex(ln["stroke"], 1.25, 0.18)
            seg += '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-opacity="0.72" stroke-linecap="round"/>' % (
                num(a[0], 1), num(a[1], 1), num(b[0], 1), num(b[1], 1), hi_col, num(max(0.35, fine_w * 0.42), 2)
            )
        drawable.append((avg_z, seg))

    drawable.sort(key=lambda item: item[0])
    nodes = [svg for _, svg in drawable]

    if model_data.get("transit"):
        p_start = _cam_project(-66.0, -3.5, 0.0, cx, cy, yaw_deg, pitch_deg, fov)
        p_end = _cam_project(66.0, -3.5, 0.0, cx, cy, yaw_deg, pitch_deg, fov)
        mx_t = num((p_start[0] + p_end[0]) * 0.5, 1)
        my_t = num((p_start[1] + p_end[1]) * 0.5, 1)
        star_d = star_path(0, 0, 4.4, 1.6, 4)
        nodes.append(
            "<style>@keyframes ff-tr{0%%{transform:translate3d(%spx,%spx,0)}100%%{transform:translate3d(%spx,%spx,0)}}"
            ".ff-tr{will-change:transform;animation:ff-tr 5.2s linear infinite}</style>"
            '<g class="pup-live ff-tr">'
            '<circle cx="0" cy="0" r="5.2" fill="%s" fill-opacity="0.22"/>'
            '<path d="%s" fill="%s"/>'
            '<circle cx="0" cy="0" r="1.2" fill="#ffffff"/>'
            "</g>"
            '<g class="pup-calm" transform="translate(%s %s)">'
            '<circle cx="0" cy="0" r="5.2" fill="%s" fill-opacity="0.22"/>'
            '<path d="%s" fill="%s"/>'
            '<circle cx="0" cy="0" r="1.2" fill="#ffffff"/>'
            "</g>"
            % (
                num(p_start[0], 1), num(p_start[1], 1), num(p_end[0], 1), num(p_end[1], 1),
                CADMIUM, star_d, IVORY_WARM, mx_t, my_t, CADMIUM, star_d, IVORY_WARM,
            )
        )
    return nodes


def _as_markup_list(payload):
    if payload is None:
        return []
    if isinstance(payload, (list, tuple)):
        return [str(x) for x in payload if x]
    return [str(payload)] if payload else []


def _ecosystem_card_bundle(prefix, scene_kind):
    if HAS_ECOSYSTEM and render_ecosystem_defs is not None and render_ecosystem_stage is not None:
        raw_defs = "".join(_as_markup_list(render_ecosystem_defs(prefix, scene_kind)))
        stage_nodes = _as_markup_list(render_ecosystem_stage(prefix, scene_kind, CARD_W, CARD_H))
        if "<defs" in raw_defs:
            return [], [raw_defs], stage_nodes
        return [raw_defs], [], stage_nodes
    return [], [], []


def ink_mark(x, y, hue):
    return '<path d="M%d %dl3-1m-6-2l3-1m-6-2l3-1" fill="none" stroke="%s" stroke-opacity=".56" stroke-width=".8"/>' % (x,y,hue)


def _render_single_card(prefix, title, subtitle, domain_tag, accent, art_nodes, meta, scene_kind="card1"):
    clip_defs, frame_nodes = nocturne_card(CARD_W, CARD_H, prefix, radius=16)
    eco_in_defs, eco_top_defs, eco_stage = _ecosystem_card_bundle(prefix, scene_kind)
    raw_lang = meta.get("lang") or ""
    lang = "TypeScript" if raw_lang in ("", "Code") else raw_lang
    stars = int(meta.get("stars") or 0)
    lang_col = LANG_PALETTE.get(lang, (accent, CREAM))[0]
    glaze = {"card1":("#164a67", "#0e1827", ".38", 29, 52),
             "card2":("#4c786f", "#152f40", ".40", 66, 34),
             "card3":("#a97249", "#4b384d", ".41", 30, 29)}[scene_kind]

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s — %s">'
        % (CARD_W, CARD_H, CARD_W, CARD_H, esc(title), esc(subtitle)),
        REDUCED_MOTION_STYLE,
        "<defs>",
    ]
    parts.extend(nocturne_defs(prefix))
    parts.extend(clip_defs)
    parts.extend(eco_in_defs)
    parts.extend(
        [
            '<clipPath id="%s-art-clip"><rect x="14" y="14" width="364" height="142" rx="10"/></clipPath>' % prefix,
            '<radialGradient id="%s-stage-glow" cx="%d%%" cy="%d%%" r="72%%">' % (prefix, glaze[3], glaze[4]),
            '<stop offset="0%%" stop-color="%s" stop-opacity="%s"/>' % (glaze[0], glaze[2]),
            '<stop offset="58%%" stop-color="%s" stop-opacity=".24"/>' % glaze[1],
            '<stop offset="100%%" stop-color="%s" stop-opacity=".28"/>' % BG_WELL,
            "</radialGradient>",
            "</defs>",
        ]
    )
    parts.extend(eco_top_defs)
    parts.extend(frame_nodes)

    parts.append('<rect x="14" y="14" width="364" height="142" rx="10" fill="%s"/>' % BG_WELL)
    parts.append('<g clip-path="url(#%s-art-clip)">' % prefix)
    parts.append('<g transform="translate(14 14)">')
    parts.extend(
        van_gogh_starry_backdrop(
            prefix,
            364,
            142,
            opacity_scale=0.90,
            glyph_stride=1,
            stroke_limit=580,
            layer_key="sky",
            dim_boxes=[(74, 24, 216, 110, 0.44)],
        )
    )
    parts.append("</g>")
    parts.append('<rect x="14" y="14" width="364" height="142" fill="url(#%s-stage-glow)"/>' % prefix)
    parts.append('<ellipse cx="196" cy="130" rx="96" ry="15" fill="%s" fill-opacity="0.09"/>' % accent)
    if scene_kind == "card2":
        curtains = []
        for row in range(6):
            for col in range(20):
                x, y = 14 + col * 19 - row * 3, 22 + row * 21 + (col * 19 % 8)
                if 18 < x < 374 and (col + row) % 4 != 0:
                    curtains.append(f"M{x},{y}l-3,6")
        parts.append('<path d="%s" stroke="#a3cec8" stroke-opacity=".27" stroke-width=".72"/>' % "".join(curtains))
    parts.extend(art_nodes)
    # Fine type specimen marks look intentional at the edges, without covering a model.
    folio = {"card1":"III", "card2":"II", "card3":"I"}[scene_kind]
    parts.append('<circle cx="32" cy="32" r="9.2" fill="#122235" fill-opacity=".86" '
                 'stroke="#cead76" stroke-opacity=".70" stroke-width=".72"/>')
    parts.append(text(32,35.6,folio,CREAM,8.7,"middle","600","",FONT_SERIF))
    parts.append(ink_mark(349, 131, accent))
    parts.append("</g>")
    parts.append('<rect x="14" y="14" width="364" height="142" rx="10" fill="none" stroke="%s" stroke-width="0.85"/>' % BORDER_WARM)

    parts.append(text(22, 184, title, CREAM, 25.0, "start", "500", ' letter-spacing="-.22"', FONT_SERIF))
    if domain_tag:
        parts.append(text(CARD_W - 22, 181, domain_tag, accent, 10.2, "end", "600"))
    parts.append(text(22, 206, subtitle, INK_SECOND, 11.8, "start", "400", "", FONT_DISPLAY))

    parts.append('<line x1="22" y1="222" x2="%d" y2="222" stroke="%s" stroke-width="0.85"/>' % (CARD_W - 22, BORDER_SUBTLE))

    parts.append('<path d="%s" fill="%s"/>' % (star_path(27, 242, 4.4, 1.8, 4), lang_col))
    parts.append(text(38, 246, lang, INK_PRIMARY, 11, "start", "600"))
    parts.append('<path d="%s" fill="%s"/>' % (star_path(136, 241.8, 5.4, 2.1, 5), FIREFLY_GOLD))
    parts.append(text(147, 246, str(stars), CREAM, 11, "start", "700"))
    parts.append(text(CARD_W - 38, 246, "360°", INK_MUTED, 10, "end", "600"))
    parts.append(
        '<path d="M%d 246.5 L%d 237.5 M%d 237.5 H%d M%d 237.5 V243.5" fill="none" stroke="%s" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>'
        % (CARD_W - 31, CARD_W - 22, CARD_W - 28, CARD_W - 22, CARD_W - 22, accent)
    )

    parts.append('<g opacity=".65">')
    parts.extend(eco_stage)
    parts.append("</g>")

    parts.append("</svg>")
    return "\n".join(parts)


def render_flagship_cards(repo_map):
    models = _load_blender_models()
    specs = [
        (
            "card-fforum-v3.svg",
            "ff3",
            "f_forumv3",
            "F-Forum v3",
            "Workbench · live studio, UI and 3D gallery",
            "fforum3.vercel.app",
            "#84c4c0",
            _render_blender_model(models.get("v3", {}), yaw_deg=27.0, pitch_deg=24.0),
            "card1",
        ),
        (
            "card-fforum-v2.svg",
            "ff2",
            "F-Forum_v2",
            "F-Forum v2",
            "Lineage bridge · development archive",
            "",
            "#91c5d2",
            _render_blender_model(models.get("v2", {}), yaw_deg=19.0, pitch_deg=21.0),
            "card2",
        ),
        (
            "card-fforum-v1.svg",
            "ff1",
            "f-forum",
            "F-Forum v1",
            "Campus · Q&A, math codex and clubs",
            "f-forum.vercel.app",
            "#e4ab6a",
            _render_blender_model(models.get("v1", {}), yaw_deg=24.0, pitch_deg=22.0),
            "card3",
        ),
    ]
    out = {}
    for fname, prefix, key, title, subtitle, domain_tag, accent, art_nodes, scene_kind in specs:
        out[fname] = _render_single_card(prefix, title, subtitle, domain_tag, accent, art_nodes, repo_map.get(key, {}), scene_kind)
    return out
