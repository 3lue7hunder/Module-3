import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime


# ──────────────────────────────────────────────
# Firebase Initialization
# ──────────────────────────────────────────────

def initialize_firebase():
    """Initialize Firebase app using service account credentials."""
    try:
        cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        print("✅ Connected to Firebase Firestore successfully.\n")
        return db
    except Exception as e:
        print(f"❌ Error connecting to Firebase: {e}")
        print("Make sure 'serviceAccountKey.json' is in the project folder.")
        exit(1)


# ──────────────────────────────────────────────
# Category Functions (Collection 1)
# ──────────────────────────────────────────────

def add_category(db):
    """Insert a new category document into the Categories collection."""
    print("\n--- Add Category ---")
    name = input("Category name (e.g. Food, Rent, Salary): ").strip()
    cat_type = input("Type (income / expense): ").strip().lower()

    if cat_type not in ("income", "expense"):
        print("❌ Type must be 'income' or 'expense'.")
        return

    category_data = {
        "name": name,
        "type": cat_type,
        "created_at": datetime.now().isoformat()
    }

    doc_ref = db.collection("Categories").document()
    doc_ref.set(category_data)
    print(f"✅ Category '{name}' added with ID: {doc_ref.id}")


def view_categories(db):
    """Retrieve and display all categories."""
    print("\n--- Categories ---")
    categories = list(db.collection("Categories").stream())
    if not categories:
        print("  No categories found. Add one first!")
        return
    for i, cat in enumerate(categories, 1):
        data = cat.to_dict()
        print(f"  {i}. {data['name']} ({data['type']})")


def update_category(db):
    """Update the name or type of an existing category."""
    print("\n--- Update Category ---")
    cat_id, cat_name = _pick_category(db, prompt="Select category number to update: ")
    if not cat_id:
        return

    doc_ref = db.collection("Categories").document(cat_id)
    data = doc_ref.get().to_dict()
    print(f"Current name: {data['name']}  |  Current type: {data['type']}")

    new_name = input("New name (press Enter to keep current): ").strip()
    new_type = input("New type - income/expense (press Enter to keep current): ").strip().lower()

    updates = {}
    if new_name:
        updates["name"] = new_name
    if new_type in ("income", "expense"):
        updates["type"] = new_type
    elif new_type:
        print("❌ Invalid type. Keeping current.")

    if updates:
        doc_ref.update(updates)
        print("✅ Category updated.")
    else:
        print("No changes made.")


def delete_category(db):
    """Delete a category (only if no transactions reference it)."""
    print("\n--- Delete Category ---")
    cat_id, cat_name = _pick_category(db, prompt="Select category number to delete: ")
    if not cat_id:
        return

    # Safety check: don't delete if transactions still reference this category
    transactions = db.collection("Transactions").where(
        filter=firestore.FieldFilter("category_id", "==", cat_id)
    ).stream()
    if any(True for _ in transactions):
        print("❌ Cannot delete: transactions still reference this category.")
        print("   Delete or reassign those transactions first.")
        return

    confirm = input(f"Are you sure you want to delete '{cat_name}'? (y/n): ").strip().lower()
    if confirm == "y":
        db.collection("Categories").document(cat_id).delete()
        print("✅ Category deleted.")
    else:
        print("Deletion cancelled.")


# ──────────────────────────────────────────────
# Transaction Functions (Collection 2)
# ──────────────────────────────────────────────

def _pick_category(db, prompt="Select category number: "):
    """Helper: list categories numbered and return (id, name) of chosen one."""
    categories = list(db.collection("Categories").stream())
    if not categories:
        print("❌ No categories found. Please add a category first.")
        return None, None

    cat_map = {}
    for i, cat in enumerate(categories, 1):
        data = cat.to_dict()
        cat_map[str(i)] = (cat.id, data["name"], data["type"])
        print(f"  {i}. {data['name']} ({data['type']})")

    choice = input(prompt).strip()
    if choice not in cat_map:
        print("❌ Invalid selection.")
        return None, None

    return cat_map[choice][0], cat_map[choice][1]


