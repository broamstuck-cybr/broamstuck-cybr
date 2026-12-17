# SPDX-License-Identifier: MIT
"""Build the three miniature architecture plates with standard-library Python.

Run python3 scripts/build_forum_models.py. The same authored meshes feed the
README's fixed camera and the Observatory's live Canvas 360° orbit.
"""

from math import cos, pi, sin
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
INK = "#172c3c"
STONE = "#426476"
SANDSTONE = "#94846a"
TEAL = "#275365"
GLASS = "#3e8390"
BRASS = "#bd9054"
GOLD = "#deb879"
PARCHMENT = "#ead7aa"
ROOF = "#3f615d"
IVY = "#527c6c"
DARK = "#15252f"


def point(pt):
    return [round(v, 3) for v in pt]


class Model:
    def __init__(self):
        self.faces = []
        self.lines = []

    def face(self, pts, fill, stroke=INK, part=0, alpha=1.0, light=False):
        self.faces.append({"pts": [point(p) for p in pts], "fill": fill, "stroke": stroke,
                           "alpha": alpha, "emissive": light, "part": part})

    def line(self, a, b, ink=GOLD, width=.65, part=0):
        if point(a) != point(b):
            self.lines.append({"p0": point(a), "p1": point(b), "stroke": ink,
                               "width": width, "part": part})

    def polyline(self, pts, ink=GOLD, width=.65, part=0, closed=False):
        if closed:
            pts = list(pts) + [pts[0]]
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, ink, width, part)

    def loft(self, lower, upper, fill, edge=INK, part=0, cap=True, other=None):
        if cap:
            self.face(lower[::-1], other or fill, edge, part)
            self.face(upper, fill, edge, part)
        for k in range(len(lower)):
            z = (k + 1) % len(lower)
            self.face([lower[k], lower[z], upper[z], upper[k]],
                      other if k % 2 == 0 and other is not None else fill, edge, part)

    def slab(self, left, right, front, back, y0, y1, cap, side, edge=INK, part=0, bevel=0.0, sealed=True):
        if bevel:
            plan = [(left + bevel, back), (right - bevel, back), (right, back + bevel),
                    (right, front - bevel), (right - bevel, front), (left + bevel, front),
                    (left, front - bevel), (left, back + bevel)]
        else:
            plan = [(left, back), (right, back), (right, front), (left, front)]
        low = [(x, y0, z) for x, z in plan]
        high = [(x, y1, z) for x, z in plan]
        self.loft(low, high, cap, edge, part, cap=sealed, other=side)

    def column(self, x, z, y0, y1, radius, fill, edge=INK, part=0, sides=8, taper=1.0):
        plan = [(cos(i * 2*pi/sides), sin(i * 2*pi/sides)) for i in range(sides)]
        self.loft([(x+u*radius, y0, z+v*radius) for u,v in plan],
                  [(x+u*radius*taper, y1, z+v*radius*taper) for u,v in plan],
                  fill, edge, part)

    def arch(self, center_x, spring_y, rear_z, front_z, inner_r, outer_r, inks, part, count=11, rise=1.0, lip=False):
        """Closed, individually cut voussoirs. Camera can see through each opening."""
        def p(rad, a, zz):
            return (center_x + rad*cos(a), spring_y + rise*rad*sin(a), zz)

        for j in range(count):
            a0, a1 = j*pi/count + .009, (j+1)*pi/count - .009
            loop0 = [p(inner_r,a0,rear_z),p(outer_r,a0,rear_z),
                     p(outer_r,a1,rear_z),p(inner_r,a1,rear_z)]
            loop1 = [(x,y,front_z) for x,y,_ in loop0]
            color = inks[(j * 13) % len(inks)]
            if lip:
                # Thin engraved rim on the visible front, without duplicating the stone volume.
                self.face(loop1, color, INK, part)
            else:
                self.loft(loop0, loop1, color, INK, part)

    def graded_roof(self, cx, cz, radii, height, tiles, rim, part, segments=12):
        prev = None
        for level, (y, r) in enumerate(zip(height, radii)):
            cur = [(cx+r*cos((i+.5)*2*pi/segments), y, cz+r*sin((i+.5)*2*pi/segments))
                   for i in range(segments)]
            if prev:
                for i in range(segments):
                    k = (i+1) % segments
                    self.face([prev[i],prev[k],cur[k],cur[i]],tiles[(i+level)%len(tiles)],INK,part)
                    if i % 2 == 0:
                        self.line(prev[i],cur[i],rim,.74,part)
            else:
                self.face(cur[::-1], DARK, INK, part)
            prev = cur
        self.face(prev, tiles[0], INK, part)

    def export(self, transit=False, lanterns=True):
        return dict(faces=self.faces,lines=self.lines,transit=bool(transit),lanterns=bool(lanterns))


