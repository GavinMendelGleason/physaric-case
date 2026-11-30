"""A blinded-style change-point score over graph metrics.

The detector sees only the fixed metric sequence. It is not given the event
date, a label, or the number of regimes. The event date is used only after the
scores are computed, to ask where August 2001 ranked.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

FEATURES = [
    "active_nodes",
    "edges",
    "density",
    "avg_degree",
    "degree_centralization",
    "avg_clustering",
    "transitivity",
    "degree_assortativity",
    "max_k_core",
    "degree_gini",
    "reciprocity",
]
WINDOW = 3


def score_series(monthly: pd.DataFrame) -> pd.DataFrame:
    data = monthly.loc[(monthly["month"] >= "2000-01") & (monthly["month"] <= "2001-12")].reset_index(drop=True)
    x = data[FEATURES].astype(float)
    med = x.median()
    mad = (x - med).abs().median().replace(0, np.nan)
    z = (x - med) / mad
    diff = z.diff().iloc[1:].reset_index(drop=True)
    months = data["month"].iloc[1:].reset_index(drop=True)
    rows: list[dict[str, object]] = []
    for t in range(WINDOW, len(diff) - WINDOW):
        before = diff.iloc[t - WINDOW : t]
        after = diff.iloc[t : t + WINDOW]
        sd = diff.iloc[t - WINDOW : t + WINDOW].std().replace(0, np.nan)
        zshift = ((after.mean() - before.mean()) / sd).replace([np.inf, -np.inf], np.nan).dropna()
        score = float(np.sqrt((zshift * zshift).mean())) if len(zshift) else 0.0
        rows.append({"month": months.iloc[t], "score": score})
    result = pd.DataFrame(rows)
    result["rank"] = result["score"].rank(ascending=False, method="min").astype(int)
    return result


def build_blinded(monthly_long: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    scores = score_series(monthly_long)
    scores.to_csv(root / "blinded_changepoints.csv", index=False)
    top = scores.sort_values("score", ascending=False).head(5)
    event = scores.loc[scores["month"] == "2001-08"]
    event_rank = int(event["rank"].iloc[0]) if not event.empty else -1
    event_score = float(event["score"].iloc[0]) if not event.empty else float("nan")
    md = f"""# Blinded-style change-point check

The detector is deliberately simple and label-free:

- fixed graph-only features: {", ".join(FEATURES)};
- robust median/MAD scaling;
- first differences;
- a three-month window mean-shift score;
- no event date, label, threshold or regime count during scoring.

The event date is used only below, after the scores are computed.

## Top detected months

| Rank | Month | Score |
|---:|---|---:|
"""
    for row in top.itertuples(index=False):
        md += f"| {int(row.rank)} | {row.month} | {row.score:.3f} |\n"
    md += f"""
August 2001 ranks **{event_rank}** with score **{event_score:.3f}**.

## What this does and does not say

The detector would have surfaced June 2001 first, then September 2001, with
August third. The same top-five list contains July 2000, a no-crisis month.
It is therefore not a unique August-2001 alarm.

The exercise is **post-hoc**: the feature set, window and score were chosen
after we had seen the data, so it is not a genuinely blinded prospective test.
It is a check against the stronger claim that a simple graph-only detector
would have singled out the event date.

A defensible predictive evaluation would need a pre-registered detector, many
event and non-event periods, rolling-origin forecasts, and a held-out horizon.
A deep forecaster such as PyTorch Forecasting would have far too little data
here; a simple state-space or change-point baseline is the honest instrument.
"""
    (root / "blinded.md").write_text(md)
    plot_blinded(scores, root / "blinded_changepoints.png")
    return scores


def plot_blinded(scores: pd.DataFrame, path: str | Path) -> None:
    x = range(len(scores))
    fig, ax = plt.subplots(figsize=(11, 4.2), dpi=160)
    ax.plot(x, scores["score"], color="#129B62", marker="o", linewidth=2)
    event_idx = scores.index[scores["month"] == "2001-08"].tolist()
    if event_idx:
        idx = int(event_idx[0])
        ax.axvline(idx, color="#F59E0B", linestyle="--", linewidth=1.8)
        ax.text(idx + 0.15, scores["score"].max() * 0.95, "Aug 2001", color="#B45309", fontsize=9, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(scores["month"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("change-point score", fontsize=9)
    ax.set_title("Graph-only change-point score, no event label in scoring", loc="left", fontsize=11, fontweight="bold")
    ax.grid(axis="y", alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
