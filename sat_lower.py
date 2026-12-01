"""
SAT-based lower bound test for obstacle number (after Berman et al. 2017, Lemma 5.1).

Variables: one Boolean per vertex triple a<b<c, true iff (a,b,c) is counter-clockwise.

Clauses, all of which hold for every point set in general position that carries a
1-obstacle representation of G:

 (A4) 4-point rule: if abc, acd, adb have the same orientation then bcd has it too.
 (A5) 3-term Grassmann-Pluecker identity [abc][ade] - [abd][ace] + [abe][acd] = 0,
      so the three signed terms cannot all have the same sign.
 (L)  One-obstacle lemma. Let ab, cd be distinct non-edges and S a closed side of line cd
      containing a and b. There are no two a-b paths P1, P2 of G inside S such that all
      internal vertices of P1 are left of line ab and all those of P2 are right of it.
      (Otherwise P1 u P2 is a closed curve in the drawing with segment ab inside and
      segment cd outside, and one connected obstacle cannot block both.)

(L) is added lazily: solve, look for a violated instance in the model, add its clause, repeat.
UNSAT  => G has obstacle number >= 2.
SAT    => inconclusive (the model is returned as a hint for where a drawing might be).
"""
import sys, itertools, random
from collections import deque
import networkx as nx
from pysat.solvers import Cadical153


class Enc:
    def __init__(self, G):
        self.G = G
        self.V = sorted(G.nodes())
        self.var = {t: i + 1 for i, t in enumerate(itertools.combinations(self.V, 3))}
        self.nonedges = [(u, v) for u, v in itertools.combinations(self.V, 2) if not G.has_edge(u, v)]

    def lit(self, a, b, c):
        """literal meaning: (a,b,c) is counter-clockwise."""
        t = [a, b, c]
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if t[i] > t[j])
        v = self.var[tuple(sorted(t))]
        return v if inv % 2 == 0 else -v

    def axioms(self):
        cl = set()
        L = self.lit
        for q in itertools.combinations(self.V, 4):
            for a, b, c, d in itertools.permutations(q):
                x, y, z, w = L(a, b, c), L(a, c, d), L(a, d, b), L(b, c, d)
                cl.add(frozenset((x, y, z, -w)))      # all cw  -> bcd cw
                cl.add(frozenset((-x, -y, -z, w)))    # all ccw -> bcd ccw
        for q in itertools.combinations(self.V, 5):
            for a, b, c, d, e in itertools.permutations(q):
                if not (b < c and d < e):            # other orders give the same relation
                    continue
                T = [(L(a, b, c), L(a, d, e)), (L(a, b, d), L(a, c, e)), (L(a, b, e), L(a, c, d))]
                # term signs: s1 = [abc][ade], s2 = -[abd][ace], s3 = [abe][acd]; not all equal
                for bits in itertools.product((False, True), repeat=6):
                    val = {}
                    ok = True
                    lits = [T[0][0], T[0][1], T[1][0], T[1][1], T[2][0], T[2][1]]
                    for l, bv in zip(lits, bits):
                        v, s = abs(l), (bv if l > 0 else not bv)
                        if val.setdefault(v, s) != s:
                            ok = False
                    if not ok:
                        continue
                    sg = lambda i: 1 if bits[2 * i] == bits[2 * i + 1] else -1
                    s1, s2, s3 = sg(0), -sg(1), sg(2)
                    if s1 == s2 == s3:
                        cl.add(frozenset(-l if bv else l for l, bv in zip(lits, bits)))
        return [sorted(c, key=abs) for c in cl if not any(-l in c for l in c)]

    def path(self, a, b, allowed):
        """shortest a-b path in G using internal vertices from `allowed`, or None."""
        prev = {a: None}
        dq = deque([a])
        while dq:
            u = dq.popleft()
            for w in self.G[u]:
                if w == b and u != a:
                    out = [b, u]
                    while prev[out[-1]] is not None:
                        out.append(prev[out[-1]])
                    return out[::-1]
                if w in allowed and w not in prev:
                    prev[w] = u
                    dq.append(w)
        return None

    def violations(self, ccw):
        """ccw(a,b,c)->bool. Yield clauses of type (L) violated by this orientation."""
        L = self.lit
        for (a, b) in self.nonedges:
            for (c, d) in self.nonedges:
                if (a, b) == (c, d):
                    continue
                for side in (True, False):
                    S = {v for v in self.V if v in (c, d) or ccw(c, d, v) == side}
                    if a not in S or b not in S:
                        continue
                    left = {v for v in S if v not in (a, b) and ccw(a, b, v)}
                    right = S - left - {a, b}
                    P1 = self.path(a, b, left)
                    if P1 is None:
                        continue
                    P2 = self.path(a, b, right)
                    if P2 is None:
                        continue
                    facts = [L(a, b, v) for v in P1[1:-1]] + [-L(a, b, v) for v in P2[1:-1]]
                    for v in set(P1) | set(P2):
                        if v not in (c, d):
                            facts.append(L(c, d, v) if side else -L(c, d, v))
                    self.last_reason = {"ab": [a, b], "cd": [c, d], "side": side, "P1": P1, "P2": P2}
                    yield sorted({-f for f in facts}, key=abs)


