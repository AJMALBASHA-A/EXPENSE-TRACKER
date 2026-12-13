"""
cli.py - Command-Line Interface for Smart Expense Tracker
"""

import os
import sys
from datetime import datetime, date
from database import (
    init_db, get_all_categories, add_category,
    add_expense, get_expenses, update_expense, delete_expense,
    add_income, get_income, delete_income,
    set_budget, get_budgets,
    get_monthly_summary, get_category_breakdown,
    get_daily_spending, get_monthly_trend, get_top_expenses, search_expenses
)

# ─────────────────────────── COLORS ────────────────────────────────
R  = "\033[0m"
B  = "\033[1m"
CY = "\033[96m"
GR = "\033[92m"
YL = "\033[93m"
RD = "\033[91m"
MG = "\033[95m"
BL = "\033[94m"
DM = "\033[2m"

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
PAYMENT_MODES = ["Cash", "Card", "UPI", "Net Banking"]
INCOME_SOURCES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header(title="Smart Expense Tracker"):
    print(f"\n{CY}{B}{'─'*54}{R}")
    print(f"{CY}{B}  💸  {title:^44}{R}")
    print(f"{CY}{B}{'─'*54}{R}\n")


def prompt(msg, default=None):
    suffix = f" [{default}]" if default else ""
    val = input(f"  {YL}▸ {msg}{suffix}: {R}").strip()
    return val if val else default


def confirm(msg):
    return input(f"  {RD}⚠  {msg} (y/n): {R}").strip().lower() == "y"


def pick_from_list(items, label="item"):
    for i, item in enumerate(items, 1):
        print(f"  {DM}{i:2}.{R} {item}")
    val = prompt(f"Choose {label} number")
    try:
        idx = int(val) - 1
        if 0 <= idx < len(items):
            return items[idx]
    except (TypeError, ValueError):
        pass
    return None


def format_currency(amount):
    return f"₹{amount:,.2f}"


def bar(pct, width=20):
    filled = int(pct / 100 * width)
    color = GR if pct < 70 else YL if pct < 90 else RD
    return f"{color}{'█' * filled}{'░' * (width - filled)}{R} {pct:.0f}%"


def current_month():
    return datetime.today().strftime("%Y-%m")


def current_year():
    return datetime.today().strftime("%Y")


# ─────────────────────────── EXPENSES ──────────────────────────────

def menu_add_expense():
    clear(); header("Add Expense")
    title = prompt("Title (e.g. Lunch, Uber)")
    if not title:
        print(f"  {RD}Title cannot be empty.{R}"); return

    try:
        amount = float(prompt("Amount (₹)"))
        assert amount > 0
    except:
        print(f"  {RD}Invalid amount.{R}"); return

    cats = get_all_categories()
    print(f"\n  {B}Category:{R}")
    for i, c in enumerate(cats, 1):
        print(f"  {DM}{i:2}.{R} {c['icon']} {c['name']}")
    try:
        cat_idx = int(prompt("Category number")) - 1
        cat = cats[cat_idx]
    except:
        print(f"  {RD}Invalid category.{R}"); return

    date_str = prompt("Date (YYYY-MM-DD)", default=str(date.today()))
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except:
        print(f"  {RD}Invalid date.{R}"); return

    note = prompt("Note (optional)", default="")
    print(f"\n  {B}Payment Mode:{R}")
    mode = pick_from_list(PAYMENT_MODES, "mode")
    if not mode:
        mode = "Cash"

    add_expense(title, amount, cat["id"], date_str, note, mode)
    print(f"\n  {GR}✅ Expense '{title}' of {format_currency(amount)} added!{R}")
    input(f"\n  {DM}Press Enter to continue...{R}")


