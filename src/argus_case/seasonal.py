"""Weekly seasonal/trend residual check for the early-warning candidate."""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .events import EVENT_WEEK
from .network import weekly_metrics

METRICS = ("reciprocity", "transitivity", "density", "avg_degree", "degree_centralization")


def _design(t: np.ndarray, is_2001: np.ndarray) -> np.ndarray:
    # Trend + annual first/second harmonic + level shift for 2001.
    w = 2 * np.pi * t / 52.0
    return np.column_stack(
        [
            np.ones_like(t),
            t,
            np.sin(w),
            np.cos(w),
            np.sin(2 * w),
            np.cos(2 * w),
            is_2001.astype(float),
        ]
    )


def seasonal_adjusted(events: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    weekly = weekly_metrics(events, years=(2000, 2001)).copy()
    weekly = weekly.sort_values("week").reset_index(drop=True)
    weekly["is_2001"] = (weekly["week"].dt.year == 2001).astype(int)
    start = weekly["week"].min()
    weekly["t"] = ((weekly["week"] - start).dt.days / 7.0).astype(float)
    event_week = pd.Timestamp(EVENT_WEEK, tz="UTC")
    fit_mask = (weekly["is_2001"] == 0) | (weekly["week"] < event_week)
    rows: list[dict[str, object]] = []
    residuals: dict[str, pd.Series] = {}
    for metric in METRICS:
        fit = weekly.loc[fit_mask, ["t", "is_2001", metric]].dropna()
        if len(fit) < 12:
            continue
        x = _design(fit["t"].to_numpy(), fit["is_2001"].to_numpy())
        beta, *_ = np.linalg.lstsq(x, fit[metric].to_numpy(), rcond=None)
        full_x = _design(weekly["t"].to_numpy(), weekly["is_2001"].to_numpy())
        resid = weekly[metric].to_numpy() - full_x @ beta
        residuals[metric] = pd.Series(resid, index=weekly["week"])
        for year, mask in (
            (2000, (weekly["is_2001"] == 0) & (weekly["week"] < pd.Timestamp("2000-08-14", tz="UTC"))),
            (2001, (weekly["is_2001"] == 1) & (weekly["week"] < event_week)),
        ):
            values = resid[mask.to_numpy()]
            if len(values) < 8:
                continue
            lag = np.corrcoef(values[:-1], values[1:])[0, 1] if len(values) > 2 else float("nan")
            rows.append(
                {
                    "year": year,
                    "metric": metric,
                    "residual_variance": float(np.var(values, ddof=1)),
                    "diff_variance": float(np.var(np.diff(values), ddof=1)),
                    "lag1_autocorr": float(lag),
                    "weeks": len(values),
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(root / "seasonal_adjusted.csv", index=False)
    md = """# Seasonally adjusted early warning

The weekly series is regressed on a linear trend, annual first/second Fourier
harmonics and a 2001 level shift, fitted only through the pre-event period. The
residuals are then compared for Jan–Aug 2000 and Jan–Aug 2001.

| Year | Metric | Residual variance | Diff variance | Lag-1 autocorrelation | Weeks |
|---|---:|---:|---:|---:|---:|
"""
    for row in df.itertuples(index=False):
        md += (
            f"| {row.year} | {row.metric} | {row.residual_variance:.6f} | "
            f"{row.diff_variance:.6f} | {row.lag1_autocorr:+.3f} | {row.weeks} |\n"
        )
    md += """
This is still exploratory: two annual cycles cannot identify a stable seasonal
model, and a linear-plus-Fourier form may not match the coverage trend. After
adjustment, 2001 residual variance is lower than 2000 for reciprocity and
transitivity, so the raw-variance alarm does not survive. The residual
autocorrelation is higher for reciprocity, but this is not enough for an alarm.
"""
    (root / "seasonal_adjusted.md").write_text(md)
    plot_residuals(weekly, residuals, event_week, root / "seasonal_adjusted.png")
    return df


def plot_residuals(weekly: pd.DataFrame, residuals: dict[str, pd.Series], event_week: pd.Timestamp, path: str | Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.2), dpi=160, sharex=True)
    for ax, metric in zip(axes, ("reciprocity", "transitivity")):
        if metric not in residuals:
            continue
        r = residuals[metric]
        ax.plot(weekly["week"], r, color="#129B62", marker="o", markersize=2.2, linewidth=1.3)
        ax.axvline(event_week, color="#F59E0B", linestyle="--", linewidth=1.6)
        ax.axhline(0, color="#94A3B8", linewidth=1)
        ax.set_title(f"Seasonally adjusted residual: {metric}", loc="left", fontweight="bold")
        ax.set_ylabel("residual")
        ax.grid(alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