def ccw_from_points(pts):
    def ccw(a, b, c):
        (ax, ay), (bx, by), (cx, cy) = pts[a], pts[b], pts[c]
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0
    return ccw


def decide(G, verbose=True, dump=None):
    """Return ('UNSAT', clauses) or ('SAT', model-as-dict)."""
    E = Enc(G)
    clauses = E.axioms()
    nax = len(clauses)
    reasons = []          # one justification per lemma clause, in order
    S = Cadical153(bootstrap_with=clauses)
    rounds = 0
    while True:
        if not S.solve():
            if verbose:
                print(f"  UNSAT after {rounds} rounds; {nax} axiom + {len(clauses) - nax} lemma clauses")
            if dump:
                with open(dump, "w") as f:
                    f.write(f"p cnf {len(E.var)} {len(clauses)}\n")
                    for c in clauses:
                        f.write(" ".join(map(str, c)) + " 0\n")
                import json
                json.dump({"n": len(E.V), "edges": sorted(map(sorted, G.edges())), "axiom_clauses": nax,
                           "lemma_reasons": reasons}, open(dump + ".reasons.json", "w"))
            return "UNSAT", clauses
        m = set(S.get_model())
        ccw = lambda a, b, c: E.lit(a, b, c) in m
        new = {}
        for c in E.violations(ccw):
            new.setdefault(tuple(c), E.last_reason)
        if not new:
            if verbose:
                print(f"  SAT after {rounds} rounds; {len(clauses) - nax} lemma clauses")
            return "SAT", {t: (v in m) for t, v in E.var.items()}
        for c in new:
            S.add_clause(list(c)); clauses.append(list(c)); reasons.append(new[c])
        rounds += 1
        if verbose and rounds % 200 == 0:
            print(f"  round {rounds}, lemma clauses {len(clauses) - nax}", flush=True)


def gyro_bipyramid(n):
    """X_n of Berman et al.: two n-wheels joined by an alternating 2n-cycle (X_5 = icosahedron)."""
    G = nx.Graph()
    for i in range(n):
        G.add_edge("h", ("t", i)); G.add_edge("g", ("b", i))
        G.add_edge(("t", i), ("t", (i + 1) % n)); G.add_edge(("b", i), ("b", (i + 1) % n))
        G.add_edge(("t", i), ("b", i)); G.add_edge(("b", i), ("t", (i + 1) % n))
    return nx.convert_node_labels_to_integers(G)


if __name__ == "__main__":
    for g6 in sys.argv[1:]:
        G = nx.from_graph6_bytes(g6.encode())
        print(g6, flush=True)
        name = "".join(ch if ch.isalnum() else "_" for ch in g6)
        print("  ->", decide(G, dump=f"proof/{name}.cnf")[0], flush=True)
