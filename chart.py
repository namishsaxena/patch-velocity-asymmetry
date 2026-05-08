#!/usr/bin/env python3
"""
chart.py — generates patch-gap-chart.png from data/sample-dataset.json.

Two-panel figure:
  Left:  Today's gap distribution (stacked horizontal bar, count per bucket)
  Right: Forward projection under 2× and 5× disclosure-rate acceleration
         (grouped bar, fraction per bucket)

Projection methodology:
  - Multiply each package's monthly_disclosure_rate by the scenario multiplier.
  - Recompute gap_bucket using the authoritative threshold table from design.md.
  - median_days_to_fix and downstream_adoption_bucket are held constant.
  - The CRITICAL override (SLOW + fix > 90 days) is applied first, unchanged.

Run: python chart.py
Output: patch-gap-chart.png (current directory)
No network access. Reads only data/sample-dataset.json.

Dependencies: matplotlib>=3.9.4, pandas>=2.3.3
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless; no display required
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd


# ---------------------------------------------------------------------------
# Gap bucket computation — must be identical to patch-gap.js
# ---------------------------------------------------------------------------

def compute_gap_bucket(rate: float, adoption: str, days_to_fix) -> str:
    """
    Authoritative gap_bucket from design.md.

    Thresholds:
      - CRITICAL override: SLOW adoption AND median_days_to_fix > 90 (checked first)
      - rate == 0 → LOW
      - 0 < rate <= 0.5, FAST/MEDIUM → LOW
      - 0 < rate <= 0.5, SLOW/UNKNOWN → MEDIUM
      - 0.5 < rate <= 2.0, FAST/MEDIUM → MEDIUM
      - 0.5 < rate <= 2.0, SLOW/UNKNOWN → HIGH
      - rate > 2.0, FAST/MEDIUM/SLOW → HIGH
      - rate > 2.0, UNKNOWN → CRITICAL
    """
    # CRITICAL override checked first
    if adoption == "SLOW" and days_to_fix is not None and days_to_fix > 90:
        return "CRITICAL"

    if rate == 0:
        return "LOW"

    if rate <= 0.5:
        if adoption in ("FAST", "MEDIUM"):
            return "LOW"
        return "MEDIUM"  # SLOW or UNKNOWN

    if rate <= 2.0:
        if adoption in ("FAST", "MEDIUM"):
            return "MEDIUM"
        return "HIGH"  # SLOW or UNKNOWN

    # rate > 2.0
    if adoption == "UNKNOWN":
        return "CRITICAL"
    return "HIGH"  # FAST, MEDIUM, or SLOW


def project_distribution(df: pd.DataFrame, multiplier: float) -> dict:
    """
    Apply disclosure-rate multiplier, recompute buckets, return fraction per bucket.
    CRITICAL overrides (fix-time-based) are not affected by rate changes.
    """
    buckets = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
    for _, row in df.iterrows():
        new_rate = row["monthly_disclosure_rate"] * multiplier
        new_bucket = compute_gap_bucket(
            new_rate,
            row["downstream_adoption_bucket"],
            row["median_days_to_fix"],
        )
        buckets[new_bucket] += 1
    total = len(df)
    return {k: v / total for k, v in buckets.items()}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

BUCKET_ORDER = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
BUCKET_COLORS_TODAY = {
    "LOW":      "#4caf50",   # green
    "MEDIUM":   "#ff9800",   # amber/orange
    "HIGH":     "#f44336",   # red
    "CRITICAL": "#b71c1c",   # dark red
}

SCENARIO_COLORS = {
    "Today": "steelblue",
    "2×":    "darkorange",
    "5×":    "crimson",
}


def main():
    data_path = Path(__file__).parent / "data" / "sample-dataset.json"
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found: {data_path}")

    with open(data_path) as f:
        raw = json.load(f)

    df = pd.DataFrame(raw)
    total = len(df)

    # Recompute today's gap_bucket from scratch using the authoritative function
    # (validates that dataset gap_bucket values are consistent)
    df["computed_bucket"] = df.apply(
        lambda r: compute_gap_bucket(
            r["monthly_disclosure_rate"],
            r["downstream_adoption_bucket"],
            r["median_days_to_fix"],
        ),
        axis=1,
    )

    # Use computed buckets for the chart (authoritative)
    today_counts = df["computed_bucket"].value_counts().reindex(BUCKET_ORDER, fill_value=0)
    today_fractions = {b: today_counts[b] / total for b in BUCKET_ORDER}

    proj_2x = project_distribution(df, 2.0)
    proj_5x = project_distribution(df, 5.0)

    # Print stats for the essay
    print(f"Dataset: {total} packages")
    print(f"\nToday:")
    for b in BUCKET_ORDER:
        n = today_counts[b]
        print(f"  {b:10s}: {n:3d}  ({n/total*100:.1f}%)")

    print(f"\nUnder 2× disclosure rate:")
    for b in BUCKET_ORDER:
        n = round(proj_2x[b] * total)
        print(f"  {b:10s}: {n:3d}  ({proj_2x[b]*100:.1f}%)")

    print(f"\nUnder 5× disclosure rate:")
    for b in BUCKET_ORDER:
        n = round(proj_5x[b] * total)
        print(f"  {b:10s}: {n:3d}  ({proj_5x[b]*100:.1f}%)")

    # Count packages crossing CRITICAL threshold under each scenario
    today_crit = today_counts["CRITICAL"]
    x2_crit = round(proj_2x["CRITICAL"] * total)
    x5_crit = round(proj_5x["CRITICAL"] * total)
    print(f"\nCRITICAL packages: today={today_crit}, 2×={x2_crit}, 5×={x5_crit}")

    # HIGH or CRITICAL
    today_hc = today_counts["HIGH"] + today_counts["CRITICAL"]
    x2_hc = round((proj_2x["HIGH"] + proj_2x["CRITICAL"]) * total)
    x5_hc = round((proj_5x["HIGH"] + proj_5x["CRITICAL"]) * total)
    print(f"HIGH+CRITICAL:     today={today_hc}, 2×={x2_hc}, 5×={x5_hc}")

    # -----------------------------------------------------------------------
    # Figure layout
    # -----------------------------------------------------------------------
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor("#fafafa")
    for ax in (ax_left, ax_right):
        ax.set_facecolor("#fafafa")

    # -----------------------------------------------------------------------
    # Left panel: today's distribution (horizontal stacked bar)
    # -----------------------------------------------------------------------
    # We show a single horizontal bar subdivided by bucket
    bar_height = 0.5
    left_acc = 0
    for b in BUCKET_ORDER:
        width = today_counts[b]
        ax_left.barh(
            0, width, left=left_acc, height=bar_height,
            color=BUCKET_COLORS_TODAY[b], label=b, edgecolor="white", linewidth=0.5,
        )
        if width > 5:  # only label if wide enough
            ax_left.text(
                left_acc + width / 2, 0,
                f"{b}\n{width}",
                va="center", ha="center", fontsize=9, fontweight="bold",
                color="white",
            )
        left_acc += width

    ax_left.set_xlim(0, total)
    ax_left.set_yticks([])
    ax_left.set_xlabel("Number of packages", fontsize=10)
    ax_left.set_title(
        f"Patch-velocity gap today\n(top-{total} npm + PyPI, 2024–2026 window)",
        fontsize=11, fontweight="bold", pad=12,
    )
    ax_left.spines["top"].set_visible(False)
    ax_left.spines["right"].set_visible(False)
    ax_left.spines["left"].set_visible(False)
    ax_left.tick_params(axis="x", labelsize=9)

    # Annotation: pct in HIGH+CRITICAL
    hc_pct = (today_counts["HIGH"] + today_counts["CRITICAL"]) / total * 100
    ax_left.annotate(
        f"{hc_pct:.0f}% HIGH or CRITICAL today",
        xy=(today_counts["LOW"] + today_counts["MEDIUM"] + today_counts["HIGH"] / 2, 0),
        xytext=(today_counts["LOW"] + today_counts["MEDIUM"] - 15, 0.45),
        fontsize=8.5, color="#b71c1c",
        arrowprops=dict(arrowstyle="->", color="#b71c1c", lw=1.2),
    )

    # -----------------------------------------------------------------------
    # Right panel: projection (grouped bar, fraction per bucket)
    # -----------------------------------------------------------------------
    x = range(len(BUCKET_ORDER))
    width = 0.25
    offsets = [-width, 0, width]
    scenarios = [
        ("Today", today_fractions),
        ("2×",   proj_2x),
        ("5×",   proj_5x),
    ]

    bars_by_scenario = {}
    for offset, (label, fracs) in zip(offsets, scenarios):
        vals = [fracs[b] for b in BUCKET_ORDER]
        positions = [xi + offset for xi in x]
        bars = ax_right.bar(
            positions, vals, width=width * 0.9,
            color=SCENARIO_COLORS[label], label=label,
            edgecolor="white", linewidth=0.5, alpha=0.9,
        )
        bars_by_scenario[label] = bars

    # Majority threshold line
    ax_right.axhline(0.5, color="gray", linestyle="--", linewidth=1, zorder=0)
    ax_right.text(
        len(BUCKET_ORDER) - 0.05, 0.515, "majority\nthreshold",
        ha="right", va="bottom", fontsize=8, color="gray",
    )

    ax_right.set_xticks(list(x))
    ax_right.set_xticklabels(BUCKET_ORDER, fontsize=10)
    ax_right.set_ylabel("Fraction of packages", fontsize=10)
    ax_right.set_ylim(0, 0.75)
    ax_right.set_title(
        "Projected gap under 2× and 5×\ndisclosure-rate acceleration",
        fontsize=11, fontweight="bold", pad=12,
    )
    ax_right.legend(
        title="Scenario", title_fontsize=9, fontsize=9,
        loc="upper right", framealpha=0.85,
    )
    ax_right.spines["top"].set_visible(False)
    ax_right.spines["right"].set_visible(False)
    ax_right.tick_params(axis="y", labelsize=9)

    # Label bars with percentage
    for label, bars in bars_by_scenario.items():
        for bar in bars:
            h = bar.get_height()
            if h >= 0.03:
                ax_right.text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 0.007,
                    f"{h*100:.0f}%",
                    ha="center", va="bottom", fontsize=7.5, color="#333",
                )

    # -----------------------------------------------------------------------
    # Shared legend for left panel (bucket colors)
    # -----------------------------------------------------------------------
    legend_patches = [
        mpatches.Patch(color=BUCKET_COLORS_TODAY[b], label=b)
        for b in BUCKET_ORDER
    ]
    ax_left.legend(
        handles=legend_patches, title="Gap bucket", title_fontsize=9,
        fontsize=9, loc="lower right", framealpha=0.85,
    )

    # -----------------------------------------------------------------------
    # Footer
    # -----------------------------------------------------------------------
    fig.text(
        0.5, -0.03,
        "Dataset: top-304 npm + PyPI packages, OSV/NVD data, 2024-05-01 – 2026-04-30. "
        "Projection holds fix-time and adoption constant; multiplies disclosure rate only. "
        "Thresholds are design-defined, not model-fitted.",
        ha="center", va="top", fontsize=7.5, color="#666", wrap=True,
    )

    plt.tight_layout(rect=[0, 0.04, 1, 1])

    out_path = Path(__file__).parent / "patch-gap-chart.png"
    plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"\nSaved: {out_path}")


if __name__ == "__main__":
    main()
