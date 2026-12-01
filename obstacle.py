"""
Search for 1-obstacle representations of graphs.

Key fact: a single obstacle is connected and avoids every edge segment, so it
lies inside ONE face of the arrangement formed by the (straight-line) edge
segments. Conversely, if some face F is crossed by every non-edge segment,
a thin tree-shaped polygon inside F blocks all non-edges and no edge.

So: G has obstacle number <= 1  <=>  there is a point placement (general
position) and a face F of the edge arrangement met by every non-edge segment.

This module does a heuristic (floating-point) search for such placements.
Positive results are later re-verified exactly (see verify.py).
"""
import sys
import random
import itertools
import networkx as nx
import numpy as np
import shapely
from shapely.geometry import LineString, box, Polygon
from shapely.ops import unary_union, polygonize

BOX = box(-10, -10, 11, 11)  # points live in [0,1]^2; outer face clipped to BOX


def faces(pts, edges):
    """All faces (bounded + clipped outer face) of the edge-segment arrangement."""
    if not edges:
        return [BOX]
    segs = unary_union([LineString([pts[u], pts[v]]) for u, v in edges])
    bounded = list(polygonize(segs))
    if bounded:
        outer = BOX.difference(unary_union(bounded))
    else:
        outer = BOX
    return bounded + [outer]


def score(pts, edges, nonedges):
    """Return (best count of non-edges crossing a single face, face index)."""
    if not nonedges:
        return 0, None
    F = faces(pts, edges)
    segs = [LineString([pts[u], pts[v]]) for u, v in nonedges]
    # hits[i][j] = non-edge j has positive-length overlap with face i
    best, besti = -1, None
    seg_arr = np.array(segs, dtype=object)
    for i, f in enumerate(F):
        inter = shapely.intersection(seg_arr, f)
        cnt = int(np.sum(shapely.length(inter) > 1e-9))
        if cnt > best:
            best, besti = cnt, i
    return best, besti


def anneal(G, iters=4000, restarts=20, seed=None):
    """Return a point placement realizing 1 obstacle, or None if not found."""
    rng = random.Random(seed)
    nodes = list(G.nodes())
    edges = list(G.edges())
    nonedges = [(u, v) for u, v in itertools.combinations(nodes, 2) if not G.has_edge(u, v)]
    target = len(nonedges)
    if target == 0:
        return {v: (rng.random(), rng.random()) for v in nodes}
    for r in range(restarts):
        pts = {v: (rng.random(), rng.random()) for v in nodes}
        cur, _ = score(pts, edges, nonedges)
        T = 1.0
        for it in range(iters):
            if cur == target:
                return pts
            v = rng.choice(nodes)
            step = 0.3 * (1 - it / iters) + 0.01
            old = pts[v]
            cand = (old[0] + rng.gauss(0, step), old[1] + rng.gauss(0, step))
            if not (0 < cand[0] < 1 and 0 < cand[1] < 1):
                continue  # never clamp: clamping creates collinear points
            pts[v] = cand
            new, _ = score(pts, edges, nonedges)
            if new >= cur or rng.random() < np.exp((new - cur) / T):
                cur = new
            else:
                pts[v] = old
            T = max(0.05, T * 0.999)
        if cur == target:
            return pts
    return None


def solve_g6(line, **kw):
    G = nx.from_graph6_bytes(line.strip().encode())
    return line.strip(), anneal(G, **kw)


if __name__ == "__main__":
    # quick sanity checks
    tests = {
        "dodecahedron": nx.dodecahedral_graph(),
        "icosahedron": nx.icosahedral_graph(),
        "cube": nx.cubical_graph(),
        "octahedron": nx.octahedral_graph(),
    }
    for name, G in tests.items():
        res = anneal(G, iters=3000, restarts=5, seed=1)
        print(f"{name:14s} {'FOUND 1-obstacle drawing' if res else 'not found'}")
