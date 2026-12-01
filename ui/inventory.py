"""
ui/inventory.py — Inventory management: acquired materials, investment tracking
Enhanced with HCI: search, tooltips, toast notifications, status bar, keyboard shortcuts
"""
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from ui.widgets import (section_header, styled_button, make_table,
                        form_field, ConfirmDialog, stat_card, ToolTip,
                        ToastNotification, search_bar)
import database as db
import charts

BG       = "#1a1a2e"
CARD_BG  = "#16213e"
ACCENT   = "#e94560"
GREEN    = "#2ecc71"
BLUE     = "#3498db"
GOLD     = "#f5a623"
PURPLE   = "#9b59b6"
LABEL_FG = "#c0c0d0"
MUTED    = "#8888aa"
WHITE    = "#ffffff"

CATEGORIES = ["Flooring", "Furniture", "Paint", "Lighting", "Fabric",
              "Plumbing", "Electrical", "Décor", "Hardware", "Wood",
              "Glass", "Stone", "General", "Other"]
UNITS = ["pcs", "sq.ft", "sq.m", "kg", "litre", "box", "roll", "sheet",
         "meter", "set", "pair", "bag", "bundle"]


def fmt(v):
    try:
        return f"₹{float(v):,.2f}"
    except Exception:
        return "₹0.00"


