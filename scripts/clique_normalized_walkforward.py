#!/usr/bin/env python3
"""Daily active-clique signal, volume-normalized, with past-only thresholds."""

from __future__ import annotations

from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def daily() -> pd.DataFrame:
    ev = pd.read_parquet(ROOT / "outputs" / "events.parquet")
    ev = ev.loc[ev["internal_edge"] & ev["sent_at"].dt.year.isin([1999, 2000, 2001])].copy()
    ev["day"] = ev["sent_at"].dt.floor("D")
    rows = []
    for day, g in ev.groupby("day"):
        G = nx.Graph()
        G.add_edges_from(zip(g["sender_id"], g["recipient_id"]))
        G.remove_edges_from(nx.selfloop_edges(G))
        # Active clique = maximal complete subgraph; size >= 3 so an edge is not a clique.
        count = sum(1 for c in nx.find_cliques(G) if len(c) >= 3)
        rows.append((day, len(g), G.number_of_nodes(), G.number_of_edges(), count))
    s = pd.DataFrame(rows, columns=["day", "messages", "nodes", "edges", "active_cliques"]).sort_values("day")
    s["cliques_per_1k_messages"] = s["active_cliques"] / s["messages"].clip(lower=1) * 1000
    s["cliques_per_edge"] = s["active_cliques"] / s["edges"].clip(lower=1)
    s["cliques_per_node"] = s["active_cliques"] / s["nodes"].clip(lower=1)
    return s.reset_index(drop=True)


def walk(s: pd.DataFrame, feature: str, q: float, lookback: int = 90) -> pd.Series:
    out = []
    for i, value in enumerate(s[feature]):
        prior = s[feature].iloc[max(0, i - lookback):i]
        out.append(len(prior) >= 30 and value > prior.quantile(q))
    return pd.Series(out, index=s.index)


def main() -> None:
    s = daily()
    rows = []
    for feature in ("active_cliques", "cliques_per_1k_messages", "cliques_per_edge", "cliques_per_node"):
        for q in (0.99, 0.995, 0.999):
            alarm = walk(s, feature, q)
            s[f"alarm_{feature}_{q}"] = alarm
            a = s[alarm]
            near = a[(a.day >= "2001-11-18") & (a.day < "2001-12-02")]
            rows.append({
                "feature": feature,
                "quantile": q,
                "2000_alarms": int((a.day.dt.year == 2000).sum()),
                "2001_alarms": int((a.day.dt.year == 2001).sum()),
                "near_collapse": ", ".join(near.day.dt.strftime("%Y-%m-%d")),
            })
    summary = pd.DataFrame(rows)
    summary.to_csv(OUT / "clique_normalized_summary.csv", index=False)
    s.to_csv(OUT / "clique_normalized_scores.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
