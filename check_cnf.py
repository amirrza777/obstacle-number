"""
Independent justification checker for the impossibility proof.

Reads a CNF file and its .reasons.json and confirms that EVERY clause is a correct instance
of one of three facts about n points in general position carrying a 1-obstacle
representation of the graph G. It shares no code with the generator (sat_lower.py).

Meaning of variables: triples {i<j<k} of vertices 0..n-1 are numbered 1,2,3,... in
lexicographic order; variable true  <=>  the points i, j, k are in counter-clockwise order.

 (A4) Among 4 points, if (a,b,c), (a,c,d), (a,d,b) all have the same orientation then
      (b,c,d) has that orientation too.          [a is then inside triangle bcd]
 (A5) [abc][ade] - [abd][ace] + [abe][acd] = 0 for 3x3 determinants of homogeneous
      coordinates (checked symbolically below), so these three signed products cannot all
      have the same sign.
 (L)  One-obstacle lemma: for distinct non-edges ab, cd and a side s of line cd, there are no
      two a-b paths P1, P2 in G whose vertices all lie on side s of line cd (or are c or d),
      with all internal vertices of P1 left of line ab and all those of P2 right of it.

usage: check_cnf.py FILE.cnf     (expects FILE.cnf.reasons.json next to it)
"""
import sys, json, itertools


def gp_identity_holds():
    import sympy as sp
    P = {k: sp.symbols(f"x{k} y{k}") for k in "abcde"}
    det = lambda p, q, r: sp.Matrix([[1, *P[p]], [1, *P[q]], [1, *P[r]]]).det()
    return sp.expand(det("a","b","c")*det("a","d","e") - det("a","b","d")*det("a","c","e") + det("a","b","e")*det("a","c","d")) == 0


def main(fn):
    info = json.load(open(fn + ".reasons.json"))
    n = info["n"]
    adj = {frozenset(e) for e in info["edges"]}
    index = {t: i + 1 for i, t in enumerate(itertools.combinations(range(n), 3))}
    triple = {i: t for t, i in index.items()}

    def ccw(p, q, r):
        """literal asserting that p, q, r are counter-clockwise."""
        s = tuple(sorted((p, q, r)))
        even = (p, q, r) in (s, (s[1], s[2], s[0]), (s[2], s[0], s[1]))
        return index[s] if even else -index[s]

    # DIMACS: comment lines start with "c", one "p cnf VARS CLAUSES" line, then literals
    # separated by any whitespace (including newlines); each clause ends with 0.
    clauses, cur, nc = [], [], None
    for line in open(fn):
        if line.startswith("c"):
            continue
        if line.startswith("p"):
            assert nc is None and not clauses and not cur, "misplaced problem line"
            _, fmt, nv, nc = line.split()
            assert fmt == "cnf" and int(nv) == len(index), "variable count"
            continue
        for tok in line.split():
            lit = int(tok)
            if lit == 0:
                clauses.append(frozenset(cur)); cur = []
            else:
                assert abs(lit) in triple, "literal out of range"
                cur.append(lit)
    assert nc is not None, "no problem line"
    assert not cur, "last clause not terminated by 0"
    assert len(clauses) == int(nc), "clause count"

    assert gp_identity_holds(), "Grassmann-Pluecker identity failed symbolic check"

    def is_A4(cl, pts):
        for a, b, c, d in itertools.permutations(pts):
            pre = [ccw(a, b, c), ccw(a, c, d), ccw(a, d, b)]
            for s in (1, -1):   # s=1: all three ccw -> bcd ccw ; s=-1: mirror image
                if cl == frozenset([-s * l for l in pre] + [s * ccw(b, c, d)]):
                    return True
        return False

    def is_A5(cl, pts):
        # the clause forbids exactly one assignment of its variables; that assignment must
        # make the three signed products of the identity all have the same sign.
        forb = {abs(l): (l < 0) for l in cl}       # value each variable takes when clause is false
        def sgn(p, q, r):
            l = ccw(p, q, r)
            if abs(l) not in forb:
                return None
            return 1 if forb[abs(l)] == (l > 0) else -1
        for a in pts:
            rest = [p for p in pts if p != a]
            for b, c, d, e in itertools.permutations(rest):
                v = [sgn(a,b,c), sgn(a,d,e), sgn(a,b,d), sgn(a,c,e), sgn(a,b,e), sgn(a,c,d)]
                if None in v:
                    continue
                t1, t2, t3 = v[0]*v[1], -v[2]*v[3], v[4]*v[5]
                if t1 == t2 == t3:
                    return True
        return False

    def is_L(cl, R):
        (a, b), (c, d), side, P1, P2 = R["ab"], R["cd"], R["side"], R["P1"], R["P2"]
        if a == b or c == d or {a, b} == {c, d}:
            return False
        if frozenset((a, b)) in adj or frozenset((c, d)) in adj:
            return False                                    # both must be non-edges
        for P in (P1, P2):
            if len(P) < 3 or P[0] != a or P[-1] != b or len(set(P)) != len(P):
                return False
            if any(frozenset(e) not in adj for e in zip(P, P[1:])):
                return False                                # must be a path of G
        hyp = set()
        hyp.update(ccw(a, b, v) for v in P1[1:-1])          # P1 strictly left of ab
        hyp.update(-ccw(a, b, v) for v in P2[1:-1])         # P2 strictly right of ab
        for v in set(P1) | set(P2):
            if v not in (c, d):
                hyp.add(ccw(c, d, v) if side else -ccw(c, d, v))   # all on one side of cd
        # the lemma says: not all of hyp. The clause must say no more than that.
        return {-l for l in cl} >= hyp

    nA4 = nA5 = nL = 0
    reasons = iter(info["lemma_reasons"])
    for k, cl in enumerate(clauses):
        if k < info["axiom_clauses"]:
            pts = sorted({p for l in cl for p in triple[abs(l)]})
            if len(pts) == 4 and is_A4(cl, pts):
                nA4 += 1
            elif len(pts) == 5 and is_A5(cl, pts):
                nA5 += 1
            else:
                print("UNJUSTIFIED axiom clause", k, sorted(cl)); return 1
        else:
            if is_L(cl, next(reasons)):
                nL += 1
            else:
                print("UNJUSTIFIED lemma clause", k, sorted(cl)); return 1
    print(f"all {len(clauses)} clauses justified: {nA4} four-point, {nA5} five-point, {nL} one-obstacle-lemma")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
