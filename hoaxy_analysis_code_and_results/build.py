"""Build the Hoaxy pre-election retweet graph and compute the paper's measures.

Edge direction follows Section 2 of the paper: (u, v) = interaction initiated by u toward v,
so a retweet becomes retweeter -> retweeted account. (The raw file stores from=retweeted,
to=retweeter, i.e. information-flow direction, so we reverse it.)
"""
import sys, json
import numpy as np, pandas as pd, igraph as ig

src, out = sys.argv[1], sys.argv[2]
df = pd.read_csv(src, dtype={"from_user_id": "int64", "to_user_id": "int64", "tweet_id": "int64",
                             "tweet_created_at": "string", "site_type": "category"})
info = {"rows": len(df), "site_type_counts": df.site_type.value_counts().to_dict(),
        "date_min": str(df.tweet_created_at.min()), "date_max": str(df.tweet_created_at.max())}

df["u"] = df.to_user_id      # retweeter (initiates)
df["v"] = df.from_user_id    # retweeted
self_loops = int((df.u == df.v).sum())
df = df[df.u != df.v]
info["self_loops_dropped"] = self_loops

# weighted edges: number of retweets from u of v
e = df.groupby(["u", "v"]).size().rename("w").reset_index()
ids = pd.Index(pd.unique(np.concatenate([e.u.values, e.v.values])))
ui, vi = ids.get_indexer(e.u), ids.get_indexer(e.v)
g = ig.Graph(n=len(ids), edges=list(zip(ui, vi)), directed=True)
g.es["weight"] = e.w.values
info["nodes"], info["edges"] = g.vcount(), g.ecount()

n = g.vcount()
outdeg = np.array(g.outdegree()); indeg = np.array(g.indegree())
und = g.as_undirected(mode="collapse")
deg_u = np.array(und.degree())
hub = np.array(g.hub_score(scale=True))
auth = np.array(g.authority_score(scale=True))
pr = np.array(g.pagerank(directed=True))
cc = np.array(und.transitivity_local_undirected(mode="zero"))

# per-account content: share of an account's own retweets that link to low-credibility claims
df["claim"] = (df.site_type == "claim").astype(int)
by_u = df.groupby("u").agg(n_rt=("claim", "size"), claim_share=("claim", "mean"))
acc = pd.DataFrame({"user_id": ids.values, "outdeg": outdeg, "indeg": indeg, "deg_und": deg_u,
                    "deg_cent_out": outdeg / (n - 1), "hub": hub, "authority": auth,
                    "pagerank": pr, "clustering": cc})
acc = acc.merge(by_u, left_on="user_id", right_index=True, how="left")
acc["n_rt"] = acc.n_rt.fillna(0).astype(int)
acc.to_parquet(out + "/accounts.parquet")
g.write_pickle(out + "/graph.pkl")
json.dump(info, open(out + "/info.json", "w"), indent=2, default=str)
print(json.dumps(info, indent=2, default=str))