def _pick_transaction(db, prompt="Select transaction number: "):
    """Helper: list transactions numbered and return (id, data) of chosen one."""
    transactions = list(
        db.collection("Transactions")
        .order_by("date", direction=firestore.Query.DESCENDING)
        .stream()
    )
    if not transactions:
        print("  No transactions found.")
        return None, None

    txn_map = {}
    for i, txn in enumerate(transactions, 1):
        d = txn.to_dict()
        txn_map[str(i)] = (txn.id, d)
        print(f"  {i}. {d['date']}  |  {d['description']}  |  ${d['amount']:.2f}  |  {d['category_name']}")

    choice = input(prompt).strip()
    if choice not in txn_map:
        print("❌ Invalid selection.")
        return None, None

    return txn_map[choice][0], txn_map[choice][1]


def add_transaction(db):
    """Insert a new transaction into the Transactions collection."""
    print("\n--- Add Transaction ---")
    description = input("Description: ").strip()

    try:
        amount = float(input("Amount: $").strip())
    except ValueError:
        print("❌ Invalid amount.")
        return

    print("\nAvailable categories:")
    cat_id, cat_name = _pick_category(db, prompt="Select category number: ")
    if not cat_id:
        return

    date_str = input("Date (YYYY-MM-DD) or press Enter for today: ").strip()
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    transaction_data = {
        "description": description,
        "amount": amount,
        "category_id": cat_id,
        "category_name": cat_name,
        "date": date_str,
        "created_at": datetime.now().isoformat()
    }

    doc_ref = db.collection("Transactions").document()
    doc_ref.set(transaction_data)
    print(f"✅ Transaction added with ID: {doc_ref.id}")


def view_transactions(db):
    """Retrieve and display all transactions, sorted by date descending."""
    print("\n--- All Transactions ---")
    transactions = list(
        db.collection("Transactions")
        .order_by("date", direction=firestore.Query.DESCENDING)
        .stream()
    )
    if not transactions:
        print("  No transactions found.")
        return
    for i, txn in enumerate(transactions, 1):
        d = txn.to_dict()
        print(f"  {i}. {d['date']}  |  {d['description']}  |  ${d['amount']:.2f}  |  {d['category_name']}")


def view_transactions_by_category(db):
    """Filter and display transactions for a specific category."""
    print("\n--- Transactions by Category ---")
    print("\nAvailable categories:")
    cat_id, cat_name = _pick_category(db, prompt="Select category number: ")
    if not cat_id:
        return

    transactions = db.collection("Transactions").where(
        filter=firestore.FieldFilter("category_id", "==", cat_id)
    ).order_by("date", direction=firestore.Query.DESCENDING).stream()

    found = False
    total = 0.0
    print(f"\n  Transactions for: {cat_name}")
    for i, txn in enumerate(transactions, 1):
        found = True
        d = txn.to_dict()
        total += d["amount"]
        print(f"  {i}. {d['date']}  |  {d['description']}  |  ${d['amount']:.2f}")
    if not found:
        print("  No transactions found for this category.")
    else:
        print(f"\n  Total: ${total:.2f}")


def update_transaction(db):
    """Update fields of an existing transaction."""
    print("\n--- Update Transaction ---")
    print("\nSelect a transaction to update:")
    txn_id, d = _pick_transaction(db, prompt="Select transaction number: ")
    if not txn_id:
        return

    doc_ref = db.collection("Transactions").document(txn_id)
    print(f"\nCurrent: {d['date']} | {d['description']} | ${d['amount']:.2f} | {d['category_name']}")

    updates = {}

    new_desc = input("New description (Enter to keep): ").strip()
    if new_desc:
        updates["description"] = new_desc

    new_amount = input("New amount (Enter to keep): $").strip()
    if new_amount:
        try:
            updates["amount"] = float(new_amount)
        except ValueError:
            print("❌ Invalid amount, keeping current.")

    new_date = input("New date YYYY-MM-DD (Enter to keep): ").strip()
    if new_date:
        updates["date"] = new_date

    change_cat = input("Change category? (y/n): ").strip().lower()
    if change_cat == "y":
        print("\nAvailable categories:")
        cat_id, cat_name = _pick_category(db, prompt="Select category number: ")
        if cat_id:
            updates["category_id"] = cat_id
            updates["category_name"] = cat_name

    if updates:
        doc_ref.update(updates)
        print("✅ Transaction updated.")
    else:
        print("No changes made.")


