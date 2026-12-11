# The one-obstacle lemma

This is the only piece of human mathematics that the lower bound rests on. It is the
argument underlying Lemma 5.1 of Berman, Chappell, Faudree, Gimbel, Hartman and Williams,
*Graphs with obstacle number greater than one* (JGAA 2017; arXiv:1606.03782), stated in
contrapositive form and with the proof written out in full. Their lemma is phrased
positively: for each pair of non-edges ab, cd there is a closed half-plane of line ab
containing an internal vertex of every "key path". The arXiv version of their proof places
the open segments ab and cd in different components without giving a reason; steps 4 and 5
below supply one. (Result numbers here refer to the arXiv version and have not been checked
against the journal PDF.)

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
* An edge of P1 or P2 has at most one endpoint in {a, b}, because ab is not an edge.
  - If it has exactly one endpoint in {a, b}, the other endpoint is an internal vertex,
    strictly on one side of line ab, so the edge meets the line only at that one endpoint.
  - If both endpoints are internal vertices, they belong to the same path and so are
    strictly on the same side of line ab, and the edge misses the line.
* By (1) both endpoints of every edge of C lie in S. The edge is not cd, so at most one
  endpoint is on line cd, and the other is in the interior of S. Hence the edge lies in S
  and meets line cd only possibly at an endpoint equal to c or d.

In particular m ∉ C and m′ ∉ C, and C ⊆ S.

**Step 4. m′ lies in the unbounded component of ℝ² ∖ C.**
Let ρ be the closed ray from m′ perpendicular to line cd, pointing away from S. Every
point of ρ other than m′ is outside S, hence not in C; and m′ ∉ C by step 3. So ρ is an
unbounded connected subset of ℝ² ∖ C containing m′. Since C is compact (a finite union of
closed segments), ℝ² ∖ C has exactly one unbounded component, and it contains ρ.

**Step 5. m lies in a bounded component of ℝ² ∖ C.**
Let γ be the closed polygonal curve that traverses P1 from a to b and then P2 from b back
to a. Its image is C, and m ∉ C. We compute the winding number of γ around m.

Apply a translation and a rotation so that m is the origin, a = (−s, 0) and b = (t, 0)
with s, t > 0. These maps preserve the sign of det, so "left of line ab" becomes the open
upper half-plane y > 0. The curve γ avoids the origin because m ∉ C. The function arg is
continuous on the closed upper half-plane minus the origin with values in [0, π], and on
the closed lower half-plane minus the origin with values in [−π, 0].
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

* The hypothesis {a, b} ≠ {c, d} is not needed for the lemma to be true: if the pairs
  coincide, S is bounded by line ab, and (2), (3) put internal vertices strictly on both
  sides of it, so (1) fails. It is kept because the computation only uses distinct pairs.
* The paths are not assumed to be non-crossing. In an obstacle representation edges of G
  may cross, so C need not be a simple closed curve; this is why step 5 uses the winding
  number and not the Jordan curve theorem.
* The proof uses three properties of O and no others: O is connected, O is disjoint from
  the vertices and edges (R1), and O meets both non-edges ab and cd (R2, used in step 2).
  It makes no assumption on the shape of O, and it covers both an obstacle in the outer
  face and one in a bounded face. (R2) cannot be dropped: with a = (0,0), b = (1,0),
  c = (2,1), d = (2,−1) and the paths a–c–b, a–d–b, the one-point set O = {(1/2, 0)} is
  connected, avoids the drawing and meets ab, but misses cd.
* **How the lemma enters the computation.** For points in general position, write
  χ(p, q, r) for the orientation of the triple. Hypothesis (2) says χ(a, b, v) is
  counter-clockwise for each internal vertex v of P1; (3) says it is clockwise for each
  internal vertex of P2; (1) says χ(c, d, v) has one fixed value for every vertex v of
  P1 ∪ P2 other than c and d. The lemma therefore forbids one conjunction of orientation
  values, which is one clause. `check_cnf.py` checks that every lemma clause in the CNF
  has exactly this form, for explicit paths of G.

## General position is no loss of generality

The lemma assumes no three vertices are collinear. Berman et al. make the same assumption
(their Observation 1.3). For completeness, here is why it costs nothing.

**Proposition.** Suppose G has a representation as above but with collinear triples
allowed: distinct vertex points, a connected set O disjoint from D, meeting the segment of
every non-edge. Then G has a 1-obstacle representation with no three vertices collinear,
in which the obstacle is a compact connected set (a finite union of segments).

**Proof.** D is closed. Let F be the connected component of the open set ℝ² ∖ D that
contains O. F is open and path-connected.

For each non-edge uv, the segment uv meets O ⊆ F at a point other than u, v (which are in
D). As F is open, we may pick a point w of the open segment uv with a small disc around w
inside F, and inside that disc a short closed segment σ(uv) through w that is not parallel
to uv and has w in its relative interior. So σ(uv) crosses uv transversally, at a point
interior to both segments.

Since F is open and path-connected, the finitely many segments σ(uv) can be joined inside
F by finitely many polygonal paths. Let K be the union of the σ(uv) and these paths. K is
compact, connected and contained in F, hence disjoint from D; as D is closed and K is
compact, their distance δ is positive.

Now move every vertex by less than ε, keeping K fixed.
* Each edge segment moves by less than ε (in Hausdorff distance), so for ε < δ every edge
  and vertex stays disjoint from K.
* Transversal crossing of uv and σ(uv) means: the endpoints of σ(uv) are strictly on
  opposite sides of line uv, and u, v are strictly on opposite sides of the line through
  σ(uv). These are strict inequalities, so they persist for ε small, and every non-edge uv
  still meets σ(uv) ⊆ K.
* The vertex points are distinct, so they remain distinct for ε small.
* The set of placements with three collinear points is a proper algebraic subset, so
  arbitrarily small movements avoid it.

For such a movement, the new points together with K form a 1-obstacle representation of G
in general position. ∎

Consequently "G has no 1-obstacle representation in general position" implies "G has no
1-obstacle representation at all".
