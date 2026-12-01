import json, random, itertools, time
import networkx as nx
from sat_lower import Enc, decide, ccw_from_points, gyro_bipyramid

# 1. axiom clauses hold for random point sets
rng = random.Random(0)
E = Enc(nx.complete_graph(8)); ax = E.axioms(); print("axiom clauses n=8:", len(ax))
for _ in range(300):
    pts = {v: (rng.random(), rng.random()) for v in E.V}
    ccw = ccw_from_points(pts)
    val = lambda l: ccw(*[t for t, v in E.var.items() if v == abs(l)][0]) == (l > 0)
    tv = {v: ccw(*t) for t, v in E.var.items()}
    assert all(any(tv[abs(l)] == (l > 0) for l in c) for c in ax), "axiom violated by real points!"
print("1. axioms hold on 300 random point sets")

# 2. verified drawings must never violate the lemma
n = bad = 0
for fn in ("results/n9.certs.r0.jsonl", "results/n8.certificates.jsonl", "results/n9.certs.r1.jsonl", "results/disc.certs.r1.jsonl"):
    for i, line in enumerate(open(fn)):
        if i >= 1500: break
        r = json.loads(line); G = nx.from_graph6_bytes(r["g6"].encode())
        pts = {int(k): tuple(v) for k, v in r["pts"].items()}
        n += 1
        if next(Enc(G).violations(ccw_from_points(pts)), None) is not None:
            bad += 1; print("LEMMA VIOLATED BY VERIFIED DRAWING", r["g6"])
print(f"2. lemma checked on {n} verified drawings, violations: {bad}")

# 3. known answers
for name, G, expect in [("X3 (obs 1)", gyro_bipyramid(3), "SAT"), ("octahedron (obs 1)", nx.octahedral_graph(), "SAT"),
                        ("X4, 10 vertices (obs 2)", gyro_bipyramid(4), "UNSAT"), ("icosahedron (obs 2)", nx.icosahedral_graph(), "UNSAT")]:
    t = time.time(); print(name, flush=True); r = decide(G)[0]
    print(f"   -> {r} (expected {expect}) {time.time()-t:.0f}s", flush=True)
assert nx.is_isomorphic(gyro_bipyramid(5), nx.icosahedral_graph())
