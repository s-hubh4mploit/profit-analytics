"""
ui/widgets.py — Shared styled widgets and reusable components
Enhanced with HCI principles: tooltips, accessibility, better feedback
"""
import tkinter as tk
from tkinter import ttk

BG        = "#1a1a2e"
CARD_BG   = "#16213e"
ACCENT    = "#e94560"
GOLD      = "#f5a623"
GREEN     = "#2ecc71"
BLUE      = "#3498db"
LABEL_FG  = "#c0c0d0"
MUTED     = "#8888aa"
WHITE     = "#ffffff"


# ─── TOOLTIP (Norman's Principle: Visibility) ─────────────────────────────────

class ToolTip:
    """Hover tooltip for any widget — improves discoverability (Norman's visibility)."""
    def __init__(self, widget, text, delay=400):
        self.widget = widget
        self.text = text
        self.delay = delay
        self._tip_window = None
        self._after_id = None
        widget.bind("<Enter>", self._schedule)
        widget.bind("<Leave>", self._hide)

    def _schedule(self, event=None):
        self._after_id = self.widget.after(self.delay, self._show)

    def _show(self):
        if self._tip_window:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self._tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, bg="#2c3e6d", fg=WHITE,
                         font=("Segoe UI", 9), relief="solid", bd=1,
                         padx=8, pady=4)
        label.pack()

    def _hide(self, event=None):
        if self._after_id:
            self.widget.after_cancel(self._after_id)
            self._after_id = None
        if self._tip_window:
            self._tip_window.destroy()
            self._tip_window = None


# ─── TOAST NOTIFICATION (Shneiderman: Informative Feedback) ──────────────────

class ToastNotification:
    """Non-blocking feedback message that auto-dismisses — Shneiderman's Rule 3."""
    def __init__(self, parent, message, duration=2500, color=GREEN):
        self.parent = parent
        self.toast = tk.Frame(parent, bg=color, padx=16, pady=8)
        tk.Label(self.toast, text=f"✓  {message}", bg=color, fg=WHITE,
                 font=("Segoe UI", 10, "bold")).pack()
        self.toast.place(relx=0.5, rely=0.02, anchor="n")
        self.toast.lift()
        parent.after(duration, self._fade)

    def _fade(self):
        try:
            self.toast.destroy()
        except Exception:
            pass


# ─── STAT CARD ────────────────────────────────────────────────────────────────

def stat_card(parent, title, value, subtitle="", color=BLUE, width=180, tooltip=None):
    """A KPI stat card widget with optional tooltip."""
    frame = tk.Frame(parent, bg=CARD_BG, bd=0, relief="flat",
                     highlightbackground=color, highlightthickness=2, width=width)
    frame.pack_propagate(False)

    tk.Label(frame, text=title, bg=CARD_BG, fg=MUTED,
             font=("Segoe UI", 9, "normal")).pack(anchor="w", padx=12, pady=(10, 0))
    tk.Label(frame, text=value, bg=CARD_BG, fg=color,
             font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=12)
    if subtitle:
        tk.Label(frame, text=subtitle, bg=CARD_BG, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=12, pady=(0, 8))
    else:
        tk.Label(frame, text=" ", bg=CARD_BG).pack(pady=(0, 4))

    if tooltip:
        ToolTip(frame, tooltip)

    return frame


# ─── SECTION HEADER ──────────────────────────────────────────────────────────

def section_header(parent, text, bg=BG):
    tk.Label(parent, text=text, bg=bg, fg=WHITE,
             font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
    tk.Frame(parent, bg=ACCENT, height=2).pack(fill="x", padx=20, pady=(0, 10))


# ─── STYLED BUTTON ──────────────────────────────────────────────────────────

def styled_button(parent, text, command, color=BLUE, fg=WHITE, small=False,
                  tooltip=None, **kwargs):
    """Styled button with hover effect and optional tooltip."""
    size = 9 if small else 10
    btn = tk.Button(parent, text=text, command=command,
                    bg=color, fg=fg, activebackground=color, activeforeground=fg,
                    font=("Segoe UI", size, "bold"),
                    relief="flat", bd=0, cursor="hand2",
                    padx=10 if small else 16, pady=4 if small else 7, **kwargs)
    btn.bind("<Enter>", lambda e: btn.config(bg=_lighten(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))

    if tooltip:
        ToolTip(btn, tooltip)

    return btn


def _lighten(hex_color):
    """Lighten a hex color slightly for hover effect."""
    try:
        r = min(255, int(hex_color[1:3], 16) + 30)
        g = min(255, int(hex_color[3:5], 16) + 30)
        b = min(255, int(hex_color[5:7], 16) + 30)
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return hex_color


# ─── SEARCH BAR (Nielsen: Flexibility & Efficiency) ─────────────────────────

def search_bar(parent, search_var, placeholder="Search...", on_change=None):
    """Search entry with icon and live filtering — Nielsen Heuristic #7."""
    frame = tk.Frame(parent, bg=CARD_BG, highlightbackground="#2a2a4a",
                     highlightthickness=1)
    tk.Label(frame, text="🔍", bg=CARD_BG, fg=MUTED,
             font=("Segoe UI", 11)).pack(side="left", padx=(8, 2))
    entry = tk.Entry(frame, textvariable=search_var, bg="#0f3460", fg=WHITE,
                     insertbackground=WHITE, relief="flat",
                     font=("Segoe UI", 10), width=22)
    entry.pack(side="left", padx=(0, 8), ipady=5, pady=4)

    if placeholder:
        entry.insert(0, placeholder)
        entry.config(fg=MUTED)

        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=WHITE)

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=MUTED)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    if on_change:
        search_var.trace_add("write", lambda *_: on_change())

    ToolTip(entry, "Type to filter results (Ctrl+F)")
    return frame, entry


