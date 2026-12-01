"""Deep multi-seed search on a few stubborn graphs. usage: deep.py IN.g6 OUT.jsonl [seeds] [iters]"""
import sys, json
from multiprocessing import Pool
import networkx as nx
from obstacle import anneal
SEEDS = int(sys.argv[3]) if len(sys.argv) > 3 else 400
ITERS = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
def work(a):
    g6, s = a
    return g6, s, anneal(nx.from_graph6_bytes(g6.encode()), iters=ITERS, restarts=1, seed=10**6 + s)
if __name__ == "__main__":
    gs = open(sys.argv[1]).read().split()
    out = open(sys.argv[2], "a"); done = set(); n = 0
    with Pool() as p:
        for g6, s, pts in p.imap_unordered(work, [(g, s) for s in range(SEEDS) for g in gs]):
            n += 1
            if pts and g6 not in done:
                done.add(g6); out.write(json.dumps({"g6": g6, "pts": {str(k): v for k, v in pts.items()}}) + "\n"); out.flush()
                print("FOUND", g6, "seed", s, flush=True)
            if n % 40 == 0: print(f"{n}/{SEEDS*len(gs)} runs, solved {sorted(done)}", flush=True)
    print("DONE solved", sorted(done), "of", gs, flush=True)
