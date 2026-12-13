"""
seed_data.py - Populate the database with realistic sample data for testing
Run: python seed_data.py
"""

import random
from datetime import date, timedelta
from database import init_db, get_all_categories, add_expense, add_income, set_budget

init_db()
cats = {c["name"]: c for c in get_all_categories()}

EXPENSES = [
    ("Lunch at Saravana Bhavan", "Food & Dining", 350, "UPI"),
    ("Dinner with family", "Food & Dining", 1200, "Card"),
    ("Swiggy order", "Food & Dining", 450, "UPI"),
    ("Coffee at CCD", "Food & Dining", 180, "Cash"),
    ("Zomato dinner", "Food & Dining", 600, "UPI"),
    ("Monthly bus pass", "Transport", 500, "Cash"),
    ("Uber ride", "Transport", 280, "UPI"),
    ("Petrol", "Transport", 1500, "Card"),
    ("Auto fare", "Transport", 120, "Cash"),
    ("Amazon purchase", "Shopping", 2500, "Card"),
    ("Clothes shopping", "Shopping", 3200, "Card"),
    ("Flipkart order", "Shopping", 1800, "UPI"),
    ("Movie tickets", "Entertainment", 700, "UPI"),
    ("Netflix subscription", "Entertainment", 649, "Card"),
    ("Spotify premium", "Entertainment", 119, "Card"),
    ("Doctor visit", "Health", 500, "Cash"),
    ("Medicine", "Health", 380, "Card"),
    ("Electricity bill", "Utilities", 1200, "Net Banking"),
    ("Internet bill", "Utilities", 799, "Net Banking"),
    ("Phone recharge", "Utilities", 299, "UPI"),
    ("Online course", "Education", 4999, "Card"),
    ("Books", "Education", 850, "Cash"),
    ("House rent", "Rent", 12000, "Net Banking"),
    ("Grocery", "Food & Dining", 2200, "UPI"),
    ("Weekend trip fuel", "Travel", 2000, "Card"),
    ("Hotel stay", "Travel", 3500, "Card"),
    ("Miscellaneous", "Others", 650, "Cash"),
]

today = date.today()
for month_offset in range(3):
    month_start = (today.replace(day=1) - timedelta(days=30 * month_offset))
    for title, cat_name, base_amount, mode in EXPENSES:
        amount = base_amount * random.uniform(0.85, 1.2)
        day_offset = random.randint(0, 27)
        exp_date = month_start.replace(day=1) + timedelta(days=day_offset)
        if exp_date > today:
            exp_date = today
        cat = cats.get(cat_name)
        if cat:
            add_expense(title, round(amount, 2), cat["id"], str(exp_date), "", mode)

    # Income
    salary_date = month_start.replace(day=1)
    add_income("Monthly Salary", 75000, str(salary_date), "Salary", "TCS payroll")
    if random.random() > 0.5:
        freelance_date = month_start.replace(day=15)
        add_income("Freelance Project", random.randint(5000, 20000), str(freelance_date), "Freelance")

    # Budgets
    budget_map = {
        "Food & Dining": 8000, "Transport": 3000, "Shopping": 5000,
        "Entertainment": 2000, "Health": 3000, "Utilities": 3500,
        "Education": 5000, "Travel": 5000, "Rent": 13000, "Others": 2000
    }
    budget_month = month_start.strftime("%Y-%m")
    for cat_name, amount in budget_map.items():
        cat = cats.get(cat_name)
        if cat:
            set_budget(cat["id"], budget_month, amount)

print("✅ Sample data seeded successfully! Launch the app now.")
