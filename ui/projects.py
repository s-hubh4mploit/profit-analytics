"""
ui/projects.py — Project list view + Add/Edit/Delete project dialogs
Enhanced: search, tooltips, toast feedback, better validation, keyboard shortcuts
"""
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from ui.widgets import (section_header, styled_button, make_table,
                        form_field, ConfirmDialog, ToolTip, ToastNotification,
                        search_bar)
import database as db

BG      = "#1a1a2e"
CARD_BG = "#16213e"
ACCENT  = "#e94560"
GREEN   = "#2ecc71"
BLUE    = "#3498db"
GOLD    = "#f5a623"
LABEL_FG= "#c0c0d0"
MUTED   = "#8888aa"
WHITE   = "#ffffff"
STATUS_COLORS = {"Active": GREEN, "Completed": BLUE, "On Hold": GOLD}


def format_inr(amount):
    try:
        return f"₹{float(amount):,.0f}"
    except Exception:
        return "₹0"


class ProjectsFrame(tk.Frame):
    def __init__(self, parent, on_open_project=None, status_bar=None, **kwargs):
        super().__init__(parent, bg=BG, **kwargs)
        self.on_open_project = on_open_project
        self.status_bar = status_bar
        self._all_projects = []
        self._search_var = tk.StringVar()
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        # ── Toolbar ──────────────────────────────────────────────
        toolbar = tk.Frame(self, bg=CARD_BG, pady=12)
        toolbar.pack(fill="x")
        tk.Label(toolbar, text="🏠  Projects", bg=CARD_BG, fg=WHITE,
                 font=("Segoe UI", 17, "bold")).pack(side="left", padx=20)

        # Search bar (Nielsen: Flexibility & efficiency)
        self._search_var = tk.StringVar()
        sf, _ = search_bar(toolbar, self._search_var,
                           placeholder="Search projects...",
                           on_change=self._filter_table)
        sf.pack(side="right", padx=(0, 8))

        styled_button(toolbar, "+ Add Project",
                      lambda: self._open_add_dialog(),
                      tooltip="Create a new project (Ctrl+N)").pack(side="right", padx=8, pady=4)

        # ── Summary strip ─────────────────────────────────────────
        self._all_projects = db.get_all_projects()
        summary_strip = tk.Frame(self, bg=BG, pady=4)
        summary_strip.pack(fill="x", padx=20, pady=(8, 0))

        total_c = sum(p["contract_amount"] for p in self._all_projects)
        total_cost = sum(db.get_project_total_cost(p["id"]) for p in self._all_projects)
        total_p = total_c - total_cost

        for label, val, fg in [
            ("Projects", str(len(self._all_projects)), BLUE),
            ("Total Contracts", format_inr(total_c), GOLD),
            ("Total Material Cost", format_inr(total_cost), ACCENT),
            ("Total Profit", format_inr(total_p), GREEN),
        ]:
            f = tk.Frame(summary_strip, bg=CARD_BG,
                         highlightbackground="#2a2a4a", highlightthickness=1)
            f.pack(side="left", padx=5, ipadx=10, ipady=6)
            tk.Label(f, text=label, bg=CARD_BG, fg=MUTED,
                     font=("Segoe UI", 8)).pack()
            tk.Label(f, text=val, bg=CARD_BG, fg=fg,
                     font=("Segoe UI", 13, "bold")).pack()

        # ── Table ─────────────────────────────────────────────────
        section_header(self, "Project List", bg=BG)

        cols = ("#", "Customer", "Location", "Contract", "Material Cost", "Profit", "Margin", "Status")
        widths = [35, 160, 140, 110, 120, 110, 80, 90]
        tbl_frame, self.tree = make_table(self, cols, widths, height=18)
        tbl_frame.pack(fill="both", expand=True, padx=20, pady=(0, 6))

        self._populate_table(self._all_projects)

        # ── Action buttons row with tooltips ─────────────────────
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", padx=20, pady=(0, 16))

        styled_button(btn_row, "📂 Open Project",
                      self._open_selected, color=BLUE,
                      tooltip="View project details (Double-click)").pack(side="left", padx=(0, 8))
        styled_button(btn_row, "✏️ Edit",
                      self._edit_selected, color=GOLD,
                      tooltip="Edit selected project").pack(side="left", padx=(0, 8))
        styled_button(btn_row, "🗑 Delete",
                      self._delete_selected, color=ACCENT,
                      tooltip="Delete project (with confirmation)").pack(side="left")
        styled_button(btn_row, "🔄 Refresh",
                      self.refresh, color="#444466",
                      tooltip="Reload project list (F5)").pack(side="right")

        self.tree.bind("<Double-1>", lambda e: self._open_selected())

        # Keyboard shortcuts
        self.bind_all("<Control-n>", lambda e: self._open_add_dialog())

    def _populate_table(self, projects):
        self.tree.delete(*self.tree.get_children())
        for i, p in enumerate(projects, 1):
            cost   = db.get_project_total_cost(p["id"])
            profit = p["contract_amount"] - cost
            margin = (profit / p["contract_amount"] * 100) if p["contract_amount"] > 0 else 0
            status = p.get("status", "Active")
            self.tree.insert("", "end", iid=str(p["id"]),
                             values=(
                                 i,
                                 p["customer_name"],
                                 p["location"],
                                 format_inr(p["contract_amount"]),
                                 format_inr(cost),
                                 format_inr(profit),
                                 f"{margin:.1f}%",
                                 status
                             ))

    def _filter_table(self):
        """Live search filtering — Nielsen Heuristic #7."""
        query = self._search_var.get().lower().strip()
        if not query or query == "search projects...":
            self._populate_table(self._all_projects)
            return
        filtered = [p for p in self._all_projects
                    if query in p["customer_name"].lower()
                    or query in p["location"].lower()
                    or query in p.get("status", "").lower()]
        self._populate_table(filtered)

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection",
                                   "Please select a project first.\n\n"
                                   "Click on a row in the table to select it.",
                                   parent=self)
            return None
        return int(sel[0])

    def _open_add_dialog(self):
        AddEditProjectDialog(self, on_save=self._on_project_saved)

    def _on_project_saved(self, action="saved"):
        self.refresh()
        ToastNotification(self, f"Project {action} successfully!")
        if self.status_bar:
            self.status_bar.set_status(f"✓ Project {action}", "#2ecc71")

    def _open_selected(self):
        pid = self._get_selected_id()
        if pid and self.on_open_project:
            self.on_open_project(pid)

    def _edit_selected(self):
        pid = self._get_selected_id()
        if pid:
            project = db.get_project(pid)
            AddEditProjectDialog(self, project=project,
                                 on_save=lambda: self._on_project_saved("updated"))

    def _delete_selected(self):
        pid = self._get_selected_id()
        if pid:
            project = db.get_project(pid)
            name = project["customer_name"] if project else "this project"
            dlg = ConfirmDialog(self,
                                f"Delete project '{name}'?\n\n"
                                f"All materials linked to this project will also be deleted.\n"
                                f"This action cannot be undone.")
            self.wait_window(dlg)
            if dlg.result:
                db.delete_project(pid)
                self.refresh()
                ToastNotification(self, f"Project '{name}' deleted", color=ACCENT)
                if self.status_bar:
                    self.status_bar.set_status(f"🗑 Deleted project: {name}", ACCENT)

    def refresh(self):
        self._build()


