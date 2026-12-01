# The smallest planar graph with obstacle number 2 has nine vertices

**Draft, not yet reviewed by a mathematician.** By amirrza777, with computational and
drafting assistance from Claude (Anthropic).

## Summary

Berman, Chappell, Faudree, Gimbel, Hartman and Williams (*Graphs with obstacle number
greater than one*, JGAA 21 (2017); arXiv:1606.03782) ask as Question 6.1:

> What is the minimum order of a planar graph with obstacle number 2?

They show the answer is at most 10 (the gyroelongated 4-bipyramid X4). Chaplick, Lipp, Park
and Wolff (*Obstructing visibilities with one obstacle*, GD 2016; arXiv:1607.00278) show
every graph of order at most 7 has obstacle number at most 1.

**Claim.** The answer is 9.

1. Every planar graph of order 8 has obstacle number at most 1.
2. There is a planar graph of order 9 with obstacle number exactly 2.

## The graph

Call it H9. It has 9 vertices and 21 edges, so it is a triangulation of the sphere. It is
4-connected, has degree sequence (4, 4, 4, 4, 5, 5, 5, 5, 6) and automorphism group of
order 4. Its graph6 string is `HEher^{`.

Description: take a wheel with hub 8 and rim cycle 0–3–1–5–2–4–0. Add two adjacent
vertices 6 and 7. Join 6 to the rim vertices 4, 0, 3, 1 and join 7 to the rim vertices
1, 5, 2, 4.

Edge list:
`03 04 06 08 13 15 16 17 18 24 25 27 28 36 38 46 47 48 57 58 67`

## Evidence for part 1 (order 8 needs only one obstacle)

* All 6,966 planar graphs of order 8 (5,974 connected, 992 disconnected) were generated
  with nauty (`geng | planarg`). The counts agree with OEIS A005470 and A003094.
* For each graph a 1-obstacle representation was found by simulated annealing.
* Each representation is stored as an explicit certificate: vertex coordinates and a tree
  of segments T. `verify.py` checks in exact rational arithmetic that no three vertices are
  collinear, that T is an embedded tree, that T is disjoint from every edge and vertex, and
  that T meets every non-edge. A thin neighbourhood of T is then a single polygonal
  obstacle. All 6,966 certificates pass.

The same was done for order 9: of the 79,853 planar graphs, 79,851 have verified
1-obstacle certificates. The two exceptions are H9 and the graph `HEhutxm` discussed below.

## Evidence for part 2 (H9 has obstacle number 2)

**Upper bound.** `proof/H9.2obstacles.jsonl` is a 2-obstacle certificate for H9,
checked by the same exact verifier.

**Lower bound.** This follows the method of Berman et al., Section 5.

* *Lemma* (`LEMMA.md`; the argument underlying their Lemma 5.1). In a 1-obstacle
  representation, for non-edges ab ≠ cd and a closed side S of line cd, there are no two
  a–b paths inside S, one with all internal vertices left of line ab and the other with
  all internal vertices right of it. `LEMMA.md` gives a complete proof using a winding
  number, and a proof that assuming general position loses no generality.
* *Encoding.* One Boolean variable per vertex triple gives its orientation (84 variables).
  Clauses: the 4-point and 5-point (Grassmann–Plücker) orientation axioms, and one clause
  per instance of the lemma, added lazily. The final formula has 11,691 clauses.
* *Result.* The formula is unsatisfiable. CaDiCaL produced a DRAT proof, which `drat-trim`
  verified (`s VERIFIED`). Glucose and MiniSat agree.
* *Clause audit.* `check_cnf.py`, which shares no code with the generator, confirms that
  each of the 11,691 clauses is an instance of an axiom or of the lemma, with explicit
  paths (252 four-point, 10,080 five-point, 1,359 lemma clauses).

**Validation of the method.**
* It reproduces the known results: unsatisfiable for X4, for the icosahedron, and for the
  8-vertex non-planar graph B8 of Chaplick et al.
* Run on all 79,853 planar graphs of order 9, it is unsatisfiable for H9 only. In
  particular it raises no false alarm on any of the 79,851 graphs with verified drawings.

## What is not established

* **Independent review.** The lemma proof and the code have been checked only by the author
  and by AI review. No mathematician has reviewed them.
* **Novelty.** A literature search found no prior answer, but it was not exhaustive.
* **The second graph.** `HEhutxm` (the triaugmented triangular prism: 9 vertices, 21 edges,
  degrees 4,4,4,5,5,5,5,5,5) passes the SAT test, so the method does not show it needs two
  obstacles. No 1-obstacle representation was found in 400 long annealing runs. Its
  obstacle number is undetermined. This does not affect the claim.
* **Completeness of the graph list** rests on nauty.

## Files

| Path | Content |
|---|---|
| `data/planar_all_8.g6`, `data/planar_all_9.g6` | all planar graphs of order 8 and 9 (graph6) |
| `drawings/planar8.jsonl`, `drawings/planar9.jsonl` | vertex coordinates of a 1-obstacle representation for each graph (6,966 and 79,851) |
| `certify.py` | builds the explicit obstacle skeleton for each drawing |
| `verify.py` | exact-arithmetic verifier for certificates |
| `proof/H9.2obstacles.jsonl` | 2-obstacle certificate for H9 |
| `proof/HEher__.cnf`, `.reasons.json`, `.drat` | SAT instance, justification of each lemma clause, DRAT proof |
| `sat_lower.py`, `check_cnf.py` | SAT instance generator and independent clause auditor |
| `LEMMA.md` | proof of the one-obstacle lemma |
| `obstacle.py`, `run.py`, `deep.py`, `two.py` | the heuristic searches |
| `test_sat.py`, `crosscheck.py` | validation of the SAT method |

## Reproducing

```
pip install networkx shapely numpy sympy python-sat
mkdir certs

# order 8: build certificates from the drawings, then verify them exactly
python certify.py drawings/planar8.jsonl certs/planar8.jsonl certs/fail8.g6
python verify.py certs/planar8.jsonl                 # expects verified=6966 failed=0

# order 9 (several hours)
python certify.py drawings/planar9.jsonl certs/planar9.jsonl certs/fail9.g6
python verify.py certs/planar9.jsonl                 # expects verified=79851 failed=0

# H9: two obstacles suffice
python verify.py proof/H9.2obstacles.jsonl

# H9: one obstacle is impossible
python check_cnf.py proof/HEher__.cnf                # audits every clause
drat-trim proof/HEher__.cnf proof/HEher__.drat       # expects "s VERIFIED"
python sat_lower.py 'HEher^{'                        # regenerates the instance
cadical proof/HEher__.cnf proof/HEher__.drat         # exit code 20 = unsatisfiable

# validation
python test_sat.py
python crosscheck.py data/planar_all_9.g6            # expects UNSAT=1 (several hours)
```

The graph lists were produced with nauty: `geng 9 -q | planarg -q`.
