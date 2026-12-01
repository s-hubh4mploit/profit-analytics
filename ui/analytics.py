"""
ui/analytics.py — Global analytics view: all projects comparison + material cost charts
Enhanced with HCI: tooltips on KPI cards, refresh indicator, better empty states
"""
import tkinter as tk
from datetime import datetime
from ui.widgets import section_header, styled_button, stat_card, ToolTip
import database as db
import charts

BG      = "#1a1a2e"
CARD_BG = "#16213e"
ACCENT  = "#e94560"
GREEN   = "#2ecc71"
BLUE    = "#3498db"
GOLD    = "#f5a623"
PURPLE  = "#9b59b6"
TEAL    = "#1abc9c"
LABEL_FG= "#c0c0d0"
MUTED   = "#8888aa"
WHITE   = "#ffffff"


def fmt(v):
    try:
        return f"₹{float(v):,.0f}"
    except Exception:
        return "₹0"


class AnalyticsFrame(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG, **kwargs)
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        stats        = db.get_dashboard_stats()
        project_data = db.get_projects_profit_data()
        material_data= db.get_material_category_breakdown()
        inv_cat_data = db.get_inventory_category_breakdown()
        inv_items    = db.get_all_inventory()

        # ── Header with refresh time ─────────────────────────────
        header = tk.Frame(self, bg=CARD_BG, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="📈  Business Analytics",
                 bg=CARD_BG, fg=WHITE, font=("Segoe UI", 17, "bold")).pack(side="left", padx=20)

        info_frame = tk.Frame(header, bg=CARD_BG)
        info_frame.pack(side="right", padx=16)
        styled_button(info_frame, "🔄 Refresh", self.refresh, color="#444466", small=True,
                      tooltip="Reload analytics data (F5)").pack(side="right", padx=(8, 0))
        tk.Label(info_frame,
                 text=f"Last refreshed: {datetime.now().strftime('%I:%M %p')}",
                 bg=CARD_BG, fg="#556677",
                 font=("Segoe UI", 8)).pack(side="right")

        # ── Key ratios strip with tooltips ────────────────────────
        stats_row = tk.Frame(self, bg=BG, pady=10)
        stats_row.pack(fill="x", padx=20)

        best_proj  = max(project_data, key=lambda x: x["profit"], default=None)
        worst_proj = min(project_data, key=lambda x: x["profit"], default=None)

        ratios = [
            ("Overall Profit Margin",  f"{stats['margin_pct']:.1f}%",          GOLD,
             "Net profit as percentage of total revenue"),
            ("Total Projects",         str(stats["total_projects"]),            BLUE,
             "Total number of projects managed"),
            ("Best Performing",        best_proj["name"][:16] if best_proj else "—",  GREEN,
             f"Profit: {fmt(best_proj['profit'])}" if best_proj else "No projects yet"),
            ("Best Project Profit",    fmt(best_proj["profit"]) if best_proj else "—", GREEN,
             "Highest profit earned from a single project"),
            ("Inventory Investment",   fmt(stats["total_inventory_investment"]), PURPLE,
             "Total capital invested in material inventory"),
        ]
        for title, val, col, tip in ratios:
            f = tk.Frame(stats_row, bg=CARD_BG,
                         highlightbackground=col, highlightthickness=1)
            f.pack(side="left", padx=6, ipadx=10, ipady=6)
            tk.Label(f, text=title, bg=CARD_BG, fg=MUTED, font=("Segoe UI", 8)).pack(padx=8)
            tk.Label(f, text=val,   bg=CARD_BG, fg=col,  font=("Segoe UI", 13, "bold")).pack(padx=8)
            ToolTip(f, tip)

        # ── Row 1: Projects bar + Material pie ────────────────────
        section_header(self, "📊  Projects & Material Analysis", bg=BG)

        row1 = tk.Frame(self, bg=BG)
        row1.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        bar_card = tk.Frame(row1, bg=CARD_BG,
                            highlightbackground="#2a2a4a", highlightthickness=1)
        bar_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(bar_card, text="Revenue vs Cost vs Profit per Project",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        bar = charts.bar_projects_comparison(bar_card, project_data)
        bar.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        pie_card = tk.Frame(row1, bg=CARD_BG,
                            highlightbackground="#2a2a4a", highlightthickness=1)
        pie_card.pack(side="left", fill="both", expand=True, padx=(8, 0))
        tk.Label(pie_card, text="Material Cost Share (All Projects)",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        pie = charts.pie_global_materials(pie_card, material_data)
        pie.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # ── Row 2: Inventory analysis ─────────────────────────────
        section_header(self, "📦  Inventory Investment Analysis", bg=BG)

        row2 = tk.Frame(self, bg=BG)
        row2.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        inv_pie_card = tk.Frame(row2, bg=CARD_BG,
                                highlightbackground="#2a2a4a", highlightthickness=1)
        inv_pie_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(inv_pie_card, text="Investment by Category",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        inv_pie = charts.pie_inventory_categories(inv_pie_card, inv_cat_data)
        inv_pie.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        inv_bar_card = tk.Frame(row2, bg=CARD_BG,
                                highlightbackground="#2a2a4a", highlightthickness=1)
        inv_bar_card.pack(side="left", fill="both", expand=True, padx=(8, 0))
        tk.Label(inv_bar_card, text="Investment per Material (Top 10)",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 10, "bold")).pack(pady=(10, 2))
        top10 = sorted(inv_items, key=lambda x: x["total_invested"], reverse=True)[:10]
        inv_bar = charts.bar_inventory_items(inv_bar_card, top10)
        inv_bar.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # ── Project profitability table ───────────────────────────
        section_header(self, "🏅  Project Profitability Summary", bg=BG)

        table_frame = tk.Frame(self, bg=CARD_BG,
                               highlightbackground="#2a2a4a", highlightthickness=1)
        table_frame.pack(fill="x", padx=20, pady=(0, 16))

        headers = ["Project", "Contract", "Material Cost", "Profit", "Margin %", "Performance"]
        hrow = tk.Frame(table_frame, bg="#0f3460")
        hrow.pack(fill="x")
        for h in headers:
            tk.Label(hrow, text=h, bg="#0f3460", fg=WHITE,
                     font=("Segoe UI", 9, "bold"),
                     width=16, pady=6).pack(side="left", padx=1)

        if not project_data:
            tk.Label(table_frame, text="No project data yet — add projects to see analysis here.",
                     bg=CARD_BG, fg=MUTED, font=("Segoe UI", 10),
                     pady=20).pack()
        else:
            for p in sorted(project_data, key=lambda x: x["profit"], reverse=True):
                margin = (p["profit"] / p["contract"] * 100) if p["contract"] > 0 else 0
                perf   = "🟢 Excellent" if margin >= 30 else ("🟡 Good" if margin >= 15 else "🔴 Low")
                col    = GREEN if margin >= 30 else (GOLD if margin >= 15 else ACCENT)

                drow = tk.Frame(table_frame, bg=CARD_BG)
                drow.pack(fill="x")
                tk.Frame(drow, bg="#2a2a4a", height=1).pack(fill="x")
                drow2 = tk.Frame(drow, bg=CARD_BG)
                drow2.pack(fill="x")
                for val, fg_col in [
                    (p["name"][:20], LABEL_FG),
                    (fmt(p["contract"]), BLUE),
                    (fmt(p["cost"]),     ACCENT),
                    (fmt(p["profit"]),   col),
                    (f"{margin:.1f}%",   col),
                    (perf,              col),
                ]:
                    tk.Label(drow2, text=val, bg=CARD_BG, fg=fg_col,
                             font=("Segoe UI", 9), width=16, pady=5).pack(side="left", padx=1)

    def refresh(self):
        self._build()
