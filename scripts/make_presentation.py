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
    ax.text(7.1, values.max() * 0.92, "15 Aug", color="#B45309", fontsize=9, fontweight="bold")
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
    d.text((120, 80), "One finding", font=font(FB, 58), fill=FG)
    if primary:
        metric = primary.get("metric", "reciprocity")
        label = primary.get("label", metric)
        fmt = lambda v: f"{v:,.4f}" if abs(v) < 10 else f"{v:,.2f}"
        d.text((120, 155), f"Primary metric: {label} (weekly mean)", font=font(FR, 27), fill=MUTED)
        d.text((120, 230), f"{fmt(primary.get('early_mean', 0))} → {fmt(primary.get('late_mean', 0))}", font=font(FB, 58), fill=FG)
        d.text((120, 310), f"{primary.get('percent_change', 0):+.1f}%", font=font(FB, 54), fill=ORANGE)
        d.text((120, 390), f"95% CI [{primary.get('ci_low', 0):+.4f}, {primary.get('ci_high', 0):+.4f}]  ·  p={primary.get('p_value', 1):.3g}", font=font(FR, 26), fill=MUTED)
        d.text((120, 450), f"Confidence: {primary.get('confidence', 'exploratory')}", font=font(FS, 28), fill=GREEN)
        para(d, "Weekly pre/post means; the chart is monthly. Volume is seasonally confounded and is a comparison. Observational, not causal.", 120, 520, 760, font(FR, 24), MUTED)
    else:
        d.text((120, 230), "Insufficient weekly data for a finding.", font=font(FS, 34), fill=ORANGE)
    chart = finding_chart(primary.get("metric", "reciprocity") if primary else "reciprocity")
    if chart:
        img = Image.open(chart).convert("RGB")
        img.thumbnail((900, 520))
        im.paste(img, (930, 250))
    slides.append(im)

    # 5
    im, d = base(5)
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

    # 6
    im, d = base(6)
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

    # 7
    im, d = base(7)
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

    # 8
    im, d = base(8)
    d.text((120, 180), "Headers only.", font=font(FB, 78), fill=FG)
    d.text((120, 285), "A graph finding with evidence.", font=font(FB, 74), fill=GREEN)
    d.text((120, 390), "A risk assessment that says what it cannot protect.", font=font(FB, 50), fill=FG)
    d.text((120, 520), "One command. Tests included. No raw identifiers in outputs.", font=font(FR, 30), fill=MUTED)
    d.line([120, 640, 760, 640], fill=ORANGE, width=6)
    d.text((120, 690), "Gavin Mendel-Gleason", font=font(FS, 30), fill=FG)
    d.text((120, 735), "Repository · decision record · AI workflow · this deck", font=font(FR, 25), fill=MUTED)
    slides.append(im)

    for i, slide in enumerate(slides, 1):
        slide.save(PNG_DIR / f"{i:02d}.png")
    slides[0].save(DEST, save_all=True, append_images=slides[1:], resolution=144.0)
    print(DEST)


if __name__ == "__main__":
    build()
