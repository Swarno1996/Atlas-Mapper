"""A celestial chart plate drawn from a real atlas.json written by atlas.py map.

usage: python3 starchart.py atlas.json out.svg plate.json

plate.json holds the words: title, notes (lines; those from red_from on are red),
family_names (family id -> a name a person gave it after reading tree.md), footer.
Sources sit on the rim grouped by family, each family under its own watercolour wash.
"""
import json
import math
import sys
from collections import defaultdict
from inkkit import *

d = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
P = json.load(open(sys.argv[3]))
W, H = 2400, 1400
cx, cy, R = P.get("cx", 1450), 700, P.get("R", 580)
WASH = ["#c9a24a", "#6f9a86", "#5d7aa6", "#a8796a", "#8d9a52", "#8a6f9e", "#b98a5e", "#6f8a96", "#4f8f95", "#9c6f86"]
body = [paper(W, H, seed=41, tone="#ece2cb")]

units = {n["id"]: n.get("units", 1) for n in d["nodes"] if n["type"] == "source"}
fam = {n["id"]: n.get("family", 1) for n in d["nodes"] if n["type"] == "source"}
fams = d.get("families", [])
forder = {f["id"]: i for i, f in enumerate(fams)}
sources = sorted(d["sources"], key=lambda s: (forder.get(fam[s], 99), -units[s]))
gaps = len(fams) if len(fams) > 1 else 0
links = defaultdict(dict)
for l in d["links"]:
    links[l["target"]][l["source"]] = l["count"]

spos = {}
slots = len(sources) + gaps
step = 2 * math.pi / slots
slot = 0
for i, s in enumerate(sources):
    if gaps and i and fam[s] != fam[sources[i - 1]]:
        slot += 1
    a = -math.pi / 2 + step * (slot + (0.5 if gaps else 0)) + (0 if gaps else 0.2)
    spos[s] = (cx + R * 0.93 * math.cos(a), cy + R * 0.93 * math.sin(a), a)
    slot += 1

# family washes on the rim, laid down before the ink
if gaps:
    for i, f in enumerate(fams):
        ms = [s for s in sources if fam[s] == f["id"]]
        if not ms:
            continue
        a0, a1 = spos[ms[0]][2] - step * 0.46, spos[ms[-1]][2] + step * 0.46
        n = max(8, int((a1 - a0) / 0.01))
        rr = Rand("wash%d" % i)
        for layer in range(3):
            pts = [(cx + (R + 8 + rr.uni(-1.5, 1.5)) * math.cos(a0 + (a1 - a0) * k / n),
                    cy + (R + 8 + rr.uni(-1.5, 1.5)) * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
            body.append(stroke(pts, 15 - layer * 3, "w%d%d" % (i, layer), color=WASH[i % len(WASH)], taper=0.08, pressure=0.25, opacity=0.32))

# graticule: declination circles, hour spokes, ecliptic
for k, f in enumerate((1.0, 0.75, 0.5, 0.25)):
    body.append(stroke(blob(cx, cy, R * f, R * f, "dec%d" % k, rough=0.0015, harm=3, fine=0.0012), 2.4 if k == 0 else 1.0, "decs%d" % k,
                       taper=0, opacity=1 if k == 0 else 0.45, closed=True))
body.append(stroke(blob(cx, cy, R + 16, R + 16, "outer", rough=0.0015, harm=3, fine=0.0012), 1.2, "outer", taper=0, closed=True))
for k in range(24):
    a = 2 * math.pi * k / 24
    body.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-opacity="0.16" stroke-width="1"/>'
                % (fmt(cx + 30 * math.cos(a)), fmt(cy + 30 * math.sin(a)), fmt(cx + R * math.cos(a)), fmt(cy + R * math.sin(a)), INK))
    for j in range(5):
        aa = a + 2 * math.pi / 24 * j / 5
        l = 8 if j == 0 else 4
        body.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.2"/>'
                    % (fmt(cx + R * math.cos(aa)), fmt(cy + R * math.sin(aa)), fmt(cx + (R + l + 4) * math.cos(aa)), fmt(cy + (R + l + 4) * math.sin(aa)), INK))
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
for k in range(0 if gaps else 12):  # hour numerals would read as family numbers
    a = -math.pi / 2 + 2 * math.pi * k / 12
    if any(abs(math.atan2(math.sin(a - v[2]), math.cos(a - v[2]))) < 0.3 for v in spos.values()):
        continue
    body.append(text(cx + (R + 44) * math.cos(a), cy + (R + 44) * math.sin(a) + 8, ROMAN[k], "roman", 22, INK, "middle", opacity=0.8))
