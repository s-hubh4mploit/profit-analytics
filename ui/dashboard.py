"""
ui/dashboard.py — Dashboard overview with KPI cards and summary charts
Enhanced: tooltips on KPI cards, refresh time indicator
"""
import tkinter as tk
from datetime import datetime
from ui.widgets import stat_card, section_header, ToolTip
import database as db
import charts

BG      = "#1a1a2e"
CARD_BG = "#16213e"
ACCENT  = "#e94560"
GOLD    = "#f5a623"
GREEN   = "#2ecc71"
BLUE    = "#3498db"
PURPLE  = "#9b59b6"


def format_inr(amount):
    try:
        return f"₹{float(amount):,.0f}"
    except Exception:
        return "₹0"


class DashboardFrame(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG, **kwargs)
        self._build()

    def _build(self):
        # Clear old widgets
        for w in self.winfo_children():
            w.destroy()

        stats = db.get_dashboard_stats()
        project_data = db.get_projects_profit_data()
        material_data = db.get_material_category_breakdown()

        # ── Header ────────────────────────────────────────────────
        header = tk.Frame(self, bg=CARD_BG, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="📊  Business Dashboard",
                 bg=CARD_BG, fg="#ffffff",
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=24)

        # Right side: project count + last refreshed time
        info_frame = tk.Frame(header, bg=CARD_BG)
        info_frame.pack(side="right", padx=24)
        tk.Label(info_frame,
                 text=f"Total Projects: {stats['total_projects']}   "
                      f"Active: {stats['active_projects']}",
                 bg=CARD_BG, fg="#8888aa",
                 font=("Segoe UI", 10)).pack()
        tk.Label(info_frame,
                 text=f"Last refreshed: {datetime.now().strftime('%I:%M %p')}",
                 bg=CARD_BG, fg="#556677",
                 font=("Segoe UI", 8)).pack()

        # ── KPI Cards with tooltips ──────────────────────────────
        cards_row = tk.Frame(self, bg=BG, pady=10)
        cards_row.pack(fill="x", padx=20)

        kpis = [
            ("Total Revenue",       format_inr(stats["total_contract"]),
             "Project contracts total", BLUE,
             "Sum of all project contract values"),
            ("Total Material Cost", format_inr(stats["total_cost"]),
             "Across all projects", ACCENT,
             "Total materials cost consumed across all projects"),
            ("Total Profit",        format_inr(stats["total_profit"]),
             "Revenue − Material Cost", GREEN,
             "Net profit = Total Revenue - Total Material Cost"),
            ("Avg Profit Margin",   f"{stats['margin_pct']:.1f}%",
             "Weighted average", GOLD,
             "Percentage of revenue retained as profit"),
            ("Inventory Invested",  format_inr(stats["total_inventory_investment"]),
             "Total stock investment", PURPLE,
             "Capital invested in material inventory"),
        ]
        for title, val, sub, col, tip in kpis:
            card = stat_card(cards_row, title, val, sub, color=col, width=195,
                             tooltip=tip)
            card.pack(side="left", padx=8, pady=4, ipady=4)

        # ── Charts Row ────────────────────────────────────────────
        section_header(self, "📈  Analytics Overview", bg=BG)

        charts_row = tk.Frame(self, bg=BG)
        charts_row.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        # Left: bar chart — projects comparison
        left = tk.Frame(charts_row, bg=CARD_BG,
                        highlightbackground="#2a2a4a", highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(left, text="Projects: Revenue vs Cost vs Profit",
                 bg=CARD_BG, fg="#c0c0d0",
                 font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        bar = charts.bar_projects_comparison(left, project_data)
        bar.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Right: pie — material breakdown
        right = tk.Frame(charts_row, bg=CARD_BG,
                         highlightbackground="#2a2a4a", highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        tk.Label(right, text="Material Cost Share (All Projects)",
                 bg=CARD_BG, fg="#c0c0d0",
                 font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        pie = charts.pie_global_materials(right, material_data)
        pie.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def refresh(self):
        self._build()
