import networkx as nx

from argus_case.smallworld import metrics


def test_complete_graph_metrics():
    g = nx.complete_graph(4)
    result = metrics(g)
    assert result["n"] == 4
    assert result["m"] == 6
    assert result["clustering"] == 1.0
    assert result["path"] == 1.0