class InventoryFrame(tk.Frame):
    def __init__(self, parent, status_bar=None, **kwargs):
        super().__init__(parent, bg=BG, **kwargs)
        self.status_bar = status_bar
        self._all_items = []
        self._search_var = tk.StringVar()
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        self._all_items = db.get_all_inventory()
        inv_items = self._all_items
        total_invested = sum(i["total_invested"] for i in inv_items)
        total_available_value = sum(i["quantity_available"] * i["unit_cost"] for i in inv_items)
        total_used_value = total_invested - total_available_value

        # ── Toolbar ──────────────────────────────────────────────
        toolbar = tk.Frame(self, bg=CARD_BG, pady=12)
        toolbar.pack(fill="x")
        tk.Label(toolbar, text="📦  Inventory Management",
                 bg=CARD_BG, fg=WHITE, font=("Segoe UI", 17, "bold")).pack(side="left", padx=20)

        # Search bar (Nielsen: Flexibility & efficiency of use)
        self._search_var = tk.StringVar()
        sf, _ = search_bar(toolbar, self._search_var,
                           placeholder="Search inventory...",
                           on_change=self._filter_table)
        sf.pack(side="right", padx=(0, 8))

        styled_button(toolbar, "+ Add Item",
                      lambda: self._open_add_dialog(),
                      tooltip="Add new inventory material (Ctrl+N)").pack(side="right", padx=8, pady=4)

        # ── KPI strip with tooltips ──────────────────────────────
        kpi_row = tk.Frame(self, bg=BG, pady=8)
        kpi_row.pack(fill="x", padx=20)

        kpis = [
            ("Total Items",      str(len(inv_items)),       BLUE,
             "Total unique materials in inventory"),
            ("Total Investment", fmt(total_invested),       ACCENT,
             "Total capital invested in purchasing materials"),
            ("Stock In Hand",    fmt(total_available_value), GREEN,
             "Current value of remaining available stock"),
            ("Used in Projects", fmt(total_used_value),     GOLD,
             "Value of materials consumed in projects"),
        ]
        for title, val, col, tip in kpis:
            f = tk.Frame(kpi_row, bg=CARD_BG,
                         highlightbackground=col, highlightthickness=1)
            f.pack(side="left", padx=6, ipadx=14, ipady=6)
            tk.Label(f, text=title, bg=CARD_BG, fg=MUTED,
                     font=("Segoe UI", 8)).pack(padx=8)
            tk.Label(f, text=val, bg=CARD_BG, fg=col,
                     font=("Segoe UI", 14, "bold")).pack(padx=8)
            ToolTip(f, tip)

        # ── Two-column layout ─────────────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=(4, 12))

        left_col = tk.Frame(body, bg=BG)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_col = tk.Frame(body, bg=BG, width=330)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        # ── Table (left) ──────────────────────────────────────────
        section_header(left_col, "📋  Inventory List", bg=BG)

        cols   = ("Material", "Category", "Qty Bought", "Available", "Unit", "Unit Cost", "Total Invested")
        widths = [160, 100, 95, 90, 60, 100, 120]
        tbl_f, self.tree = make_table(left_col, cols, widths, height=16)
        tbl_f.pack(fill="both", expand=True)

        self._populate_table(inv_items)

        # Action buttons with tooltips
        btn_row = tk.Frame(left_col, bg=BG, pady=6)
        btn_row.pack(fill="x")
        styled_button(btn_row, "✏️ Edit Selected",
                      self._edit_selected, color=GOLD,
                      tooltip="Edit the selected inventory item").pack(side="left", padx=(0, 8))
        styled_button(btn_row, "🗑 Delete",
                      self._delete_selected, color=ACCENT,
                      tooltip="Delete selected item (with confirmation)").pack(side="left", padx=(0, 8))
        styled_button(btn_row, "🔄 Refresh",
                      self.refresh, color="#444466",
                      tooltip="Reload inventory data (F5)").pack(side="right")

        # ── Charts (right) ────────────────────────────────────────
        section_header(right_col, "📊  Investment Breakdown", bg=BG)

        cat_data = db.get_inventory_category_breakdown()
        pie_f = tk.Frame(right_col, bg=CARD_BG,
                         highlightbackground="#2a2a4a", highlightthickness=1)
        pie_f.pack(fill="x", pady=(0, 10))
        tk.Label(pie_f, text="Investment by Category",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 9, "bold")).pack(pady=(8, 2))
        pie = charts.pie_inventory_categories(pie_f, cat_data)
        pie.pack(pady=(0, 8))

        bar_f = tk.Frame(right_col, bg=CARD_BG,
                         highlightbackground="#2a2a4a", highlightthickness=1)
        bar_f.pack(fill="both", expand=True)
        tk.Label(bar_f, text="Investment per Material (Top 10)",
                 bg=CARD_BG, fg=LABEL_FG, font=("Segoe UI", 9, "bold")).pack(pady=(8, 2))
        top_items = sorted(inv_items, key=lambda x: x["total_invested"], reverse=True)[:10]
        bar = charts.bar_inventory_items(bar_f, top_items)
        bar.pack(fill="both", expand=True, pady=(0, 8))

    def _populate_table(self, items):
        self.tree.delete(*self.tree.get_children())
        for item in items:
            self.tree.insert("", "end", iid=str(item["id"]),
                             values=(
                                 item["material_name"],
                                 item["category"],
                                 f"{item['quantity_purchased']} {item['unit']}",
                                 f"{item['quantity_available']} {item['unit']}",
                                 item["unit"],
                                 fmt(item["unit_cost"]),
                                 fmt(item["total_invested"]),
                             ))

    def _filter_table(self):
        """Live search filtering — Nielsen Heuristic #7."""
        query = self._search_var.get().lower().strip()
        if not query or query == "search inventory...":
            self._populate_table(self._all_items)
            return
        filtered = [i for i in self._all_items
                    if query in i["material_name"].lower()
                    or query in i["category"].lower()
                    or query in i.get("supplier", "").lower()]
        self._populate_table(filtered)

    def _get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection",
                                   "Please select an inventory item first.\n\n"
                                   "Click on a row in the table to select it.",
                                   parent=self)
            return None
        return int(sel[0])

    def _open_add_dialog(self):
        AddEditInventoryDialog(self, on_save=self._on_item_saved)

    def _on_item_saved(self, action="saved"):
        self.refresh()
        ToastNotification(self, f"Inventory item {action} successfully!")
        if self.status_bar:
            self.status_bar.set_status(f"✓ Inventory item {action}", "#2ecc71")

    def _edit_selected(self):
        iid = self._get_selected_id()
        if iid:
            items = db.get_all_inventory()
            item  = next((i for i in items if i["id"] == iid), None)
            if item:
                AddEditInventoryDialog(self, item=item,
                                       on_save=lambda: self._on_item_saved("updated"))

    def _delete_selected(self):
        iid = self._get_selected_id()
        if iid:
            items = db.get_all_inventory()
            item = next((i for i in items if i["id"] == iid), None)
            name = item["material_name"] if item else "this item"
            dlg = ConfirmDialog(self,
                                f"Delete '{name}' from inventory?\n\n"
                                f"This action cannot be undone.")
            self.wait_window(dlg)
            if dlg.result:
                db.delete_inventory_item(iid)
                self.refresh()
                ToastNotification(self, f"'{name}' deleted", color=ACCENT)
                if self.status_bar:
                    self.status_bar.set_status(f"🗑 Deleted: {name}", ACCENT)

    def refresh(self):
        self._build()


# ─── Add / Edit Inventory Dialog ─────────────────────────────────────────────