# ─── Add / Edit Dialog ───────────────────────────────────────────────────────

class AddEditProjectDialog(tk.Toplevel):
    def __init__(self, parent, project=None, on_save=None):
        super().__init__(parent)
        self.on_save = on_save
        self.project = project
        self.title("Edit Project" if project else "Add New Project")
        self.configure(bg=CARD_BG)
        self.resizable(False, False)
        self.grab_set()

        # Variables
        self.v_name     = tk.StringVar(value=project["customer_name"] if project else "")
        self.v_location = tk.StringVar(value=project["location"] if project else "")
        self.v_contract = tk.StringVar(value=str(project["contract_amount"]) if project else "")
        self.v_notes    = tk.StringVar(value=project["notes"] if project else "")
        self.v_status   = tk.StringVar(value=project.get("status", "Active") if project else "Active")

        self._build()
        self._center()

        # Keyboard: Escape to close, Enter to save
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self._save())

    def _build(self):
        tk.Label(self, text="✏️  Project Details", bg=CARD_BG, fg=WHITE,
                 font=("Segoe UI", 13, "bold")).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x", padx=20, pady=(0, 12))

        form = tk.Frame(self, bg=CARD_BG, padx=20)
        form.pack(fill="x")

        fields = [
            ("Customer Name *", self.v_name, "e.g. Priya Sharma"),
            ("Location *",      self.v_location, "City / Area"),
            ("Contract Amount *", self.v_contract, "e.g. 150000"),
            ("Notes",           self.v_notes, "Optional notes"),
        ]
        for label, var, ph in fields:
            row, _ = form_field(form, label, var, placeholder=ph)
            row.pack(fill="x", pady=5)

        # Status
        status_row = tk.Frame(form, bg=CARD_BG)
        status_row.pack(fill="x", pady=5)
        tk.Label(status_row, text="Status", bg=CARD_BG, fg=LABEL_FG,
                 font=("Segoe UI", 9), width=18, anchor="w").pack(side="left")
        status_cb = ttk.Combobox(status_row, textvariable=self.v_status,
                                 values=["Active", "Completed", "On Hold"],
                                 state="readonly", width=20)
        status_cb.pack(side="left", padx=4)

        # Help text (Norman: Constraints & affordance)
        tk.Label(form, text="* Required fields. Press Enter to save, Escape to cancel.",
                 bg=CARD_BG, fg="#556677", font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 0))

        # Buttons
        btn_f = tk.Frame(self, bg=CARD_BG, pady=14, padx=20)
        btn_f.pack(fill="x")
        styled_button(btn_f, "💾 Save Project", self._save, color=GREEN,
                      tooltip="Save project details (Enter)").pack(side="right", padx=4)
        styled_button(btn_f, "Cancel", self.destroy, color="#444466",
                      tooltip="Discard changes (Esc)").pack(side="right", padx=4)

    def _save(self):
        name     = self.v_name.get().strip()
        location = self.v_location.get().strip()
        contract = self.v_contract.get().strip()
        notes    = self.v_notes.get().strip()
        status   = self.v_status.get()

        # Clear, specific validation messages (Nielsen: Error prevention)
        if not name:
            messagebox.showerror("Validation Error",
                                 "Customer Name is required.\n\nPlease enter the customer's name.",
                                 parent=self)
            return
        if not location:
            messagebox.showerror("Validation Error",
                                 "Location is required.\n\nPlease enter the project location (city/area).",
                                 parent=self)
            return
        if not contract:
            messagebox.showerror("Validation Error",
                                 "Contract Amount is required.\n\nPlease enter the total contract value.",
                                 parent=self)
            return
        try:
            contract = float(contract)
            if contract <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Contract Amount must be a positive number.\n\n"
                                 "Example: 150000 or 250000.50",
                                 parent=self)
            return

        if self.project:
            db.update_project(self.project["id"], name, location, contract, notes, status)
        else:
            db.add_project(name, location, contract, notes)

        if self.on_save:
            self.on_save()
        self.destroy()

    def _center(self):
        self.update_idletasks()
        px, py = self.master.winfo_rootx(), self.master.winfo_rooty()
        pw, ph = self.master.winfo_width(), self.master.winfo_height()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw - w)//2}+{py + (ph - h)//2}")
