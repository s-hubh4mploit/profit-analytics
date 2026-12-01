"""
database.py — SQLite data layer for Interior Design Profit Analytics
"""
import sys
import os
import sqlite3
from datetime import date

# When packaged as a PyInstaller .exe, store the database next to the .exe
# so data persists. When running as a script, store it next to the script.
if getattr(sys, "frozen", False):
    _BASE_DIR = os.path.dirname(sys.executable)
else:
    _BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(_BASE_DIR, "profit_analytics.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            location TEXT NOT NULL,
            contract_amount REAL NOT NULL DEFAULT 0,
            notes TEXT,
            created_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active'
        );

        CREATE TABLE IF NOT EXISTS project_materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            material_name TEXT NOT NULL,
            quantity REAL NOT NULL DEFAULT 0,
            unit TEXT NOT NULL DEFAULT 'pcs',
            unit_price REAL NOT NULL DEFAULT 0,
            amount_used REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'General',
            quantity_purchased REAL NOT NULL DEFAULT 0,
            unit TEXT NOT NULL DEFAULT 'pcs',
            unit_cost REAL NOT NULL DEFAULT 0,
            total_invested REAL NOT NULL DEFAULT 0,
            quantity_available REAL NOT NULL DEFAULT 0,
            date_acquired TEXT NOT NULL,
            supplier TEXT,
            notes TEXT
        );
    """)
    conn.commit()
    conn.close()


# ─── PROJECTS ────────────────────────────────────────────────────────────────

def add_project(customer_name, location, contract_amount, notes=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO projects (customer_name, location, contract_amount, notes, created_date) VALUES (?,?,?,?,?)",
        (customer_name, location, float(contract_amount), notes, str(date.today()))
    )
    conn.commit()
    pid = cur.lastrowid
    conn.close()
    return pid


def get_all_projects():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM projects ORDER BY created_date DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_project(pid):
    conn = get_connection()
    row = conn.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_project(pid, customer_name, location, contract_amount, notes, status):
    conn = get_connection()
    conn.execute(
        "UPDATE projects SET customer_name=?, location=?, contract_amount=?, notes=?, status=? WHERE id=?",
        (customer_name, location, float(contract_amount), notes, status, pid)
    )
    conn.commit()
    conn.close()


def delete_project(pid):
    conn = get_connection()
    conn.execute("DELETE FROM projects WHERE id=?", (pid,))
    conn.commit()
    conn.close()


# ─── PROJECT MATERIALS ────────────────────────────────────────────────────────

def add_material(project_id, material_name, quantity, unit, unit_price, amount_used):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO project_materials (project_id, material_name, quantity, unit, unit_price, amount_used) VALUES (?,?,?,?,?,?)",
        (project_id, material_name, float(quantity), unit, float(unit_price), float(amount_used))
    )
    conn.commit()
    mid = cur.lastrowid
    conn.close()
    return mid


def get_project_materials(project_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM project_materials WHERE project_id=? ORDER BY id",
        (project_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_material(mid, material_name, quantity, unit, unit_price, amount_used):
    conn = get_connection()
    conn.execute(
        "UPDATE project_materials SET material_name=?, quantity=?, unit=?, unit_price=?, amount_used=? WHERE id=?",
        (material_name, float(quantity), unit, float(unit_price), float(amount_used), mid)
    )
    conn.commit()
    conn.close()


def delete_material(mid):
    conn = get_connection()
    conn.execute("DELETE FROM project_materials WHERE id=?", (mid,))
    conn.commit()
    conn.close()


def get_project_total_cost(project_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(amount_used * unit_price), 0) as total FROM project_materials WHERE project_id=?",
        (project_id,)
    ).fetchone()
    conn.close()
    return row["total"] if row else 0.0


# ─── INVENTORY ───────────────────────────────────────────────────────────────

def add_inventory_item(material_name, category, quantity_purchased, unit, unit_cost, supplier="", notes=""):
    total_invested = float(quantity_purchased) * float(unit_cost)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO inventory
           (material_name, category, quantity_purchased, unit, unit_cost, total_invested, quantity_available, date_acquired, supplier, notes)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (material_name, category, float(quantity_purchased), unit, float(unit_cost),
         total_invested, float(quantity_purchased), str(date.today()), supplier, notes)
    )
    conn.commit()
    iid = cur.lastrowid
    conn.close()
    return iid


def get_all_inventory():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM inventory ORDER BY date_acquired DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_inventory_item(iid, material_name, category, quantity_purchased, unit, unit_cost,
                          quantity_available, supplier, notes):
    total_invested = float(quantity_purchased) * float(unit_cost)
    conn = get_connection()
    conn.execute(
        """UPDATE inventory SET material_name=?, category=?, quantity_purchased=?, unit=?,
           unit_cost=?, total_invested=?, quantity_available=?, supplier=?, notes=? WHERE id=?""",
        (material_name, category, float(quantity_purchased), unit, float(unit_cost),
         total_invested, float(quantity_available), supplier, notes, iid)
    )
    conn.commit()
    conn.close()


def delete_inventory_item(iid):
    conn = get_connection()
    conn.execute("DELETE FROM inventory WHERE id=?", (iid,))
    conn.commit()
    conn.close()


# ─── ANALYTICS HELPERS ───────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()

    total_projects = conn.execute("SELECT COUNT(*) as c FROM projects").fetchone()["c"]
    total_contract = conn.execute("SELECT COALESCE(SUM(contract_amount),0) as s FROM projects").fetchone()["s"]

    # total material cost across all projects
    total_cost = conn.execute(
        "SELECT COALESCE(SUM(amount_used * unit_price), 0) as s FROM project_materials"
    ).fetchone()["s"]

    total_profit = total_contract - total_cost
    margin = (total_profit / total_contract * 100) if total_contract > 0 else 0

    total_inventory_investment = conn.execute(
        "SELECT COALESCE(SUM(total_invested),0) as s FROM inventory"
    ).fetchone()["s"]

    active_projects = conn.execute(
        "SELECT COUNT(*) as c FROM projects WHERE status='Active'"
    ).fetchone()["c"]

    conn.close()
    return {
        "total_projects": total_projects,
        "active_projects": active_projects,
        "total_contract": total_contract,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "margin_pct": margin,
        "total_inventory_investment": total_inventory_investment,
    }


def get_projects_profit_data():
    """Returns list of (customer_name, contract, cost, profit) for all projects."""
    conn = get_connection()
    projects = conn.execute("SELECT id, customer_name, contract_amount FROM projects").fetchall()
    result = []
    for p in projects:
        cost = conn.execute(
            "SELECT COALESCE(SUM(amount_used * unit_price),0) as s FROM project_materials WHERE project_id=?",
            (p["id"],)
        ).fetchone()["s"]
        result.append({
            "name": p["customer_name"],
            "contract": p["contract_amount"],
            "cost": cost,
            "profit": p["contract_amount"] - cost,
        })
    conn.close()
    return result


def get_material_category_breakdown():
    """Returns material name → total cost across all projects."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT material_name, SUM(amount_used * unit_price) as total
           FROM project_materials GROUP BY material_name ORDER BY total DESC"""
    ).fetchall()
    conn.close()
    return [(r["material_name"], r["total"]) for r in rows]


def get_inventory_category_breakdown():
    """Returns category → total invested."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT category, SUM(total_invested) as total FROM inventory GROUP BY category ORDER BY total DESC"
    ).fetchall()
    conn.close()
    return [(r["category"], r["total"]) for r in rows]
