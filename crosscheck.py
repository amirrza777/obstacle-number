"""Soundness cross-check: run the SAT test on graphs that HAVE verified 1-obstacle drawings.
Any UNSAT here would mean the SAT test is wrong. usage: crosscheck.py file.g6 [limit] [offset-step]"""
import sys
from multiprocessing import Pool
import networkx as nx
from sat_lower import decide
def work(g6):
    return g6, decide(nx.from_graph6_bytes(g6.encode()), verbose=False)[0]
if __name__ == "__main__":
    gs = open(sys.argv[1]).read().split()
    step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    gs = gs[::step]
    sat = 0; uns = []
    with Pool() as p:
        for i, (g6, r) in enumerate(p.imap_unordered(work, gs, chunksize=4)):
            if r == "SAT": sat += 1
            else: uns.append(g6); print("UNSAT", g6, flush=True)
            if (i + 1) % 2000 == 0: print(f"{i+1}/{len(gs)} sat={sat} unsat={len(uns)}", flush=True)
    print(f"DONE graphs={len(gs)} SAT={sat} UNSAT={len(uns)} {uns}", flush=True)