class AddEditInventoryDialog(tk.Toplevel):
    def __init__(self, parent, item=None, on_save=None):
        super().__init__(parent)
        self.item    = item
        self.on_save = on_save
        self.title("Edit Inventory Item" if item else "Add Inventory Item")
        self.configure(bg=CARD_BG)
        self.resizable(False, False)
        self.grab_set()

        self.v_name     = tk.StringVar(value=item["material_name"] if item else "")
        self.v_category = tk.StringVar(value=item["category"] if item else "General")
        self.v_qty      = tk.StringVar(value=str(item["quantity_purchased"]) if item else "")
        self.v_available= tk.StringVar(value=str(item["quantity_available"]) if item else "")
        self.v_unit     = tk.StringVar(value=item["unit"] if item else "pcs")
        self.v_cost     = tk.StringVar(value=str(item["unit_cost"]) if item else "")
        self.v_supplier = tk.StringVar(value=item.get("supplier", "") if item else "")
        self.v_notes    = tk.StringVar(value=item.get("notes", "") if item else "")

        self._build()
        self._center()

        # Keyboard: Escape to close, Enter to save (Nielsen: Flexibility)
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Return>", lambda e: self._save())

        for v in (self.v_qty, self.v_cost):
            v.trace_add("write", lambda *_: self._update_preview())

    def _build(self):
        tk.Label(self, text="📦  Inventory Item", bg=CARD_BG, fg=WHITE,
                 font=("Segoe UI", 13, "bold")).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x", padx=20, pady=(0, 10))

        form = tk.Frame(self, bg=CARD_BG, padx=20)
        form.pack(fill="x")

        row, _ = form_field(form, "Material Name *", self.v_name, "e.g. Oak Wood Panels", width=26)
        row.pack(fill="x", pady=4)

        cat_row = tk.Frame(form, bg=CARD_BG)
        cat_row.pack(fill="x", pady=4)
        tk.Label(cat_row, text="Category", bg=CARD_BG, fg=LABEL_FG,
                 font=("Segoe UI", 9), width=18, anchor="w").pack(side="left")
        ttk.Combobox(cat_row, textvariable=self.v_category,
                     values=CATEGORIES, state="readonly", width=23).pack(side="left", padx=4)

        qu_row = tk.Frame(form, bg=CARD_BG)
        qu_row.pack(fill="x", pady=4)
        tk.Label(qu_row, text="Quantity Purchased *", bg=CARD_BG, fg=LABEL_FG,
                 font=("Segoe UI", 9), width=18, anchor="w").pack(side="left")
        tk.Entry(qu_row, textvariable=self.v_qty, bg="#0f3460", fg=WHITE,
                 insertbackground=WHITE, relief="flat",
                 font=("Segoe UI", 10), width=10).pack(side="left", padx=4, ipady=5)
        tk.Label(qu_row, text="Unit:", bg=CARD_BG, fg=LABEL_FG,
                 font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        ttk.Combobox(qu_row, textvariable=self.v_unit,
                     values=UNITS, width=10).pack(side="left")

        avail_row, _ = form_field(form, "Qty Available", self.v_available, "Remaining stock", width=26)
        avail_row.pack(fill="x", pady=4)

        cost_row, _ = form_field(form, "Unit Cost (₹) *", self.v_cost, "Cost per unit", width=26)
        cost_row.pack(fill="x", pady=4)

        sup_row, _ = form_field(form, "Supplier", self.v_supplier, "Supplier name", width=26)
        sup_row.pack(fill="x", pady=4)

        notes_row, _ = form_field(form, "Notes", self.v_notes, "Optional notes", width=26)
        notes_row.pack(fill="x", pady=4)

        # Help text (Norman: Constraints & affordance)
        tk.Label(form, text="* Required fields. Press Enter to save, Escape to cancel.",
                 bg=CARD_BG, fg="#556677", font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 0))

        self.preview_label = tk.Label(form, text="Total Investment: ₹0.00",
                                      bg="#0f3460", fg=GREEN,
                                      font=("Segoe UI", 11, "bold"),
                                      pady=6, padx=10)
        self.preview_label.pack(fill="x", pady=(10, 0))

        btn_f = tk.Frame(self, bg=CARD_BG, pady=14, padx=20)
        btn_f.pack(fill="x")
        styled_button(btn_f, "💾 Save", self._save, color=GREEN,
                      tooltip="Save inventory item (Enter)").pack(side="right", padx=4)
        styled_button(btn_f, "Cancel", self.destroy, color="#444466",
                      tooltip="Discard changes (Esc)").pack(side="right", padx=4)

    def _update_preview(self):
        try:
            total = float(self.v_qty.get()) * float(self.v_cost.get())
            self.preview_label.config(text=f"Total Investment: ₹{total:,.2f}")
        except Exception:
            self.preview_label.config(text="Total Investment: ₹—")

    def _save(self):
        name     = self.v_name.get().strip()
        category = self.v_category.get()
        unit     = self.v_unit.get().strip() or "pcs"
        supplier = self.v_supplier.get().strip()
        notes    = self.v_notes.get().strip()

        # Specific validation (Nielsen: Error prevention)
        if not name:
            messagebox.showerror("Validation Error",
                                 "Material Name is required.\n\nPlease enter the material name.",
                                 parent=self)
            return
        try:
            qty = float(self.v_qty.get())
            if qty <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Quantity must be a positive number.\n\nExample: 10 or 25.5",
                                 parent=self)
            return
        try:
            cost = float(self.v_cost.get())
            if cost <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Validation Error",
                                 "Unit Cost must be a positive number.\n\nExample: 150.00 or 2500",
                                 parent=self)
            return

        try:
            available = float(self.v_available.get()) if self.v_available.get().strip() else qty
        except ValueError:
            available = qty

        if self.item:
            db.update_inventory_item(self.item["id"], name, category, qty, unit,
                                     cost, available, supplier, notes)
        else:
            db.add_inventory_item(name, category, qty, unit, cost, supplier, notes)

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
