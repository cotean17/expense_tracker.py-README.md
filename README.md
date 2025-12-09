# Expense Tracker – SQL Relational Database Module

## Overview

This project is a simple command-line **Expense Tracker** built with **Python** and **SQLite** for the CSE 310 SQL Relational Databases module. It allows a user to record expenses, categorize them, view them, update or delete entries, and view summary information by category.

The goal of this module is to demonstrate how software can interact with a relational database using SQL.

## Technologies Used

- Python 3
- SQLite (via Python's built-in `sqlite3` module)

## Database Design

The database contains two tables:

1. `categories`
   - `id` (INTEGER, PRIMARY KEY, AUTOINCREMENT)
   - `name` (TEXT, UNIQUE, NOT NULL)

2. `expenses`
   - `id` (INTEGER, PRIMARY KEY, AUTOINCREMENT)
   - `amount` (REAL, NOT NULL)
   - `category_id` (INTEGER, NOT NULL, FOREIGN KEY references `categories.id`)
   - `description` (TEXT, optional)
   - `date` (TEXT, NOT NULL, formatted as `YYYY-MM-DD`)

### SQL Concepts Demonstrated

- Creating tables
- Inserting, updating, deleting rows
- Selecting and filtering data
- Using **JOIN** between tables
- Using **aggregate functions**: `SUM`, `AVG`, and `COUNT`
- Filtering within a **date range**

## Features

- Add a new expense (amount, category, description, date)
- Automatically creates categories if they do not exist
- List all expenses with their category names (JOIN)
- List expenses in a given date range
- Update an existing expense
- Delete an expense
- View summary by category:
  - Number of expenses
  - Total amount spent
  - Average expense amount

## How to Run

1. Make sure Python 3 is installed.
2. Clone this repository or download the project files.
3. From the project folder, run:

   ```bash
   python expense_tracker.py
