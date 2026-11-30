#!/usr/bin/env python3
"""Cross-check Lean fixture values against the Python graph implementation."""

from __future__ import annotations

import re
import sys

import networkx as nx

NUM = re.compile(r"^-?(?:\d+(?:\.\d+)?|\.\d+)$")


def main() -> int:
    raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    values = [line.strip() for line in raw.splitlines() if NUM.match(line.strip())]
    if len(values) < 7:
        print(f"expected 7 numeric Lean outputs, got {values!r}", file=sys.stderr)
        return 1
    # The fixture is the complete graph K3 and the complete directed graph on
    # three vertices; the path has one-way arcs only.
    g = nx.Graph()
    g.add_edges_from([(0, 1), (1, 2), (0, 2)])
    d = nx.DiGraph()
    d.add_edges_from([(0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)])
    p = nx.DiGraph()
    p.add_edges_from([(0, 1), (1, 2)])
    expected = [
        g.number_of_edges(),
        g.degree(0),
        sum(dict(g.degree()).values()),
        2 * g.number_of_edges() / g.number_of_nodes(),
        nx.density(g),
        nx.reciprocity(d),
        nx.reciprocity(p),
    ]
    actual = [float(v) for v in values[-7:]]
    ok = True
    for got, want in zip(actual, expected):
        if abs(got - want) > 1e-9:
            ok = False
            print(f"mismatch: Lean={got} Python={want}", file=sys.stderr)
    if not ok:
        return 1
    print("Lean fixture matches Python graph values")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
