# The one-obstacle lemma

This is the only piece of human mathematics that the lower bound rests on. It is a
restatement of Lemma 5.1 of Berman, Chappell, Faudree, Gimbel, Hartman and Williams,
*Graphs with obstacle number greater than one* (JGAA 2017), with the proof written out in
full. The published proof asserts without argument that the two segments lie in different
components; steps 4 and 5 below supply that argument.

## Definitions

A **1-obstacle representation** of a graph G consists of

* an injective placement of the vertices of G as points of the plane, no three collinear, and
* a connected set O (the obstacle) in the plane,

such that, writing D for the union of all vertex points and all closed segments uv with
uv an edge of G:

* (R1) O is disjoint from D, and
* (R2) for every non-edge uv (u ≠ v, not adjacent) the segment uv meets O.

We identify a vertex with its point. For distinct points p, q, "left of line pq" means the
open half-plane of points r with det(q − p, r − p) > 0, and "right" the other open
half-plane.

## Statement

**Lemma.** Let G have a 1-obstacle representation. Let ab and cd be non-edges of G with
{a, b} ≠ {c, d}, and let S be one of the two closed half-planes bounded by line cd. Then
there do **not** exist two a–b paths P1, P2 in G such that

1. every vertex of P1 and of P2 lies in S,
2. every internal vertex of P1 is left of line ab, and
3. every internal vertex of P2 is right of line ab.

(The pairs {a, b} and {c, d} may share one vertex. Internal vertices may be c or d.)

## Proof

Suppose such P1, P2 exist. Since ab is a non-edge, each path has at least one internal
vertex. Let C be the union of the closed edge segments of P1 and P2.

**Step 1. O lies in one component of the complement of C.**
C ⊆ D, so O ∩ C = ∅ by (R1). O is connected, so it is contained in a single connected
component of ℝ² ∖ C.

**Step 2. O contains a point m of the open segment ab and a point m′ of the open segment cd.**
By (R2) the segment ab meets O, and by (R1) the points a, b ∈ D are not in O. So O meets
the open segment. The same holds for cd.

**Step 3. C meets line ab only in a and b, and meets line cd at most in c and d.**
No three vertices are collinear, so the only vertices on line ab are a and b, and the only
vertices on line cd are c and d. A closed segment uv with u ≠ v meets a line in a single
point, or is contained in it, or misses it.
* An edge of P1 or P2 has at most one endpoint in {a, b}, because ab is not an edge. Its
  other endpoint is an internal vertex, strictly on one side of line ab. If both endpoints
  are internal vertices they are strictly on the same side (both in P1 or both in P2).
  Hence the edge meets line ab only possibly at an endpoint equal to a or b.
* By (1) both endpoints of every edge of C lie in S. The edge is not cd, so at most one
  endpoint is on line cd, and the other is in the interior of S. Hence the edge lies in S
  and meets line cd only possibly at an endpoint equal to c or d.

In particular m ∉ C and m′ ∉ C, and C ⊆ S.

**Step 4. m′ lies in the unbounded component of ℝ² ∖ C.**
Let ρ be the closed ray from m′ perpendicular to line cd, pointing away from S. Every
point of ρ other than m′ is outside S, hence not in C; and m′ ∉ C by step 3. So ρ is an
unbounded connected subset of ℝ² ∖ C containing m′.

**Step 5. m lies in a bounded component of ℝ² ∖ C.**
Let γ be the closed polygonal curve that traverses P1 from a to b and then P2 from b back
to a. Its image is C, and m ∉ C. We compute the winding number of γ around m.

Choose coordinates with m at the origin, a = (−s, 0) and b = (t, 0) with s, t > 0. Then
"left of line ab" is the open upper half-plane y > 0.
* By step 3 and (2), every point of P1 other than a and b has y > 0. So on P1 the angle
  θ = arg(x, y) can be chosen continuously with values in [0, π]. It equals π at a and 0
  at b. The change of angle along P1 is −π.
* By step 3 and (3), every point of P2 other than a and b has y < 0. Traversing P2 from b
  to a, the angle can be chosen continuously in [−π, 0]. It equals 0 at b and −π at a.
  The change of angle is again −π.

The total change of angle around γ is −2π, so the winding number of γ around m is −1.
The winding number of a closed curve is constant on each component of the complement of
its image and is 0 on the unbounded component. Hence m is not in the unbounded component.

**Step 6. Contradiction.**
By step 2, m and m′ are both in O. By steps 4 and 5 they lie in different components of
ℝ² ∖ C. This contradicts step 1. ∎

## Remarks

* The paths are not assumed to be non-crossing. In an obstacle representation edges of G
  may cross, so C need not be a simple closed curve; this is why step 5 uses the winding
  number and not the Jordan curve theorem.
* The proof uses only that O is connected and disjoint from the vertices and edges. It
  makes no assumption on the shape of O, and it covers both an obstacle in the outer face
  and one in a bounded face.
* **How the lemma enters the computation.** For points in general position, write
  χ(p, q, r) for the orientation of the triple. Hypothesis (2) says χ(a, b, v) is
  counter-clockwise for each internal vertex v of P1; (3) says it is clockwise for each
  internal vertex of P2; (1) says χ(c, d, v) has one fixed value for every vertex v of
  P1 ∪ P2 other than c and d. The lemma therefore forbids one conjunction of orientation
  values, which is one clause. `check_cnf.py` checks that every lemma clause in the CNF
  has exactly this form, for explicit paths of G.
