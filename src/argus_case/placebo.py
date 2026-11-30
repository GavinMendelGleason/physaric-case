"""Seasonal placebo and simple difference-in-differences checks."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

METRICS = [
    "messages",
    "active_nodes",
    "edges",
    "density",
    "avg_degree",
    "degree_centralization",
    "transitivity",
    "degree_gini",
    "reciprocity",
]


def _means(monthly: pd.DataFrame, year: int, start: str, end: str) -> dict[str, float]:
    q = monthly.loc[(monthly["month"] >= f"{year}-{start}") & (monthly["month"] <= f"{year}-{end}")]
    return {m: float(q[m].mean()) for m in METRICS}


def build_placebo(monthly_long: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for year in (2000, 2001):
        # August is the event month; exclude it from the pre/post windows.
        pre = _means(monthly_long, year, "01", "07")
        post = _means(monthly_long, year, "09", "12")
        summer = _means(monthly_long, year, "06", "08")
        autumn = _means(monthly_long, year, "09", "11")
        for metric in METRICS:
            rows.append(
                {
                    "year": year,
                    "metric": metric,
                    "jan_jul": pre[metric],
                    "sep_dec": post[metric],
                    "jun_aug": summer[metric],
                    "sep_nov": autumn[metric],
                    "post_minus_pre": post[metric] - pre[metric],
                    "autumn_minus_summer": autumn[metric] - summer[metric],
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(root / "placebo.csv", index=False)

    selected = df.loc[df["metric"].isin(["reciprocity", "transitivity", "density"])]
    md = """# Seasonal placebo check

The 2000 calendar year has no Enron CEO transition, but it has the same
summer/autumn calendar. If 2001's graph changes were driven by season or
coverage rather than the event, 2000 should show a similar direction.

August is excluded from the pre/post windows because the event is on
14 August.

| Year | Metric | Jan-Jul | Sep-Dec | Post - pre | Jun-Aug | Sep-Nov | Autumn - summer |
|---|---|---:|---:|---:|---:|---:|---:|
"""
    for row in selected.itertuples(index=False):
        md += (
            f"| {row.year} | {row.metric} | {row.jan_jul:.4f} | {row.sep_dec:.4f} | "
            f"{row.post_minus_pre:+.4f} | {row.jun_aug:.4f} | {row.sep_nov:.4f} | "
            f"{row.autumn_minus_summer:+.4f} |\n"
        )
    md += """
## Difference-in-differences

For a metric,

`DiD = (post_2001 - pre_2001) - (post_2000 - pre_2000)`.

"""
    for metric in ("reciprocity", "transitivity", "density"):
        y0 = df.loc[(df.year == 2000) & (df.metric == metric)].iloc[0]
        y1 = df.loc[(df.year == 2001) & (df.metric == metric)].iloc[0]
        did = (y1.post_minus_pre - y0.post_minus_pre)
        md += f"- **{metric}**: {did:+.4f}\n"
    md += """
## Reading

The 2000 no-crisis year shows the same summer-to-autumn increase in
reciprocity and transitivity as 2001. The 2001 increase is larger, but with one
event year, one placebo year, and changing mailbox coverage, this is not a
defensible event-specific effect. Treat the before/after result as descriptive.
"""
    (root / "placebo.md").write_text(md)
    return df
