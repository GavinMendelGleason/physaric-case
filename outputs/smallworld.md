# Small-world comparison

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
| before | 2,000 | 2,284 | 0.0738 | 0.0011 | 3.853 | 8.890 | 149.0 |
| after | 2,000 | 2,098 | 0.0775 | 0.0010 | 4.601 | 9.784 | 157.0 |

## Reading

The observed graphs are more clustered than the matched random graphs and have
comparable or shorter sampled path lengths. That is small-world-like, but the
result is exploratory: the subgraphs are sparse, path lengths are sampled, and
the lattice/scale-free references are not degree-preserving. Do not read the
before/after difference as a causal effect.
