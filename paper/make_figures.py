"""Figures for the paper. usage (from the repository root): python paper/make_figures.py"""
import json, itertools
from fractions import Fraction as Fr
import numpy as np, networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = nx.from_graph6_bytes(b"HEher^{")
INK, GREY, RED, BLUE = "#1a1a1a", "#b9b9b9", "#c0392b", "#1f5fa8"


def dots(ax, pos, size=150, fs=8):
    for v, (x, y) in pos.items():
        ax.scatter([x], [y], s=size, color="white", edgecolor=INK, linewidth=1.0, zorder=5)
        ax.text(x, y, str(v), ha="center", va="center", fontsize=fs, zorder=6, color=INK)


# Figure 1: a plane drawing of H9 (Tutte embedding with outer face 4, 6, 7)
outer = {4: (0.0, -1.0), 6: (-1.25, 1.0), 7: (1.25, 1.0)}
inner = [v for v in H if v not in outer]
A = np.zeros((len(inner), len(inner))); bx = np.zeros(len(inner)); by = np.zeros(len(inner))
for i, v in enumerate(inner):
    A[i, i] = H.degree(v)
    for w in H[v]:
        if w in outer:
            bx[i] += outer[w][0]; by[i] += outer[w][1]
        else:
            A[i, inner.index(w)] -= 1
pos = dict(outer)
for v, x, y in zip(inner, np.linalg.solve(A, bx), np.linalg.solve(A, by)):
    pos[v] = (x, y)
fig, ax = plt.subplots(figsize=(3.4, 2.9))
for u, v in H.edges():
    ax.plot(*zip(pos[u], pos[v]), color=INK, linewidth=1.0, zorder=1)
dots(ax, pos)
ax.set_aspect("equal"); ax.axis("off")
fig.savefig("paper/fig_h9.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)

# Figure 2: the certified 2-obstacle representation. The two faces of the arrangement of edge
# segments that contain the obstacles are shaded.
import sys
sys.path.insert(0, ".")
from obstacle import faces
from shapely.geometry import Point, box
c = json.loads(open("proof/H9.2obstacles.jsonl").read())
pts = {int(k): (float(Fr(v[0])), float(Fr(v[1]))) for k, v in c["pts"].items()}
F = faces(pts, list(H.edges()))
fig, ax = plt.subplots(figsize=(5.2, 5.0))
m = 0.07
frame = box(-m, -m, 1 + m, 1 + m)
for tree in c["trees"]:
    p = Point(float(Fr(tree[0][0][0])), float(Fr(tree[0][0][1])))
    (f,) = [g for g in F if g.contains(p)]
    outer = len(f.interiors) > 0                 # the outer face is the one with a hole
    f = f.intersection(frame)
    ax.fill(*f.exterior.xy, color=BLUE if outer else RED, alpha=0.22 if outer else 0.45, linewidth=0,
            zorder=0 if outer else 0.6)
    for hole in f.interiors:
        ax.fill(*hole.xy, color="white", linewidth=0, zorder=0.3)
for u, v in itertools.combinations(sorted(pts), 2):
    if not H.has_edge(u, v):
        ax.plot(*zip(pts[u], pts[v]), color="#7a7a7a", linewidth=0.8, linestyle=(0, (4, 3)), zorder=1)
for u, v in H.edges():
    ax.plot(*zip(pts[u], pts[v]), color=INK, linewidth=1.1, zorder=2)
dots(ax, pts, size=130, fs=7.5)
ax.set_xlim(-m, 1 + m); ax.set_ylim(-m, 1 + m)
ax.set_aspect("equal"); ax.axis("off")
fig.savefig("paper/fig_two_obstacles.pdf", bbox_inches="tight", pad_inches=0.02)
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=170, bbox_inches="tight")
plt.close(fig)
