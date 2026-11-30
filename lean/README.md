# Graph measures in Lean

This package mirrors the graph vocabulary in `src/argus_case/topology.py`.
It formalises finite simple undirected graphs, degree, total degree, average
degree, density, directed graphs, reciprocal arcs and reciprocity, and proves
the basic invariants used by the empirical analysis.

The toolchain and mathlib come from the flake, following the same
`leanPackages`/Lake-override approach as `../lean-llvm`.

```bash
./check.sh
```

`GraphMetricsTest` is a default target, so `lake build` also checks the triangle
fixture, reciprocity bounds and degree bound. `check.sh` evaluates the same
fixture through Lean and compares it with the networkx values in
`scripts/check_lean_fixture.py`.

The package deliberately does not claim a formalisation of transitivity,
community structure or shortest paths yet. Those are empirical measures in the
Python report and are candidates for the next Lean slice.
