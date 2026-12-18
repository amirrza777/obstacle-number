"""Improve the readability of a 2-obstacle drawing of H9 by local search, keeping it valid.
Maximises the minimum of: distance of any vertex from the line through two others, and the
length along which each non-edge runs through its obstacle face.
usage (repository root): python paper/nice_drawing.py SEED OUT.json"""
import sys, json, itertools, math, random
import numpy as np, networkx as nx, shapely
from shapely.geometry import LineString
sys.path.insert(0, ".")
from obstacle import faces

G6 = "HEher^{"
G = nx.from_graph6_bytes(G6.encode())
E = list(G.edges()); NE = [(u, v) for u, v in itertools.combinations(sorted(G), 2) if not G.has_edge(u, v)]


def quality(pts):
    """-1 if not a 2-obstacle drawing, else the readability measure (larger is better)."""
    F = faces(pts, E)
    segs = np.array([LineString([pts[u], pts[v]]) for u, v in NE], dtype=object)
    L = np.array([shapely.length(shapely.intersection(segs, f)) for f in F])   # faces x nonedges
    best = -1.0
    for i in range(len(F)):
        for j in range(i + 1, len(F)):
            m = float(np.min(np.maximum(L[i], L[j])))
            best = max(best, m)
    if best < 1e-6:
        return -1.0
    sep = min(abs((pts[b][0]-pts[a][0])*(pts[c][1]-pts[a][1]) - (pts[b][1]-pts[a][1])*(pts[c][0]-pts[a][0]))
              / math.dist(pts[a], pts[b])
              for a, b in itertools.combinations(sorted(pts), 2) for c in pts if c not in (a, b))
    return min(best, sep)


if __name__ == "__main__":
    seed = int(sys.argv[1]); rng = random.Random(seed)
    pts = {int(k): tuple(v) for k, v in json.loads(open("proof/H9.2obstacles.jsonl").read())["pts"].items()}
    q = quality(pts); assert q > 0
    N = 6000
    for it in range(N):
        v = rng.choice(sorted(pts)); old = pts[v]
        step = 0.08 * (1 - it / N) + 0.004
        cand = (old[0] + rng.gauss(0, step), old[1] + rng.gauss(0, step))
        if not (0 < cand[0] < 1 and 0 < cand[1] < 1):
            continue
        pts[v] = cand
        q2 = quality(pts)
        if q2 >= q:
            q = q2
        else:
            pts[v] = old
    json.dump({"q": q, "pts": {str(k): list(v) for k, v in pts.items()}}, open(sys.argv[2], "w"))
    print(seed, round(q, 4), flush=True)
