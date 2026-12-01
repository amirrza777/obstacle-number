"""Turn heuristic placements (run.py output) into explicit certificates for verify.py.
usage: certify.py FOUND.jsonl CERTS.jsonl FAILED.g6"""
import sys, json, itertools, math
from multiprocessing import Pool
import numpy as np, networkx as nx, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from fractions import Fraction as Fr
from verify import orient, on_seg, intersects
from obstacle import faces, score
from verify import check


def planar_tree(path_segs, stubs):
    """Exactly planarize the segments (split at all mutual intersections) and return a
    spanning tree of the resulting plane graph that keeps every stub piece if possible."""
    F2 = lambda p: (Fr(p[0]), Fr(p[1]))
    segs = [(F2(a), F2(b), 1) for a, b in path_segs] + [(F2(a), F2(b), 0) for a, b in stubs]
    H = nx.Graph()
    for i, (a, b, w) in enumerate(segs):
        cuts = {a, b}
        for j, (c, d, _) in enumerate(segs):
            if i == j or not intersects(a, b, c, d):
                continue
            if orient(a, b, c) == 0 and orient(a, b, d) == 0:   # collinear overlap
                cuts.update(x for x in (c, d) if on_seg(a, b, x))
            else:                                               # single crossing point
                r = (b[0] - a[0], b[1] - a[1]); s = (d[0] - c[0], d[1] - c[1])
                den = r[0] * s[1] - r[1] * s[0]
                t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
                cuts.add((a[0] + t * r[0], a[1] + t * r[1]))
        order = sorted(cuts, key=lambda x: (x[0] - a[0]) ** 2 + (x[1] - a[1]) ** 2)
        for x, y in zip(order, order[1:]):
            if not H.has_edge(x, y) or H[x][y]["w"] > w:
                H.add_edge(x, y, w=w)
    S = lambda x: [str(x[0]), str(x[1])]
    return [[S(x), S(y)] for x, y in nx.minimum_spanning_tree(H, weight="w").edges()]


def build(g6, pts):
    G = nx.from_graph6_bytes(g6.encode())
    edges = list(G.edges())
    nonedges = [(u, v) for u, v in itertools.combinations(G.nodes(), 2) if not G.has_edge(u, v)]
    if not nonedges:
        return []
    best, bi = score(pts, edges, nonedges)
    if best != len(nonedges):
        return None
    F = faces(pts, edges)[bi]
    allsegs = unary_union([LineString([pts[u], pts[v]]) for u, v in edges]) if edges else Point(50, 50)
    for eps in (3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 1e-6, 1e-7):
        Fs = F.buffer(-eps, join_style=2).difference(allsegs.buffer(eps, quad_segs=2))
        R = F.buffer(-eps / 2, join_style=2).difference(allsegs.buffer(eps / 2, quad_segs=2))
        if Fs.is_empty:
            continue
        nodes, stubs, ok = [], [], True
        for u, v in nonedges:
            inter = LineString([pts[u], pts[v]]).intersection(Fs)
            pieces = [g for g in getattr(inter, "geoms", [inter]) if g.geom_type == "LineString" and g.length > 0]
            if not pieces:
                ok = False; break
            w = max(pieces, key=lambda g: g.length).interpolate(0.5, normalized=True)
            dx, dy = pts[v][0] - pts[u][0], pts[v][1] - pts[u][1]
            L = math.hypot(dx, dy); nx_, ny_ = -dy / L, dx / L
            d = eps / 4
            p, q = (w.x + d * nx_, w.y + d * ny_), (w.x - d * nx_, w.y - d * ny_)
            stubs.append((p, q))
        if not ok:
            continue
        terms = [p for p, q in stubs]
        polys = list(getattr(Fs, "geoms", [Fs]))
        corner = [c for pl in polys for ring in [pl.exterior, *pl.interiors] for c in ring.coords[:-1]]
        nodes = list(dict.fromkeys(terms + [tuple(c) for c in corner]))
        pairs = list(itertools.combinations(range(len(nodes)), 2))
        lines = np.array([LineString([nodes[i], nodes[j]]) for i, j in pairs], dtype=object)
        vis = shapely.covers(R, lines)
        H = nx.Graph(); H.add_nodes_from(range(len(nodes)))
        for (i, j), s in zip(pairs, vis):
            if s:
                H.add_edge(i, j, w=math.dist(nodes[i], nodes[j]))
        idx = {n: i for i, n in enumerate(nodes)}
        src = idx[terms[0]]
        try:
            paths = nx.single_source_dijkstra_path(H, src, weight="w")
        except Exception:
            continue
        if any(idx[t] not in paths for t in terms):
            continue
        tre = set()
        for t in terms:
            pth = paths[idx[t]]
            tre.update((min(a, b), max(a, b)) for a, b in zip(pth, pth[1:]))
        tree = planar_tree([(nodes[a], nodes[b]) for a, b in sorted(tre)], stubs)
        cert = {"g6": g6, "pts": {str(k): list(v) for k, v in pts.items()}, "tree": tree}
        if check(cert) is None:
            return tree
    return None


def work(line):
    rec = json.loads(line)
    pts = {int(k): tuple(v) for k, v in rec["pts"].items()}
    try:
        tree = build(rec["g6"], pts)
    except Exception as e:
        tree = None
    return rec, tree


if __name__ == "__main__":
    lines = [l for l in open(sys.argv[1]) if l.strip()]
    out, fail = open(sys.argv[2], "w"), open(sys.argv[3], "w")
    nok = nbad = 0
    with Pool() as p:
        for rec, tree in p.imap_unordered(work, lines, chunksize=8):
            if tree is None:
                nbad += 1; fail.write(rec["g6"] + "\n")
            else:
                nok += 1; rec["tree"] = tree; out.write(json.dumps(rec) + "\n")
    print(f"certified={nok} failed={nbad}")
