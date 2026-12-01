# Profit Analytics — Project & Inventory Financial Dashboard

A desktop data analytics and financial tracking application built with **Python**, **SQLite**, and **Matplotlib** to analyze project profitability, material cost drivers, and inventory capital allocation for interior design operations.

## Analytics Capabilities

- **Executive KPI Monitoring (`ui/dashboard.py`)**
  - Aggregates total contract revenue, material expenditure, net profit, weighted profit margin percentage, and total inventory capital invested across all projects.
- **Comparative Project Profitability (`ui/analytics.py`, `charts.py`)**
  - Grouped bar visualizations comparing **Contract Value vs. Material Cost vs. Profit** per project.
  - Automated project profitability ranking table with margin percentage calculations and performance tiering (`Excellent >= 30%`, `Good >= 15%`, `Low < 15%`).
- **Material Cost Breakdown (`charts.py`, `ui/project_detail.py`)**
  - Project-level profit-margin donut charts and per-material cost share pie charts.
  - Cross-project material spend distribution highlighting top cost drivers (top 8 materials + `Others`).
- **Inventory Capital & Stock Analytics (`ui/inventory.py`, `database.py`)**
  - Tracks total capital invested, stock-in-hand valuation, and consumed material value.
  - Category-wise investment pie chart and top-10 highest-invested materials horizontal bar chart.

## Data Model (`database.py`)

Backed by a normalized **SQLite** database (`profit_analytics.db`, initialized automatically on first run):

- `projects`: Client contract values, locations, creation dates, and project status (`Active`, `Completed`, `On Hold`).
- `project_materials`: Material quantities, unit prices, and amounts consumed per project (`FOREIGN KEY` with `ON DELETE CASCADE`).
- `inventory`: Purchased stock quantities, unit costs, total capital invested, available quantities, categories, and supplier metadata.

## Tech Stack

- **Data & Visualization:** Matplotlib, NumPy, SQLite3
- **Desktop Interface:** Tkinter, `ttkbootstrap`, Pillow
- **Packaging:** PyInstaller (`Profit Analytics.spec`)

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python main.py
   ```
   The SQLite schema is initialized automatically on startup in `profit_analytics.db`.

## Project Structure

```text
.
├── main.py                 # Application entry point, navigation, keyboard shortcuts
├── database.py             # SQLite schema, CRUD operations, and SQL aggregation queries
├── charts.py               # Matplotlib figure generators embedded in Tkinter
├── requirements.txt        # Python dependencies
├── Profit Analytics.spec   # PyInstaller build specification
└── ui/
    ├── dashboard.py        # Executive KPI summary and overview charts
    ├── projects.py         # Project portfolio table, search, and summary metrics
    ├── project_detail.py   # Per-project material cost table and margin visuals
    ├── inventory.py        # Inventory stock valuation and investment charts
    ├── analytics.py        # Cross-project profitability and cost-share analytics
    └── widgets.py          # Reusable KPI cards, tables, tooltips, and feedback widgets
```
