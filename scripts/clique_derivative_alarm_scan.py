#!/usr/bin/env python3
"""Scan derivative features for an alarm with no prior 2001 alarms."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
TARGET = pd.Timestamp("2001-11-29", tz="UTC")
FINAL_END = pd.Timestamp("2001-12-02", tz="UTC")


def main() -> None:
    s = pd.read_csv(OUT / "clique_normalized_scores.csv", parse_dates=["day"]).sort_values("day").reset_index(drop=True)
    base = ["active_cliques", "cliques_per_1k_messages", "cliques_per_edge", "cliques_per_node", "messages", "edges", "nodes"]
    for c in base:
        s[f"d1_{c}"] = s[c].diff()
        s[f"d7_{c}"] = s[c].diff(7)
        s[f"slope7_{c}"] = s[c].diff(7) / 7
        s[f"logd1_{c}"] = np.log1p(s[c].clip(lower=0)).diff()
        s[f"d2_{c}"] = s[f"d1_{c}"].diff()
    features = [c for c in s.columns if c.startswith(("d1_", "d2_", "d7_", "slope7_", "logd1_"))]

    rows = []
    for feature in features:
        x = s[feature]
        for direction, q in [("high", 0.99), ("high", 0.995), ("high", 0.999),
                             ("low", 0.01), ("low", 0.005), ("low", 0.001)]:
            alarms = []
            for i, value in enumerate(x):
                prior = x.iloc[max(0, i - 90):i]
                if len(prior) < 30 or pd.isna(value):
                    alarms.append(False)
                elif direction == "high":
                    alarms.append(value > prior.quantile(q))
                else:
                    alarms.append(value < prior.quantile(q))
            a = s[pd.Series(alarms, index=s.index).values]
            a2001 = a[a.day.dt.year == 2001]
            before = a2001[a2001.day < TARGET]
            final = a2001[(a2001.day >= TARGET) & (a2001.day < FINAL_END)]
            rows.append({
                "feature": feature,
                "direction": direction,
                "quantile": q,
                "prior_2001_alarms": len(before),
                "first_prior": before.day.min().strftime("%Y-%m-%d") if len(before) else "",
                "final_window": ", ".join(final.day.dt.strftime("%Y-%m-%d")),
                "2001_total": len(a2001),
                "2000_total": int((a.day.dt.year == 2000).sum()),
            })
    r = pd.DataFrame(rows)
    r = r.sort_values(["prior_2001_alarms", "2000_total", "2001_total", "feature"])
    r.to_csv(OUT / "clique_derivative_alarm_scan.csv", index=False)
    print("no prior alarms and final-window alarm:")
    print(r[(r.prior_2001_alarms == 0) & (r.final_window != "")].to_string(index=False))
    print("\nminimum prior alarms:")
    print(r.head(30).to_string(index=False))


if __name__ == "__main__":
    main()
