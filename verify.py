"""Exact, independent verifier for 1-obstacle certificates. Uses only rational arithmetic.

A certificate is a JSON line: {"g6": ..., "pts": {vertex: [x, y]}, "tree": [[[x1,y1],[x2,y2]], ...]}
(coordinates are floats, read as the exact rationals they denote, or "p/q" strings).

It is accepted iff
  1. no two vertices coincide and no three are collinear (general position);
  2. the tree segments form a geometrically embedded tree T: connected, acyclic, and two
     segments meet only in a common endpoint;
  3. T is disjoint from every edge segment of the drawing and from every vertex;
  4. T meets every non-edge segment.
Then a sufficiently thin polygonal neighbourhood of T is a single simple-polygon obstacle
representing the graph, so its obstacle number is <= 1.
A certificate may instead carry "trees": a list of k pairwise disjoint such trees (conditions
2 and 3 for each, condition 4 for their union), which shows obstacle number <= k.

usage: verify.py CERTS.jsonl [more.jsonl ...]
"""
import sys, json, itertools
from fractions import Fraction as Fr
import networkx as nx


def orient(a, b, c):
    v = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    return (v > 0) - (v < 0)

def on_seg(a, b, p):
    """p on closed segment ab (exact)."""
    return (orient(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

def intersects(a, b, c, d):
    """closed segments ab and cd share a point (exact)."""
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if o1 != o2 and o3 != o4:
        return True
    return on_seg(a, b, c) or on_seg(a, b, d) or on_seg(c, d, a) or on_seg(c, d, b)

def P(xy):
    # coordinates are floats (read as the exact rational they denote) or "p/q" strings
    return (Fr(xy[0]), Fr(xy[1]))


def check_tree(G, pts, V, tree):
    """conditions 2 and 3 for one obstacle skeleton."""
    if not tree or any(a == b for a, b in tree):
        return "bad tree segment"
    # 2. embedded tree
    T = nx.Graph(); T.add_edges_from(tree)
    if T.number_of_edges() != len(tree) or not nx.is_tree(T):
        return "tree segments do not form a tree"
    for (a, b), (c, d) in itertools.combinations(tree, 2):
        shared = {a, b} & {c, d}
        if not shared:
            if intersects(a, b, c, d):
                return "tree segments cross"
        else:
            (s,) = shared
            x = b if a == s else a
            y = d if c == s else c
            if on_seg(s, x, y) or on_seg(s, y, x):
                return "tree segments overlap"
    # 3. avoids edges and vertices
    for u, v in G.edges():
        for a, b in tree:
            if intersects(pts[u], pts[v], a, b):
                return f"tree meets edge {u}-{v}"
    for v in V:
        for a, b in tree:
            if on_seg(a, b, pts[v]):
                return f"tree meets vertex {v}"
    return None


def check(cert):
    G = nx.from_graph6_bytes(cert["g6"].encode())
    pts = {int(k): P(v) for k, v in cert["pts"].items()}
    if set(pts) != set(G.nodes()):
        return "vertex set mismatch"
    V = sorted(pts)
    if len(set(pts.values())) != len(V):
        return "coincident vertices"
    for a, b, c in itertools.combinations(V, 3):
        if orient(pts[a], pts[b], pts[c]) == 0:
            return "three collinear vertices"
    # one obstacle: cert["tree"]; several obstacles: cert["trees"] (a list of trees)
    trees = [[(P(s[0]), P(s[1])) for s in t] for t in (cert["trees"] if "trees" in cert else [cert["tree"]])]
    for tree in trees:
        err = check_tree(G, pts, V, tree)
        if err:
            return err
    for t1, t2 in itertools.combinations(trees, 2):      # distinct obstacles are disjoint
        if any(intersects(a, b, c, d) for a, b in t1 for c, d in t2):
            return "two trees meet"
    tree = [s for t in trees for s in t]
    # 4. blocks all non-edges
    for u, v in itertools.combinations(V, 2):
        if not G.has_edge(u, v):
            if not any(intersects(pts[u], pts[v], a, b) for a, b in tree):
                return f"non-edge {u}-{v} not blocked"
    return None


if __name__ == "__main__":
    ok = bad = 0
    seen = set()
    for fn in sys.argv[1:]:
        for line in open(fn):
            cert = json.loads(line)
            err = check(cert)
            if err:
                bad += 1; print("FAIL", cert["g6"], err)
            else:
                ok += 1; seen.add(cert["g6"])
    print(f"verified={ok} failed={bad} distinct_graphs={len(seen)}")
