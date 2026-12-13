# 💸 Smart Expense Tracker

A full-featured personal finance tracker built with **Python + SQLite**.  
Includes both a **Web App (Flask)** and a **CLI** interface.

---

## 📁 Project Structure

```
expense_tracker/
├── database.py       ← All SQLite DB logic (models + queries)
├── app.py            ← Flask web application + REST API
├── cli.py            ← Terminal CLI interface
├── seed_data.py      ← Populate with sample data
├── requirements.txt  ← Python dependencies
├── expenses.db       ← SQLite database (auto-created)
└── README.md
```

---

## 🗃️ Database Schema (SQLite)

| Table        | Description                          |
|-------------|--------------------------------------|
| `categories` | Expense categories with icon & color |
| `expenses`   | All expense records                  |
| `income`     | All income records                   |
| `budgets`    | Monthly budget per category          |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install flask
```

### 2. (Optional) Load sample data
```bash
python seed_data.py
```

### 3a. Run the Web App
```bash
python app.py
```
Open → **http://localhost:5000**

### 3b. Run the CLI
```bash
python cli.py
```

---

## ✨ Features

### 📊 Dashboard
- Monthly income / expense / savings summary
- Spending breakdown by category (doughnut chart)
- Daily spending bar chart
- Top 5 largest expenses

### 📋 Expense Management
- Add / view / delete expenses
- Filter by month
- Live search by title or note
- Categorized with payment mode (Cash / Card / UPI / Net Banking)

### 💰 Income Tracking
- Add multiple income sources (Salary, Freelance, Business, etc.)
- Monthly income view

### 🎯 Budget Planner
- Set monthly budgets per category
- Visual progress bars with colour warnings (green → yellow → red)
- Over-budget alerts

### 📈 Analytics
- Yearly trend line chart (income vs. expense)
- Month-by-month comparison

### 🏷 Categories
- 10 built-in categories with emojis
- Add custom categories with icon and colour

---

## 🛠 Tech Stack

| Layer      | Technology            |
|------------|----------------------|
| Language   | Python 3.8+          |
| Database   | SQLite (via sqlite3) |
| Web        | Flask 3.x            |
| Charts     | Chart.js 4.x         |
| CLI colors | ANSI escape codes    |
| Fonts      | Google Fonts (web)   |

---

## 📱 Web App Screenshots

The web app features a **dark theme** with:
- Sticky navigation with month picker
- Responsive card layout
- Interactive charts
- Modal forms for data entry
- Toast notifications

---

## 🧪 API Endpoints

| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/api/expenses`       | List expenses (+ ?month) |
| POST   | `/api/expenses`       | Add expense              |
| DELETE | `/api/expenses/<id>`  | Delete expense           |
| GET    | `/api/income`         | List income              |
| POST   | `/api/income`         | Add income               |
| DELETE | `/api/income/<id>`    | Delete income            |
| GET    | `/api/budgets`        | Get budgets for month    |
| POST   | `/api/budgets`        | Set/update budget        |
| GET    | `/api/summary`        | Monthly summary          |
| GET    | `/api/breakdown`      | Category breakdown       |
| GET    | `/api/daily`          | Daily spending data      |
| GET    | `/api/trend`          | Yearly trend data        |
| GET    | `/api/categories`     | All categories           |
| POST   | `/api/categories`     | Add category             |
