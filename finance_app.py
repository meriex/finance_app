"""
PERSONAL FINANCE APP - SIMPLE CLI (In-Memory Storage)

No frameworks, no JSON files. Just pure Python.
All data stored in memory as lists and dictionaries.

CORE LOGIC:
1. transactions = list of all income/expense transactions
2. categories = dictionary mapping category name to budget
3. Calculate spending by filtering and summing transactions
"""

from datetime import datetime

# ============================================================
# IN-MEMORY DATA STORAGE (Global Variables)
# ============================================================

# List of all transactions: [{"date", "amount", "category", "type", "description"}, ...]
transactions = []

# Dictionary of categories: {"Groceries": 500, "Salary": 0, ...}
# Key = category name, Value = monthly budget limit
categories = {
    "Salary": 0,
    "Freelance": 0,
    "Groceries": 500,
    "Utilities": 200,
    "Entertainment": 150,
    "Transport": 200,
    "Health": 100,
}

# Track what type each category is (income or expense)
category_types = {
    "Salary": "income",
    "Freelance": "income",
    "Groceries": "expense",
    "Utilities": "expense",
    "Entertainment": "expense",
    "Transport": "expense",
    "Health": "expense",
}

# ============================================================
# TRANSACTION MANAGEMENT LOGIC
# ============================================================

def add_transaction(amount, category, trans_type, description):
    """
    LOGIC: Add a new transaction to memory
    
    - Get today's date
    - Check if category exists
    - Add to transactions list
    """
    # Check if category exists
    if category not in categories:
        print(f"❌ Category '{category}' does not exist!")
        return False
    
    # Create transaction dict
    transaction = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "amount": amount,
        "category": category,
        "type": trans_type,  # "income" or "expense"
        "description": description
    }
    
    # Add to list in memory
    transactions.append(transaction)
    print(f"✓ {trans_type.capitalize()} added: ${amount:.2f} - {description}")
    return True


def list_transactions(month=None):
    """
    LOGIC: Get transactions (all or filtered by month)
    
    - If month provided (YYYY-MM), filter to that month
    - Otherwise return all transactions
    """
    if month is None:
        return transactions
    else:
        # Filter: only include transactions that start with "YYYY-MM"
        return [t for t in transactions if t["date"].startswith(month)]


def delete_transaction(index):
    """
    LOGIC: Delete transaction by position in list
    
    - Remove from transactions list
    """
    if 0 <= index < len(transactions):
        removed = transactions.pop(index)
        print(f"✓ Deleted: {removed['date']} - ${removed['amount']:.2f}")
        return True
    else:
        print("❌ Invalid transaction number")
        return False

# ============================================================
# CATEGORY & BUDGET MANAGEMENT LOGIC
# ============================================================

def create_category(name, budget, cat_type):
    """
    LOGIC: Add a new spending category
    
    - Check if name already exists
    - Add to categories dictionary with budget limit
    - Track the type (income/expense)
    """
    if name in categories:
        print(f"❌ Category '{name}' already exists!")
        return False
    
    categories[name] = budget
    category_types[name] = cat_type
    print(f"✓ Category '{name}' created with ${budget:.2f} budget")
    return True


def list_categories():
    """List all categories with their budgets and types"""
    return categories


def update_budget(category_name, new_budget):
    """
    LOGIC: Update a category's monthly budget limit
    """
    if category_name not in categories:
        print(f"❌ Category '{category_name}' not found")
        return False
    
    categories[category_name] = new_budget
    print(f"✓ Budget for '{category_name}' updated to ${new_budget:.2f}")
    return True

# ============================================================
# BUDGET & SPENDING ANALYSIS LOGIC
# ============================================================

def calculate_category_spending(month, category=None):
    """
    LOGIC: Calculate total spending by category for a month
    
    Algorithm:
    1. Filter transactions for the given month
    2. Filter only "expense" type (not income)
    3. Sum amounts grouped by category
    4. Return as dictionary {category: total_spent}
    """
    month_transactions = list_transactions(month)
    
    # Only look at expenses
    expenses = [t for t in month_transactions if t["type"] == "expense"]
    
    # Sum by category
    spending = {}
    for trans in expenses:
        cat = trans["category"]
        if cat not in spending:
            spending[cat] = 0
        spending[cat] += trans["amount"]
    
    if category:
        return spending.get(category, 0)
    return spending


def calculate_monthly_income(month):
    """
    LOGIC: Calculate total income for a month
    
    - Filter by month
    - Filter type="income"
    - Sum all amounts
    """
    month_transactions = list_transactions(month)
    income_trans = [t for t in month_transactions if t["type"] == "income"]
    return sum(t["amount"] for t in income_trans)


def calculate_monthly_expenses(month):
    """
    LOGIC: Calculate total expenses for a month
    
    - Filter by month
    - Filter type="expense"
    - Sum all amounts
    """
    month_transactions = list_transactions(month)
    expense_trans = [t for t in month_transactions if t["type"] == "expense"]
    return sum(t["amount"] for t in expense_trans)