def filigree(m, x, y, z, r, part):
    # A maker's four-prong mark in warm brass. Every mark lies on a real plane.
    pts = [(x,y+r,z),(x+r*.28,y+r*.28,z),(x+r,y,z),(x+r*.28,y-r*.28,z),
           (x,y-r,z),(x-r*.28,y-r*.28,z),(x-r,y,z),(x-r*.28,y+r*.28,z)]
    m.polyline(pts, GOLD, .65, part, closed=True)


def lamp(m, x, y0, z, height, part=3):
    y = y0 + height
    m.line((x,y0,z),(x,y,z),BRASS,1.,part)
    # A small eight-plane warm core with a discreet dark bronze roof.
    m.column(x,z,y,y+2.8,1.7,PARCHMENT,BRASS,part,sides=6)
    m.column(x,z,y+2.8,y+4.1,2.3,"#5f644e",BRASS,part,sides=6,taper=.52)
    m.line((x,y-.1,z+1.7),(x,y+2.7,z+1.7),GOLD,.55,part)


def tree(m, x, z, base, h, variant, part=1):
    m.line((x,base,z),(x+1.4,base+h*.42,z),"#927359",.9,part)
    if variant == "spire":
        rings = ((.17,1.7),(.33,4.6),(.59,3.55),(.83,1.78),(1.,.35))
    else:
        rings = ((.34,1.7),(.55,4.5),(.70,5.8),(.96,.45))
    tones = ("#224b43","#305a4d","#4d7861","#365f50") if variant=="spire" else ("#345947","#61806b","#82906c","#466f5f")
    m.graded_roof(x+1,z,[r for _,r in rings],[base+h*q for q,_ in rings],tones,"#789584",part,segments=6)


def stone_steps(m, x0, x1, z, y, depth, part=0):
    for i in range(4):
        m.slab(x0+i*.5,x1-i*.5,z+depth-i*2.25,z-1,y+i*.81,y+(i+1)*.81,
               "#59727b" if i % 2 == 0 else "#647d83", STONE, INK, part, bevel=.60)


