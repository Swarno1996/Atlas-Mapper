"""Atlas Mapper Plate II: the survey, four commands as four stations on a red route."""
import math
import sys
from inkkit import *

W, H = 2400, 760
b = [paper(W, H, seed=57, tone="#ece2cb")]
stations = [
    ("discover", "I", "read the sources,", "propose the concepts"),
    ("map", "II", "tag every line; write the chart,", "the skill tree and the index"),
    ("query", "III", "answer from the index: only the", "lines a task needs, in a budget"),
    ("merge", "IV", "fold a blueprint into", "another, adding only"),
]
xs = [420, 950, 1480, 2010]
y = 370
route = []
for i in range(len(xs) - 1):
    x0, x1 = xs[i] + 150, xs[i + 1] - 150
    pts = [(x0 + (x1 - x0) * t, y + 34 * math.sin(math.pi * t) * (1 if i % 2 else -1)) for t in [j / 40 for j in range(41)]]
    for k, run in enumerate(dashed(pts, 14, 9)):
        b.append(stroke(run, 2.4, "r%d%d" % (i, k), color=RED, taper=0.3))
    a = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    xe, ye = pts[-1]
    b.append(stroke([(xe - 16 * math.cos(a - 0.5), ye - 16 * math.sin(a - 0.5)), (xe, ye), (xe - 16 * math.cos(a + 0.5), ye - 16 * math.sin(a + 0.5))], 2.6, "ar%d" % i, color=RED, taper=0))

for i, (name, num, l1, l2) in enumerate(stations):
    x = xs[i]
    ring = blob(x, y, 128, 128, "st" + name, rough=0.02, harm=6, fine=0.006)
    b.append('<path d="%s" fill="%s"/>' % (path_d(ring, True), "#e6d7b4"))
    b.append(stroke(ring, 3.0, "sr" + name, taper=0, closed=True))
    b.append(stroke(blob(x, y, 114, 114, "st2" + name, rough=0.01, harm=5, fine=0.004), 1.1, "sr2" + name, taper=0, closed=True))
    for k in range(36):
        a = 2 * math.pi * k / 36
        b.append(stroke([(x + 128 * math.cos(a), y + 128 * math.sin(a)), (x + (136 if k % 3 else 144) * math.cos(a), y + (136 if k % 3 else 144) * math.sin(a))], 1.2, "tk%s%d" % (name, k)))
    b.append(text(x, y - 18, num, "roman", 30, RED, "middle"))
    b.append(text(x, y + 28, name.upper(), "sc", 32, INK, "middle", spacing=3))
    b.append(text(x, y + 206, l1, "italic", 25, INK, "middle"))
    b.append(text(x, y + 238, l2, "italic", 25, INK, "middle"))

b.append(text(110, 128, "PLATE II", "sc", 28, RED, "start", spacing=8))
b.append(text(110, 182, "The Survey", "roman", 54, INK, "start"))
b.append(text(560, 175, "standard library Python; any sources: skills, notes, exported chats, memory, blueprints", "italic", 25, INK, "start"))
b.append(frame(W, H, 34, "surveyframe"))
open(sys.argv[1], "w").write(svg(W, H, "\n".join(b)))
