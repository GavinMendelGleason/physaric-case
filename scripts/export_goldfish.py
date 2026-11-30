#!/usr/bin/env python3
"""Export a bounded actor/event sample for a goldfish DyNAM."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from argus_case.events import EVENT_DATE, SPLIT_DATE, EVENT_WEEK
from argus_case.study import _exposure_sets

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("/tmp/goldfish")
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(23)
N_ACTORS = 60
MAX_EVENTS = 5000


def main() -> None:
    ev = pd.read_parquet(ROOT / "outputs" / "events.parquet")
    ev = ev.loc[ev["internal_edge"] & ev["sent_at"].dt.year.isin([2000, 2001])].copy()
    active = pd.concat([ev["sender_id"], ev["recipient_id"]], ignore_index=True).value_counts().head(N_ACTORS).index
    actors = set(active)
    for year in (2000, 2001):
        y = ev.loc[ev["sent_at"].dt.year == year].copy()
        exposed, _ = _exposure_sets(y, pd.Timestamp(f"{year}-08-14", tz="UTC"))
        nodes = pd.DataFrame({"label": sorted(actors), "exposed": [int(a in exposed) for a in sorted(actors)]})
        nodes.to_csv(OUT / f"nodes_{year}.csv", index=False)
        periods = {
            "pre": (pd.Timestamp(f"{year}-01-01", tz="UTC"), pd.Timestamp(f"{year}-08-13", tz="UTC")),
            "post": (pd.Timestamp(f"{year}-08-20", tz="UTC"), pd.Timestamp(f"{year + 1}-01-01", tz="UTC")),
        }
        for name, (lo, hi) in periods.items():
            q = y.loc[(y["sent_at"] >= lo) & (y["sent_at"] < hi) & y["sender_id"].isin(actors) & y["recipient_id"].isin(actors)].copy()
            if len(q) > MAX_EVENTS:
                q = q.sample(MAX_EVENTS, random_state=23)
            q = q.sort_values("sent_at")
            q["time"] = ((q["sent_at"] - pd.Timestamp(f"{year}-01-01", tz="UTC")).dt.total_seconds() / 86400.0).round(4)
            q["sender"] = q["sender_id"].astype(str)
            q["receiver"] = q["recipient_id"].astype(str)
            q["increment"] = 1
            q[["time", "sender", "receiver", "increment"]].to_csv(OUT / f"events_{year}_{name}.csv", index=False)
            print(year, name, len(q), "events", q["time"].min(), q["time"].max())


if __name__ == "__main__":
    main()