def delete_transaction(db):
    """Delete a transaction by ID."""
    print("\n--- Delete Transaction ---")
    print("\nSelect a transaction to delete:")
    txn_id, d = _pick_transaction(db, prompt="Select transaction number: ")
    if not txn_id:
        return

    confirm = input(f"Are you sure you want to delete '{d['description']}'? (y/n): ").strip().lower()
    if confirm == "y":
        db.collection("Transactions").document(txn_id).delete()
        print("✅ Transaction deleted.")
    else:
        print("Deletion cancelled.")


# ──────────────────────────────────────────────
# Reports
# ──────────────────────────────────────────────

def spending_summary(db):
    """Show a spending summary: totals per category, net income vs expenses."""
    print("\n--- Spending Summary ---")
    transactions = db.collection("Transactions").stream()

    summary = {}
    total_income = 0.0
    total_expense = 0.0

    # We need category type info to classify totals
    categories = {c.id: c.to_dict() for c in db.collection("Categories").stream()}

    for txn in transactions:
        d = txn.to_dict()
        cat_name = d.get("category_name", "Unknown")
        cat_id = d.get("category_id", "")
        amount = d.get("amount", 0.0)
        cat_type = categories.get(cat_id, {}).get("type", "expense")

        if cat_name not in summary:
            summary[cat_name] = {"type": cat_type, "total": 0.0}
        summary[cat_name]["total"] += amount

        if cat_type == "income":
            total_income += amount
        else:
            total_expense += amount

    if not summary:
        print("  No transactions to summarize.")
        return

    print(f"\n  {'Category':<25} {'Type':<10} {'Total':>10}")
    print("  " + "-" * 47)
    for name, info in sorted(summary.items()):
        print(f"  {name:<25} {info['type']:<10} ${info['total']:>9.2f}")

    print("  " + "-" * 47)
    print(f"  {'Total Income':<35} ${total_income:>9.2f}")
    print(f"  {'Total Expenses':<35} ${total_expense:>9.2f}")
    net = total_income - total_expense
    label = "Net Savings" if net >= 0 else "Net Deficit"
    print(f"  {label:<35} ${net:>9.2f}")


# ──────────────────────────────────────────────
# Main Menu
# ──────────────────────────────────────────────

def main_menu(db):
    """Display the main menu and route user input to the appropriate function."""
    while True:
        print("\n" + "=" * 40)
        print("   Personal Finance Manager")
        print("=" * 40)
        print("  *** CATEGORIES ***")
        print("  1. Add Category")
        print("  2. View All Categories")
        print("  3. Update Category")
        print("  4. Delete Category")
        print("  *** TRANSACTIONS ***")
        print("  5. Add Transaction")
        print("  6. View All Transactions")
        print("  7. View Transactions by Category")
        print("  8. Update Transaction")
        print("  9. Delete Transaction")
        print("  *** REPORTS ***")
        print("  10. Spending Summary")
        print("  0. Exit")
        print("=" * 40)

        choice = input("Select an option: ").strip()

        if choice == "1":
            add_category(db)
        elif choice == "2":
            view_categories(db)
        elif choice == "3":
            update_category(db)
        elif choice == "4":
            delete_category(db)
        elif choice == "5":
            add_transaction(db)
        elif choice == "6":
            view_transactions(db)
        elif choice == "7":
            view_transactions_by_category(db)
        elif choice == "8":
            update_transaction(db)
        elif choice == "9":
            delete_transaction(db)
        elif choice == "10":
            spending_summary(db)
        elif choice == "0":
            print("\nGoodbye! 💰")
            break
        else:
            print("❌ Invalid option. Please try again.")


# ──────────────────────────────────────────────
# Entry Point
# ──────────────────────────────────────────────

if __name__ == "__main__":
    db = initialize_firebase()
    main_menu(db)