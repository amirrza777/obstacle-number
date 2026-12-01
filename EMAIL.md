**To:** one of the authors of "Graphs with obstacle number greater than one". Glenn Chappell
wrote the SAT software for that paper, so he is the natural first choice. Look up the
current address on the author's university page; do not guess it.

**Subject:** A 9-vertex planar graph with obstacle number 2 (your Question 6.1)

---

Dear Professor [NAME],

I am writing about Question 6.1 of your paper "Graphs with obstacle number greater than
one": the minimum order of a planar graph with obstacle number 2.

I believe the answer is 9, and I would be grateful if you could tell me whether this is
already known, and whether the argument looks sound to you.

The 9-vertex graph is a 4-connected triangulation with degree sequence
(4,4,4,4,5,5,5,5,6), graph6 string `HEher^{`. It is a wheel with hub 8 and rim
0–3–1–5–2–4, plus two adjacent vertices 6 and 7, with 6 joined to rim vertices 4, 0, 3, 1
and 7 joined to 1, 5, 2, 4.

What I did:

1. Lower bound. I implemented the SAT test of your Section 5 (orientation axioms plus
   Lemma 5.1 clauses). The instance for this graph is unsatisfiable, with a DRAT proof
   verified by drat-trim. The same code reports unsatisfiable for X4, the icosahedron and
   the graph B8 of Chaplick et al., and satisfiable for every other planar graph of
   order 9.
2. Upper bound. An explicit 2-obstacle drawing, checked in exact rational arithmetic.
3. Order 8. For each of the 6,966 planar graphs of order 8 I found an explicit 1-obstacle
   drawing, each checked in exact rational arithmetic. With the result of Chaplick, Lipp,
   Park and Wolff for order at most 7, this gives the lower bound of 9.

One point I would especially value your opinion on: I wrote out a full proof of the
separation step in Lemma 5.1 using a winding number, since the two paths may cross. It is
in the attached LEMMA.md.

I should be open about how this was done. I am not a professional mathematician. The
search, the code and the write-up were produced with substantial help from an AI assistant
(Claude). The results that matter are machine-checkable and do not depend on trusting the
AI: the drawings are verified by a short exact-arithmetic script, and the unsatisfiability
proof by drat-trim. The lemma proof has not been reviewed by a mathematician.

A short note and the code are attached / available at [LINK].

One graph of order 9 remains undecided: the triaugmented triangular prism passes the SAT
test, but I could not find a 1-obstacle drawing of it.

Thank you for your time.

Yours sincerely,
[YOUR NAME]
[AFFILIATION OR CITY, IF ANY]
