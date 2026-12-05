# Coordinated Engagement in the Hoaxy Misinformation Network

Network analysis code for the CECS 427 (Dynamic Networks) final project at California State University, Long Beach:
*"Coordinated Bot Engagement Spreading Disinformation and Hate on Social Media."*

The scripts model Twitter retweets from the 2016 U.S. presidential election as a directed graph, compute centrality
and clustering measures for every account, and flag accounts whose behavior stands out from the rest of the network.

## Results

Running the steps below on the Hoaxy pre-election network gives:

| Result | Value |
|---|---|
| Accounts (nodes) | 346,573 |
| Retweet connections (edges) | 1,091,552 |
| Flagged accounts | 9,180 (2.6% of all accounts) |
| Share of all retweets made by flagged accounts | 37.8% |
| Retweets linking to low-credibility sources, flagged vs. comparable accounts | 96% vs. 74% |

The node and edge counts match those reported by Shao et al. (2018) for the same network.

## Method

1. **Graph.** Each account is a node. A directed edge (u, v) means account u retweeted account v.
2. **Measures.** For every account, the scripts compute:
   - out-degree centrality (how many different accounts it retweets)
   - HITS hub and authority scores, and PageRank
   - the local clustering coefficient (on the undirected version of the graph)
3. **Flagging rule.** An account is flagged on a measure when its score is more than 2 standard deviations above the
   network average. It is counted as suspicious when it is flagged on at least 2 of 3 measures (out-degree centrality,
   hub score, clustering coefficient) **and** has at least 5 connections.
4. **Groups.** Suspicious accounts that are connected to each other are grouped into clusters, and the largest
   cluster is split into communities with Louvain community detection.

Flagged accounts show *coordinated-looking behavior*. They are not confirmed bots.

## What you need

- Python 3.9 or newer
- About 1 GB of free disk space
- The Hoaxy dataset (download steps below)

## Step 1: Download the dataset

1. Go to https://zenodo.org/records/1154840.
2. Download `PLOS_hoaxy_network_dataset.zip` (147.6 MB).
3. Extract it so the folders look like this:

```
your-project-folder/
├── README.md
├── hoaxy_analysis_code_and_results/
│   ├── build.py
│   ├── flag.py
│   ├── communities.py
│   └── figure.py
└── PLOS_hoaxy_network_dataset/
    └── release_datasets/
        ├── README.pdf
        ├── retweet.preelection.all.csv
        └── retweet.postelection.claim.csv
```

The dataset is not included in this repository: the CSV files are larger than GitHub's 100 MB file limit, and the
dataset is provided for non-commercial research use only.

## Step 2: Install the Python libraries

Open a terminal in the project folder (in VS Code: **File → Open Folder**, then **Terminal → New Terminal**) and run:

```
python3 -m pip install python-igraph pandas pyarrow matplotlib
```

If `python3` is not recognized on Windows, use `python` or `py` instead, in this command and in every command below.

## Step 3: Run the analysis

```
cd hoaxy_analysis_code_and_results
mkdir out
python3 build.py "../PLOS_hoaxy_network_dataset/release_datasets/retweet.preelection.all.csv" out
python3 flag.py out 5
python3 communities.py out
python3 figure.py out
```

| Script | What it does | Time |
|---|---|---|
| `build.py` | Loads the CSV, builds the directed graph, and computes every measure for every account | about 10 seconds |
| `flag.py` | Applies the flagging rule and finds clusters. The last argument is the minimum number of connections | a few seconds |
| `communities.py` | Splits the largest flagged cluster into communities (Louvain) | a few seconds |
| `figure.py` | Draws the comparison figure as PNG and PDF | a few seconds |

`build.py` prints a warning that more than 30% of hub or authority scores are zero. This is expected: most accounts
are never retweeted, so HITS scores concentrate in the most connected part of the network. It is not an error.

## Step 4: Check the output

Everything is saved in `hoaxy_analysis_code_and_results/out/`:

| File | Contents |
|---|---|
| `info.json` | Dataset summary: rows, date range, nodes, edges |
| `results_mindeg5.json` | Flagging results: counts, cutoffs, and averages for flagged vs. comparable accounts |
| `communities.json` | Size, density, and low-credibility share of each community |
| `figure2_hoaxy_flagged_vs_comparable.png` / `.pdf` | The comparison figure |
| `accounts.parquet`, `accounts_flagged.parquet`, `graph.pkl` | Intermediate files (not uploaded to GitHub; rebuilt by `build.py`) |

Copies of `info.json`, `results_mindeg5.json`, and `communities.json` from our run are in
`hoaxy_analysis_code_and_results/`. Your files in `out/` should match them, except that Louvain community sizes can
vary slightly between runs.

## Optional: Test different thresholds

To check that the results don't depend on the minimum-connections rule, run `flag.py` with other values:

```
python3 flag.py out 3
python3 flag.py out 10
python3 flag.py out 5
```

Run it with `5` last: `communities.py` and `figure.py` read whichever result `flag.py` saved most recently.

## References

Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large
networks. *Journal of Statistical Mechanics: Theory and Experiment, 2008*(10), P10008.
https://doi.org/10.1088/1742-5468/2008/10/P10008

Kleinberg, J. M. (1999). Authoritative sources in a hyperlinked environment. *Journal of the ACM, 46*(5), 604–632.
https://doi.org/10.1145/324133.324140

Pacheco, D., Hui, P.-M., Torres-Lugo, C., Truong, B. T., Flammini, A., & Menczer, F. (2021). Uncovering coordinated
networks on social media: Methods and case studies. *Proceedings of the International AAAI Conference on Web and Social
Media, 15*(1), 455–466. https://doi.org/10.1609/icwsm.v15i1.18075

Shao, C., Hui, P.-M., Wang, L., Jiang, X., Flammini, A., Menczer, F., & Ciampaglia, G. L. (2018). Anatomy of an online
misinformation network. *PLOS ONE, 13*(4), e0196087. https://doi.org/10.1371/journal.pone.0196087

Shao, C., Hui, P.-M., Wang, L., Jiang, X., Flammini, A., Menczer, F., & Ciampaglia, G. L. (2018). *Anatomy of an online
misinformation network* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.1154840

Watts, D. J., & Strogatz, S. H. (1998). Collective dynamics of "small-world" networks. *Nature, 393*(6684), 440–442.
https://doi.org/10.1038/30918
