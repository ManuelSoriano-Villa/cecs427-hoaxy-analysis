"""Apply the Part A flagging rule and group flagged accounts into candidate clusters.

Rule (as proposed in Section 3):
  - z-score > 2 (score more than 2 SD above the network mean) on a measure = flagged on it
  - measures: out-degree centrality, HITS hub score, local clustering coefficient
  - suspicious = flagged on >= 2 of 3 AND undirected degree >= MIN_DEG
Candidate clusters = connected components (undirected) of the subgraph induced by suspicious
accounts, excluding singletons.
"""
import sys, json
import numpy as np, pandas as pd, igraph as ig

d = sys.argv[1]; MIN_DEG = int(sys.argv[2]) if len(sys.argv) > 2 else 5
a = pd.read_parquet(f"{d}/accounts.parquet")
g = ig.Graph.Read_Pickle(f"{d}/graph.pkl")

def z_flag(col):
    x = a[col]; return x > x.mean() + 2 * x.std()

a["f_deg"] = z_flag("deg_cent_out"); a["f_hub"] = z_flag("hub"); a["f_cc"] = z_flag("clustering")
a["n_flags"] = a[["f_deg", "f_hub", "f_cc"]].sum(axis=1)
a["suspicious"] = (a.n_flags >= 2) & (a.deg_und >= MIN_DEG)
# what the rule would flag WITHOUT the minimum-degree requirement (to show why it matters)
no_min = (a.n_flags >= 2)

und = g.as_undirected(mode="collapse")
a["coreness"] = und.coreness()
sus_idx = np.flatnonzero(a.suspicious.values)
sub = und.induced_subgraph(sus_idx)
comps = sub.connected_components()
sizes = sorted([len(c) for c in comps if len(c) > 1], reverse=True)
in_cluster = np.zeros(len(a), bool)
for c in comps:
    if len(c) > 1: in_cluster[sus_idx[c]] = True
a["in_cluster"] = in_cluster
big = max(comps, key=len)
big_sub = sub.induced_subgraph(big)

S, R = a[a.suspicious], a[~a.suspicious & (a.deg_und >= MIN_DEG)]   # compare against peers that pass min degree
def summ(df):
    return {"n": int(len(df)), "mean_outdeg": df.outdeg.mean(), "median_outdeg": float(df.outdeg.median()),
            "mean_deg_cent_out": df.deg_cent_out.mean(), "mean_hub": df.hub.mean(), "mean_pagerank": df.pagerank.mean(),
            "mean_clustering": df.clustering.mean(), "mean_claim_share": df.claim_share.mean(),
            "mean_coreness": df.coreness.mean(), "total_retweets": int(df.n_rt.sum())}
res = {
    "MIN_DEG": MIN_DEG, "n_accounts": int(len(a)), "n_min_deg": int((a.deg_und >= MIN_DEG).sum()),
    "cutoffs": {c: float(a[c].mean() + 2 * a[c].std()) for c in ["deg_cent_out", "hub", "clustering"]},
    "flag_counts": {"deg": int(a.f_deg.sum()), "hub": int(a.f_hub.sum()), "cc": int(a.f_cc.sum())},
    "flag_combos_suspicious": a[a.suspicious].groupby(["f_deg", "f_hub", "f_cc"]).size().rename("n").reset_index().to_dict("records"),
    "n_suspicious": int(a.suspicious.sum()), "pct_suspicious": 100 * a.suspicious.mean(),
    "n_two_flags_without_min_deg": int(no_min.sum()),
    "n_low_deg_cc1_ones": int(((a.deg_und < MIN_DEG) & (a.clustering == 1)).sum()),
    "n_clusters": len(sizes), "cluster_sizes_top10": sizes[:10], "n_in_clusters": int(in_cluster.sum()),
    "largest_cluster": {"n": big_sub.vcount(), "edges": big_sub.ecount(), "density": big_sub.density(),
                        "avg_local_clustering_within": float(np.mean(big_sub.transitivity_local_undirected(mode="zero")))},
    "suspicious_share_of_all_retweets": 100 * S.n_rt.sum() / a.n_rt.sum(),
    "suspicious": summ(S), "rest_min_deg": summ(R), "all": summ(a),
    "max_coreness": int(a.coreness.max()),
}
a.to_parquet(f"{d}/accounts_flagged.parquet")
json.dump(res, open(f"{d}/results_mindeg{MIN_DEG}.json", "w"), indent=2, default=float)
print(json.dumps(res, indent=2, default=float))
