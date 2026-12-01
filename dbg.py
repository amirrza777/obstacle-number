import re, json, collections, itertools, math, sys
import certify, verify
import networkx as nx
fails=set(open('results/n8.certfail.g6').read().split())
recs=[json.loads(l) for l in open('results/n8.all.jsonl')]
recs=[r for r in recs if r['g6'] in fails][:60]
cnt=collections.Counter()
orig=verify.check
def chk(c):
    e=orig(c); cnt[re.sub(r"[0-9]+","N",e or "ok")]+=1; return e
certify.check=chk
import shapely
from obstacle import faces, score
for r in recs:
    pts={int(k):tuple(v) for k,v in r['pts'].items()}
    G=nx.from_graph6_bytes(r['g6'].encode())
    E=list(G.edges()); NE=[(u,v) for u,v in itertools.combinations(G.nodes(),2) if not G.has_edge(u,v)]
    b,bi=score(pts,E,NE)
    if b!=len(NE): cnt['score mismatch']+=1; continue
    try:
        t=certify.build(r['g6'],pts)
    except Exception as e:
        cnt['exc '+repr(e)[:80]]+=1
print(cnt)