# ─── TABLE ────────────────────────────────────────────────────────────────────

def make_table(parent, columns, col_widths=None, height=14, bg=CARD_BG):
    """Create a styled Treeview table."""
    style = ttk.Style()
    style.configure("Custom.Treeview",
                    background=CARD_BG, foreground=LABEL_FG,
                    rowheight=28, fieldbackground=CARD_BG,
                    borderwidth=0, font=("Segoe UI", 9))
    style.configure("Custom.Treeview.Heading",
                    background="#0f3460", foreground=WHITE,
                    relief="flat", font=("Segoe UI", 9, "bold"))
    style.map("Custom.Treeview",
              background=[("selected", "#0f3460")],
              foreground=[("selected", WHITE)])

    frame = tk.Frame(parent, bg=bg)
    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        style="Custom.Treeview", height=height)

    for i, col in enumerate(columns):
        w = col_widths[i] if col_widths and i < len(col_widths) else 120
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="center" if i > 1 else "w", minwidth=50)

    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)

    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    return frame, tree


# ─── FORM FIELD ──────────────────────────────────────────────────────────────

def form_field(parent, label, var, placeholder="", width=32):
    """Label + Entry combo with placeholder support."""
    row = tk.Frame(parent, bg=CARD_BG)
    tk.Label(row, text=label, bg=CARD_BG, fg=LABEL_FG,
             font=("Segoe UI", 9), width=18, anchor="w").pack(side="left")
    entry = tk.Entry(row, textvariable=var, bg="#0f3460", fg=WHITE,
                     insertbackground=WHITE, relief="flat",
                     font=("Segoe UI", 10), width=width)
    entry.pack(side="left", padx=(4, 0), ipady=5)
    if placeholder and not var.get():
        entry.config(fg=MUTED)
        entry.insert(0, placeholder)

        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=WHITE)

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=MUTED)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
    return row, entry


# ─── CONFIRM DIALOG (Shneiderman: Permit easy reversal) ─────────────────────

class ConfirmDialog(tk.Toplevel):
    """Confirmation dialog — prevents accidental destructive actions."""
    def __init__(self, parent, message):
        super().__init__(parent)
        self.result = False
        self.title("Confirm Action")
        self.configure(bg=CARD_BG)
        self.resizable(False, False)
        self.grab_set()

        # Warning icon + message
        msg_frame = tk.Frame(self, bg=CARD_BG)
        msg_frame.pack(pady=(16, 8), padx=20, fill="x")
        tk.Label(msg_frame, text="⚠️", bg=CARD_BG, fg=GOLD,
                 font=("Segoe UI", 22)).pack(side="left", padx=(0, 12))
        tk.Label(msg_frame, text=message, bg=CARD_BG, fg=LABEL_FG,
                 font=("Segoe UI", 10), wraplength=280, justify="left").pack(side="left")

        btn_frame = tk.Frame(self, bg=CARD_BG)
        btn_frame.pack(pady=(0, 16), padx=20, fill="x")

        styled_button(btn_frame, "Yes, Delete", self._yes, color=ACCENT,
                      tooltip="Permanently delete this item").pack(side="right", padx=4)
        styled_button(btn_frame, "Cancel", self._no, color="#444466",
                      tooltip="Go back without deleting (Esc)").pack(side="right", padx=4)

        # Keyboard shortcut: Escape to cancel
        self.bind("<Escape>", lambda e: self._no())
        self.center()

    def center(self):
        self.update_idletasks()
        x = self.master.winfo_rootx() + (self.master.winfo_width() - self.winfo_width()) // 2
        y = self.master.winfo_rooty() + (self.master.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")

    def _yes(self):
        self.result = True
        self.destroy()

    def _no(self):
        self.destroy()


# ─── STATUS BAR (Shneiderman: Informative Feedback) ─────────────────────────

class StatusBar(tk.Frame):
    """Bottom status bar showing contextual info and last action feedback."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#0d1b3e", height=28, **kwargs)
        self.pack_propagate(False)

        self._status_label = tk.Label(self, text="Ready", bg="#0d1b3e", fg=MUTED,
                                       font=("Segoe UI", 8), padx=12)
        self._status_label.pack(side="left")

        self._shortcut_label = tk.Label(self, text="Ctrl+N: New  |  Del: Delete  |  F5: Refresh",
                                         bg="#0d1b3e", fg="#555577",
                                         font=("Segoe UI", 8), padx=12)
        self._shortcut_label.pack(side="right")

    def set_status(self, text, color=MUTED):
        self._status_label.config(text=text, fg=color)
        self.after(5000, lambda: self._status_label.config(text="Ready", fg=MUTED))
