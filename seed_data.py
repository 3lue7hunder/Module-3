import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime


def initialize_firebase():
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    return firestore.client()


def seed(db):
    print("🌱 Seeding sample data...\n")

    # ── Categories ──────────────────────────────
    categories = [
        {"name": "Salary",       "type": "income"},
        {"name": "Freelance",    "type": "income"},
        {"name": "Groceries",    "type": "expense"},
        {"name": "Rent",         "type": "expense"},
        {"name": "Utilities",    "type": "expense"},
        {"name": "Dining Out",   "type": "expense"},
        {"name": "Gas",          "type": "expense"},
        {"name": "Entertainment","type": "expense"},
    ]

    cat_ids = {}
    print("Adding categories...")
    for cat in categories:
        doc_ref = db.collection("Categories").document()
        doc_ref.set({
            "name": cat["name"],
            "type": cat["type"],
            "created_at": datetime.now().isoformat()
        })
        cat_ids[cat["name"]] = doc_ref.id
        print(f"  ✅ {cat['name']} ({cat['type']})")

    # ── Transactions ─────────────────────────────
    transactions = [
        # Income
        {"description": "May Paycheck",          "amount": 3200.00, "category": "Salary",        "date": "2026-05-01"},
        {"description": "June Paycheck",         "amount": 3200.00, "category": "Salary",        "date": "2026-06-01"},
        {"description": "Website design client", "amount":  750.00, "category": "Freelance",     "date": "2026-05-14"},
        {"description": "Logo design project",   "amount":  300.00, "category": "Freelance",     "date": "2026-06-05"},
        # Expenses
        {"description": "Monthly rent",          "amount": 1100.00, "category": "Rent",          "date": "2026-05-01"},
        {"description": "Monthly rent",          "amount": 1100.00, "category": "Rent",          "date": "2026-06-01"},
        {"description": "Electric bill",         "amount":   82.50, "category": "Utilities",     "date": "2026-05-06"},
        {"description": "Internet bill",         "amount":   59.99, "category": "Utilities",     "date": "2026-05-08"},
        {"description": "Electric bill",         "amount":   76.00, "category": "Utilities",     "date": "2026-06-06"},
        {"description": "Walmart grocery run",   "amount":  134.22, "category": "Groceries",     "date": "2026-05-03"},
        {"description": "Costco haul",           "amount":  210.47, "category": "Groceries",     "date": "2026-05-17"},
        {"description": "Weekly groceries",      "amount":   89.15, "category": "Groceries",     "date": "2026-06-07"},
        {"description": "Chick-fil-A",           "amount":   14.85, "category": "Dining Out",    "date": "2026-05-09"},
        {"description": "Date night dinner",     "amount":   63.40, "category": "Dining Out",    "date": "2026-05-22"},
        {"description": "Pizza with friends",    "amount":   22.00, "category": "Dining Out",    "date": "2026-06-10"},
        {"description": "Gas fill-up",           "amount":   48.30, "category": "Gas",           "date": "2026-05-05"},
        {"description": "Gas fill-up",           "amount":   51.10, "category": "Gas",           "date": "2026-05-20"},
        {"description": "Gas fill-up",           "amount":   46.75, "category": "Gas",           "date": "2026-06-09"},
        {"description": "Movie tickets",         "amount":   28.00, "category": "Entertainment", "date": "2026-05-16"},
        {"description": "Netflix subscription",  "amount":   15.99, "category": "Entertainment", "date": "2026-06-03"},
    ]

    print("\nAdding transactions...")
    for txn in transactions:
        cat_name = txn["category"]
        cat_id = cat_ids[cat_name]
        doc_ref = db.collection("Transactions").document()
        doc_ref.set({
            "description":   txn["description"],
            "amount":        txn["amount"],
            "category_id":   cat_id,
            "category_name": cat_name,
            "date":          txn["date"],
            "created_at":    datetime.now().isoformat()
        })
        print(f"  ✅ {txn['date']}  {txn['description']:<30} ${txn['amount']:.2f}  ({cat_name})")

    print("\n✅ Done! Sample data loaded. Run 'python finance_manager.py' to see it.")


if __name__ == "__main__":
    db = initialize_firebase()
    seed(db)