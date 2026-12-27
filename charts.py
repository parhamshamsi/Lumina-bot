import io
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scoring import AXIS_CONFIG

BG_COLOR = "#080C18"
PANEL_COLOR = "#0E1528"
GRID_COLOR = "#25304D"
PRIMARY_LINE = "#A855F7"
PRIMARY_FILL = "#8B5CF6"
SECONDARY_LINE = "#22D3EE"
SECONDARY_FILL = "#06B6D4"
TEXT_COLOR = "#F1F5F9"
MUTED_TEXT = "#94A3B8"


def _build_polar_base(categories, title_text):
    n = len(categories)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6.4, 6.4), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(PANEL_COLOR)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", ""], color=MUTED_TEXT, size=8)
    ax.set_rlabel_position(18)

    ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.9, alpha=0.8)
    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="-", linewidth=0.9, alpha=0.8)
    ax.spines["polar"].set_color("#334155")
    ax.spines["polar"].set_linewidth(1.2)

    plt.title(title_text, size=16, color=TEXT_COLOR, y=1.14, fontweight="bold")
    return fig, ax, angles


def generate_radar_chart(scores, test_type):
    """Render a dark-mode 5-axis radar chart from computed scores."""
    cfg = AXIS_CONFIG[test_type]
    categories = cfg["categories"]
    title_text = cfg["title"]

    values = [scores[cat] for cat in categories]
    values_closed = values + values[:1]
    labels = [f"{cat}\n({scores[cat]:.1f})" for cat in categories]

    fig, ax, angles = _build_polar_base(categories, title_text)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color=TEXT_COLOR, size=10, fontweight="bold")
    ax.tick_params(axis="x", pad=16)

    ax.plot(angles, values_closed, linewidth=2.6, linestyle="solid", color=PRIMARY_LINE)
    ax.fill(angles, values_closed, color=PRIMARY_FILL, alpha=0.28)
    ax.scatter(
        angles[:-1],
        values,
        s=58,
        color=SECONDARY_LINE,
        edgecolors=TEXT_COLOR,
        linewidths=1.0,
        zorder=5,
    )

    fig.text(
        0.5,
        -0.02,
        "LUMINA  •  Cognitive & Personality Analytics",
        ha="center",
        va="center",
        color=MUTED_TEXT,
        fontsize=8.5,
        fontweight="bold",
    )

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=160, bbox_inches="tight", pad_inches=0.35, facecolor=BG_COLOR)
    buf.seek(0)
    plt.close(fig)
    return buf


def generate_comparison_chart(host_scores, guest_scores, test_type):
    """Render an overlaid radar chart comparing host and guest profiles."""
    cfg = AXIS_CONFIG[test_type]
    categories = cfg["categories"]
    title_text = f"{cfg['title']} — Match Overlay"

    host_vals = [host_scores[cat] for cat in categories]
    guest_vals = [guest_scores[cat] for cat in categories]

    fig, ax, angles = _build_polar_base(categories, title_text)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, color=TEXT_COLOR, size=10, fontweight="bold")
    ax.tick_params(axis="x", pad=14)

    ax.plot(angles, host_vals + host_vals[:1], linewidth=2.4, color=PRIMARY_LINE, label="Host")
    ax.fill(angles, host_vals + host_vals[:1], color=PRIMARY_FILL, alpha=0.24)
    ax.scatter(angles[:-1], host_vals, s=42, color=PRIMARY_LINE, edgecolors=TEXT_COLOR, linewidths=0.8, zorder=5)

    ax.plot(angles, guest_vals + guest_vals[:1], linewidth=2.4, color=SECONDARY_LINE, label="Guest")
    ax.fill(angles, guest_vals + guest_vals[:1], color=SECONDARY_FILL, alpha=0.22)
    ax.scatter(angles[:-1], guest_vals, s=42, color=SECONDARY_LINE, edgecolors=TEXT_COLOR, linewidths=0.8, zorder=5)

    legend = ax.legend(
        loc="upper right",
        bbox_to_anchor=(1.22, 1.12),
        frameon=True,
        facecolor=BG_COLOR,
        edgecolor="#334155",
        labelcolor=TEXT_COLOR,
        fontsize=9.5,
    )
    for text in legend.get_texts():
        text.set_color(TEXT_COLOR)

    fig.text(
        0.5,
        -0.02,
        "LUMINA  •  Compatibility Comparison",
        ha="center",
        va="center",
        color=MUTED_TEXT,
        fontsize=8.5,
        fontweight="bold",
    )

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=160, bbox_inches="tight", pad_inches=0.35, facecolor=BG_COLOR)
    buf.seek(0)
    plt.close(fig)
    return buf