def menu_view_expenses():
    clear(); header("View Expenses")
    month = prompt("Month (YYYY-MM)", default=current_month())
    expenses = get_expenses(month=month)

    if not expenses:
        print(f"  {DM}No expenses found for {month}.{R}")
        input(f"\n  {DM}Press Enter...{R}"); return

    print(f"\n  {'#':<4} {'Date':<12} {'Title':<22} {'Category':<18} {'Mode':<12} {'Amount':>10}")
    print(f"  {'─'*80}")
    total = 0
    for i, e in enumerate(expenses, 1):
        cat = f"{e.get('category_icon','?')} {e.get('category_name','—')}"
        print(f"  {DM}{i:<4}{R} {e['date']:<12} {e['title']:<22} {cat:<18} {e['payment_mode']:<12} {GR}{format_currency(e['amount']):>10}{R}")
        total += e["amount"]
    print(f"  {'─'*80}")
    print(f"  {B}{'Total':>60} {YL}{format_currency(total):>10}{R}")
    input(f"\n  {DM}Press Enter...{R}")


def menu_delete_expense():
    clear(); header("Delete Expense")
    month = prompt("Month (YYYY-MM)", default=current_month())
    expenses = get_expenses(month=month)
    if not expenses:
        print(f"  {DM}No expenses found.{R}"); input(); return

    for i, e in enumerate(expenses, 1):
        print(f"  {DM}{i:2}.{R} {e['date']} | {e['title']:<20} | {format_currency(e['amount'])}")

    try:
        idx = int(prompt("Enter number to delete")) - 1
        exp = expenses[idx]
    except:
        print(f"  {RD}Invalid selection.{R}"); return

    if confirm(f"Delete '{exp['title']}' ({format_currency(exp['amount'])})?"):
        delete_expense(exp["id"])
        print(f"  {GR}✅ Deleted.{R}")
    input(f"\n  {DM}Press Enter...{R}")


def menu_search_expenses():
    clear(); header("Search Expenses")
    keyword = prompt("Search keyword")
    if not keyword:
        return
    results = search_expenses(keyword)
    if not results:
        print(f"  {DM}No results found.{R}")
    else:
        for e in results:
            cat = f"{e.get('category_icon','?')} {e.get('category_name','—')}"
            print(f"  {e['date']}  {e['title']:<22}  {cat:<18}  {GR}{format_currency(e['amount'])}{R}")
    input(f"\n  {DM}Press Enter...{R}")


# ─────────────────────────── INCOME ────────────────────────────────

def menu_add_income():
    clear(); header("Add Income")
    title = prompt("Title (e.g. Monthly Salary)")
    if not title: return
    try:
        amount = float(prompt("Amount (₹)")); assert amount > 0
    except:
        print(f"  {RD}Invalid amount.{R}"); return
    date_str = prompt("Date (YYYY-MM-DD)", default=str(date.today()))
    source = pick_from_list(INCOME_SOURCES, "source") or "Other"
    note = prompt("Note (optional)", default="")
    add_income(title, amount, date_str, source, note)
    print(f"\n  {GR}✅ Income '{title}' of {format_currency(amount)} added!{R}")
    input(f"\n  {DM}Press Enter...{R}")


def menu_view_income():
    clear(); header("Income Records")
    month = prompt("Month (YYYY-MM)", default=current_month())
    records = get_income(month=month)
    if not records:
        print(f"  {DM}No income records.{R}"); input(); return
    total = 0
    print(f"\n  {'Date':<12} {'Title':<28} {'Source':<15} {'Amount':>10}")
    print(f"  {'─'*68}")
    for r in records:
        print(f"  {r['date']:<12} {r['title']:<28} {r['source']:<15} {GR}{format_currency(r['amount']):>10}{R}")
        total += r["amount"]
    print(f"  {'─'*68}")
    print(f"  {B}{'Total':>55} {YL}{format_currency(total):>10}{R}")
    input(f"\n  {DM}Press Enter...{R}")


# ─────────────────────────── BUDGETS ───────────────────────────────

