"""
main.py — Entry point for Interior Design Profit Analytics
Enhanced with HCI: Sidebar navigation, keyboard shortcuts, status bar, breadcrumbs
"""
import tkinter as tk
from tkinter import ttk
import sys
import os

# Ensure local imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database as db
from ui.dashboard      import DashboardFrame
from ui.projects       import ProjectsFrame
from ui.project_detail import ProjectDetailFrame
from ui.inventory      import InventoryFrame
from ui.analytics      import AnalyticsFrame
from ui.widgets        import StatusBar, ToolTip

# ─── THEME CONSTANTS ─────────────────────────────────────────────────────────
BG          = "#1a1a2e"
SIDEBAR_BG  = "#0f3460"
CARD_BG     = "#16213e"
ACCENT      = "#e94560"
GOLD        = "#f5a623"
WHITE       = "#ffffff"
MUTED       = "#8888aa"
SIDEBAR_W   = 210

NAV_ITEMS = [
    ("🏠  Dashboard",   "dashboard",  "View business overview (Ctrl+1)"),
    ("🏗️  Projects",    "projects",   "Manage projects (Ctrl+2)"),
    ("📦  Inventory",   "inventory",  "Track materials stock (Ctrl+3)"),
    ("📈  Analytics",   "analytics",  "Deep insights & charts (Ctrl+4)"),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        db.init_db()

        self.title("Interior Design — Profit Analytics")
        self.geometry("1300x800")
        self.minsize(1050, 660)
        self.configure(bg=BG)

        # App icon (text-based fallback)
        try:
            self.iconbitmap()
        except Exception:
            pass

        self._current_frame = None
        self._active_section = tk.StringVar(value="dashboard")
        self._nav_history = []  # Breadcrumb trail

        self._build_layout()
        self._bind_shortcuts()
        self._show_section("dashboard")

    # ── Layout ───────────────────────────────────────────────────────────────

    def _build_layout(self):
        # ── Sidebar ──────────────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=SIDEBAR_W)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / branding
        logo_frame = tk.Frame(self.sidebar, bg=ACCENT, pady=18)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="✨", bg=ACCENT, fg=WHITE,
                 font=("Segoe UI", 22)).pack()
        tk.Label(logo_frame, text="Profit Analytics", bg=ACCENT, fg=WHITE,
                 font=("Segoe UI", 11, "bold")).pack()
        tk.Label(logo_frame, text="Interior Design", bg=ACCENT, fg="#ffd0d8",
                 font=("Segoe UI", 8)).pack(pady=(0, 4))

        # Nav buttons with tooltips
        nav_frame = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        nav_frame.pack(fill="x", pady=(12, 0))

        self._nav_btns = {}
        for label, key, tip in NAV_ITEMS:
            btn = tk.Button(
                nav_frame, text=label,
                command=lambda k=key: self._show_section(k),
                bg=SIDEBAR_BG, fg="#b0c4de",
                activebackground=CARD_BG, activeforeground=WHITE,
                font=("Segoe UI", 10), relief="flat", bd=0,
                anchor="w", padx=16, pady=12, cursor="hand2",
                width=22
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn, k=key: (
                b.config(bg=CARD_BG, fg=WHITE) if self._active_section.get() != k else None
            ))
            btn.bind("<Leave>", lambda e, b=btn, k=key: (
                b.config(bg=SIDEBAR_BG, fg="#b0c4de") if self._active_section.get() != k else None
            ))
            self._nav_btns[key] = btn
            ToolTip(btn, tip)

        # Separator
        tk.Frame(self.sidebar, bg="#1a3a60", height=1).pack(fill="x", pady=8)

        # Keyboard shortcut reference
        shortcut_frame = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        shortcut_frame.pack(fill="x", padx=12, pady=(4, 0))
        tk.Label(shortcut_frame, text="⌨ Shortcuts", bg=SIDEBAR_BG, fg="#556688",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        for text in ["Ctrl+1-4  Navigate", "Ctrl+N   New item",
                     "F5       Refresh", "Esc      Cancel/Back"]:
            tk.Label(shortcut_frame, text=text, bg=SIDEBAR_BG, fg="#445566",
                     font=("Consolas", 7)).pack(anchor="w")

        # Footer
        tk.Label(self.sidebar, text="© 2026  Interior Pro",
                 bg=SIDEBAR_BG, fg=MUTED, font=("Segoe UI", 7)).pack(side="bottom", pady=10)

        # ── Main content area ─────────────────────────────────────
        main_container = tk.Frame(self, bg=BG)
        main_container.pack(side="right", fill="both", expand=True)

        # Breadcrumb bar (Norman: Visibility of system status)
        self._breadcrumb_frame = tk.Frame(main_container, bg="#0d1b3e", height=30)
        self._breadcrumb_frame.pack(fill="x")
        self._breadcrumb_frame.pack_propagate(False)
        self._breadcrumb_label = tk.Label(self._breadcrumb_frame,
                                           text="🏠 Dashboard",
                                           bg="#0d1b3e", fg="#667799",
                                           font=("Segoe UI", 9), padx=16)
        self._breadcrumb_label.pack(side="left")

        self.content_area = tk.Frame(main_container, bg=BG)
        self.content_area.pack(fill="both", expand=True)

        # Status bar at bottom (Shneiderman: Informative feedback)
        self.status_bar = StatusBar(main_container)
        self.status_bar.pack(fill="x", side="bottom")

    # ── Keyboard Shortcuts (Nielsen: Flexibility & efficiency of use) ────────

    def _bind_shortcuts(self):
        self.bind("<Control-Key-1>", lambda e: self._show_section("dashboard"))
        self.bind("<Control-Key-2>", lambda e: self._show_section("projects"))
        self.bind("<Control-Key-3>", lambda e: self._show_section("inventory"))
        self.bind("<Control-Key-4>", lambda e: self._show_section("analytics"))
        self.bind("<F5>", lambda e: self._refresh_current())
        self.bind("<Escape>", lambda e: self._go_back())

    def _refresh_current(self):
        if self._current_frame and hasattr(self._current_frame, 'refresh'):
            self._current_frame.refresh()
            self.status_bar.set_status("🔄 Refreshed", "#2ecc71")

    def _go_back(self):
        if self._nav_history and len(self._nav_history) > 1:
            self._nav_history.pop()
            prev = self._nav_history[-1]
            self._show_section(prev, add_history=False)

    # ── Navigation ───────────────────────────────────────────────────────────

    def _set_active_nav(self, key):
        self._active_section.set(key)
        for k, btn in self._nav_btns.items():
            if k == key:
                btn.config(bg=ACCENT, fg=WHITE)
            else:
                btn.config(bg=SIDEBAR_BG, fg="#b0c4de")

    def _update_breadcrumb(self, section, **kwargs):
        labels = {
            "dashboard": "🏠 Dashboard",
            "projects": "🏠 Home  ›  🏗️ Projects",
            "project_detail": "🏠 Home  ›  🏗️ Projects  ›  📋 Detail",
            "inventory": "🏠 Home  ›  📦 Inventory",
            "analytics": "🏠 Home  ›  📈 Analytics",
        }
        self._breadcrumb_label.config(text=labels.get(section, "🏠 Home"))

    def _show_section(self, section, add_history=True, **kwargs):
        if add_history:
            self._nav_history.append(section)
        self._set_active_nav(section)
        self._update_breadcrumb(section, **kwargs)

        if self._current_frame:
            self._current_frame.destroy()

        if section == "dashboard":
            frame = DashboardFrame(self.content_area)
        elif section == "projects":
            frame = ProjectsFrame(
                self.content_area,
                on_open_project=lambda pid: self._show_project_detail(pid),
                status_bar=self.status_bar
            )
        elif section == "project_detail":
            pid = kwargs.get("project_id")
            frame = ProjectDetailFrame(
                self.content_area,
                project_id=pid,
                on_back=lambda: self._show_section("projects"),
                status_bar=self.status_bar
            )
        elif section == "inventory":
            frame = InventoryFrame(self.content_area, status_bar=self.status_bar)
        elif section == "analytics":
            frame = AnalyticsFrame(self.content_area)
        else:
            frame = tk.Frame(self.content_area, bg=BG)

        frame.pack(fill="both", expand=True)
        self._current_frame = frame
        self.status_bar.set_status(f"Navigated to {section.replace('_', ' ').title()}")

    def _show_project_detail(self, project_id):
        self._nav_history.append("project_detail")
        self._show_section("project_detail", add_history=False, project_id=project_id)
        # Keep Projects highlighted in nav
        for k, btn in self._nav_btns.items():
            if k == "projects":
                btn.config(bg=ACCENT, fg=WHITE)
            else:
                btn.config(bg=SIDEBAR_BG, fg="#b0c4de")


# ─── SCROLLABLE WRAPPER ──────────────────────────────────────────────────────

class ScrollableApp(tk.Tk):
    """Same as App but with a vertical scrollbar on the content area."""
    pass


if __name__ == "__main__":
    app = App()
    app.mainloop()
