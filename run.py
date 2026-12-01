"""Run the heuristic search over a graph6 file in parallel.
usage: run.py IN.g6 OUT_PREFIX [iters] [restarts]
Writes OUT_PREFIX.found.jsonl (g6 + float coords) and OUT_PREFIX.open.g6 (unresolved)."""
import sys, json, zlib
from multiprocessing import Pool
import networkx as nx
from obstacle import anneal

ITERS = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
RESTARTS = int(sys.argv[4]) if len(sys.argv) > 4 else 3

def work(line):
    g6 = line.strip()
    G = nx.from_graph6_bytes(g6.encode())
    pts = anneal(G, iters=ITERS, restarts=RESTARTS, seed=zlib.crc32(g6.encode()) + ITERS)
    return g6, pts

if __name__ == "__main__":
    lines = [l for l in open(sys.argv[1]) if l.strip()]
    found = open(sys.argv[2] + ".found.jsonl", "a")
    opened = open(sys.argv[2] + ".open.g6", "w")
    nf = no = 0
    with Pool() as p:
        for i, (g6, pts) in enumerate(p.imap_unordered(work, lines, chunksize=4)):
            if pts:
                nf += 1
                found.write(json.dumps({"g6": g6, "pts": {str(k): v for k, v in pts.items()}}) + "\n"); found.flush()
            else:
                no += 1
                opened.write(g6 + "\n"); opened.flush()
            if (i + 1) % 250 == 0:
                print(f"{i+1}/{len(lines)} found={nf} open={no}", flush=True)
    print(f"DONE total={len(lines)} found={nf} open={no}", flush=True)