def workbench():
    """A book of mechanisms under a copper-ribbed, barrel-vaulted glass roof."""
    m = Model()
    m.slab(-67,68,32,-34,-26,-22.1,STONE,"#223a4d",INK,bevel=4)
    m.slab(-63,64,28,-30,-22.1,-20.3,"#4b6874","#293f4f",INK,bevel=3)
    stone_steps(m,-23,23,23,-22.4,16)
    for z in (-23,-4,18):
        m.line((-60,-20.17,z),(61,-20.17,z),"#7a867e",.57)
    for x in range(-56,62,12):
        for z in (-16,4,22):
            m.line((x,-20.12,z-3),(x,-20.12,z+3),"#5f7b87",.58)

    # Long main hall: an engineered ribbed vault, not an opaque box.
    m.slab(-51,48,19,-23,-20.4,-18.3,"#365465",STONE,INK,1,bevel=3)
    xs = [-50,-39,-28,-17,-6,5,16,27,38,49]
    top = 5
    def section(x,i,r=22.):
        a = pi*i/10
        return (x,top+18.5*sin(a)*(r/22),-2+r*cos(a))

    for k,x in enumerate(xs):
        for z in (-23,19):
            m.column(x,z,-18.1,4.8,.94,"#46666c","#284955",2,sides=5)
            m.line((x,-17.6,z+.25),(x,4.6,z+.25),BRASS,.88,2)
        m.polyline([section(x,j) for j in range(11)],"#d2aa70" if k % 3 == 0 else "#9b9c80",1.06 if k % 3 == 0 else .72,3)
        if k==len(xs)-1:
            continue
        right=xs[k+1]
        for z in (-22.7,18.7):
            yy = -17.75
            m.face([(x,yy,z),(right,yy,z),(right,4.7,z),(x,4.7,z)],
                   "#4a8c8d" if (k+int(z))%4==0 else "#376d76","#48737a",2,.26)
            m.line((x,0.2,z+.15),(right,0.2,z+.15),"#91a294",.46,2)
        for j in range(10):
            tone=("#4b8890","#3f6e7a","#50798a","#578786")[(j+k*3)%4]
            m.face([section(x,j),section(right,j),section(right,j+1),section(x,j+1)],
                   tone,"#385963",3,.44 if j in (3,4,5,6) else .23)

    # Bronze ridge, thin horizontal girders and end fan tracery.
    for j in (0,2,4,5,6,8,10):
        m.line(section(xs[0],j),section(xs[-1],j),"#c49f6b" if j in (0,5,10) else "#8c9a87",
               .83 if j in (0,5,10) else .57,3)
    for x in (xs[0],xs[-1]):
        hub=(x,5,-2)
        for j in (1,3,5,7,9):
            m.line(hub,section(x,j),"#a68b67",.65,3)

    # Warm workshop tables and illuminated work on a dark floor.
    for x,z in [(-31,4),(-14,5),(7,4),(27,2),(-29,-12),(13,-13)]:
        m.slab(x-5,x+5,z+3.6,z-3.6,-8.8,-7.6,"#b08556","#916444",INK,1,.65)
        for ax in (-3.9,3.9):
            m.line((x+ax,-17.6,z),(x+ax,-8.7,z),"#9e784f",1.18,1)
        m.face([(x-3,-7.48,z-1.8),(x+3,-7.48,z-1.8),(x+3,-7.48,z+1.8),(x-3,-7.48,z+1.8)],
               "#e9cc87","#b88c55",1,.96,True)
    # Workshop amber behind the glazing: easels angle to the drafting tables,
    # the visible reverse faces contain the support rails, not an image plane.
    for x in (-32,-8,15,33):
        z=-10.2 if x%2 else -12.8
        m.face([(x-4.1,-8,z+2),(x+4.1,-8,z+2),(x+4.1,2,z-1),(x-4.1,2,z-1)],
               "#b37d52","#a17d58",1,.96)
        m.face([(x-3,-7.1,z+2.02),(x+3,-7.1,z+2.02),(x+3,.75,z-.86),(x-3,.75,z-.86)],
               "#eac890","#c39a69",1,.95,True)
        for j in range(4):
            py=-1.3-j*1.20
            m.line((x-2.45,py,z-.12+j*.45),(x+1.90-j*.17,py,z-.12+j*.45),
                   "#946851",.39,1)
        for dx in (-3.6,3.6):
            m.line((x+dx,-18.1,z+3),(x+dx,1.4,z-.55),"#f1bc7a",.83,1)
    # Side clock bay and entry with small star-tipped bronze gate.
    m.arch(8,-4.9,19.2,20.5,8.7,10.8,("#947753","#b39362","#73888b"),2,count=9,rise=1.08)
    for px in (-1.3,17.3):
        m.column(px,20.,-19.2,-4.95,1.05,"#a08c70",INK,2,sides=6)
    filigree(m,8,5.9,20.68,2.1,3)
    for x,z in ((-57,19),(54,19),(52,-23),(-54,-22)):
        lamp(m,x,-20.1,z,10.0)
    tree(m,-57,-16,-20.24,20,"spire")
    tree(m,59,-17,-20.24,15.7,"spire")
    return m.export()