def check_budget_status(month):
    """
    LOGIC: Check if each category is within budget
    
    Algorithm:
    1. Get budget limit for each category
    2. Get actual spending for that category this month
    3. Calculate: remaining = budget - spent
    4. Flag if spent > budget (over budget)
    5. Calculate: percent_used = (spent / budget) * 100
    """
    spending = calculate_category_spending(month)
    budget_status = {}
    
    for cat_name, budget_limit in categories.items():
        # Only check expense categories
        if category_types[cat_name] == "expense":
            actual_spent = spending.get(cat_name, 0)
            remaining = budget_limit - actual_spent
            is_over = actual_spent > budget_limit
            percent_used = (actual_spent / budget_limit * 100) if budget_limit > 0 else 0
            
            budget_status[cat_name] = {
                "budget": budget_limit,
                "spent": actual_spent,
                "remaining": remaining,
                "over_budget": is_over,
                "percent_used": percent_used
            }
    
    return budget_status

# ============================================================
# REPORT GENERATION LOGIC
# ============================================================

def generate_monthly_report(month):
    """
    LOGIC: Generate comprehensive monthly report
    
    Steps:
    1. Calculate total income
    2. Calculate total expenses
    3. Calculate net (income - expenses)
    4. Get spending breakdown by category
    5. Get budget status for all categories
    6. Display everything nicely formatted
    """
    total_income = calculate_monthly_income(month)
    total_expenses = calculate_monthly_expenses(month)
    net = total_income - total_expenses
    spending = calculate_category_spending(month)
    budget_status = check_budget_status(month)
    
    print("\n" + "="*60)
    print(f"MONTHLY REPORT - {month}")
    print("="*60)
    
    # SUMMARY SECTION
    print(f"\n📊 SUMMARY:")
    print(f"   Total Income:      ${total_income:>10.2f}")
    print(f"   Total Expenses:    ${total_expenses:>10.2f}")
    print(f"   Net Balance:       ${net:>10.2f}")
    
    if net > 0:
        print(f"   💰 You SAVED ${net:.2f} this month!")
    elif net < 0:
        print(f"   ⚠️  You OVERSPENT ${abs(net):.2f} this month!")
    else:
        print(f"   ➡️  Balanced month!")
    
    # SPENDING BREAKDOWN
    print(f"\n💸 SPENDING BY CATEGORY:")
    if spending:
        # Sort by amount (highest first)
        for cat, amount in sorted(spending.items(), key=lambda x: x[1], reverse=True):
            print(f"   {cat:<20} ${amount:>8.2f}")
    else:
        print("   No expenses")
    
    # BUDGET STATUS
    print(f"\n📈 BUDGET STATUS:")
    for cat, status in sorted(budget_status.items()):
        if status["spent"] > 0 or status["budget"] > 0:
            status_icon = "❌" if status["over_budget"] else "✓"
            remaining_str = f"-${abs(status['remaining']):.2f}" if status["over_budget"] else f"${status['remaining']:.2f}"
            print(f"   {status_icon} {cat:<15} Budget: ${status['budget']:>7.2f}  " +
                  f"Spent: ${status['spent']:>7.2f}  Remaining: {remaining_str}")
    
    print("="*60 + "\n")


def view_transactions_menu(month=None):
    """
    LOGIC: Display all transactions in a nice format
    
    - Separate income and expenses
    - Show transaction details
    - Calculate totals
    """
    trans_list = list_transactions(month)
    
    if not trans_list:
        print("\n❌ No transactions found\n")
        return
    
    # Separate income and expenses
    income = [t for t in trans_list if t["type"] == "income"]
    expenses = [t for t in trans_list if t["type"] == "expense"]
    
    print("\n" + "="*80)
    print(f"TRANSACTIONS - {month if month else 'ALL'}")
    print("="*80)
    
    # INCOME SECTION
    if income:
        print("\n💵 INCOME:")
        total_income = 0
        for i, t in enumerate(sorted(income, key=lambda x: x["date"])):
            print(f"   [{i}] {t['date']} | {t['category']:<15} | ${t['amount']:>8.2f} | {t['description']}")
            total_income += t["amount"]
        print(f"   {'Total Income:':<48} ${total_income:>8.2f}")
    
    # EXPENSES SECTION
    if expenses:
        print("\n💰 EXPENSES:")
        total_expenses = 0
        for i, t in enumerate(sorted(expenses, key=lambda x: x["date"]), start=len(income)):
            print(f"   [{i}] {t['date']} | {t['category']:<15} | ${t['amount']:>8.2f} | {t['description']}")
            total_expenses += t["amount"]
        print(f"   {'Total Expenses:':<48} ${total_expenses:>8.2f}")
    
    print("="*80 + "\n")

# ============================================================
# CLI MENU SYSTEM
# ============================================================