def menu_set_budget():
    clear(); header("Set Monthly Budget")
    month = prompt("Month (YYYY-MM)", default=current_month())
    cats = get_all_categories()
    for i, c in enumerate(cats, 1):
        print(f"  {DM}{i:2}.{R} {c['icon']} {c['name']}")
    try:
        cat = cats[int(prompt("Category number")) - 1]
    except:
        print(f"  {RD}Invalid.{R}"); return
    try:
        amount = float(prompt(f"Budget for '{cat['name']}' in {month} (₹)")); assert amount >= 0
    except:
        print(f"  {RD}Invalid amount.{R}"); return
    set_budget(cat["id"], month, amount)
    print(f"\n  {GR}✅ Budget set: {cat['icon']} {cat['name']} → {format_currency(amount)} for {month}{R}")
    input(f"\n  {DM}Press Enter...{R}")


def menu_view_budgets():
    clear(); header("Budget Overview")
    month = prompt("Month (YYYY-MM)", default=current_month())
    budgets = get_budgets(month)
    if not budgets:
        print(f"  {DM}No budgets set for {month}.{R}"); input(); return
    print()
    for b in budgets:
        pct = (b["spent"] / b["amount"] * 100) if b["amount"] > 0 else 0
        status = f"{RD}OVER BUDGET{R}" if pct > 100 else ""
        print(f"  {b['category_icon']} {b['category_name']:<18}  Budget: {YL}{format_currency(b['amount']):<10}{R}  Spent: {GR}{format_currency(b['spent']):<10}{R}")
        print(f"  {'':4}{bar(min(pct,100))} {status}")
        print()
    input(f"  {DM}Press Enter...{R}")


# ─────────────────────────── ANALYTICS ────────────────────────────

def menu_dashboard():
    clear(); header("Monthly Dashboard")
    month = prompt("Month (YYYY-MM)", default=current_month())
    s = get_monthly_summary(month)
    breakdown = get_category_breakdown(month)
    top = get_top_expenses(month)

    print(f"\n  {B}📅 Summary for {month}{R}")
    print(f"  {'─'*40}")
    print(f"  {GR}Income   : {format_currency(s['total_income'])}{R}")
    print(f"  {RD}Expenses : {format_currency(s['total_expense'])}{R}")
    net_color = GR if s["net_savings"] >= 0 else RD
    print(f"  {net_color}Savings  : {format_currency(s['net_savings'])}{R}")

    print(f"\n  {B}📊 Spending by Category{R}")
    print(f"  {'─'*40}")
    grand = sum(b["total"] for b in breakdown) or 1
    for b in breakdown:
        if b["total"] > 0:
            pct = b["total"] / grand * 100
            filled = int(pct / 100 * 18)
            print(f"  {b['icon']} {b['name']:<16} {YL}{format_currency(b['total']):>10}{R}  {'█'*filled}{'░'*(18-filled)} {pct:.1f}%")

    print(f"\n  {B}🏆 Top 5 Expenses{R}")
    print(f"  {'─'*40}")
    for t in top:
        print(f"  {t.get('icon','?')} {t['title']:<22} {RD}{format_currency(t['amount']):>10}{R}  {DM}{t['date']}{R}")

    input(f"\n  {DM}Press Enter...{R}")


def menu_yearly_trend():
    clear(); header("Yearly Trend")
    year = prompt("Year (YYYY)", default=current_year())
    trend = get_monthly_trend(year)

    print(f"\n  {B}{'Month':<8} {'Income':>12} {'Expense':>12} {'Savings':>12}{R}")
    print(f"  {'─'*48}")
    for t in trend:
        mo = MONTHS[int(t["month"]) - 1]
        savings = t["income"] - t["expense"]
        sc = GR if savings >= 0 else RD
        print(f"  {mo:<8} {GR}{format_currency(t['income']):>12}{R} {RD}{format_currency(t['expense']):>12}{R} {sc}{format_currency(savings):>12}{R}")

    total_inc = sum(t["income"] for t in trend)
    total_exp = sum(t["expense"] for t in trend)
    print(f"  {'─'*48}")
    print(f"  {B}{'Total':<8} {GR}{format_currency(total_inc):>12}{R} {RD}{format_currency(total_exp):>12}{R} {GR if total_inc>=total_exp else RD}{format_currency(total_inc-total_exp):>12}{R}")
    input(f"\n  {DM}Press Enter...{R}")


