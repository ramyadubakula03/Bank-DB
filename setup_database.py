# ============================================================
# Bank Database Setup Script
# Creates all tables and inserts sample data
# ============================================================

import sqlite3
import hashlib
import os

DB_FILE = "bankdb.sqlite"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # -------------------------------------------------------
    # CREATE TABLES
    # -------------------------------------------------------

    # Employees table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            department TEXT NOT NULL,
            branch TEXT NOT NULL,
            salary REAL NOT NULL,
            join_date TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    ''')

    # Customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            cust_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cust_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT,
            created_date TEXT NOT NULL,
            created_by TEXT NOT NULL
        )
    ''')

    # Accounts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            acc_id INTEGER PRIMARY KEY AUTOINCREMENT,
            acc_number TEXT UNIQUE NOT NULL,
            cust_id INTEGER NOT NULL,
            acc_type TEXT NOT NULL,
            balance REAL DEFAULT 0.0,
            status TEXT DEFAULT 'ACTIVE',
            opened_date TEXT NOT NULL,
            FOREIGN KEY (cust_id) REFERENCES customers(cust_id)
        )
    ''')

    # Transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            txn_id INTEGER PRIMARY KEY AUTOINCREMENT,
            txn_code TEXT UNIQUE NOT NULL,
            acc_number TEXT NOT NULL,
            txn_type TEXT NOT NULL,
            amount REAL NOT NULL,
            balance_after REAL NOT NULL,
            description TEXT,
            txn_date TEXT NOT NULL,
            processed_by TEXT NOT NULL,
            FOREIGN KEY (acc_number) REFERENCES accounts(acc_number)
        )
    ''')

    # -------------------------------------------------------
    # INSERT SAMPLE DATA
    # -------------------------------------------------------

    # Employees
    employees = [
        ('EMP001', 'Admin User', 'admin@barclays.com', hash_password('admin123'), 'ADMIN', 'IT', 'Mumbai HQ', 95000, '2020-01-15'),
        ('EMP002', 'Ramya Dubakula', 'ramya@barclays.com', hash_password('ramya123'), 'MANAGER', 'Operations', 'Pune Branch', 75000, '2021-03-10'),
        ('EMP003', 'Ravi Kumar', 'ravi@barclays.com', hash_password('ravi123'), 'OFFICER', 'Accounts', 'Hyderabad Branch', 55000, '2022-06-01'),
        ('EMP004', 'Priya Sharma', 'priya@barclays.com', hash_password('priya123'), 'OFFICER', 'Customer Service', 'Delhi Branch', 50000, '2023-01-20'),
        ('EMP005', 'Suresh Babu', 'suresh@barclays.com', hash_password('suresh123'), 'ANALYST', 'Risk & Compliance', 'Mumbai HQ', 65000, '2021-09-15'),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO employees
        (emp_code, name, email, password, role, department, branch, salary, join_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', employees)

    # Customers
    customers = [
        ('CUST001', 'Anil Mehta', 'anil@email.com', '9876543210', 'Mumbai, Maharashtra', '2021-01-10', 'EMP002'),
        ('CUST002', 'Sunita Rao', 'sunita@email.com', '9876543211', 'Pune, Maharashtra', '2021-03-15', 'EMP002'),
        ('CUST003', 'Kiran Reddy', 'kiran@email.com', '9876543212', 'Hyderabad, Telangana', '2022-05-20', 'EMP003'),
        ('CUST004', 'Meena Iyer', 'meena@email.com', '9876543213', 'Chennai, Tamil Nadu', '2022-08-12', 'EMP003'),
        ('CUST005', 'Rajesh Singh', 'rajesh@email.com', '9876543214', 'Delhi, NCR', '2023-02-28', 'EMP004'),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO customers
        (cust_code, name, email, phone, address, created_date, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', customers)

    # Accounts
    accounts = [
        ('ACC10001', 1, 'SAVINGS', 125000.00, 'ACTIVE', '2021-01-10'),
        ('ACC10002', 2, 'CURRENT', 250000.00, 'ACTIVE', '2021-03-15'),
        ('ACC10003', 3, 'SAVINGS', 75000.00, 'ACTIVE', '2022-05-20'),
        ('ACC10004', 4, 'FIXED DEPOSIT', 500000.00, 'ACTIVE', '2022-08-12'),
        ('ACC10005', 5, 'SAVINGS', 35000.00, 'ACTIVE', '2023-02-28'),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO accounts
        (acc_number, cust_id, acc_type, balance, status, opened_date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', accounts)

    # Transactions
    transactions = [
        ('TXN001', 'ACC10001', 'CREDIT', 50000.00, 125000.00, 'Salary credit', '2026-03-01', 'EMP002'),
        ('TXN002', 'ACC10001', 'DEBIT', 15000.00, 110000.00, 'Online shopping', '2026-03-05', 'EMP002'),
        ('TXN003', 'ACC10002', 'CREDIT', 100000.00, 250000.00, 'Business income', '2026-03-02', 'EMP002'),
        ('TXN004', 'ACC10003', 'CREDIT', 25000.00, 75000.00, 'Salary credit', '2026-03-01', 'EMP003'),
        ('TXN005', 'ACC10003', 'DEBIT', 5000.00, 70000.00, 'ATM withdrawal', '2026-03-10', 'EMP003'),
        ('TXN006', 'ACC10005', 'CREDIT', 35000.00, 35000.00, 'Initial deposit', '2026-03-01', 'EMP004'),
        ('TXN007', 'ACC10001', 'DEBIT', 10000.00, 100000.00, 'Rent payment', '2026-03-15', 'EMP002'),
        ('TXN008', 'ACC10002', 'DEBIT', 50000.00, 200000.00, 'Equipment purchase', '2026-03-18', 'EMP002'),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO transactions
        (txn_code, acc_number, txn_type, amount, balance_after, description, txn_date, processed_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', transactions)

    conn.commit()
    conn.close()
    print("✅ Database setup complete!")
    print(f"✅ Database saved: {DB_FILE}")
    print("✅ Tables created: employees, customers, accounts, transactions")
    print("✅ Sample data inserted!")
    print("\n📋 Login Credentials:")
    print("  Admin  : admin@barclays.com / admin123")
    print("  Manager: ramya@barclays.com / ramya123")
    print("  Officer: ravi@barclays.com  / ravi123")

if __name__ == "__main__":
    setup_database()
