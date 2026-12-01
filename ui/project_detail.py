"""
ui/project_detail.py — Per-project detailed view: materials table + profit analysis + charts
Enhanced with HCI: tooltips, toast notifications, status bar, keyboard shortcuts, better validation
"""
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from ui.widgets import (section_header, styled_button, make_table,
                        form_field, ConfirmDialog, ToolTip, ToastNotification)
import database as db
import charts

BG       = "#1a1a2e"
CARD_BG  = "#16213e"
ACCENT   = "#e94560"
GREEN    = "#2ecc71"
BLUE     = "#3498db"
GOLD     = "#f5a623"
LABEL_FG = "#c0c0d0"
MUTED    = "#8888aa"
WHITE    = "#ffffff"
PURPLE   = "#9b59b6"


def fmt(amount):
    try:
        return f"₹{float(amount):,.2f}"
    except Exception:
        return "₹0.00"


class ProjectDetailFrame(tk.Frame):
    def __init__(self, parent, project_id, on_back=None, status_bar=None, **kwargs):
        super().__init__(parent, bg=BG, **kwargs)
        self.project_id = project_id
        self.on_back = on_back
        self.status_bar = status_bar
        self._chart_widgets = []
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()
        self._chart_widgets = []

        project   = db.get_project(self.project_id)
        materials = db.get_project_materials(self.project_id)
        total_cost = db.get_project_total_cost(self.project_id)
        contract   = project["contract_amount"]
        profit     = contract - total_cost
        margin     = (profit / contract * 100) if contract > 0 else 0

        # ── Header bar ───────────────────────────────────────────
        header = tk.Frame(self, bg=CARD_BG, pady=12)
        header.pack(fill="x")

        styled_button(header, "← Back to Projects",
                      self.on_back, color="#444466", small=True,
                      tooltip="Return to project list (Esc)").pack(side="left", padx=12, pady=2)
        tk.Label(header,
                 text=f"🏡  {project['customer_name']}  —  {project['location']}",
                 bg=CARD_BG, fg=WHITE,
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=8)
        status = project.get("status", "Active")
        status_color = {"Active": GREEN, "Completed": BLUE, "On Hold": GOLD}.get(status, BLUE)
        status_lbl = tk.Label(header, text=f"  {status}  ", bg=status_color, fg=WHITE,
                 font=("Segoe UI", 9, "bold"))
        status_lbl.pack(side="right", padx=16)
        ToolTip(status_lbl, f"Project status: {status}")

        # ── KPI strip with tooltips ──────────────────────────────
        kpi_row = tk.Frame(self, bg=BG, pady=8)
        kpi_row.pack(fill="x", padx=20)

        kpis = [
            ("Contract Value",   fmt(contract),   BLUE,
             "Total contract value agreed with client"),
            ("Material Cost",    fmt(total_cost), ACCENT,
             "Sum of all material costs in this project"),
            ("Profit",           fmt(profit),     GREEN if profit >= 0 else ACCENT,
             "Contract Value minus Material Cost"),
            ("Profit Margin",    f"{margin:.1f}%", GREEN if margin >= 20 else GOLD,
             "Profit as percentage of contract value"),
            ("Materials Count",  str(len(materials)), PURPLE,
             "Number of distinct materials used"),
        ]
        for title, val, col, tip in kpis:
            f = tk.Frame(kpi_row, bg=CARD_BG,
                         highlightbackground=col, highlightthickness=1)
            f.pack(side="left", padx=6, ipadx=10, ipady=6, fill="y")
            tk.Label(f, text=title, bg=CARD_BG, fg=MUTED,
                     font=("Segoe UI", 8)).pack(padx=8)
            tk.Label(f, text=val, bg=CARD_BG, fg=col,
                     font=("Segoe UI", 14, "bold")).pack(padx=8)
            ToolTip(f, tip)

        # ── Two-column layout: left=materials, right=charts ──────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        left_col  = tk.Frame(body, bg=BG)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right_col = tk.Frame(body, bg=BG, width=340)
        right_col.pack(side="right", fill="y", padx=(8, 0))
        right_col.pack_propagate(False)

        # ── Materials section (left) ──────────────────────────────
        section_header(left_col, "🧱  Materials Used", bg=BG)
        cols   = ("Material", "Qty", "Unit", "Unit Price", "Amount Used", "Total Cost")
        widths = [160, 65, 55, 100, 110, 110]
        tbl_f, self.tree = make_table(left_col, cols, widths, height=12)
        tbl_f.pack(fill="both", expand=True)

        for m in materials:
            total = m["amount_used"] * m["unit_price"]
            self.tree.insert("", "end", iid=str(m["id"]),
                             values=(
                                 m["material_name"],
                                 m["quantity"],
                                 m["unit"],
                                 fmt(m["unit_price"]),
                                 m["amount_used"],
                                 fmt(total),
                             ))

        # Material action buttons with tooltips
        mat_btns = tk.Frame(left_col, bg=BG)
        mat_btns.pack(fill="x", pady=(6, 0))
        styled_button(mat_btns, "+ Add Material",
                      lambda: self._open_add_material(), color=GREEN,
                      tooltip="Add a new material to this project (Ctrl+N)").pack(side="left", padx=(0, 6))
        styled_button(mat_btns, "✏️ Edit",
                      self._edit_material, color=GOLD,
                      tooltip="Edit the selected material entry").pack(side="left", padx=(0, 6))
        styled_button(mat_btns, "🗑 Delete",
                      self._delete_material, color=ACCENT,
                      tooltip="Delete material (with confirmation)").pack(side="left")

        # Notes
        if project.get("notes"):
            notes_f = tk.Frame(left_col, bg=CARD_BG,
                               highlightbackground="#2a2a4a", highlightthickness=1)
            notes_f.pack(fill="x", pady=(10, 0))
            tk.Label(notes_f, text="📝 Notes:", bg=CARD_BG, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=10, pady=(6, 0))
            tk.Label(notes_f, text=project["notes"], bg=CARD_BG, fg=LABEL_FG,
                     font=("Segoe UI", 9), wraplength=400, justify="left").pack(anchor="w", padx=10, pady=(0, 8))

        # ── Right: charts ────────────────────────────────────────
        section_header(right_col, "📊  Profit Analysis", bg=BG)

        donut_f = tk.Frame(right_col, bg=CARD_BG,
                           highlightbackground="#2a2a4a", highlightthickness=1)
        donut_f.pack(fill="x", pady=(0, 10))
        tk.Label(donut_f, text="Profit vs Material Cost",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 9, "bold")).pack(pady=(8, 2))
        donut = charts.donut_profit_cost(donut_f, contract, total_cost, profit)
        donut.pack(pady=(0, 8))
        self._chart_widgets.append(donut)

        pie_f = tk.Frame(right_col, bg=CARD_BG,
                         highlightbackground="#2a2a4a", highlightthickness=1)
        pie_f.pack(fill="x", pady=(0, 10))
        tk.Label(pie_f, text="Material Cost Breakdown",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 9, "bold")).pack(pady=(8, 2))
        pie = charts.pie_material_breakdown(pie_f, materials)
        pie.pack(pady=(0, 8))
        self._chart_widgets.append(pie)

    def _get_selected_material_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection",
                                   "Please select a material row first.\n\n"
                                   "Click on a row in the table to select it.",
                                   parent=self)
            return None
        return int(sel[0])

    def _open_add_material(self):
        AddEditMaterialDialog(self, self.project_id, on_save=self._on_material_saved)

    def _on_material_saved(self, action="saved"):
        self._refresh()
        ToastNotification(self, f"Material {action} successfully!")
        if self.status_bar:
            self.status_bar.set_status(f"✓ Material {action}", "#2ecc71")

    def _edit_material(self):
        mid = self._get_selected_material_id()
        if mid:
            mats = db.get_project_materials(self.project_id)
            mat  = next((m for m in mats if m["id"] == mid), None)
            if mat:
                AddEditMaterialDialog(self, self.project_id, material=mat,
                                      on_save=lambda: self._on_material_saved("updated"))

    def _delete_material(self):
        mid = self._get_selected_material_id()
        if mid:
            mats = db.get_project_materials(self.project_id)
            mat = next((m for m in mats if m["id"] == mid), None)
            name = mat["material_name"] if mat else "this material"
            dlg = ConfirmDialog(self,
                                f"Delete material '{name}'?\n\n"
                                f"This action cannot be undone.")
            self.wait_window(dlg)
            if dlg.result:
                db.delete_material(mid)
                self._refresh()
                ToastNotification(self, f"'{name}' deleted", color=ACCENT)
                if self.status_bar:
                    self.status_bar.set_status(f"🗑 Deleted material: {name}", ACCENT)

    def _refresh(self):
        self._build()

    def refresh(self):
        self._build()


