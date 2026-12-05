"""Real-data figure: flagged accounts vs comparable accounts in the Hoaxy pre-election network.
All numbers are read from results_mindeg5.json produced by flag.py (nothing typed by hand)."""
import sys, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

d = sys.argv[1]
r = json.load(open(f"{d}/results_mindeg5.json"))
S, R = r["suspicious"], r["rest_min_deg"]
BLUE, ORANGE = "#257de0", "#f47230"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#bdbdbd",
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})

panels = [
    ("(a) Out-degree: distinct accounts\nretweeted (mean)", S["mean_outdeg"], R["mean_outdeg"], "{:.1f}"),
    ("(b) HITS hub score\n(mean)", S["mean_hub"], R["mean_hub"], "{:.2f}"),
    ("(c) Local clustering\ncoefficient (mean)", S["mean_clustering"], R["mean_clustering"], "{:.2f}"),
    ("(d) Retweets linking to low-\ncredibility sources (mean %)", 100 * S["mean_claim_share"], 100 * R["mean_claim_share"], "{:.0f}%"),
]
fig, axes = plt.subplots(1, 4, figsize=(12, 3.9))
for ax, (title, s, o, fmt) in zip(axes, panels):
    bars = ax.bar([0, 1], [o, s], width=0.6, color=[BLUE, ORANGE], edgecolor="white", linewidth=2)
    top = max(s, o)
    for b, v in zip(bars, [o, s]):
        ax.text(b.get_x() + b.get_width() / 2, v + top * 0.03, fmt.format(v), ha="center", va="bottom", color=TXT, fontsize=10)
    ax.set_ylim(0, top * 1.2); ax.set_xticks([0, 1]); ax.set_xticklabels(["comparable", "flagged"])
    ax.set_title(title, fontsize=10, color=TXT, loc="left")
    ax.yaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)

fig.legend(handles=[Patch(color=BLUE, label=f"Comparable accounts (≥5 connections, not flagged; n = {R['n']:,})"),
                    Patch(color=ORANGE, label=f"Flagged accounts (n = {S['n']:,})")],
           loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02), fontsize=9.5)
fig.suptitle("Flagged vs. comparable accounts in the Hoaxy pre-election retweet network (May–Nov 2016)",
             x=0.01, ha="left", fontsize=12, color=TXT)
edges = json.load(open(f"{d}/info.json"))["edges"]
fig.text(0.01, 0.905, f"{r['n_accounts']:,} accounts, {edges:,} retweet edges. Flagged = more than 2 SD above the network mean on at least "
         f"2 of 3 measures, with at least {r['MIN_DEG']} connections.\nFlagged accounts are {r['pct_suspicious']:.1f}% of all accounts "
         f"but made {r['suspicious_share_of_all_retweets']:.1f}% of all retweets.", ha="left", va="top", fontsize=9, color=TXT2)
fig.tight_layout(rect=(0, 0.07, 1, 0.86))
for ext in ("png", "pdf"):
    fig.savefig(f"{d}/figure2_hoaxy_flagged_vs_comparable.{ext}", dpi=300, facecolor="white")
print("saved")
