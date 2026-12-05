import sys, json, numpy as np, pandas as pd, igraph as ig
d=sys.argv[1]
a=pd.read_parquet(f"{d}/accounts_flagged.parquet"); g=ig.Graph.Read_Pickle(f"{d}/graph.pkl")
und=g.as_undirected(mode="collapse")
idx=np.flatnonzero(a.suspicious.values)
sub=und.induced_subgraph(idx)
comp=max(sub.connected_components(), key=len)
big=sub.induced_subgraph(comp); bidx=idx[comp]
rng=np.random.seed(0); import random; random.seed(0)
part=big.community_multilevel()
mem=np.array(part.membership)
out=[]
for c in range(len(part)):
    m=np.flatnonzero(mem==c)
    if len(m)<50: continue
    s=big.induced_subgraph(m); rows=a.iloc[bidx[m]]
    out.append({"size":len(m),"internal_density":s.density(),
                "avg_clustering_within":float(np.mean(s.transitivity_local_undirected(mode="zero"))),
                "mean_claim_share":rows.claim_share.mean(),"mean_outdeg":rows.outdeg.mean()})
out=sorted(out,key=lambda r:-r["size"])
res={"modularity":part.modularity,"n_communities":len(part),"n_ge50":len(out),"communities_ge50":out}
json.dump(res,open(f"{d}/communities.json","w"),indent=2)
print(json.dumps(res,indent=1))
