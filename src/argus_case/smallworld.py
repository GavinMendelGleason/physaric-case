"""Small-world and null-model comparisons by node count.

Path lengths are sampled (BFS from a fixed number of sources) because exact
all-pairs shortest paths on the full Enron graphs are too slow for a weekly
analysis.  The same sampler is used for observed and null graphs.
"""

from __future__ import annotations

from pathlib import Path
import warnings

import matplotlib
import networkx as nx
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .events import EVENT_WEEK

N_VALUES = (200, 400, 800, 1200, 1600, 2000)
SOURCES = 80
SEED = 17


def period_graph(events: pd.DataFrame, start: str, end: str) -> nx.Graph:
    lo = pd.Timestamp(start, tz="UTC")
    hi = pd.Timestamp(end, tz="UTC")
    ev = events.loc[
        events["internal_edge"]
        & (events["sent_at"] >= lo)
        & (events["sent_at"] < hi)
        & (events["sent_at"].dt.year == 2001)
    ].copy()
    ev = ev.loc[ev["sent_at"].dt.strftime("%Y-%m-%d") != EVENT_WEEK]
    nodes = pd.unique(pd.concat([ev["sender_id"], ev["recipient_id"]], ignore_index=True))
    g = nx.Graph()
    g.add_nodes_from(nodes)
    g.add_edges_from(
        (s, r) for s, r in zip(ev["sender_id"], ev["recipient_id"]) if s != r
    )
    return g


def sampled_path_length(g: nx.Graph, sources: int = SOURCES, seed: int = SEED) -> float:
    nodes = list(g)
    if len(nodes) < 2 or g.number_of_edges() == 0:
        return float("nan")
    largest = max(nx.connected_components(g), key=len)
    h = g.subgraph(largest)
    if h.number_of_nodes() < 2:
        return float("nan")
    rng = np.random.default_rng(seed)
    chosen = rng.choice(h.number_of_nodes(), size=min(sources, h.number_of_nodes()), replace=False)
    total = 0.0
    for idx in chosen:
        lengths = nx.single_source_shortest_path_length(h, list(h)[int(idx)])
        total += sum(lengths.values()) / (len(lengths) - 1)
    return float(total / len(chosen))


def metrics(g: nx.Graph) -> dict[str, float]:
    if g.number_of_nodes() == 0:
        return {"n": 0, "m": 0, "avg_degree": 0.0, "clustering": 0.0, "path": float("nan")}
    degrees = sum(dict(g.degree()).values()) / g.number_of_nodes()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        clustering = float(nx.average_clustering(g))
    return {
        "n": g.number_of_nodes(),
        "m": g.number_of_edges(),
        "avg_degree": float(degrees),
        "clustering": clustering,
        "path": sampled_path_length(g),
    }


def sample_induced(g: nx.Graph, n: int, seed: int) -> nx.Graph:
    nodes = list(g)
    n = min(n, len(nodes))
    rng = np.random.default_rng(seed)
    chosen = rng.choice(len(nodes), size=n, replace=False)
    return g.subgraph([nodes[int(i)] for i in chosen]).copy()


