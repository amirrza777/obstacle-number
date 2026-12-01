"""Search for and certify a 2-obstacle representation. usage: two.py G6 OUT.jsonl"""
import sys, json, itertools, math, random
import numpy as np, networkx as nx, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from obstacle import faces
import certify
from verify import check


def hits(pts, edges, nonedges):
    F = faces(pts, edges)
    segs = np.array([LineString([pts[u], pts[v]]) for u, v in nonedges], dtype=object)
    H = np.array([shapely.length(shapely.intersection(segs, f)) > 1e-9 for f in F])
    return F, H


def score2(pts, edges, nonedges):
    F, H = hits(pts, edges, nonedges)
    best = (-1, None)
    for i in range(len(F)):
        for j in range(i, len(F)):
            c = int(np.sum(H[i] | H[j]))
            if c > best[0]:
                best = (c, (i, j))
    return best


def anneal2(G, iters=6000, restarts=30, seed=0):
    rng = random.Random(seed)
    nodes, edges = list(G.nodes()), list(G.edges())
    nonedges = [(u, v) for u, v in itertools.combinations(nodes, 2) if not G.has_edge(u, v)]
    for r in range(restarts):
        pts = {v: (rng.random(), rng.random()) for v in nodes}
        cur = score2(pts, edges, nonedges)[0]; T = 1.0
        for it in range(iters):
            if cur == len(nonedges):
                return pts
            v = rng.choice(nodes); step = 0.3 * (1 - it / iters) + 0.01; old = pts[v]
            cand = (old[0] + rng.gauss(0, step), old[1] + rng.gauss(0, step))
            if not (0 < cand[0] < 1 and 0 < cand[1] < 1):
                continue
            pts[v] = cand
            new = score2(pts, edges, nonedges)[0]
            if new >= cur or rng.random() < math.exp((new - cur) / T):
                cur = new
            else:
                pts[v] = old
            T = max(0.05, T * 0.999)
    return None


def tree_for(pts, edges, F, sub, eps):
    """skeleton tree inside face F crossing every non-edge in `sub` (same method as certify.build)."""
    allsegs = unary_union([LineString([pts[u], pts[v]]) for u, v in edges])
    Fs = F.buffer(-eps, join_style=2).difference(allsegs.buffer(eps, quad_segs=2))
    R = F.buffer(-eps / 2, join_style=2).difference(allsegs.buffer(eps / 2, quad_segs=2))
    if Fs.is_empty:
        return None
    stubs = []
    for u, v in sub:
        inter = LineString([pts[u], pts[v]]).intersection(Fs)
        pieces = [g for g in getattr(inter, "geoms", [inter]) if g.geom_type == "LineString" and g.length > 0]
        if not pieces:
            return None
        w = max(pieces, key=lambda g: g.length).interpolate(0.5, normalized=True)
        dx, dy = pts[v][0] - pts[u][0], pts[v][1] - pts[u][1]; L = math.hypot(dx, dy); d = eps / 4
        stubs.append(((w.x - d * dy / L, w.y + d * dx / L), (w.x + d * dy / L, w.y - d * dx / L)))
    terms = [p for p, q in stubs]
    polys = list(getattr(Fs, "geoms", [Fs]))
    corner = [tuple(c) for pl in polys for ring in [pl.exterior, *pl.interiors] for c in ring.coords[:-1]]
    nodes = list(dict.fromkeys(terms + corner))
    pairs = list(itertools.combinations(range(len(nodes)), 2))
    vis = shapely.covers(R, np.array([LineString([nodes[i], nodes[j]]) for i, j in pairs], dtype=object))
    H = nx.Graph(); H.add_nodes_from(range(len(nodes)))
    H.add_weighted_edges_from((i, j, math.dist(nodes[i], nodes[j])) for (i, j), s in zip(pairs, vis) if s)
    idx = {n: i for i, n in enumerate(nodes)}
    paths = nx.single_source_dijkstra_path(H, idx[terms[0]])
    if any(idx[t] not in paths for t in terms):
        return None
    tre = set()
    for t in terms:
        p = paths[idx[t]]; tre.update((min(a, b), max(a, b)) for a, b in zip(p, p[1:]))
    return certify.planar_tree([(nodes[a], nodes[b]) for a, b in sorted(tre)], stubs)


def certify2(g6, pts):
    G = nx.from_graph6_bytes(g6.encode()); edges = list(G.edges())
    nonedges = [(u, v) for u, v in itertools.combinations(G.nodes(), 2) if not G.has_edge(u, v)]
    c, (i, j) = score2(pts, edges, nonedges)
    if c != len(nonedges) or i == j:
        return None
    F, H = hits(pts, edges, nonedges)
    A = [ne for k, ne in enumerate(nonedges) if H[i][k]]
    B = [ne for k, ne in enumerate(nonedges) if not H[i][k]]
    for eps in (3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5):
        t1, t2 = tree_for(pts, edges, F[i], A, eps), tree_for(pts, edges, F[j], B, eps)
        if t1 and t2:
            cert = {"g6": g6, "pts": {str(k): list(v) for k, v in pts.items()}, "trees": [t1, t2]}
            if check(cert) is None:
                return cert
    return None


if __name__ == "__main__":
    g6 = sys.argv[1]; G = nx.from_graph6_bytes(g6.encode())
    for seed in range(50):
        pts = anneal2(G, seed=seed, restarts=3)
        if pts is None:
            print("seed", seed, "no drawing"); continue
        cert = certify2(g6, pts)
        print("seed", seed, "drawing found;", "certified" if cert else "certificate failed", flush=True)
        if cert:
            open(sys.argv[2], "w").write(json.dumps(cert) + "\n"); break
