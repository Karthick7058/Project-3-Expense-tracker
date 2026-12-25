"""Personal Expense Tracker with CSV storage (Python 3.10+)."""

import csv
import math
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

# Keep the CSV beside this script, whichever folder the program is run from.
FILE = Path(__file__).with_name("expenses.csv")
FIELDS = ["date", "category", "description", "amount"]
CATEGORIES = ["Food", "Travel", "Study", "Bills", "Fun"]


# ---------- Validation ----------

def parse_date(text):
    """Return the date as YYYY-MM-DD, or raise ValueError."""
    # Re-formatting turns 2026-1-5 into 2026-01-05, so the month filter works.
    return datetime.strptime(text.strip(), "%Y-%m-%d").date().isoformat()


def parse_amount(text):
    """Return a positive amount rounded to 2 places, or raise ValueError."""
    amount = round(float(text), 2)
    # float() also accepts "nan" and "inf", which would ruin the totals.
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("amount must be a positive number")
    return amount


# ---------- Storage ----------

def ensure_file():
    """Create the CSV with its header row if it is missing or empty."""
    if not FILE.exists() or FILE.stat().st_size == 0:
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, FIELDS).writeheader()


def load_expenses():
    """Read all valid rows, warning about any that are damaged."""
    ensure_file()
    expenses = []
    with open(FILE, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"The first line of {FILE.name} must be: {','.join(FIELDS)}")
        for row in reader:
            try:
                expenses.append({
                    "date": parse_date(row["date"]),
                    "category": row["category"].strip(),
                    "description": row["description"].strip(),
                    "amount": parse_amount(row["amount"]),
                })
            except (ValueError, TypeError, AttributeError):
                print(f"Warning: skipped a bad row at line {reader.line_num}.")
    return expenses


def save_expense(expense):
    """Append one expense to the CSV."""
    ensure_file()
    # A hand-edited file may lack a final newline, which would join two rows.
    needs_newline = not FILE.read_bytes().endswith((b"\n", b"\r"))
    with open(FILE, "a", newline="", encoding="utf-8") as f:
        if needs_newline:
            f.write("\n")
        csv.DictWriter(f, FIELDS).writerow(
            {**expense, "amount": f"{expense['amount']:.2f}"})


# ---------- Input helpers ----------

def ask(prompt, parse, error):
    """Repeat the question until parse() accepts the answer."""
    while True:
        try:
            return parse(input(prompt).strip())
        except ValueError:
            print(error)


def parse_category(text):
    """Accept a category number or name."""
    for number, name in enumerate(CATEGORIES, start=1):
        if text == str(number) or text.lower() == name.lower():
            return name
    raise ValueError("unknown category")


def parse_description(text):
    if not text:
        raise ValueError("empty description")
    return text


def parse_month(text):
    return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")


def ask_category():
    print("  ".join(f"{i}.{name}" for i, name in enumerate(CATEGORIES, start=1)))
    return ask("Category: ", parse_category, "Pick a number or name from the list.")


# ---------- Menu actions ----------

def add_expense():
    today = date.today().isoformat()
    expense = {
        "date": ask(f"Date YYYY-MM-DD (Enter for {today}): ",
                    lambda t: parse_date(t or today), "That is not a valid date."),
        "category": ask_category(),
        "description": ask("Description: ", parse_description,
                           "Description cannot be empty."),
        "amount": ask("Amount (Rs): ", parse_amount,
                      "Enter a number above zero, such as 120.50."),
    }
    save_expense(expense)
    print("Saved.")


def show_table(expenses):
    if not expenses:
        print("No expenses found.")
        return
    print(f"\n{'Date':<12}{'Category':<10}{'Description':<26}{'Amount':>10}")
    print("-" * 58)
    for e in sorted(expenses, key=lambda e: e["date"]):
        print(f"{e['date']:<12}{e['category']:<10}"
              f"{e['description'][:24]:<26}{e['amount']:>10.2f}")
    print("-" * 58)
    print(f"{'Total':<48}{sum(e['amount'] for e in expenses):>10.2f}")


def filter_expenses():
    expenses = load_expenses()
    choice = input("Filter by 1) category or 2) month: ").strip()
    if choice == "1":
        category = ask_category()
        show_table([e for e in expenses if e["category"] == category])
    elif choice == "2":
        month = ask("Month YYYY-MM: ", parse_month, "Use the form 2026-12.")
        show_table([e for e in expenses if e["date"][:7] == month])
    else:
        print("Please choose 1 or 2.")


def show_summary():
    expenses = load_expenses()
    if not expenses:
        print("No expenses found.")
        return
    totals = defaultdict(float)
    for e in expenses:
        totals[e["category"]] += e["amount"]
    grand_total = sum(totals.values())

    print(f"\n{'Category':<12}{'Total':>12}{'Share':>9}")
    print("-" * 33)
    for category, total in sorted(totals.items(), key=lambda item: -item[1]):
        print(f"{category:<12}{total:>12.2f}{total / grand_total:>9.1%}")
    print("-" * 33)
    print(f"{'Grand total':<12}{grand_total:>12.2f}")

    biggest = max(expenses, key=lambda e: e["amount"])
    print(f"Biggest expense: {biggest['description']} "
          f"(Rs {biggest['amount']:.2f}, {biggest['date']})")


def main():
    actions = {
        "1": add_expense,
        "2": lambda: show_table(load_expenses()),
        "3": filter_expenses,
        "4": show_summary,
    }
    while True:
        print("\n1. Add  2. View all  3. Filter  4. Summary  5. Quit")
        choice = input("Choose 1-5: ").strip()
        if choice == "5":
            break
        if choice not in actions:
            print("Please enter a number from 1 to 5.")
            continue
        try:
            actions[choice]()
        except (OSError, ValueError, csv.Error) as error:
            # For example, the file is locked by a spreadsheet app.
            print(f"File problem: {error}")
    print("Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