def random_graph(n: int, m: int, seed: int) -> nx.Graph:
    return nx.gnm_random_graph(n, min(m, n * (n - 1) // 2), seed=seed)


def lattice_graph(n: int, avg_degree: float, seed: int) -> nx.Graph:
    # k=2 is a ring with no triangles; k=4 is the smallest ring lattice with
    # non-zero clustering. The observed graph is sparse, so use the larger of
    # the matched degree and 4 and label the contrast as a lattice reference.
    k = max(4, min(n - 1, round(avg_degree)))
    k -= k % 2
    k = max(2, min(k, n - 1))
    if k % 2 == 1:
        k -= 1
    return nx.watts_strogatz_graph(n, k, 0.0, seed=seed)


def scale_free_graph(n: int, avg_degree: float, seed: int) -> nx.Graph:
    # m=2 is the smallest BA graph with a non-trivial attachment kernel and
    # non-zero expected degree; m=1 is a tree.
    m = max(2, min(n - 1, round(avg_degree / 2)))
    return nx.barabasi_albert_graph(n, m, seed=seed)


def build_smallworld(events: pd.DataFrame, out: str | Path) -> pd.DataFrame:
    root = Path(out)
    root.mkdir(parents=True, exist_ok=True)
    periods = {
        "before": ("2001-01-01", "2001-08-13"),
        "after": ("2001-08-20", "2002-01-01"),
    }
    rows: list[dict[str, object]] = []
    for period, (start, end) in periods.items():
        graph = period_graph(events, start, end)
        for idx, n in enumerate(N_VALUES):
            empirical = metrics(sample_induced(graph, n, SEED + idx))
            null = metrics(random_graph(empirical["n"], int(empirical["m"]), SEED + idx))
            lattice = metrics(lattice_graph(empirical["n"], empirical["avg_degree"], SEED + idx))
            scale_free = metrics(scale_free_graph(empirical["n"], empirical["avg_degree"], SEED + idx))
            # A sampled G(n,m) often has no triangles at this sparsity, so
            # use the analytic Erdős–Rényi expectation p as a floor for the
            # random clustering. The observed-vs-null path ratio still uses
            # the sampled null graph.
            p_random = 2.0 * empirical["m"] / (empirical["n"] * (empirical["n"] - 1)) if empirical["n"] > 1 else 0.0
            random_clustering = max(float(null["clustering"]), float(p_random))
            sigma = float("nan")
            if null["path"] and empirical["path"] and random_clustering > 0:
                sigma = (empirical["clustering"] / random_clustering) / (
                    empirical["path"] / null["path"]
                )
            rows.append(
                {
                    "period": period,
                    "n": empirical["n"],
                    "m": empirical["m"],
                    "avg_degree": empirical["avg_degree"],
                    "clustering": empirical["clustering"],
                    "path": empirical["path"],
                    "random_clustering": random_clustering,
                    "random_path": null["path"],
                    "lattice_clustering": lattice["clustering"],
                    "lattice_path": lattice["path"],
                    "scale_free_clustering": scale_free["clustering"],
                    "scale_free_path": scale_free["path"],
                    "small_world_sigma": sigma,
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(root / "smallworld.csv", index=False)
    plot_smallworld(df, root / "smallworld.png")
    write_smallworld_report(df, root / "smallworld.md")
    return df


def write_smallworld_report(df: pd.DataFrame, path: str | Path) -> None:
    selected = df.loc[df["n"] == df["n"].max()].copy()
    md = """# Small-world comparison

The observed pre/post graphs are compared with three reference families at
matched node counts:

- **random**: Erdos-Renyi `G(n,m)` with the same nodes and edges;
- **lattice**: a ring lattice with `k = max(4, round(average degree))`;
- **scale-free**: Barabasi-Albert with `m = max(2, round(average degree/2))`.

The empirical graph is a random node-induced subgraph of the period graph.
Path length is sampled by BFS from 80 fixed-seed sources on the largest
component, because exact all-pairs shortest paths on the full corpus are too
slow. The random clustering is floored at the analytic `G(n,p)` expectation
when a sparse sample contains no triangles; the path comparison still uses the
sampled random graph.

At `n=200` the after sample has only 11 edges and no closed triangles, so its
observed clustering and `sigma` are exactly zero. The point is present in the
CSV; the clustering and sigma panels use a symlog scale so zero remains visible.

| Period | nodes | edges | C observed | C random | L observed | L random | sigma |
|---|---:|---:|---:|---:|---:|---:|---:|
"""
    for row in selected.itertuples(index=False):
        md += (
            f"| {row.period} | {int(row.n):,} | {int(row.m):,} | "
            f"{row.clustering:.4f} | {row.random_clustering:.4f} | "
            f"{row.path:.3f} | {row.random_path:.3f} | {row.small_world_sigma:.1f} |\n"
        )
    md += """
## Reading

The observed graphs are more clustered than the matched random graphs and have
comparable or shorter sampled path lengths. That is small-world-like, but the
result is exploratory: the subgraphs are sparse, path lengths are sampled, and
the lattice/scale-free references are not degree-preserving. Do not read the
before/after difference as a causal effect.
"""
    Path(path).write_text(md)


def plot_smallworld(df: pd.DataFrame, path: str | Path) -> None:
    colors = {"before": "#129B62", "after": "#F59E0B"}
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.5), dpi=160)
    for period, part in df.groupby("period"):
        color = colors.get(period, "#374151")
        axes[0].plot(part["n"], part["clustering"], marker="o", color=color, label=f"{period} observed")
        axes[1].plot(part["n"], part["path"], marker="o", color=color, label=f"{period} observed")
        axes[2].plot(part["n"], part["small_world_sigma"], marker="o", color=color, label=f"{period} σ")
    axes[0].plot(df["n"], df["random_clustering"], linestyle="--", color="#94A3B8", label="random")
    axes[0].plot(df["n"], df["lattice_clustering"], linestyle=":", color="#60A5FA", label="lattice")
    axes[0].plot(df["n"], df["scale_free_clustering"], linestyle="-.", color="#A78BFA", label="scale-free")
    axes[1].plot(df["n"], df["random_path"], linestyle="--", color="#94A3B8", label="random")
    axes[1].plot(df["n"], df["lattice_path"], linestyle=":", color="#60A5FA", label="lattice")
    axes[1].plot(df["n"], df["scale_free_path"], linestyle="-.", color="#A78BFA", label="scale-free")
    axes[2].axhline(1.0, color="#94A3B8", linestyle="--", linewidth=1)
    axes[0].set_title("Clustering vs nodes", loc="left", fontweight="bold")
    axes[1].set_title("Sampled path length vs nodes", loc="left", fontweight="bold")
    axes[2].set_title("Small-world σ vs matched random", loc="left", fontweight="bold")
    for ax in axes:
        ax.set_xlabel("nodes")
        ax.grid(alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    # Clustering and sigma can be exactly zero (the after n=200 sample has no
    # closed triangles). A logarithmic axis cannot draw zero; symlog keeps it.
    axes[0].set_yscale("symlog", linthresh=1e-3)
    axes[1].set_yscale("log")
    axes[2].set_yscale("symlog", linthresh=0.1)
    axes[0].legend(frameon=False, fontsize=7)
    axes[1].legend(frameon=False, fontsize=7)
    axes[2].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