def lineage():
    """Stone lineage archive: three spanning openings support a brass upper walk."""
    m = Model()
    m.slab(-83,83,26,-27,-28.2,-24,"#1f4057","#263747",INK,bevel=0, sealed=False)
    m.face([(-83,-28.2,-27),(83,-28.2,-27),(83,-28.2,26),(-83,-28.2,26)],DARK)
    # Narrow adjoining water strips keep painter ordering correct from all sides.
    for ix in range(13):
        a, b = -83+166*ix/13, -83+166*(ix+1)/13
        for iz in range(5):
            z0,z1=-27+53*iz/5,-27+53*(iz+1)/5
            col=("#1b3e52","#1c4358","#1c4053","#20475b")[(ix*3+iz*7)%4]
            m.face([(a,-24,z0),(b,-24,z0),(b,-24,z1),(a,-24,z1)],col,col)
    # Reflected broken ripples; geometry remains attached to the water plane.
    for j in range(50):
        x=-78+(j*83%156);z=-23+(j*41%47)
        m.line((x,-23.91,z),(min(82,x+2.2+j%11),-23.91,z),("#759ca3","#376783","#456c82","#b39c72")[j%4],
               .52 if j%7 else .88)
    for x in (-75,-25,25,75):
        m.slab(x-5.8,x+5.8,10,-10,-24.1,-19.4,"#776f62","#4d5760",INK,0,2.)
        m.slab(x-4.7,x+4.7,8.1,-8.1,-19.4,-12.1,"#899385","#65737b",INK,0,1.3)
    for x in (-50.,0.,50.):
        m.arch(x,-12.3,-7.8,7.8,16.9,21.2,
               ("#797568","#948471","#aa9880","#9e9279"),1,count=13,rise=.54)
        m.arch(x,-12.3,7.85,8.82,18.4,19.2,
               ("#c9ab81","#af987b","#9e8a70"),1,count=13,rise=.54,lip=True)
        for px in (x-18.8,x+18.8):
            m.slab(px-2.38,px+2.38,7.7,-7.7,-20.4,-10.5,"#798985","#60737a",INK,1,.8)
    # A slender promenade above the fixed arch crowns.
    for k in range(13):
        x0=-78+156*k/13
        x1=-78+156*(k+1)/13
        y=-2.05 + 1.0*(1-(x0/80)**2)
        m.slab(x0,x1,9.25,-9.25,y-3.,y,"#8e8d7a" if k%3 else "#b9aa88","#5f7077",INK,1)
    for z in (-8.05,8.05):
        rail = []
        for k in range(29):
            x=-78+k*156/28
            y=.45+1.0*(1-(x/80)**2)
            rail.append((x,y+3.2,z))
            if k%2==0:
                m.line((x,y-2.4,z),(x,y+3.2,z),"#ac936c",.79,1)
        m.polyline(rail,"#c7a676",.95,1)
    # Two paired tracery pylons. The bridge is archival, not a playable route.
    for x in (-29.,29.):
        for z in (-8,8):
            y0=-.6
            m.column(x,z,y0,18.7,2.5,"#64838c",INK,2,sides=8,taper=.69)
            m.column(x,z,18.7,19.5,2.28,"#aa9976",INK,2,sides=8)
            lamp(m,x,19.6,z,3.6,3)
            m.line((x-1.7,2.1,z+1.1),(x-1.21,18.7,z+1.1),"#b99768",.64,2)
        for z0,z1 in ((-6.5,0),(0,6.5)):
            m.line((x,12,z0),(x,17,z1),BRASS,.92,2)
        filigree(m,x,13.5,8.7,2.15,2)
    for z in (-7.5,7.5):
        prior=None
        for k in range(47):
            x=-76+152*k/46
            y=8.3 + 10.2*(x/29)**2 if abs(x)<29 else 18.5 - (abs(x)-29)*.295
            if prior:
                m.line(prior,(x,y,z),"#ab9e81",.8,3)
            prior=(x,y,z)
            if k%3==0:
                m.line((x,3.3,z),prior,"#829293",.52,3)
    # Bookend vegetation makes the mass feel attached to riverbanks.
    tree(m,-76,-16,-23.96,18.7,"spire",0)
    tree(m,74,-16.1,-23.96,15.6,"round",0)
    return m.export(transit=True)