def menu_daily_spending():
    clear(); header("Daily Spending Chart")
    month = prompt("Month (YYYY-MM)", default=current_month())
    data = get_daily_spending(month)
    if not data:
        print(f"  {DM}No data.{R}"); input(); return
    max_val = max(d["total"] for d in data) or 1
    print()
    for d in data:
        w = int(d["total"] / max_val * 35)
        bar_str = f"{'█'*w}{'░'*(35-w)}"
        print(f"  {d['date']}  {YL}{bar_str}{R}  {format_currency(d['total'])}")
    input(f"\n  {DM}Press Enter...{R}")


# ─────────────────────────── CATEGORIES ───────────────────────────

def menu_manage_categories():
    clear(); header("Categories")
    cats = get_all_categories()
    for i, c in enumerate(cats, 1):
        print(f"  {DM}{i:2}.{R} {c['icon']} {c['name']:<20} {DM}{c['color']}{R}")
    print()
    choice = prompt("Press A to add new category or Enter to go back", default="")
    if choice.lower() == "a":
        name = prompt("Category name")
        icon = prompt("Emoji icon", default="💰")
        add_category(name, icon)
        print(f"  {GR}✅ Category added.{R}")
    input(f"\n  {DM}Press Enter...{R}")


# ─────────────────────────── MAIN MENU ────────────────────────────

def main_menu():
    while True:
        clear(); header()
        today = datetime.today()
        summary = get_monthly_summary(today.strftime("%Y-%m"))

        print(f"  {DM}Today: {today.strftime('%A, %d %B %Y')}{R}")
        print(f"  {GR}This month income   : {format_currency(summary['total_income'])}{R}")
        print(f"  {RD}This month expenses : {format_currency(summary['total_expense'])}{R}")
        net_c = GR if summary["net_savings"] >= 0 else RD
        print(f"  {net_c}Net savings         : {format_currency(summary['net_savings'])}{R}\n")

        options = [
            ("1", "➕  Add Expense"),
            ("2", "📋  View Expenses"),
            ("3", "🗑   Delete Expense"),
            ("4", "🔍  Search Expenses"),
            ("─", ""),
            ("5", "💰  Add Income"),
            ("6", "📥  View Income"),
            ("─", ""),
            ("7", "🎯  Set Budget"),
            ("8", "📊  Budget Overview"),
            ("─", ""),
            ("9", "🖥   Monthly Dashboard"),
            ("10", "📈  Yearly Trend"),
            ("11", "📅  Daily Spending Chart"),
            ("─", ""),
            ("12", "🏷   Manage Categories"),
            ("0", "🚪  Exit"),
        ]

        for key, label in options:
            if key == "─":
                print(f"  {DM}  {'─'*38}{R}")
            else:
                print(f"  {CY}[{key}]{R} {label}")

        choice = prompt("\n  Enter choice")

        actions = {
            "1":  menu_add_expense,
            "2":  menu_view_expenses,
            "3":  menu_delete_expense,
            "4":  menu_search_expenses,
            "5":  menu_add_income,
            "6":  menu_view_income,
            "7":  menu_set_budget,
            "8":  menu_view_budgets,
            "9":  menu_dashboard,
            "10": menu_yearly_trend,
            "11": menu_daily_spending,
            "12": menu_manage_categories,
            "0":  lambda: sys.exit(print(f"\n  {CY}Goodbye! 👋{R}\n")),
        }

        fn = actions.get(choice)
        if fn:
            fn()
        else:
            print(f"  {RD}Invalid option.{R}")


if __name__ == "__main__":
    init_db()
    main_menu()
