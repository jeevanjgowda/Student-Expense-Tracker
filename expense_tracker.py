# ==============================================================
# Student Expense Tracker  –  Enhanced Version
# ==============================================================
# Features:
#   • Add / Edit / Delete / View expenses
#   • Category-wise filtering
#   • Search by description
#   • Budget limit with warnings
#   • Detailed spending report with % breakdown
#   • Export summary to a .txt report file
#   • CSV-based persistent storage
# ==============================================================

import os
import sys
from datetime import datetime

# ──────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────
FILE_NAME       = "expenses.csv"
REPORT_FILE     = "expense_report.txt"
CURRENCY        = "₹"
CATEGORY_OPTIONS = ["Food", "Travel", "Books", "Entertainment", "Health", "Misc"]
DEFAULT_BUDGET  = 5000.0          # monthly budget (user can change)

# ──────────────────────────────────────────────────────────────
# In-memory store  (parallel lists → simple and beginner-friendly)
# ──────────────────────────────────────────────────────────────
descriptions : list[str]   = []
amounts      : list[float] = []
categories   : list[str]   = []
dates        : list[str]   = []   # date added (YYYY-MM-DD)

budget: list[float] = [DEFAULT_BUDGET]   # mutable container so helpers can modify it


# ==============================================================
# SECTION 1 – FILE HANDLING
# ==============================================================