def campus():
    """Open campus reading room: tile roofs, arcaded wings and a lantern dome."""
    m = Model()
    m.slab(-66,66,37,-31,-25.5,-21.5,"#72857d","#344f57",INK,bevel=6.)
    m.slab(-61,61,34,-29,-21.5,-20.5,"#8b9382","#4e6772",INK,bevel=5.)
    stone_steps(m,-18,18,23.,-21.2,17.)
    for x in (-51.,-30.,31.,52.):
        tree(m,x,-19,-20.5,20 if abs(x)>35 else 14.5,"round")
    for x in (-50,50):
        lamp(m,x,-20.35,27,9.6)
        m.slab(x-8.6,x+8.6,26,16,-20.5,-17.6,"#7c8b6e","#536953",INK,1,1.4)
        for i in range(3):
            m.line((x-4+i*3,-17.6,21),(x-4.7+i*3,-13.5-i%2,21),"#9c9f69",1.0,1)
            m.line((x-4.7+i*3,-13.5-i%2,21),(x-5+i*3,-13.25-i%2,21.2),"#d39872",1.3,1)

    # Two wing arcades and overhanging green tile bands.
    for start in (-48,18):
        finish=start+30
        m.slab(start-1,finish+1,13,-14,-20.5,-18.9,"#9a9b84",STONE,INK,1,1.0)
        for px in (start,start+10,start+20,finish):
            m.column(px,11.5,-19.7,-7,1.68,SANDSTONE,INK,1,6)
        for px in (start+5,start+15,start+25):
            m.arch(px,-7.4,10.3,13,3.58,4.95,("#b4a78c","#ac9d81","#9c9680"),1,count=7,rise=.85)
        for px in (start+.9,finish-1.):
            m.column(px,-11,-19.7,-3.4,2.3,"#877f6a",INK,1,6)
        for j in range(7):
            x0=start-2+j*34/7
            x1=start-2+(j+1)*34/7
            m.face([(x0,-3.8,15),(x1,-3.8,15),(x1,3.6,.5),(x0,3.6,.5)],
                   ("#3f7d72","#4b7d60","#72886e")[j%3],INK,2)
            m.face([(x0,3.6,.5),(x1,3.6,.5),(x1,-3.8,-15),(x0,-3.8,-15)],
                   ("#31695f","#376f61","#517462")[j%3],INK,2)
            m.line((x0,-3.7,15.2),(x0,3.75,.5),"#9aab87",.51,2)
            for fy in (.23,.52,.77):
                y=-3.7+7.49*fy
                z=15.17-14.5*fy
                m.line((x0+.39,y,z),(x1-.26,y,z),"#91a081",.37,2)
        m.line((start-2,3.8,.5),(finish+2,3.8,.5),"#bda16e",.95,2)

    # Open central pavilion. Green-blue dome rises above warm stone arches.
    m.column(0,-1,-20.4,-17.8,20.4,"#9c9a81",INK,1,sides=12)
    for j in range(12):
        a=(j+.5)*2*pi/12
        x,z=cos(a)*17.6,-1+sin(a)*17.6
        m.column(x,z,-17.85,2.4,1.62,"#aa9e83" if j%2 else "#857d6e",INK,1,sides=5)
        m.line((x+.72,-17.7,z+.33),(x+.72,2.4,z+.33),"#c2aa7f",.58,1)
    m.arch(0,-6.7,14.,17.9,6.86,8.71,("#baaa8b","#bca786","#927a67"),1,count=9,rise=1.0)
    m.graded_roof(0,-1,[19.5,20.6,18.9,14.9,9.2,1.42],[1.9,4.8,10.2,16.1,20.2,22.5],
                  ("#396b72","#527a7a","#3c6a6e","#688682"), "#c8ac74",2,segments=12)
    m.column(0,-1,22.0,24.6,1.65,BRASS,INK,3,sides=6,taper=.66)
    m.line((0,24.6,-1),(0,28.1,-1),GOLD,1.05,3)
    filigree(m,0,26.5,-.75,1.85,3)

    # Original open codex motif on the visible forecourt.
    m.slab(-4,4,26,17,-20.45,-16.2,"#998468","#736650",INK,1,1)
    for sign in (-1,1):
        cover=[(0,-15.4,17.5),(sign*7.5,-13.45,18.7),(sign*7.5,-13.8,24.15),(0,-15.2,25.05)]
        m.face(cover,PARCHMENT,BRASS,2)
        for k in range(5):
            rp=19.05+k*.9
            m.line((sign*.62,-15.12,rp),(sign*6.5,-13.69,rp-.24),"#8c674e",.52,2)
    return m.export()


def main():
    models={"v3":workbench(),"v2":lineage(),"v1":campus()}
    encoded=json.dumps(models,separators=(",",":"))+"\n"
    for folder in (ROOT/"assets",ROOT/"docs"/"assets"):
        (folder/"models_3d.json").write_text(encoded,encoding="utf-8")
    for label,mesh in models.items():
        print(f"{label}: {len(mesh['faces'])} faces, {len(mesh['lines'])} engraved edges")


if __name__ == "__main__":
    main()
