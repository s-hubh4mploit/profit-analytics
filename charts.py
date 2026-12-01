"""
charts.py — Matplotlib chart generators for the Profit Analytics App
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

# ─── COLOUR PALETTE ──────────────────────────────────────────────────────────
BG        = "#1a1a2e"
CARD_BG   = "#16213e"
ACCENT    = "#e94560"
GOLD      = "#f5a623"
GREEN     = "#2ecc71"
BLUE      = "#3498db"
PURPLE    = "#9b59b6"
TEAL      = "#1abc9c"

PALETTE = [ACCENT, GOLD, GREEN, BLUE, PURPLE, TEAL,
           "#e67e22", "#e74c3c", "#1abc9c", "#2980b9",
           "#8e44ad", "#27ae60", "#f39c12", "#d35400"]

plt.rcParams.update({
    "figure.facecolor": CARD_BG,
    "axes.facecolor":   CARD_BG,
    "axes.edgecolor":   "#2a2a4a",
    "axes.labelcolor":  "#c0c0d0",
    "text.color":       "#c0c0d0",
    "xtick.color":      "#888",
    "ytick.color":      "#888",
    "grid.color":       "#2a2a4a",
    "grid.linestyle":   "--",
    "grid.alpha":       0.5,
    "legend.facecolor": CARD_BG,
    "legend.edgecolor": "#2a2a4a",
    "font.family":      "sans-serif",
})


def _embed(fig, parent):
    """Embed a Matplotlib figure into a Tkinter parent widget."""
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    widget = canvas.get_tk_widget()
    # Prevent white flash: set the canvas widget background to match dark theme
    widget.config(bg=CARD_BG, highlightthickness=0)
    return widget


def donut_profit_cost(parent, contract, cost, profit):
    """Donut: profit vs. material cost."""
    fig = Figure(figsize=(3.8, 3.2), dpi=96)
    ax = fig.add_subplot(111)

    if contract <= 0:
        ax.text(0.5, 0.5, "No data", ha="center", va="center", fontsize=12)
        ax.axis("off")
        return _embed(fig, parent)

    labels = ["Profit", "Material Cost"]
    values = [max(profit, 0), max(cost, 0)]
    colors = [GREEN, ACCENT]

    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=colors,
        autopct="%1.1f%%", pctdistance=0.75,
        wedgeprops=dict(width=0.55, edgecolor=CARD_BG, linewidth=2),
        startangle=90
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(9)
    for t in texts:
        t.set_color("#c0c0d0")
        t.set_fontsize(9)

    centre = plt.Circle((0, 0), 0.35, color=CARD_BG)
    ax.add_patch(centre)
    margin = (profit / contract * 100) if contract > 0 else 0
    ax.text(0, 0, f"{margin:.1f}%\nMargin", ha="center", va="center",
            fontsize=10, color=GREEN, fontweight="bold")
    fig.tight_layout(pad=0.5)
    return _embed(fig, parent)


def pie_material_breakdown(parent, materials):
    """Pie: per-material cost share for a project."""
    fig = Figure(figsize=(4.2, 3.5), dpi=96)
    ax = fig.add_subplot(111)

    if not materials:
        ax.text(0.5, 0.5, "No materials added yet", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return _embed(fig, parent)

    labels = [m["material_name"] for m in materials]
    values = [round(m["amount_used"] * m["unit_price"], 2) for m in materials]

    if sum(values) == 0:
        ax.text(0.5, 0.5, "All material costs are zero", ha="center", va="center", fontsize=10)
        ax.axis("off")
        return _embed(fig, parent)

    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=PALETTE[:len(labels)],
        autopct="%1.1f%%", pctdistance=0.8,
        wedgeprops=dict(edgecolor=CARD_BG, linewidth=2),
        startangle=140,
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(8)
    for t in texts:
        t.set_color("#c0c0d0")
        t.set_fontsize(8)

    ax.set_title("Material Cost Breakdown", color="#c0c0d0", pad=8, fontsize=11, fontweight="bold")
    fig.tight_layout(pad=0.5)
    return _embed(fig, parent)


def bar_projects_comparison(parent, data):
    """Grouped bar: contract vs cost vs profit per project."""
    fig = Figure(figsize=(6.5, 3.8), dpi=96)
    ax = fig.add_subplot(111)

    if not data:
        ax.text(0.5, 0.5, "No project data yet", ha="center", va="center", fontsize=12)
        ax.axis("off")
        return _embed(fig, parent)

    names    = [d["name"][:12] for d in data]
    contracts = [d["contract"] for d in data]
    costs     = [d["cost"] for d in data]
    profits   = [d["profit"] for d in data]

    x = np.arange(len(names))
    w = 0.25

    ax.bar(x - w, contracts, w, label="Contract",      color=BLUE,   alpha=0.85)
    ax.bar(x,     costs,     w, label="Material Cost", color=ACCENT, alpha=0.85)
    ax.bar(x + w, profits,   w, label="Profit",        color=GREEN,  alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=20, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v:,.0f}"))
    ax.set_title("Projects: Contract vs Cost vs Profit", color="#c0c0d0",
                 pad=8, fontsize=11, fontweight="bold")
    ax.legend(fontsize=8)
    ax.grid(axis="y")
    fig.tight_layout(pad=0.8)
    return _embed(fig, parent)


def pie_inventory_categories(parent, data):
    """Pie: inventory investment by category."""
    fig = Figure(figsize=(4.0, 3.4), dpi=96)
    ax = fig.add_subplot(111)

    if not data:
        ax.text(0.5, 0.5, "No inventory data", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return _embed(fig, parent)

    labels = [d[0] for d in data]
    values = [d[1] for d in data]

    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=PALETTE[:len(labels)],
        autopct="%1.1f%%",
        wedgeprops=dict(edgecolor=CARD_BG, linewidth=2),
        startangle=90,
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(9)
    for t in texts:
        t.set_color("#c0c0d0")
        t.set_fontsize(9)

    ax.set_title("Investment by Category", color="#c0c0d0", pad=8, fontsize=11, fontweight="bold")
    fig.tight_layout(pad=0.5)
    return _embed(fig, parent)


def bar_inventory_items(parent, items):
    """Horizontal bar: investment per inventory item."""
    fig = Figure(figsize=(6.0, max(3.0, 0.5 * len(items) + 1.2)), dpi=96)
    ax = fig.add_subplot(111)

    if not items:
        ax.text(0.5, 0.5, "No inventory data", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return _embed(fig, parent)

    names  = [i["material_name"][:18] for i in items]
    values = [i["total_invested"] for i in items]
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(names))]

    y = np.arange(len(names))
    bars = ax.barh(y, values, color=colors, alpha=0.85, edgecolor=CARD_BG, linewidth=1.2)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{v:,.0f}"))
    ax.set_title("Inventory Investment per Material", color="#c0c0d0",
                 pad=8, fontsize=11, fontweight="bold")
    ax.grid(axis="x")
    fig.tight_layout(pad=0.8)
    return _embed(fig, parent)


def pie_global_materials(parent, data):
    """Pie for global material cost breakdown."""
    fig = Figure(figsize=(5.0, 4.0), dpi=96)
    ax = fig.add_subplot(111)

    if not data:
        ax.text(0.5, 0.5, "No material data across projects", ha="center", va="center", fontsize=11)
        ax.axis("off")
        return _embed(fig, parent)

    # top 8 + "Others"
    if len(data) > 8:
        top  = data[:8]
        rest = sum(d[1] for d in data[8:])
        top.append(("Others", rest))
        data = top

    labels = [d[0] for d in data]
    values = [d[1] for d in data]

    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=PALETTE[:len(labels)],
        autopct="%1.1f%%",
        wedgeprops=dict(edgecolor=CARD_BG, linewidth=2),
        startangle=120,
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(8.5)
    for t in texts:
        t.set_color("#c0c0d0")
        t.set_fontsize(8.5)

    ax.set_title("Global Material Cost Breakdown", color="#c0c0d0",
                 pad=8, fontsize=12, fontweight="bold")
    fig.tight_layout(pad=0.5)
    return _embed(fig, parent)
