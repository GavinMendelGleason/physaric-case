#!/usr/bin/env python3
"""Daily walk-forward maximal-clique signal and threshold sweep."""

from __future__ import annotations

from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
COLLAPSE = pd.Timestamp("2001-12-02", tz="UTC")


def daily_cliques() -> pd.DataFrame:
    ev = pd.read_parquet(ROOT / "outputs" / "events.parquet")
    ev = ev.loc[ev["internal_edge"] & (ev["sent_at"].dt.year == 2001)].copy()
    ev["day"] = ev["sent_at"].dt.floor("D")
    rows = []
    for day, g in ev.groupby("day"):
        G = nx.Graph()
        G.add_edges_from(zip(g["sender_id"], g["recipient_id"]))
        G.remove_edges_from(nx.selfloop_edges(G))
        n_cliques = sum(1 for c in nx.find_cliques(G) if len(c) >= 3)
        rows.append({
            "day": day,
            "messages": len(g),
            "nodes": G.number_of_nodes(),
            "edges": G.number_of_edges(),
            "max_cliques3": n_cliques,
        })
    return pd.DataFrame(rows).sort_values("day").reset_index(drop=True)


def sweep(df: pd.DataFrame, lookback: int = 90) -> tuple[pd.DataFrame, pd.DataFrame]:
    scores = df.copy()
    for q in (0.90, 0.95, 0.99, 0.995, 0.999):
        thresholds = []
        alarms = []
        for i, row in scores.iterrows():
            prior = scores["max_cliques3"].iloc[max(0, i - lookback):i]
            if len(prior) < 30:
                thresholds.append(np.nan)
                alarms.append(False)
                continue
            thr = prior.quantile(q)
            thresholds.append(thr)
            alarms.append(row["max_cliques3"] > thr)
        scores[f"thr_{q}"] = thresholds
        scores[f"alarm_{q}"] = alarms
    rows = []
    for q in (0.90, 0.95, 0.99, 0.995, 0.999):
        alarms = scores[scores[f"alarm_{q}"]]
        pre = alarms[(alarms.day >= COLLAPSE - pd.Timedelta(days=3)) & (alarms.day < COLLAPSE)]
        rows.append({
            "quantile": q,
            "threshold_rule": f"prior {lookback}d q={q}",
            "2001_alarm_days": len(alarms),
            "first_alarm": alarms.day.min().strftime("%Y-%m-%d") if len(alarms) else "",
            "alarm_within_3d": ", ".join(pre.day.dt.strftime("%Y-%m-%d")),
        })
    return scores, pd.DataFrame(rows)


def main() -> None:
    df = daily_cliques()
    scores, summary = sweep(df)
    scores.to_csv(OUT / "clique_daily_scores.csv", index=False)
    summary.to_csv(OUT / "clique_threshold_sweep.csv", index=False)
    print(summary.to_string(index=False))
    cols = ["day", "max_cliques3", "messages", "nodes", "edges", "thr_0.99", "alarm_0.99", "thr_0.95", "alarm_0.95"]
    print(scores[(scores.day >= "2001-11-19") & (scores.day <= "2001-12-04")][cols].to_string(index=False))
    print("\nDec 2 2001 was", COLLAPSE.strftime("%A"))


if __name__ == "__main__":
    main()