def show_menu():
    """Display main menu"""
    print("\n" + "="*50)
    print("💰 PERSONAL FINANCE APP")
    print("="*50)
    print("1. Add Income")
    print("2. Add Expense")
    print("3. View Transactions (This Month)")
    print("4. View All Transactions")
    print("5. View Categories")
    print("6. Create New Category")
    print("7. Update Category Budget")
    print("8. Generate Monthly Report")
    print("9. View Budget Status")
    print("10. Delete Transaction")
    print("0. Exit")
    print("="*50)


def add_income_menu():
    """Menu: Add income"""
    try:
        print("\n--- Add Income ---")
        amount = float(input("Amount: $"))
        if amount <= 0:
            print("❌ Amount must be positive")
            return
        category = input("Category (e.g., Salary, Freelance): ").strip()
        description = input("Description: ").strip()
        add_transaction(amount, category, "income", description)
    except ValueError:
        print("❌ Please enter a valid amount")


def add_expense_menu():
    """Menu: Add expense"""
    try:
        print("\n--- Add Expense ---")
        amount = float(input("Amount: $"))
        if amount <= 0:
            print("❌ Amount must be positive")
            return
        category = input("Category (Groceries, Transport, etc.): ").strip()
        description = input("Description: ").strip()
        add_transaction(amount, category, "expense", description)
    except ValueError:
        print("❌ Please enter a valid amount")


def view_this_month_menu():
    """Menu: View transactions for current month"""
    month = datetime.now().strftime("%Y-%m")
    view_transactions_menu(month)


def view_all_menu():
    """Menu: View all transactions"""
    view_transactions_menu()


def view_categories_menu():
    """Menu: View all categories"""
    print("\n--- All Categories ---")
    for cat_name, budget in sorted(categories.items()):
        cat_type = category_types.get(cat_name, "unknown")
        if budget > 0:
            print(f"   {cat_name:<20} [{cat_type:<7}] Budget: ${budget:.2f}")
        else:
            print(f"   {cat_name:<20} [{cat_type:<7}] No budget")
    print()


def create_category_menu():
    """Menu: Create new category"""
    try:
        print("\n--- Create Category ---")
        name = input("Category name: ").strip()
        if not name:
            print("❌ Category name cannot be empty")
            return
        
        cat_type = input("Type (income/expense): ").strip().lower()
        if cat_type not in ["income", "expense"]:
            print("❌ Type must be 'income' or 'expense'")
            return
        
        budget = float(input("Monthly budget ($): "))
        if budget < 0:
            print("❌ Budget cannot be negative")
            return
        
        create_category(name, budget, cat_type)
    except ValueError:
        print("❌ Please enter valid input")


def update_budget_menu():
    """Menu: Update category budget"""
    try:
        print("\n--- Update Budget ---")
        name = input("Category name: ").strip()
        new_budget = float(input("New monthly budget ($): "))
        if new_budget < 0:
            print("❌ Budget cannot be negative")
            return
        update_budget(name, new_budget)
    except ValueError:
        print("❌ Please enter a valid amount")


def generate_report_menu():
    """Menu: Generate monthly report"""
    month = input("\nEnter month (YYYY-MM) or press Enter for current month: ").strip()
    if not month:
        month = datetime.now().strftime("%Y-%m")
    generate_monthly_report(month)


def view_budget_menu():
    """Menu: View budget status"""
    month = input("Enter month (YYYY-MM) or press Enter for current month: ").strip()
    if not month:
        month = datetime.now().strftime("%Y-%m")
    
    status = check_budget_status(month)
    print(f"\n--- Budget Status - {month} ---")
    for cat, info in sorted(status.items()):
        if info["spent"] > 0 or info["budget"] > 0:
            icon = "❌" if info["over_budget"] else "✓"
            print(f"{icon} {cat:<20} ${info['spent']:.2f} / ${info['budget']:.2f} ({info['percent_used']:.0f}%)")
    print()


def delete_transaction_menu():
    """Menu: Delete transaction"""
    view_this_month_menu()
    try:
        trans_num = input("Enter transaction number to delete (or press Enter to cancel): ").strip()
        if trans_num:
            index = int(trans_num)
            delete_transaction(index)
    except ValueError:
        print("❌ Please enter a valid number")

# ============================================================
# MAIN PROGRAM
# ============================================================

def main():
    """Main CLI loop"""
    print("\n🎉 Welcome to Personal Finance App!")
    
    while True:
        show_menu()
        choice = input("Enter choice: ").strip()
        
        if choice == "1":
            add_income_menu()
        elif choice == "2":
            add_expense_menu()
        elif choice == "3":
            view_this_month_menu()
        elif choice == "4":
            view_all_menu()
        elif choice == "5":
            view_categories_menu()
        elif choice == "6":
            create_category_menu()
        elif choice == "7":
            update_budget_menu()
        elif choice == "8":
            generate_report_menu()
        elif choice == "9":
            view_budget_menu()
        elif choice == "10":
            delete_transaction_menu()
        elif choice == "0":
            print("\n👋 Goodbye!\n")
            break
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
