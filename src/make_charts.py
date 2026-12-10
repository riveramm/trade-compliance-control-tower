"""Draw the README charts from the sample data.

Usage:
    python src/make_charts.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

from control_tower import STAGES, delay_by_cause, load_shipments  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BLUE, RED, GREY = "#2f6690", "#c0392b", "#9aa5b1"


def axes(w=8, h=4.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=130)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(labelsize=9)
    return fig, ax


def pipeline_chart(s):
    counts = s["status"].value_counts().reindex(STAGES, fill_value=0)
    fig, ax = axes(h=3.6)
    colors = [RED if st == "CBP hold" else (GREY if st in ("Cleared", "Delivered") else BLUE) for st in STAGES]
    ax.bar(STAGES, counts.values, color=colors)
    for i, v in enumerate(counts.values):
        ax.text(i, v + 0.1, str(v), ha="center", fontsize=9)
    ax.set_ylabel("Shipments")
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.set_title("Where every shipment is (red = CBP hold)", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "shipments_by_stage.png")


def cause_chart(s):
    c = delay_by_cause(s).sort_values("days")
    fig, ax = axes(h=3.8)
    ax.barh(c["delay_cause"], c["days"], color=[BLUE] * (len(c) - 1) + [RED])
    for y, v in enumerate(c["days"]):
        ax.text(v + 0.15, y, f"{v} days", va="center", fontsize=8)
    ax.set_xlabel("Days lost at the border")
    ax.set_title("What's causing delays", loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(ROOT / "reports" / "delay_days_by_cause.png")


if __name__ == "__main__":
    shipments = load_shipments()
    pipeline_chart(shipments)
    cause_chart(shipments)
    print("Wrote reports/shipments_by_stage.png and reports/delay_days_by_cause.png")