ecl = [(cx + R * 0.8 * math.cos(t), cy + R * 0.36 * math.sin(t) - R * 0.25 * math.cos(t) * 0.4) for t in [2 * math.pi * j / 200 for j in range(201)]]
for i, run in enumerate(dashed(ecl, 14, 10)):
    body.append(stroke(run, 1.4, "ec%d" % i, color=RED, opacity=0.6))

# concepts: placed between the sources that speak of them
cpos = {}
for c, srcs in links.items():
    tot = sum(srcs.values())
    wx = wy = ws = 0.0
    for s, n in srcs.items():
        w = (n / max(1, units[s])) ** 1.6
        wx += spos[s][0] * w
        wy += spos[s][1] * w
        ws += w
    x, y = wx / ws, wy / ws
    x, y = cx + (x - cx) * 1.9, cy + (y - cy) * 1.9
    # spread out of the centre a little, deterministically
    rr = Rand("c" + c)
    x += rr.uni(-90, 90)
    y += rr.uni(-70, 70)
    dx, dy = x - cx, y - cy
    dist = math.hypot(dx, dy)
    lim = R * 0.78
    if dist > lim:
        x, y = cx + dx / dist * lim, cy + dy / dist * lim
    cpos[c] = (x, y, tot, len(srcs))

# relax overlaps
items = list(cpos.items())
for _ in range(60):
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (a, (x1, y1, t1, n1)), (b, (x2, y2, t2, n2)) = items[i], items[j]
            dx, dy = x2 - x1, y2 - y1
            dd = math.hypot(dx, dy) or 0.01
            if dd < 46:
                p = (46 - dd) / 2
                items[i] = (a, (x1 - dx / dd * p, y1 - dy / dd * p, t1, n1))
                items[j] = (b, (x2 + dx / dd * p, y2 + dy / dd * p, t2, n2))
cpos = dict(items)

# constellation lines: each concept to its two strongest sources
for c, srcs in links.items():
    x, y, tot, n = cpos[c]
    for s, cnt in sorted(srcs.items(), key=lambda kv: -kv[1] / max(1, units[kv[0]]))[:2]:
        sx, sy, _ = spos[s]
        body.append(stroke(jitter_line([(x, y), (sx, sy)], 0.8, c + s, 10), 0.9, c + s, opacity=0.28, taper=0.1))


def star(x, y, r, col, seed, points=8):
    pts = []
    for k in range(points * 2):
        a = -math.pi / 2 + math.pi * k / points
        rr = r if k % 2 == 0 else r * 0.32
        if k % 4 == 2:
            rr = r * 0.62 if k % 2 == 0 else rr
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return '<path d="%s" fill="%s"/>' % (path_d(pts, True), col)


tmax = max(v[2] for v in cpos.values())
labelled = []
order = sorted(cpos.items(), key=lambda kv: -kv[1][2])
for rank, (c, (x, y, tot, n)) in enumerate(order):
    r = 4 + 13 * math.sqrt(tot / tmax)
    col = RED if n >= len(sources) - 1 else INK
    body.append(star(x, y, r, col, c, 4 if r < 9 else 6))
    if rank < P.get("concept_labels", 30):
        label = c.replace("-", " ")
        tw = text_width(label, "italic", 21)
        bx = (x + r + 6, y - 12, x + r + 6 + tw, y + 8)
        if all(bx[2] < l[0] or bx[0] > l[2] or bx[3] < l[1] or bx[1] > l[3] for l in labelled) and bx[2] < cx + R - 10 and all(not (bx[0] - 50 < sx < bx[2] + 50 and bx[1] - 50 < sy < bx[3] + 50) for sx, sy, _ in spos.values()):
            labelled.append(bx)
            body.append(text(x + r + 6, y + 6, label, "italic", 21, col, "start", opacity=0.92))

