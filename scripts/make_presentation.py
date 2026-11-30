#!/usr/bin/env python3
"""Build the 15-minute Physaric case presentation from pipeline outputs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DEST = ROOT / "docs" / "presentation.pdf"
PNG_DIR = ROOT / "docs" / "slides"
W, H = 1920, 1080
BG = (11, 15, 20)
PANEL = (21, 27, 35)
BORDER = (42, 52, 65)
FG = (245, 247, 250)
MUTED = (154, 164, 178)
GREEN = (52, 211, 153)
ORANGE = (251, 146, 60)
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"


def finding_chart(metric: str = "reciprocity") -> Path | None:
    monthly_path = OUT / "monthly_metrics.csv"
    if not monthly_path.exists():
        return None
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    monthly = pd.read_csv(monthly_path)
    if monthly.empty:
        return None
    labels = pd.to_datetime(monthly["month"]).dt.strftime("%b").tolist()
    values = monthly[metric] if metric in monthly.columns else monthly["messages"]
    title = "Monthly internal-tie reciprocity, 2001" if metric == "reciprocity" else "Monthly internal messages, 2001"
    ylabel = "reciprocity" if metric == "reciprocity" else "messages"
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=160)
    ax.plot(range(len(monthly)), values, color="#129B62", marker="o", linewidth=2.4, markersize=5)
    ax.axvline(7.0, color="#F59E0B", linestyle="--", linewidth=1.8)
    ax.text(7.1, values.max() * 0.92, "14 Aug", color="#B45309", fontsize=9, fontweight="bold")
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = PNG_DIR / "finding_chart.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def seasonal_chart() -> Path | None:
    path = OUT / "seasonal_topology.csv"
    if not path.exists():
        return None
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = pd.read_csv(path)
    names = {
        "pre_summer": "Pre-summer",
        "summer": "Summer",
        "post": "Post-Aug",
        "late": "Late",
    }
    data["label"] = data["period"].map(names).fillna(data["period"])
    fig, ax = plt.subplots(figsize=(7.8, 4.5), dpi=160)
    x = range(len(data))
    width = 0.36
    ax.bar([i - width / 2 for i in x], data["reciprocity"], width, color="#129B62", label="reciprocity")
    ax.bar([i + width / 2 for i in x], data["transitivity"], width, color="#94A3B8", label="transitivity")
    ax.set_xticks(list(x))
    ax.set_xticklabels(data["label"], fontsize=10)
    ax.set_ylabel("mean", fontsize=10)
    ax.set_title("Seasonal view: reciprocity and transitivity", loc="left", fontsize=12, fontweight="bold")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = PNG_DIR / "seasonal_topology.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def topology_effect_chart() -> Path | None:
    path = OUT / "topology_comparisons.csv"
    if not path.exists():
        return None
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = pd.read_csv(path)
    metrics = ["reciprocity", "transitivity", "density", "avg_degree", "max_k_core", "degree_gini"]
    selected = data.loc[data["metric"].isin(metrics)].copy()
    if selected.empty:
        return None
    order = {m: i for i, m in enumerate(metrics)}
    selected["order"] = selected["metric"].map(order)
    selected = selected.sort_values("order", ascending=False)
    labels = {
        "reciprocity": "reciprocity",
        "transitivity": "transitivity",
        "density": "density",
        "avg_degree": "avg degree",
        "max_k_core": "max k-core",
        "degree_gini": "degree Gini",
    }
    sig = (selected["p_value"] < 0.05) & ((selected["ci_low"] > 0) | (selected["ci_high"] < 0))
    colors = ["#129B62" if v else "#94A3B8" for v in sig]
    fig, ax = plt.subplots(figsize=(7.8, 4.5), dpi=160)
    y = range(len(selected))
    ax.barh(list(y), selected["percent_change"], color=colors, height=0.58)
    ax.axvline(0, color="#111827", linewidth=1)
    ax.set_yticks(list(y))
    ax.set_yticklabels([labels.get(m, m) for m in selected["metric"]], fontsize=10)
    ax.set_xlabel("relative change after event (%)", fontsize=10)
    ax.set_title("Topology changed; size controls stayed flat", loc="left", fontsize=12, fontweight="bold")
    for yi, (_, row) in zip(y, selected.iterrows()):
        xval = row["percent_change"]
        shown = 0.0 if abs(xval) < 0.05 else xval
        ax.text(shown + (0.8 if shown >= 0 else -0.8), yi, f"{shown:+.1f}%  p={row['p_value']:.3g}",
                va="center", ha="left" if shown >= 0 else "right", fontsize=8.5, color="#334155")
    ax.set_xlim(-12, 48)
    ax.grid(axis="x", alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = PNG_DIR / "topology_effect.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def clique_chart() -> Path | None:
    path = OUT / "clique_normalized_scores.csv"
    if not path.exists():
        return None
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    data = pd.read_csv(path, parse_dates=["day"])
    data = data.loc[data["day"].dt.year == 2001].copy()
    if data.empty:
        return None
    data["threshold"] = (
        data["cliques_per_1k_messages"].rolling(90, min_periods=30).quantile(0.99).shift(1)
    )
    alarm_col = "alarm_cliques_per_1k_messages_0.99"
    alarms = data.loc[data[alarm_col]] if alarm_col in data else data.iloc[0:0]
    fig, ax = plt.subplots(figsize=(9.8, 5.0), dpi=160)
    ax.plot(data["day"], data["cliques_per_1k_messages"], color="#129B62", linewidth=1.8,
            label="active cliques / 1k messages")
    ax.plot(data["day"], data["threshold"], color="#F59E0B", linewidth=1.7, linestyle="--",
            label="prior 90d 99th-percentile threshold")
    if len(alarms):
        ax.scatter(alarms["day"], alarms["cliques_per_1k_messages"], s=28, color="#DC2626",
                   zorder=5, label="alarm day")
    alarm_day = pd.Timestamp("2001-11-29")
    collapse = pd.Timestamp("2001-12-02")
    ax.axvline(collapse, color="#64748B", linewidth=1.4, linestyle=":")
    ax.text(collapse, 168, "2 Dec filing", color="#475569", fontsize=8.5, ha="left", va="top")
    ax.annotate("29 Nov alarm\n3 days before", xy=(alarm_day, 127.9), xytext=(alarm_day - pd.Timedelta(days=65), 155),
                arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.5), color="#B91C1C",
                fontsize=9, fontweight="bold")
    ax.set_ylim(0, 180)
    ax.set_ylabel("cliques per 1,000 messages", fontsize=10)
    ax.set_title("Volume-normalized active-clique signal, 2001", loc="left", fontsize=12, fontweight="bold")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    out = PNG_DIR / "clique_normalized_signal.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap(d: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, maxw: int) -> list[str]:
    out, cur = [], ""
    for word in text.split():
        nxt = (cur + " " + word).strip()
        if d.textlength(nxt, font=f) <= maxw:
            cur = nxt
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(d: ImageDraw.ImageDraw, text: str, x: int, y: int, maxw: int, f: ImageFont.FreeTypeFont, fill=FG, lh=None) -> int:
    lh = lh or int(f.size * 1.3)
    for line in wrap(d, text, f, maxw):
        d.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def base(n: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=GREEN)
    d.text((W - 140, H - 54), f"{n:02d}", font=font(FR, 22), fill=MUTED)
    return im, d


def get_finding() -> dict:
    p = OUT / "finding.json"
    if not p.exists():
        return {}
    data = json.loads(p.read_text())
    return data.get("primary") or {}


def get_summary() -> dict:
    p = OUT / "summary.json"
    return json.loads(p.read_text()) if p.exists() else {}


def build() -> None:
    summary = get_summary()
    ingest = summary.get("ingest", {})
    primary = get_finding()
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    slides: list[Image.Image] = []

    # 1
    im, d = base(1)
    d.text((120, 180), "What Enron's network", font=font(FB, 90), fill=FG)
    d.text((120, 285), "knew before Enron did", font=font(FB, 90), fill=GREEN)
    d.text((124, 430), "A header-only communication-network case for Argus.", font=font(FR, 34), fill=FG)
    d.text((124, 500), "Pseudonymised. Reproducible. One command.", font=font(FR, 28), fill=MUTED)
    d.line([124, 640, 760, 640], fill=ORANGE, width=6)
    d.text((124, 690), "Gavin Mendel-Gleason", font=font(FS, 30), fill=FG)
    d.text((124, 735), "Physaric engineering case · 30 November 2026", font=font(FR, 25), fill=MUTED)
    slides.append(im)

    # 2
    im, d = base(2)
    d.text((120, 80), "The rule: content never enters", font=font(FB, 58), fill=FG)
    d.text((120, 155), "Headers only. The parser is an allowlist, not a filter after the fact.", font=font(FR, 27), fill=MUTED)
    bullets = [
        ("Read", "Stop at the first blank line. Never read the body."),
        ("Allow", "From, To, Cc, Bcc, Date, Message-ID and X- variants."),
        ("Discard", "Subject, folders, file names, MIME headers and attachments."),
        ("Transient", "Names and addresses are held only for resolution and HMAC."),
        ("Prove", "A sentinel-body test asserts the body never reaches the record."),
    ]
    y = 260
    for label, text in bullets:
        d.text((140, y), label.upper(), font=font(FS, 24), fill=GREEN)
        y = para(d, text, 360, y - 2, 1350, font(FR, 28), FG, 37) + 24
    slides.append(im)

    # 3
    im, d = base(3)
    d.text((120, 80), "Pipeline", font=font(FB, 58), fill=FG)
    d.text((120, 155), "One command from raw maildir to finding and risk report.", font=font(FR, 27), fill=MUTED)
    steps = [
        ("Header allowlist", "stop at blank line"),
        ("Identity resolution", "multi-token, same org root"),
        ("HMAC pseudonyms", "stable, keyed, no raw output"),
        ("Edge table", "Parquet, deduped"),
        ("Temporal graph", "monthly and weekly 2001"),
        ("Finding + risk", "CI, p-value, k-anonymity"),
    ]
    for i, (head, sub) in enumerate(steps):
        x = 130 + (i % 3) * 600
        y = 270 + (i // 3) * 300
        d.rounded_rectangle([x, y, x + 540, y + 220], radius=20, fill=PANEL, outline=BORDER, width=2)
        d.text((x + 28, y + 30), head, font=font(FS, 29), fill=GREEN if i < 3 else ORANGE)
        para(d, sub, x + 28, y + 95, 480, font(FR, 24), MUTED)
    d.text((120, 930), f"{ingest.get('files_seen', 0):,} files · {ingest.get('messages_kept', 0):,} messages · {ingest.get('edges_kept', 0):,} edges", font=font(FS, 30), fill=FG)
    slides.append(im)

    # 4
    im, d = base(4)
    d.text((120, 80), "The signal starts before the event", font=font(FB, 54), fill=FG)
    d.text((120, 150), "Monthly residuals after removing trend and annual seasonality; fit through July 2001.", font=font(FR, 24), fill=MUTED)
    chart = ROOT / "docs" / "slides" / "05-seasonal-preview.png"
    if not chart.exists():
        chart = OUT / "seasonal_adjusted.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1540, 740))
        im.paste(img, (170, 220))
    d.text((160, 990), "Messages, active nodes, ties and reciprocity are below trend before 14 August; reciprocity recovers afterward.", font=font(FR, 21), fill=MUTED)
    d.text((160, 1025), "2000 shows a similar summer dip. The pre-event decline is not a unique event alarm.", font=font(FS, 21), fill=ORANGE)
    slides.append(im)

    # 5
    im, d = base(5)
    d.text((120, 80), "The longer view: 1999-2002", font=font(FB, 58), fill=FG)
    d.text((120, 155), "The 2001 shape is not an isolated year; 1999 is sparse and 2002 is partial.", font=font(FR, 27), fill=MUTED)
    chart = OUT / "monthly_network_long.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1600, 720))
        im.paste(img, (160, 225))
    d.text((160, 970), "Orange line: 14 August 2001. 1999 has low coverage; 2002 is a partial year.", font=font(FR, 22), fill=MUTED)
    d.text((160, 1005), "2000 no-crisis reciprocity 0.118 → 0.137; 2001 0.104 → 0.167: same direction.", font=font(FR, 20), fill=ORANGE)
    slides.append(im)

    # 6
    im, d = base(6)
    d.text((120, 80), "Could a blinded detector have flagged it?", font=font(FB, 54), fill=FG)
    d.text((120, 150), "Graph-only change-point score; the event date is used only after scoring.", font=font(FR, 26), fill=MUTED)
    chart = OUT / "blinded_changepoints.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1600, 560))
        im.paste(img, (160, 220))
    d.text((160, 800), "Top five: Jun 2001, Sep 2001, Aug 2001, Jul 2000, Apr 2001. August ranks third.", font=font(FS, 24), fill=FG)
    d.text((160, 842), "2000 no-crisis reciprocity: 0.118 → 0.137; 2001: 0.104 → 0.167. Same direction; DiD 0.026.", font=font(FR, 22), fill=MUTED)
    d.text((160, 884), "Post-hoc, not a prospective predictor; deep forecasting is not defensible at this sample size.", font=font(FR, 22), fill=ORANGE)
    slides.append(im)

    # 7
    im, d = base(7)
    d.text((120, 80), "What survives controls?", font=font(FB, 58), fill=FG)
    d.text((120, 155), "Fixed cohort, executive exposure and degree-preserving nulls.", font=font(FR, 27), fill=MUTED)
    chart = OUT / "exposure_event_study.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1080, 390))
        im.paste(img, (80, 245))
    d.text((1210, 245), "Fixed cohort (7,296 people)", font=font(FS, 28), fill=GREEN)
    lines = [
        ("Reciprocity", "+27.2%, p=0.009"),
        ("Transitivity", "+28.2%, p=0.013"),
        ("Degree-null z", "358 / 112 before; 630 / 132 after"),
        ("2000 exposed", "+4.06 vs +0.11 unexposed"),
        ("2001 exposed", "+0.09 vs -0.04 unexposed"),
    ]
    y = 300
    for label, value in lines:
        d.text((1210, y), label, font=font(FS, 21), fill=FG)
        y = para(d, value, 1460, y, 360, font(FR, 21), MUTED, 30) + 18
    d.text((1210, 670), "Structure survives coverage; event-specific exposure does not.", font=font(FS, 23), fill=ORANGE)
    slides.append(im)

    # 8
    im, d = base(8)
    d.text((120, 80), "Dyad-level: no unique alarm", font=font(FB, 56), fill=FG)
    d.text((120, 150), "Inner = both endpoints were direct contacts of Lay/Skilling; dotted 2000, solid 2001.", font=font(FR, 24), fill=MUTED)
    chart = OUT / "dyad_event_study.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1480, 760))
        im.paste(img, (170, 220))
    d.text((160, 1000), "2001 inner turn-taking rises after +1; 2000 inner also moves. No pre-event break unique to 2001.", font=font(FR, 22), fill=ORANGE)
    slides.append(im)

    # 9
    im, d = base(9)
    d.text((120, 80), "One candidate alarm: critical slowing", font=font(FB, 52), fill=FG)
    d.text((120, 150), "Variance and lag-1 autocorrelation of reciprocity before the event.", font=font(FR, 24), fill=MUTED)
    d.text((120, 210), "Raw monthly: variance 0.000140 → 0.000468 (3.3×); lag −0.565 → +0.535", font=font(FS, 22), fill=GREEN)
    d.text((120, 250), "Weekly residual: variance 0.000553 → 0.000130 (lower); lag +0.069 → +0.302", font=font(FS, 22), fill=ORANGE)
    chart = OUT / "seasonal_adjusted.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1640, 500))
        im.paste(img, (140, 315))
    d.text((120, 850), "Verdict: the raw variance signal does not survive seasonal adjustment.", font=font(FS, 24), fill=ORANGE)
    d.text((120, 890), "Candidate only; not a predictor or alarm.", font=font(FR, 23), fill=MUTED)
    slides.append(im)

    # 10
    im, d = base(10)
    d.text((120, 80), "The signal: three days before", font=font(FB, 54), fill=FG)
    d.text((120, 150), "Active cliques per 1,000 messages; threshold uses only the prior 90 days.", font=font(FR, 25), fill=MUTED)
    chart = clique_chart()
    if chart:
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1540, 700))
        im.paste(img, (170, 220))
    d.text((160, 970), "29 Nov 2001: 127.9 vs 127.05 threshold · 2 Dec bankruptcy filing", font=font(FS, 24), fill=GREEN)
    d.text((160, 1012), "18 alarm days in 2001; 6 in 2000. Candidate for review, not a deployable alarm.", font=font(FR, 21), fill=ORANGE)
    slides.append(im)

    # 11
    im, d = base(11)
    d.text((120, 80), "Method: active cliques, normalized", font=font(FB, 52), fill=FG)
    d.text((120, 155), "The unit is a complete group, not an edge; the score is group formation per message.", font=font(FR, 25), fill=MUTED)
    steps = [
        ("1  Build", "Daily internal graph. Nodes are people; an edge is a direct email."),
        ("2  Count", "Maximal complete subgraphs of size at least three. Every member has direct contact with every other member."),
        ("3  Normalize", "Active cliques ÷ messages × 1,000. This removes the raw volume spike."),
        ("4  Threshold", "Prior 90-day 99th percentile. Walk forward; no future data and no event date in the score."),
    ]
    y = 260
    for head, body in steps:
        d.text((140, y), head.upper(), font=font(FS, 25), fill=GREEN)
        y = para(d, body, 390, y - 2, 1360, font(FR, 27), FG, 36) + 22
    d.rounded_rectangle([120, 760, 1800, 930], radius=20, fill=PANEL, outline=BORDER, width=2)
    d.text((150, 785), "Result", font=font(FS, 27), fill=GREEN)
    d.text((330, 787), "29 Nov 2001: 127.9 vs 127.05 · three days before the 2 Dec filing.", font=font(FS, 25), fill=FG)
    d.text((150, 840), "Limits", font=font(FS, 27), fill=ORANGE)
    d.text((330, 842), "Margin 0.84; q=0.995 misses. 18 alarms in 2001, 6 in 2000.", font=font(FR, 23), fill=MUTED)
    d.text((330, 882), "Candidate for human review; not a deployable catastrophe alarm.", font=font(FS, 23), fill=ORANGE)
    d.text((120, 965), "Method lineage: Zenk & Stadtfeld (2010), dynamic email-network change.", font=font(FR, 18), fill=MUTED)
    slides.append(im)

    # 12
    im, d = base(12)
    d.text((120, 80), "Topology, not just volume", font=font(FB, 58), fill=FG)
    d.text((120, 155), "Reciprocity and closure rose; density and size controls stayed flat.", font=font(FR, 27), fill=MUTED)
    seasonal = seasonal_chart()
    if seasonal:
        img = Image.open(seasonal).convert("RGB")
        img.thumbnail((860, 470))
        im.paste(img, (90, 260))
    effect = topology_effect_chart()
    if effect:
        img = Image.open(effect).convert("RGB")
        img.thumbnail((860, 470))
        im.paste(img, (980, 260))
    d.text((110, 770), "Seasonal means: summer dip, post recovery.", font=font(FR, 23), fill=MUTED)
    d.text((990, 770), "Green = p<0.05 and CI excludes zero.", font=font(FR, 23), fill=MUTED)
    d.text((110, 815), "June placebo is not significant; event timing is not a clean experiment.", font=font(FS, 23), fill=ORANGE)
    slides.append(im)

    # 13
    im, d = base(13)
    d.text((120, 80), "Small-world? Compare, don't name", font=font(FB, 58), fill=FG)
    d.text((120, 155), "Pre/post graphs versus matched random, lattice and scale-free references.", font=font(FR, 27), fill=MUTED)
    chart = OUT / "smallworld.png"
    if chart.exists():
        img = Image.open(chart).convert("RGB")
        img.thumbnail((1700, 610))
        im.paste(img, (110, 250))
    d.text((120, 900), "Sampled BFS paths; sparse induced subgraphs; exploratory, not a causal comparison.", font=font(FR, 23), fill=MUTED)
    slides.append(im)

    # 14
    im, d = base(14)
    d.text((120, 80), "Risk: pseudonyms are not anonymity", font=font(FB, 58), fill=FG)
    d.text((120, 155), "The network is a behavioural fingerprint. Test it, report it, mitigate it.", font=font(FR, 27), fill=MUTED)
    d.rounded_rectangle([120, 250, 900, 760], radius=22, fill=PANEL, outline=BORDER, width=2)
    d.text((150, 280), "What we test", font=font(FS, 32), fill=GREEN)
    tests = [
        "Raw email-shaped strings in output",
        "k-anonymity over volume, degree, activity, timing",
        "Exact monthly activity-vector linkage",
        "Mitigated view: quarters, coarse bins, suppression",
    ]
    y = 350
    for t in tests:
        y = para(d, "— " + t, 150, y, 700, font(FR, 25), FG) + 18
    d.rounded_rectangle([980, 250, 1800, 760], radius=22, fill=PANEL, outline=BORDER, width=2)
    d.text((1010, 280), "What we found", font=font(FS, 32), fill=ORANGE)
    findings = [
        "All people: 18.8% unique by monthly activity.",
        "Retained cohort: 84.1% monthly, 74.8% quarterly.",
        "Minimum k is still 1; not a release guarantee.",
        "Real deployment: DPIA, works council, ISO 27001.",
    ]
    y = 350
    for t in findings:
        y = para(d, "— " + t, 1010, y, 730, font(FR, 25), FG) + 18
    slides.append(im)

    # 15
    im, d = base(15)
    d.text((120, 80), "Limits and trade-offs", font=font(FB, 58), fill=FG)
    items = [
        ("Corpus", "Senior-staff archive, not a census. Missing messages and aliases."),
        ("Identity", "Conservative merge under-merges; safer than false joins."),
        ("Finding", "Reciprocity rises after the split, but the June placebo is not significant; not causal."),
        ("Volume", "Message volume is summer-confounded and is only a comparison."),
        ("Privacy", "Person-level behaviour is identifying; release aggregates or DP."),
        ("Scope", "Headers only by design; no topic or content analysis."),
    ]
    y = 240
    for head, body in items:
        d.text((140, y), head, font=font(FS, 30), fill=GREEN)
        y = para(d, body, 400, y, 1350, font(FR, 27), FG) + 30
    slides.append(im)

    # 16
    im, d = base(16)
    d.text((120, 80), "What I would do at Physaric", font=font(FB, 58), fill=FG)
    d.text((120, 155), "Formalise the flow model; test the data against it.", font=font(FR, 27), fill=MUTED)
    left = [
        "Define the finite graph vocabulary in Lean 4 + mathlib",
        "Prove degree, density and reciprocity invariants",
        "Keep the Python implementation as the empirical instrument",
        "Flag stochastic assumptions as testable hypotheses",
    ]
    right = [
        "Ingest pseudonymised M365/Slack metadata",
        "Check missing edges, sampling bias and confounding",
        "Compare production against the Lean reference",
        "Measure error against stated bounds",
    ]
    d.rounded_rectangle([120, 250, 900, 760], radius=22, fill=PANEL, outline=BORDER, width=2)
    d.text((150, 280), "Lean", font=font(FS, 34), fill=GREEN)
    y = 350
    for t in left:
        y = para(d, "— " + t, 150, y, 700, font(FR, 24), FG) + 18
    d.rounded_rectangle([980, 250, 1800, 760], radius=22, fill=PANEL, outline=BORDER, width=2)
    d.text((1010, 280), "Data", font=font(FS, 34), fill=ORANGE)
    y = 350
    for t in right:
        y = para(d, "— " + t, 1010, y, 730, font(FR, 24), FG) + 18
    d.text((120, 840), "Data is not proved. The model is proved; the data is checked against it.", font=font(FS, 31), fill=FG)
    slides.append(im)

    # 17
    im, d = base(17)
    d.text((120, 180), "Headers only.", font=font(FB, 78), fill=FG)
    d.text((120, 285), "A pre-event decline.", font=font(FB, 74), fill=GREEN)
    d.text((120, 380), "A failed event-specific predictor.", font=font(FB, 58), fill=ORANGE)
    d.text((120, 470), "A risk assessment that says what it cannot protect.", font=font(FB, 42), fill=FG)
    d.text((120, 570), "One command. Tests included. No raw identifiers in outputs.", font=font(FR, 30), fill=MUTED)
    d.line([120, 640, 760, 640], fill=ORANGE, width=6)
    d.text((120, 690), "Gavin Mendel-Gleason", font=font(FS, 30), fill=FG)
    d.text((120, 735), "Repository · decision record · AI workflow · this deck", font=font(FR, 25), fill=MUTED)
    slides.append(im)

    for i, slide in enumerate(slides, 1):
        slide.save(PNG_DIR / f"{i:02d}.png")

    slides[0].save(
        ROOT / "docs" / "presentation-full.pdf",
        save_all=True,
        append_images=slides[1:],
        resolution=144.0,
    )

    # Predictive cut: title, pre-event signal, blinded detector, dyad alarm,
    # critical-slowing candidate, normalized-clique signal + method, closing.
    # The full deck is preserved separately.
    selected_indices = [0, 3, 5, 7, 8, 9, 10, 16]
    selected: list[Image.Image] = []
    for new_number, index in enumerate(selected_indices, 1):
        slide = slides[index].copy()
        draw = ImageDraw.Draw(slide)
        draw.rectangle([W - 180, H - 70, W, H], fill=BG)
        draw.text((W - 140, H - 54), f"{new_number:02d}", font=font(FR, 22), fill=MUTED)
        selected.append(slide)
        slide.save(PNG_DIR / f"predictive-{new_number:02d}.png")
    selected[0].save(DEST, save_all=True, append_images=selected[1:], resolution=144.0)
    print(DEST)


if __name__ == "__main__":
    build()
