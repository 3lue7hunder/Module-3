# Overview

As a software engineer, I am always looking to expand my skill set beyond local applications and into the world of cloud based development. One area I wanted to explore is how to connect a Python application to a live cloud database, manage data remotely, and perform real time create, read, update, and delete operations. Building this project helped me understand how modern applications store and retrieve data in the cloud rather than relying solely on local files or local databases.

I wrote a Personal Finance Manager using Python that integrates with Google Firebase Firestore as its cloud database backend. The application runs in the command line and allows users to manage their income and expenses by organizing transactions into categories. Users can add, view, update, and delete both categories and transactions, as well as view a spending summary report that breaks down totals by category and calculates net savings. To use the program, run `python finance_manager.py` in the terminal, then navigate the numbered menu to manage your financial data.

My purpose in writing this software was to gain hands on experience with cloud database technology by building something practical and useful. I wanted to learn how to structure NoSQL data in Firestore, connect to it from Python, and perform all core database operations in a real cloud environment rather than just a local one.

[Software Demo Video](https://www.loom.com/share/b9c6070dee5e4a25bf6c4e709e23ed6f)

# Cloud Database

This project uses Google Firebase Firestore, a NoSQL cloud database provided by Google. Firestore stores data as documents organized into collections, making it flexible and scalable. All data is stored and synced in the cloud in real time, meaning no local database file is needed — the application communicates directly with Google's servers on every operation.

The database contains two related collections:

**Categories** — Each document represents a financial category and contains the following fields:
- `name` (string) — The category name, such as "Groceries" or "Salary"
- `type` (string) — Either `income` or `expense`
- `created_at` (string) — ISO timestamp of when the category was created

**Transactions** — Each document represents a single financial transaction and references a category document:
- `description` (string) — A short description of the transaction
- `amount` (float) — The dollar amount
- `category_id` (string) — The Firestore document ID of the related category
- `category_name` (string) — The category name, stored for quick display
- `date` (string) — The transaction date in YYYY-MM-DD format
- `created_at` (string) — ISO timestamp of when the transaction was created

# Development Environment

- **Editor:** Visual Studio Code
- **Terminal:** Windows PowerShell
- **Version Control:** Git and GitHub
- **Cloud Platform:** Google Firebase Console

The application is written in Python 3. The primary library used is `firebase-admin`, which is the official Google SDK for connecting Python applications to Firebase services including Firestore. The `datetime` module from the Python standard library is also used for timestamping records.

# Useful Websites

- [Firebase Documentation](https://firebase.google.com/docs)
- [Firestore Python SDK Reference](https://googleapis.dev/python/firestore/latest/index.html)
- [Firebase Admin Python GitHub](https://github.com/firebase/firebase-admin-python)
- [Google Cloud Firestore Quickstart](https://cloud.google.com/firestore/docs/quickstart-servers)

# Future Work

- Add user authentication so multiple users can each have their own private financial data
- Add date range filtering to view transactions within a specific month or time period
- Export spending summary reports to a CSV or PDF file for record keeping
- Add a budget feature that lets users set spending limits per category and get warnings when approaching them
- Build a graphical user interface to replace the command-line menu and make the app more accessible