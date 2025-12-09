"""
expense_tracker.py

A simple command-line Expense Tracker using Python and SQLite.

Features:
- Create and initialize a SQLite database
- Add categories
- Add expenses
- Update expenses
- Delete expenses
- List all expenses (with JOIN between expenses and categories)
- List expenses in a date range
- Show summary by category using aggregate functions (SUM, AVG)

This file is intended for a CSE 310 SQL Relational Databases module.
"""

import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"


def get_connection():
    """
    Create and return a connection to the SQLite database.
    """
    return sqlite3.connect(DB_NAME)


def init_db():
    """
    Create the tables if they do not already exist.

    Tables:
    - categories: stores expense categories (e.g., Groceries, Rent)
    - expenses: stores individual expenses linked to a category
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Create categories table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        """
    )

    # Create expenses table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category_id INTEGER NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        """
    )

    conn.commit()
    conn.close()


def ensure_category(name):
    """
    Ensure that a category with the given name exists.

    If the category does not exist, it is created.
    Returns the id of the category.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM categories WHERE name = ?;", (name,))
    row = cursor.fetchone()

    if row:
        category_id = row[0]
    else:
        cursor.execute(
            "INSERT INTO categories (name) VALUES (?);",
            (name,),
        )
        category_id = cursor.lastrowid

    conn.commit()
    conn.close()
    return category_id


def add_expense():
    """
    Prompt the user for expense details and insert a new expense into the database.
    """
    try:
        amount_str = input("Amount (e.g., 12.50): ").strip()
        amount = float(amount_str)
    except ValueError:
        print("Invalid amount. Please enter a number.")
        return

    category_name = input("Category (e.g., Groceries, Rent): ").strip()
    description = input("Description (optional): ").strip()
    date_str = input("Date (YYYY-MM-DD, blank for today): ").strip()

    if not date_str:
        date_str = datetime.today().strftime("%Y-%m-%d")
    else:
        # Basic validation
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD.")
            return

    category_id = ensure_category(category_name)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO expenses (amount, category_id, description, date)
        VALUES (?, ?, ?, ?);
        """,
        (amount, category_id, description, date_str),
    )

    conn.commit()
    conn.close()
    print("✅ Expense added successfully.")


def list_expenses():
    """
    Retrieve and display all expenses with their category names.
    Demonstrates a JOIN between expenses and categories tables.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT e.id, e.date, c.name, e.amount, e.description
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        ORDER BY e.date DESC, e.id DESC;
        """
    )

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No expenses found.")
        return

    print("\nID | Date       | Category        | Amount  | Description")
    print("-------------------------------------------------------------")
    for exp_id, date_str, category, amount, description in rows:
        desc_display = description if description else ""
        print(f"{exp_id:2d} | {date_str} | {category:<14} | {amount:7.2f} | {desc_display}")
    print()


def list_expenses_by_date_range():
    """
    Prompt the user for a start and end date and display expenses in that range.
    Demonstrates filtering using a date column.
    """
    start_date = input("Start date (YYYY-MM-DD): ").strip()
    end_date = input("End date (YYYY-MM-DD): ").strip()

    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT e.id, e.date, c.name, e.amount, e.description
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        WHERE date BETWEEN ? AND ?
        ORDER BY e.date ASC;
        """,
        (start_date, end_date),
    )

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No expenses found in this date range.")
        return

    print("\nID | Date       | Category        | Amount  | Description")
    print("-------------------------------------------------------------")
    for exp_id, date_str, category, amount, description in rows:
        desc_display = description if description else ""
        print(f"{exp_id:2d} | {date_str} | {category:<14} | {amount:7.2f} | {desc_display}")
    print()


def update_expense():
    """
    Prompt the user for an expense ID and updated values,
    then update that expense in the database.
    """
    try:
        exp_id = int(input("Enter the ID of the expense to update: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    # Ask for new values
    try:
        amount_str = input("New amount (leave blank to keep current): ").strip()
        category_name = input("New category (leave blank to keep current): ").strip()
        description = input("New description (leave blank to keep current): ").strip()
        date_str = input("New date (YYYY-MM-DD, leave blank to keep current): ").strip()
    except KeyboardInterrupt:
        print("\nUpdate cancelled.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    # Fetch current values
    cursor.execute(
        """
        SELECT amount, category_id, description, date
        FROM expenses
        WHERE id = ?;
        """,
        (exp_id,),
    )
    row = cursor.fetchone()

    if not row:
        print("Expense not found.")
        conn.close()
        return

    current_amount, current_category_id, current_desc, current_date = row

    # Determine new values
    if amount_str:
        try:
            new_amount = float(amount_str)
        except ValueError:
            print("Invalid amount. Update cancelled.")
            conn.close()
            return
    else:
        new_amount = current_amount

    if category_name:
        new_category_id = ensure_category(category_name)
    else:
        new_category_id = current_category_id

    new_desc = description if description else current_desc

    if date_str:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format. Update cancelled.")
            conn.close()
            return
        new_date = date_str
    else:
        new_date = current_date

    # Perform update
    cursor.execute(
        """
        UPDATE expenses
        SET amount = ?, category_id = ?, description = ?, date = ?
        WHERE id = ?;
        """,
        (new_amount, new_category_id, new_desc, new_date, exp_id),
    )

    conn.commit()
    conn.close()
    print("✅ Expense updated successfully.")


def delete_expense():
    """
    Prompt the user for an expense ID and delete that expense.
    """
    try:
        exp_id = int(input("Enter the ID of the expense to delete: ").strip())
    except ValueError:
        print("Invalid ID.")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id = ?;", (exp_id,))
    conn.commit()
    conn.close()

    print("✅ Expense deleted (if the ID existed).")


def show_summary_by_category():
    """
    Display a summary of expenses by category using aggregate functions.

    Demonstrates:
    - SUM(amount) per category
    - AVG(amount) per category
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT c.name,
               COUNT(e.id) AS num_expenses,
               SUM(e.amount) AS total,
               AVG(e.amount) AS average
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        GROUP BY c.name
        ORDER BY total DESC;
        """
    )

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No expenses to summarize.")
        return

    print("\nCategory Summary")
    print("Category        | #Expenses |   Total   | Average")
    print("-------------------------------------------------")
    for name, count, total, avg in rows:
        print(f"{name:<14} | {count:^9} | {total:9.2f} | {avg:7.2f}")
    print()


def print_menu():
    """
    Display the main menu options to the user.
    """
    print("=== Expense Tracker Menu ===")
    print("1. Add expense")
    print("2. List all expenses")
    print("3. List expenses by date range")
    print("4. Update an expense")
    print("5. Delete an expense")
    print("6. Show summary by category")
    print("0. Exit")


def main():
    """
    Main function that initializes the database and runs the menu loop.
    """
    init_db()
    print("Welcome to the Expense Tracker (SQLite Edition)")

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            list_expenses()
        elif choice == "3":
            list_expenses_by_date_range()
        elif choice == "4":
            update_expense()
        elif choice == "5":
            delete_expense()
        elif choice == "6":
            show_summary_by_category()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.\n")


if __name__ == "__main__":
    main()