umax = max(units.values())
for s, (x, y, a) in spos.items():
    r = 16 + 22 * math.sqrt(units[s] / umax)
    body.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (fmt(x), fmt(y), fmt(r + 7), "#ece2cb"))
    body.append(star(x, y, r, INK, s, 8))
    body.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (fmt(x), fmt(y), fmt(r * 0.22), "#ece2cb"))
    lx, ly = cx + (R + 40) * math.cos(a), cy + (R + 40) * math.sin(a)
    anchor = "start" if math.cos(a) > 0.1 else ("end" if math.cos(a) < -0.1 else "middle")
    if anchor == "middle":
        ly += 22 if math.sin(a) > 0 else -6
    body.append(text(lx, ly + 8, s.upper(), "sc", P.get("label_size", 25), INK, anchor, spacing=P.get("label_spacing", 4)))

# cartouche and legend, words from plate.json
x0, y0 = 96, 96
body.append(text(x0, y0 + 70, P["title"], "sc", 68, INK, "start", spacing=6))
body.append(stroke(jitter_line([(x0, y0 + 98), (x0 + 430, y0 + 98)], 1, "u"), 1.8, "u", color=RED))
notes = P.get("notes", [])
red_from = P.get("red_from", len(notes))
y = y0 + 150
for k, l in enumerate(notes):
    if l:
        body.append(text(x0, y, l, "italic" if k else "roman", 25 if k else 30, RED if k >= red_from else INK, "start"))
    y += 34
names = P.get("family_names", {})
if gaps:
    y += 30
    body.append(text(x0, y, "FAMILIES", "sc", 24, INK, "start", spacing=4))
    y += 44
    for i, f in enumerate(fams):
        n = sum(1 for s in sources if fam[s] == f["id"])
        body.append('<path d="%s" fill="%s" fill-opacity="0.62"/>'
                    % (path_d(blob(x0 + 16, y - 8, 16, 9, "sw%d" % i, rough=0.12, harm=5), True), WASH[i % len(WASH)]))
        label = "%s. %s" % (ROMAN[i] if i < len(ROMAN) else i + 1, names.get(str(f["id"]), ", ".join(c.replace("-", " ") for c in f["themes"][:2])))
        body.append(text(x0 + 46, y, label, "italic", 23, INK, "start"))
        body.append(text(x0 + 46 + text_width(label, "italic", 23) + 10, y, "(%d)" % n, "italic", 19, INK, "start", opacity=0.7))
        y += 36
y += 26
body.append(star(x0 + 18, y - 8, 20, INK, "leg1", 8))
body.append(text(x0 + 52, y, "a source", "italic", 22, INK, "start"))
body.append(star(x0 + 218, y - 8, 10, INK, "leg2", 6))
body.append(text(x0 + 238, y, "a concept", "italic", 22, INK, "start"))
if any(v[3] >= len(sources) - 1 for v in cpos.values()):
    body.append(star(x0 + 368, y - 8, 10, RED, "leg3", 6))
    body.append(text(x0 + 388, y, "shared by nearly all", "italic", 22, RED, "start"))
nunits = sum(units.values())
body.append(text(x0, H - 150, "%s lines read, %d links drawn" % ("{:,}".format(nunits), len(d["links"])), "italic", 24, INK, "start"))
body.append(text(x0, H - 116, P.get("footer", "plotted by atlas.py from the sources themselves"), "italic", 20, INK, "start", opacity=0.75))
body.append(frame(W, H, 34, "starframe"))
open(OUT, "w").write(svg(W, H, "\n".join(body)))
