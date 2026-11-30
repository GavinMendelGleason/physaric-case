import pandas as pd

from argus_case.network import monthly_metrics, weekly_metrics
from argus_case.risk import k_anonymity, person_features, scan_for_raw_email
from argus_case.topology import TOPOLOGY_METRICS, metrics_for_group


def make_events():
    rows = [
        ("m1", "2001-01-02T10:00:00Z", "P_a", "P_b", True),
        ("m2", "2001-01-03T10:00:00Z", "P_b", "P_a", True),
        ("m3", "2001-02-03T10:00:00Z", "P_a", "P_c", True),
        ("m4", "2001-02-04T10:00:00Z", "P_c", "P_b", True),
        ("m5", "2001-02-05T10:00:00Z", "P_a", "P_d", False),
    ]
    df = pd.DataFrame(rows, columns=["message_key", "sent_at", "sender_id", "recipient_id", "internal_edge"])
    df["sent_at"] = pd.to_datetime(df["sent_at"], utc=True)
    df["recipient_type"] = "to"
    df["sender_org"] = "O_x"
    df["recipient_org"] = "O_x"
    df["sender_internal"] = True
    df["recipient_internal"] = df["internal_edge"]
    return df


def test_monthly_metrics():
    m = monthly_metrics(make_events())
    assert m["month"].tolist() == ["2001-01", "2001-02"]
    assert m.loc[0, "messages"] == 2
    assert m.loc[0, "active_nodes"] == 2
    assert m.loc[1, "active_nodes"] == 3


def test_weekly_metrics():
    w = weekly_metrics(make_events())
    assert len(w) == 2
    assert w["messages"].sum() == 4
    assert set(TOPOLOGY_METRICS).issubset(w.columns)


def test_topology_measures():
    metrics = metrics_for_group(make_events().loc[lambda d: d["internal_edge"]])
    assert metrics["active_nodes"] == 3
    assert metrics["edges"] == 3
    assert metrics["density"] == 1.0
    assert metrics["avg_degree"] == 2.0
    assert metrics["largest_component_share"] == 1.0
    assert metrics["transitivity"] == 1.0
    assert metrics["max_k_core"] == 2.0
    assert metrics["degree_gini"] == 0.0
    assert metrics["reciprocity"] == 0.5


def test_risk_overview():
    e = make_events()
    f = person_features(e)
    assert set(f["person_id"]) == {"P_a", "P_b", "P_c", "P_d"}
    assert scan_for_raw_email(e) == 0
    k = k_anonymity(f)
    assert k.n_people == 4
    assert k.min_k >= 1