def load_expenses() -> None:
    """Load expenses from CSV file into memory on start-up."""
    if not os.path.exists(FILE_NAME):
        return
    with open(FILE_NAME, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 3:
                continue
            # Support old 3-field format (no date) and new 4-field format
            desc, amt_str, cat = parts[0], parts[1], parts[2]
            date = parts[3] if len(parts) >= 4 else datetime.today().strftime("%Y-%m-%d")
            try:
                amt = float(amt_str)
            except ValueError:
                continue
            descriptions.append(desc)
            amounts.append(amt)
            categories.append(cat)
            dates.append(date)


def save_expenses() -> None:
    """Persist in-memory data to CSV."""
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        for d, a, c, dt in zip(descriptions, amounts, categories, dates):
            f.write(f"{d},{a},{c},{dt}\n")


# ==============================================================
# SECTION 2 – DISPLAY HELPERS
# ==============================================================

def print_header(title: str) -> None:
    width = 52
    print("\n" + "═" * width)
    print(f"  {title}")
    print("═" * width)


def print_table(indices: list[int]) -> None:
    """Print a formatted table for the given list of record indices."""
    if not indices:
        print("  (no records to show)")
        return
    print(f"\n  {'#':<4} {'Description':<18} {'Amount':>10} {'Category':<14} {'Date'}")
    print("  " + "─" * 62)
    for idx in indices:
        print(
            f"  {idx+1:<4} "
            f"{descriptions[idx]:<18} "
            f"{CURRENCY}{amounts[idx]:>9.2f} "
            f"{categories[idx]:<14} "
            f"{dates[idx]}"
        )
    subtotal = sum(amounts[i] for i in indices)
    print("  " + "─" * 62)
    print(f"  {'Subtotal':<23} {CURRENCY}{subtotal:>9.2f}")


def budget_warning() -> None:
    """Warn the user if total spending is near or over the budget."""
    total = sum(amounts)
    pct   = (total / budget[0]) * 100 if budget[0] > 0 else 0
    if pct >= 100:
        print(f"\n  ⚠️  OVER BUDGET! Spent {CURRENCY}{total:.2f} / {CURRENCY}{budget[0]:.2f}")
    elif pct >= 80:
        print(f"\n  ⚠️  Warning: {pct:.1f}% of budget used ({CURRENCY}{total:.2f} / {CURRENCY}{budget[0]:.2f})")


# ==============================================================
# SECTION 3 – CORE FUNCTIONS
# ==============================================================

# ── 3a. Add ──────────────────────────────────────────────────
def add_expenses() -> None:
    print_header("Add New Expenses")
    print("  Enter descriptions separated by spaces  (e.g.: lunch pen bus)")
    desc_input = input("  Descriptions : ").strip()
    print("  Enter amounts  separated by spaces  (e.g.: 40 59 30)")
    amt_input  = input("  Amounts      : ").strip()

    desc_list   = desc_input.split()
    amt_str_list = amt_input.split()

    if not desc_list:
        print("\n  [Info] Nothing entered.")
        return

    if len(desc_list) != len(amt_str_list):
        print(f"\n  [Error] {len(desc_list)} descriptions but {len(amt_str_list)} amounts – must match.")
        return

    # Category
    print("\n  Select a category for ALL items entered now:")
    for i, opt in enumerate(CATEGORY_OPTIONS, start=1):
        print(f"    {i}. {opt}")
    cat_choice = input(f"  Choice (1–{len(CATEGORY_OPTIONS)}): ").strip()
    try:
        cat_index = int(cat_choice) - 1
        if not (0 <= cat_index < len(CATEGORY_OPTIONS)):
            raise ValueError
        chosen_cat = CATEGORY_OPTIONS[cat_index]
    except ValueError:
        print("  [Warning] Invalid choice – defaulting to 'Misc'")
        chosen_cat = "Misc"

    today = datetime.today().strftime("%Y-%m-%d")
    added = 0
    for d, amt_str in zip(desc_list, amt_str_list):
        amt_str = amt_str.replace(",", ".")
        try:
            amt = float(amt_str)
            if amt < 0:
                raise ValueError
        except ValueError:
            print(f"  → Skipping '{d}': '{amt_str}' is not a valid positive number.")
            continue
        descriptions.append(d)
        amounts.append(amt)
        categories.append(chosen_cat)
        dates.append(today)
        added += 1
        print(f"  ✔  '{d}'  {CURRENCY}{amt:.2f}  [{chosen_cat}]")

    if added:
        save_expenses()
        print(f"\n  [Success] {added} expense(s) added.")
        budget_warning()
    else:
        print("\n  [Info] No valid expense was added.")


# ── 3b. View / Filter ────────────────────────────────────────
def view_expenses() -> None:
    print_header("View Expenses")
    if not descriptions:
        print("  No expenses recorded yet.")
        return

    print("  Filter by:\n  1. All\n  2. Category\n  3. Search by keyword")
    choice = input("  Choice: ").strip()

    if choice == "2":
        print("\n  Categories:")
        for i, c in enumerate(CATEGORY_OPTIONS, 1):
            print(f"    {i}. {c}")
        sel = input("  Choose category number: ").strip()
        try:
            cat = CATEGORY_OPTIONS[int(sel) - 1]
        except (ValueError, IndexError):
            print("  Invalid choice.")
            return
        indices = [i for i, c in enumerate(categories) if c == cat]
        print(f"\n  Expenses in '{cat}':")
        print_table(indices)

    elif choice == "3":
        keyword = input("  Enter keyword: ").strip().lower()
        indices = [i for i, d in enumerate(descriptions) if keyword in d.lower()]
        print(f"\n  Results for '{keyword}':")
        print_table(indices)

    else:
        print_table(list(range(len(descriptions))))


# ── 3c. Edit ─────────────────────────────────────────────────
def edit_expense() -> None:
    print_header("Edit an Expense")
    if not descriptions:
        print("  No expenses to edit.")
        return
    print_table(list(range(len(descriptions))))
    try:
        num = int(input("\n  Enter expense number to edit: ").strip()) - 1
        if not (0 <= num < len(descriptions)):
            raise ValueError
    except ValueError:
        print("  [Error] Invalid number.")
        return

    print(f"\n  Editing: {descriptions[num]} | {CURRENCY}{amounts[num]:.2f} | {categories[num]}")
    new_desc = input(f"  New description [{descriptions[num]}]: ").strip()
    new_amt  = input(f"  New amount      [{amounts[num]}]: ").strip()
    print("  Categories:")
    for i, c in enumerate(CATEGORY_OPTIONS, 1):
        print(f"    {i}. {c}")
    new_cat = input(f"  New category (1–{len(CATEGORY_OPTIONS)}) [{categories[num]}]: ").strip()

    if new_desc:
        descriptions[num] = new_desc
    if new_amt:
        try:
            amounts[num] = float(new_amt.replace(",", "."))
        except ValueError:
            print("  [Warning] Invalid amount – keeping old value.")
    if new_cat:
        try:
            idx = int(new_cat) - 1
            if 0 <= idx < len(CATEGORY_OPTIONS):
                categories[num] = CATEGORY_OPTIONS[idx]
        except ValueError:
            pass

    save_expenses()
    print("  [Success] Expense updated.")


# ── 3d. Delete ───────────────────────────────────────────────
def delete_expense() -> None:
    print_header("Delete an Expense")
    if not descriptions:
        print("  No expenses to delete.")
        return
    print_table(list(range(len(descriptions))))
    try:
        num = int(input("\n  Enter expense number to delete: ").strip()) - 1
        if not (0 <= num < len(descriptions)):
            raise ValueError
    except ValueError:
        print("  [Error] Invalid number.")
        return

    confirm = input(
        f"  Delete '{descriptions[num]}' ({CURRENCY}{amounts[num]:.2f})? (y/n): "
    ).strip().lower()
    if confirm == "y":
        descriptions.pop(num)
        amounts.pop(num)
        categories.pop(num)
        dates.pop(num)
        save_expenses()
        print("  [Success] Expense deleted.")
    else:
        print("  Cancelled.")


# ── 3e. Total ────────────────────────────────────────────────
def calculate_total() -> None:
    print_header("Total Expenses")
    if not amounts:
        print("  No expenses to total.")
        return
    total = sum(amounts)
    print(f"\n  Total spending  : {CURRENCY}{total:.2f}")
    print(f"  Budget          : {CURRENCY}{budget[0]:.2f}")
    remaining = budget[0] - total
    status = "remaining" if remaining >= 0 else "OVER budget"
    print(f"  {CURRENCY}{abs(remaining):.2f} {status}")


# ── 3f. Report ───────────────────────────────────────────────
def show_report() -> None:
    print_header("Spending Report")
    if not descriptions:
        print("  No data to report.")
        return

    total = sum(amounts)

    # Per-category breakdown
    cat_totals: dict[str, float] = {c: 0.0 for c in CATEGORY_OPTIONS}
    cat_counts: dict[str, int]   = {c: 0   for c in CATEGORY_OPTIONS}
    for amt, cat in zip(amounts, categories):
        cat_totals[cat] = cat_totals.get(cat, 0.0) + amt
        cat_counts[cat] = cat_counts.get(cat, 0)   + 1

    print(f"\n  {'Category':<14} {'Count':>5} {'Total':>10} {'Share':>8}")
    print("  " + "─" * 42)
    for cat in CATEGORY_OPTIONS:
        if cat_totals[cat] > 0:
            share = (cat_totals[cat] / total) * 100
            bar   = "█" * int(share / 5)        # simple text bar (each █ ≈ 5%)
            print(
                f"  {cat:<14} {cat_counts[cat]:>5} "
                f"{CURRENCY}{cat_totals[cat]:>9.2f} {share:>7.1f}%  {bar}"
            )

    # Summary stats
    max_i = amounts.index(max(amounts))
    min_i = amounts.index(min(amounts))
    avg   = total / len(amounts)

    print(f"\n  Total expenses   : {CURRENCY}{total:.2f}  ({len(amounts)} items)")
    print(f"  Average expense  : {CURRENCY}{avg:.2f}")
    print(f"  Highest expense  : {descriptions[max_i]} – {CURRENCY}{amounts[max_i]:.2f} [{categories[max_i]}]")
    print(f"  Lowest  expense  : {descriptions[min_i]} – {CURRENCY}{amounts[min_i]:.2f} [{categories[min_i]}]")
    budget_warning()

    # Offer to export
    export = input("\n  Export this report to a file? (y/n): ").strip().lower()
    if export == "y":
        export_report(cat_totals, cat_counts, total, avg, max_i, min_i)


def export_report(cat_totals, cat_counts, total, avg, max_i, min_i) -> None:
    """Write a plain-text summary report."""
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        f.write("  STUDENT EXPENSE TRACKER – SUMMARY REPORT\n")
        f.write(f"  Generated : {datetime.today().strftime('%Y-%m-%d %H:%M')}\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"{'Category':<14} {'Count':>5} {'Total':>12}\n")
        f.write("-" * 34 + "\n")
        for cat in CATEGORY_OPTIONS:
            if cat_totals[cat] > 0:
                f.write(f"{cat:<14} {cat_counts[cat]:>5} {CURRENCY}{cat_totals[cat]:>11.2f}\n")
        f.write("-" * 34 + "\n")
        f.write(f"\nTotal    : {CURRENCY}{total:.2f}\n")
        f.write(f"Average  : {CURRENCY}{avg:.2f}\n")
        f.write(f"Highest  : {descriptions[max_i]} – {CURRENCY}{amounts[max_i]:.2f}\n")
        f.write(f"Lowest   : {descriptions[min_i]} – {CURRENCY}{amounts[min_i]:.2f}\n")
        f.write(f"Budget   : {CURRENCY}{budget[0]:.2f}\n")
    print(f"  [Success] Report saved to '{REPORT_FILE}'")


# ── 3g. Set Budget ───────────────────────────────────────────
def set_budget() -> None:
    print_header("Set Monthly Budget")
    print(f"  Current budget: {CURRENCY}{budget[0]:.2f}")
    new_val = input("  Enter new budget amount: ").strip()
    try:
        budget[0] = float(new_val.replace(",", "."))
        print(f"  [Success] Budget set to {CURRENCY}{budget[0]:.2f}")
        budget_warning()
    except ValueError:
        print("  [Error] Invalid amount – budget unchanged.")


# ==============================================================
# SECTION 4 – MAIN MENU
# ==============================================================

MENU = """
╔══════════════════════════════════╗
║   Student Expense Tracker  💰    ║
╠══════════════════════════════════╣
║  1. Add Expense(s)               ║
║  2. View / Filter Expenses       ║
║  3. Edit an Expense              ║
║  4. Delete an Expense            ║
║  5. Calculate Total              ║
║  6. Spending Report              ║
║  7. Set Budget                   ║
║  8. Exit                         ║
╚══════════════════════════════════╝"""

ACTIONS = {
    "1": add_expenses,
    "2": view_expenses,
    "3": edit_expense,
    "4": delete_expense,
    "5": calculate_total,
    "6": show_report,
    "7": set_budget,
}


def main() -> None:
    load_expenses()
    print(f"\n  Welcome! Loaded {len(descriptions)} expense(s) from file.")
    if amounts:
        budget_warning()

    while True:
        print(MENU)
        choice = input("  Enter choice (1–8): ").strip()
        if choice == "8":
            print("\n  Thank you for using Student Expense Tracker. Goodbye! 👋\n")
            sys.exit(0)
        action = ACTIONS.get(choice)
        if action:
            action()
        else:
            print("\n  [Error] Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
