#!/usr/bin/env python3
"""Walk-forward, label-free alarm test for Enron 1999-2001.

At each week the feature is compared only with the previous 52 weeks. The event
date is not used until the final evaluation table.
"""

from __future__ import annotations

from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from argus_case.events import EVENT_DATE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
EVENT = pd.Timestamp(EVENT_DATE)
PRE_START = EVENT - pd.Timedelta(days=30)


def weekly_features() -> pd.DataFrame:
    ev = pd.read_parquet(ROOT / "outputs" / "events.parquet")
    ev = ev.loc[ev["internal_edge"] & ev["sent_at"].dt.year.isin([1999, 2000, 2001])].copy()
    ev["week"] = ev["sent_at"].dt.tz_localize(None).dt.to_period("W").dt.start_time
    rows = []
    graphs = {}
    for week, g in ev.groupby("week"):
        G = nx.Graph()
        G.add_edges_from(zip(g["sender_id"], g["recipient_id"]))
        G.remove_edges_from(nx.selfloop_edges(G))
        graphs[week] = G
        cliques = [c for c in nx.find_cliques(G) if len(c) >= 3]
        triangles = sum(nx.triangles(G).values()) // 3
        rows.append({
            "week": week,
            "year": week.year,
            "messages": len(g),
            "nodes": G.number_of_nodes(),
            "edges": G.number_of_edges(),
            "max_cliques3": len(cliques),
            "triangles": triangles,
        })
    df = pd.DataFrame(rows).sort_values("week").reset_index(drop=True)
    # A fixed historical community partition: 1999-2000 only.
    hist = [graphs[w] for w in graphs if w.year in (1999, 2000)]
    H = nx.Graph()
    for G in hist:
        H.add_edges_from(G.edges())
    communities = nx.community.louvain_communities(H, seed=23)
    label = {node: i for i, c in enumerate(communities) for node in c}
    inter, intra = [], []
    for week, G in graphs.items():
        cross = within = 0
        for a, b in G.edges():
            if a in label and b in label and label[a] == label[b]:
                within += 1
            else:
                cross += 1
        total = max(cross + within, 1)
        inter.append(cross / total)
        intra.append(within / total)
    df["inter_share"] = inter
    df["intra_share"] = intra
    df["inter_intra_gap"] = df["inter_share"] - df["intra_share"]
    df["clique_per_node"] = df["max_cliques3"] / df["nodes"].clip(lower=1)
    return df


def walk_forward(df: pd.DataFrame, feature: str, direction: str = "high", window: int = 52, alpha: float = 0.05) -> pd.DataFrame:
    out = []
    for i in range(len(df)):
        prior = df[feature].iloc[max(0, i - window):i]
        if len(prior) < 26:
            out.append(np.nan)
            continue
        value = df[feature].iloc[i]
        if direction == "high":
            p = (1 + int((prior >= value).sum())) / (len(prior) + 1)
        else:
            p = (1 + int((prior <= value).sum())) / (len(prior) + 1)
        out.append(p)
    result = df.copy()
    result[f"p_{feature}"] = out
    result[f"alarm_{feature}"] = result[f"p_{feature}"] <= alpha
    return result


def main() -> None:
    df = weekly_features()
    candidates = {
        "max_cliques3": "high",
        "clique_per_node": "high",
        "triangles": "high",
        "inter_share": "high",
        "intra_share": "high",
        "inter_intra_gap": "high",
    }
    scores = df.copy()
    for feature, direction in candidates.items():
        scores = walk_forward(scores, feature, direction)
    rows = []
    for feature in candidates:
        alarm = scores[f"alarm_{feature}"]
        for year in (2000, 2001):
            y = scores[scores.year == year]
            a = y[alarm.loc[y.index]]
            pre = a[(a.week >= PRE_START) & (a.week < EVENT)] if year == 2001 else a.iloc[0:0]
            rows.append({
                "feature": feature,
                "year": year,
                "alarms": len(a),
                "pre_event_alarms": len(pre),
                "alarm_weeks": ", ".join(a.week.dt.strftime("%Y-%m-%d")),
                "pre_event_weeks": ", ".join(pre.week.dt.strftime("%Y-%m-%d")),
            })
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "walkforward_alarm.csv", index=False)
    scores.to_csv(OUT / "walkforward_scores.csv", index=False)
    print(result.to_string(index=False))
    print("\n2001 weekly scores around event:")
    cols = ["week", "max_cliques3", "clique_per_node", "triangles", "inter_share", "intra_share", "inter_intra_gap"]
    print(scores.loc[(scores.week >= "2001-07-01") & (scores.week <= "2001-08-31"), cols].to_string(index=False))


if __name__ == "__main__":
    main()
