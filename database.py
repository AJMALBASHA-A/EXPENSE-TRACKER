"""
database.py - SQLite Database Layer for Smart Expense Tracker
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")


def get_connection():
    """Return a database connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT NOT NULL UNIQUE,
            icon      TEXT DEFAULT '💰',
            color     TEXT DEFAULT '#6366f1'
        );

        CREATE TABLE IF NOT EXISTS budgets (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id   INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
            month         TEXT NOT NULL,          -- Format: YYYY-MM
            amount        REAL NOT NULL CHECK(amount >= 0),
            UNIQUE(category_id, month)
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            title         TEXT NOT NULL,
            amount        REAL NOT NULL CHECK(amount > 0),
            category_id   INTEGER REFERENCES categories(id) ON DELETE SET NULL,
            date          TEXT NOT NULL,           -- Format: YYYY-MM-DD
            note          TEXT DEFAULT '',
            payment_mode  TEXT DEFAULT 'Cash',     -- Cash / Card / UPI / Net Banking
            created_at    TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS income (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            amount      REAL NOT NULL CHECK(amount > 0),
            date        TEXT NOT NULL,
            source      TEXT DEFAULT 'Salary',
            note        TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now'))
        );

        -- Seed default categories
        INSERT OR IGNORE INTO categories (name, icon, color) VALUES
            ('Food & Dining',   '🍔', '#f97316'),
            ('Transport',       '🚗', '#3b82f6'),
            ('Shopping',        '🛍️', '#ec4899'),
            ('Entertainment',   '🎬', '#a855f7'),
            ('Health',          '🏥', '#10b981'),
            ('Utilities',       '💡', '#f59e0b'),
            ('Education',       '📚', '#6366f1'),
            ('Travel',          '✈️', '#14b8a6'),
            ('Rent',            '🏠', '#64748b'),
            ('Others',          '📦', '#94a3b8');
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialised at:", DB_PATH)


# ─────────────────────────── CATEGORIES ───────────────────────────

def get_all_categories():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_category(name, icon="💰", color="#6366f1"):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO categories (name, icon, color) VALUES (?,?,?)", (name, icon, color))
        conn.commit()
        return True, "Category added."
    except sqlite3.IntegrityError:
        return False, "Category already exists."
    finally:
        conn.close()


# ─────────────────────────── EXPENSES ─────────────────────────────

def add_expense(title, amount, category_id, date, note="", payment_mode="Cash"):
    conn = get_connection()
    conn.execute(
        "INSERT INTO expenses (title, amount, category_id, date, note, payment_mode) VALUES (?,?,?,?,?,?)",
        (title, amount, category_id, date, note, payment_mode)
    )
    conn.commit()
    conn.close()


def get_expenses(month=None, category_id=None, limit=200):
    """Fetch expenses, optionally filtered by month (YYYY-MM) and/or category."""
    conn = get_connection()
    query = """
        SELECT e.*, c.name AS category_name, c.icon AS category_icon, c.color AS category_color
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE 1=1
    """
    params = []
    if month:
        query += " AND strftime('%Y-%m', e.date) = ?"
        params.append(month)
    if category_id:
        query += " AND e.category_id = ?"
        params.append(category_id)
    query += " ORDER BY e.date DESC, e.created_at DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_expense(expense_id, title, amount, category_id, date, note, payment_mode):
    conn = get_connection()
    conn.execute(
        "UPDATE expenses SET title=?, amount=?, category_id=?, date=?, note=?, payment_mode=? WHERE id=?",
        (title, amount, category_id, date, note, payment_mode, expense_id)
    )
    conn.commit()
    conn.close()


def delete_expense(expense_id):
    conn = get_connection()
    conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()


# ─────────────────────────── INCOME ───────────────────────────────

def add_income(title, amount, date, source="Salary", note=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO income (title, amount, date, source, note) VALUES (?,?,?,?,?)",
        (title, amount, date, source, note)
    )
    conn.commit()
    conn.close()


def get_income(month=None):
    conn = get_connection()
    query = "SELECT * FROM income WHERE 1=1"
    params = []
    if month:
        query += " AND strftime('%Y-%m', date) = ?"
        params.append(month)
    query += " ORDER BY date DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_income(income_id):
    conn = get_connection()
    conn.execute("DELETE FROM income WHERE id=?", (income_id,))
    conn.commit()
    conn.close()


# ─────────────────────────── BUDGETS ──────────────────────────────

def set_budget(category_id, month, amount):
    conn = get_connection()
    conn.execute(
        "INSERT INTO budgets (category_id, month, amount) VALUES (?,?,?) "
        "ON CONFLICT(category_id, month) DO UPDATE SET amount=excluded.amount",
        (category_id, month, amount)
    )
    conn.commit()
    conn.close()


def get_budgets(month):
    conn = get_connection()
    rows = conn.execute("""
        SELECT b.*, c.name AS category_name, c.icon AS category_icon, c.color AS category_color,
               COALESCE((
                   SELECT SUM(e.amount) FROM expenses e
                   WHERE e.category_id = b.category_id
                     AND strftime('%Y-%m', e.date) = b.month
               ), 0) AS spent
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.month = ?
        ORDER BY c.name
    """, (month,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────── ANALYTICS ────────────────────────────

def get_monthly_summary(month):
    """Returns total income, total expense, and net savings for a month."""
    conn = get_connection()
    total_expense = conn.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE strftime('%Y-%m', date)=?", (month,)
    ).fetchone()[0]
    total_income = conn.execute(
        "SELECT COALESCE(SUM(amount),0) FROM income WHERE strftime('%Y-%m', date)=?", (month,)
    ).fetchone()[0]
    conn.close()
    return {
        "month": month,
        "total_income": total_income,
        "total_expense": total_expense,
        "net_savings": total_income - total_expense
    }


def get_category_breakdown(month):
    """Expense breakdown by category for given month."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.name, c.icon, c.color,
               COALESCE(SUM(e.amount), 0) AS total
        FROM categories c
        LEFT JOIN expenses e ON e.category_id = c.id
            AND strftime('%Y-%m', e.date) = ?
        GROUP BY c.id
        ORDER BY total DESC
    """, (month,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_daily_spending(month):
    """Day-by-day expense totals for a month."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT date, SUM(amount) AS total
        FROM expenses
        WHERE strftime('%Y-%m', date) = ?
        GROUP BY date
        ORDER BY date
    """, (month,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_monthly_trend(year):
    """Month-by-month expense/income totals for a year."""
    conn = get_connection()
    expenses = conn.execute("""
        SELECT strftime('%m', date) AS month, SUM(amount) AS total
        FROM expenses WHERE strftime('%Y', date)=?
        GROUP BY month
    """, (year,)).fetchall()
    income = conn.execute("""
        SELECT strftime('%m', date) AS month, SUM(amount) AS total
        FROM income WHERE strftime('%Y', date)=?
        GROUP BY month
    """, (year,)).fetchall()
    conn.close()

    exp_map = {r["month"]: r["total"] for r in expenses}
    inc_map = {r["month"]: r["total"] for r in income}
    months = [f"{int(m):02d}" for m in range(1, 13)]
    return [
        {"month": m, "expense": exp_map.get(m, 0), "income": inc_map.get(m, 0)}
        for m in months
    ]


def get_top_expenses(month, limit=5):
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.title, e.amount, e.date, c.name AS category, c.icon
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE strftime('%Y-%m', e.date)=?
        ORDER BY e.amount DESC LIMIT ?
    """, (month, limit)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_expenses(keyword):
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.*, c.name AS category_name, c.icon AS category_icon, c.color AS category_color
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE e.title LIKE ? OR e.note LIKE ?
        ORDER BY e.date DESC LIMIT 100
    """, (f"%{keyword}%", f"%{keyword}%")).fetchall()
    conn.close()
    return [dict(r) for r in rows]
