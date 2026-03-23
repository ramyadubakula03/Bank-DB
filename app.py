from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import hashlib
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'barclays_secret_2026'
DB_FILE = "bankdb.sqlite"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# -------------------------------------------------------
# AUTH ROUTES
# -------------------------------------------------------
@app.route('/')
def index():
    if 'emp_code' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = hash_password(data.get('password', ''))
    conn = get_db()
    emp = conn.execute(
        'SELECT * FROM employees WHERE email=? AND password=? AND is_active=1',
        (email, password)
    ).fetchone()
    conn.close()
    if emp:
        session['emp_code'] = emp['emp_code']
        session['name'] = emp['name']
        session['role'] = emp['role']
        return jsonify({'status': 'success', 'name': emp['name'], 'role': emp['role']})
    return jsonify({'status': 'error', 'message': 'Invalid credentials'}), 401

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'emp_code' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html',
        name=session['name'], role=session['role'])

# -------------------------------------------------------
# API ROUTES
# -------------------------------------------------------
@app.route('/api/summary')
def summary():
    conn = get_db()
    total_emp = conn.execute("SELECT COUNT(*) as c FROM employees WHERE is_active=1").fetchone()['c']
    total_cust = conn.execute("SELECT COUNT(*) as c FROM customers").fetchone()['c']
    total_acc = conn.execute("SELECT COUNT(*) as c FROM accounts WHERE status='ACTIVE'").fetchone()['c']
    total_bal = conn.execute("SELECT SUM(balance) as s FROM accounts WHERE status='ACTIVE'").fetchone()['s'] or 0
    total_txn = conn.execute("SELECT COUNT(*) as c FROM transactions").fetchone()['c']
    conn.close()
    return jsonify({
        'employees': total_emp,
        'customers': total_cust,
        'accounts': total_acc,
        'total_balance': round(total_bal, 2),
        'transactions': total_txn
    })

@app.route('/api/employees')
def get_employees():
    conn = get_db()
    rows = conn.execute(
        'SELECT emp_code, name, email, role, department, branch, salary, join_date FROM employees WHERE is_active=1'
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/customers')
def get_customers():
    conn = get_db()
    rows = conn.execute('SELECT * FROM customers').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/accounts')
def get_accounts():
    conn = get_db()
    rows = conn.execute('''
        SELECT a.acc_number, c.name as customer_name, a.acc_type,
               a.balance, a.status, a.opened_date
        FROM accounts a JOIN customers c ON a.cust_id = c.cust_id
    ''').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/transactions')
def get_transactions():
    conn = get_db()
    rows = conn.execute('''
        SELECT t.txn_code, t.acc_number, c.name as customer_name,
               t.txn_type, t.amount, t.balance_after,
               t.description, t.txn_date, t.processed_by
        FROM transactions t
        JOIN accounts a ON t.acc_number = a.acc_number
        JOIN customers c ON a.cust_id = c.cust_id
        ORDER BY t.txn_date DESC
    ''').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/dept_stats')
def dept_stats():
    conn = get_db()
    rows = conn.execute('''
        SELECT department, COUNT(*) as count, AVG(salary) as avg_salary
        FROM employees WHERE is_active=1
        GROUP BY department
    ''').fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/add_customer', methods=['POST'])
def add_customer():
    if 'emp_code' not in session:
        return jsonify({'status': 'error'}), 401
    data = request.get_json()
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) as c FROM customers").fetchone()['c']
    cust_code = f"CUST{str(count+1).zfill(3)}"
    conn.execute('''INSERT INTO customers
        (cust_code, name, email, phone, address, created_date, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (cust_code, data['name'], data['email'], data['phone'],
         data.get('address', ''), datetime.now().strftime('%Y-%m-%d'), session['emp_code']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success', 'cust_code': cust_code})

if __name__ == '__main__':
    if not os.path.exists(DB_FILE):
        print("Setting up database...")
        import setup_database
        setup_database.setup_database()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
