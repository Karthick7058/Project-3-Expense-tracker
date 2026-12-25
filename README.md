# Project-3-Expense-tracker
Expense Tracker That Saves Expenses on a CSV File.


# Personal Expense Tracker

Records expenses by category and saves them in `expenses.csv`, so they survive restarts.

## Run
Needs Python 3.10 or newer, with no extra installs. From this folder:

    python expense_tracker.py

## Menu
1. Add an expense (press Enter at the date prompt for today)
2. View all
3. Filter by category or by month (YYYY-MM)
4. Summary: total and share per category, grand total, biggest expense
5. Quit

Categories: Food, Travel, Study, Bills, Fun.

## CSV example
    date,category,description,amount
    2026-11-03,Food,Lunch at canteen,80.00
    2026-11-05,Travel,Bus pass,350.00

`expenses.csv` holds made-up sample data. It is created automatically if missing.