# ─── Add / Edit Material Dialog ──────────────────────────────────────────────

class AddEditMaterialDialog(tk.Toplevel):
    def __init__(self, parent, project_id, material=None, on_save=None):
        super().__init__(parent)
        self.project_id = project_id
        self.material   = material
        self.on_save    = on_save
        self.title("Edit Material" if material else "Add Material")
        self.configure(bg=CARD_BG)
        self.resizable(False, False)
        self.grab_set()

        self.v_name      = tk.StringVar(value=material["material_name"] if material else "")
        self.v_qty       = tk.StringVar(value=str(material["quantity"]) if material else "")
        self.v_unit      = tk.StringVar(value=material["unit"] if material else "pcs")
        self.v_price     = tk.StringVar(value=str(material["unit_price"]) if material else "")
        self.v_used      = tk.StringVar(value=str(material["amount_used"]) if material else "")

        self._build()
        self._center()

        # Keyboard: Escape to close, Enter to save
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self._save())

        # Live cost preview
        for v in (self.v_price, self.v_used):
            v.trace_add("write", lambda *_: self._update_preview())

    def _build(self):
        tk.Label(self, text="🧱  Material Details", bg=CARD_BG, fg=WHITE,
                 font=("Segoe UI", 13, "bold")).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x", padx=20, pady=(0, 10))

        form = tk.Frame(self, bg=CARD_BG, padx=20)
        form.pack(fill="x")

        fields = [
            ("Material Name *",    self.v_name,  "e.g. Italian Marble"),
            ("Quantity Ordered",   self.v_qty,   "Total qty you have"),
            ("Unit",               self.v_unit,  "pcs / sq.ft / kg ..."),
            ("Unit Price (₹) *",   self.v_price, "Price per unit"),
            ("Amount Used *",      self.v_used,  "Units consumed in project"),
        ]
        for label, var, ph in fields:
            row, _ = form_field(form, label, var, placeholder=ph, width=26)
            row.pack(fill="x", pady=5)

        # Help text (Norman: Constraints & affordance)
        tk.Label(form, text="* Required fields. Press Enter to save, Escape to cancel.",
                 bg=CARD_BG, fg="#556677", font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 0))

        # Live cost preview
        self.preview_label = tk.Label(form, text="Estimated Cost: ₹0.00",
                                      bg="#0f3460", fg=GREEN,
                                      font=("Segoe UI", 11, "bold"),
                                      pady=6, padx=10)
        self.preview_label.pack(fill="x", pady=(10, 0))

        btn_f = tk.Frame(self, bg=CARD_BG, pady=14, padx=20)
        btn_f.pack(fill="x")
        styled_button(btn_f, "💾 Save", self._save, color=GREEN,
                      tooltip="Save material (Enter)").pack(side="right", padx=4)
        styled_button(btn_f, "Cancel", self.destroy, color="#444466",
                      tooltip="Discard changes (Esc)").pack(side="right", padx=4)

    def _update_preview(self):
        try:
            cost = float(self.v_price.get()) * float(self.v_used.get())
            self.preview_label.config(text=f"Estimated Cost: ₹{cost:,.2f}")
        except Exception:
            self.preview_label.config(text="Estimated Cost: ₹—")

    def _save(self):
        name  = self.v_name.get().strip()
        unit  = self.v_unit.get().strip() or "pcs"

        # Specific validation (Nielsen: Error prevention)
        if not name:
            messagebox.showerror("Validation Error",
                                 "Material Name is required.\n\nPlease enter the material name.",
                                 parent=self)
            return
        try:
            qty   = float(self.v_qty.get() or 0)
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Quantity must be a valid number.\n\nExample: 10 or 25.5",
                                 parent=self)
            return
        try:
            price = float(self.v_price.get())
            if price <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Unit Price must be a positive number.\n\nExample: 250.00",
                                 parent=self)
            return
        try:
            used  = float(self.v_used.get())
            if used < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Amount Used must be a non-negative number.\n\nExample: 5 or 12.5",
                                 parent=self)
            return

        if self.material:
            db.update_material(self.material["id"], name, qty, unit, price, used)
        else:
            db.add_material(self.project_id, name, qty, unit, price, used)

        if self.on_save:
            self.on_save()
        self.destroy()

    def _center(self):
        self.update_idletasks()
        px = self.master.winfo_rootx()
        py = self.master.winfo_rooty()
        pw = self.master.winfo_width()
        ph = self.master.winfo_height()
        self.geometry(f"+{px + (pw - self.winfo_width())//2}+{py + (ph - self.winfo_height())//2}")
