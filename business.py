import sqlite3
from datetime import datetime, timedelta

# -------------------- DB CONNECTION --------------------
conn = sqlite3.connect("employees.db")
cursor = conn.cursor()

# -------------------- TABLES --------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT,
    last_name TEXT,
    department TEXT,
    floor INTEGER,
    salary REAL,
    active INTEGER DEFAULT 1
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS raise_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    raise_amount REAL,
    date TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS vacations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    start_date TEXT,
    return_date TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    amount REAL,
    date TEXT
)
""")

conn.commit()

# -------------------- FUNCTIONS --------------------
def department_menu():
    departments = {
        1: ("Administration", 1),
        2: ("Sales", 2),
        3: ("Human Resources", 3),
        4: ("IT", 4)
    }
    print("\nDEPARTMENTS")
    for k, v in departments.items():
        print(f"{k}. {v[0]} - Floor {v[1]}")
    option = int(input("Select department: "))
    return departments.get(option, ("No department", 0))

def add_employee():
    first_name = input("First name: ")
    last_name = input("Last name: ")
    department, floor = department_menu()
    salary = 500000

    cursor.execute("""
    INSERT INTO employees (first_name, last_name, department, floor, salary)
    VALUES (?, ?, ?, ?, ?)
    """, (first_name, last_name, department, floor, salary))
    conn.commit()
    print("Employee added successfully.")

def increase_salary():
    emp_id = int(input("Employee ID: "))
    cursor.execute("SELECT salary FROM employees WHERE id=? AND active=1", (emp_id,))
    emp = cursor.fetchone()

    if emp:
        increase = emp[0] * 0.10
        new_salary = emp[0] + increase
        date = datetime.now().strftime("%d-%m-%Y")

        cursor.execute("UPDATE employees SET salary=? WHERE id=?", (new_salary, emp_id))
        cursor.execute("""
        INSERT INTO raise_history (employee_id, raise_amount, date)
        VALUES (?, ?, ?)
        """, (emp_id, increase, date))
        conn.commit()
        print("Salary increase applied.")
    else:
        print("Employee not found.")

def promote_employee():
    emp_id = int(input("Employee ID: "))
    department, floor = department_menu()
    cursor.execute(
        "UPDATE employees SET department=?, floor=? WHERE id=?",
        (department, floor, emp_id)
    )
    conn.commit()
    print("Employee promoted.")

def deactivate_employee():
    emp_id = int(input("Employee ID: "))
    cursor.execute("UPDATE employees SET active=0 WHERE id=?", (emp_id,))
    conn.commit()
    print("Employee deactivated.")

def employee_vacation():
    emp_id = int(input("Employee ID: "))
    start = datetime.now()
    end = start + timedelta(days=14)

    cursor.execute("""
    INSERT INTO vacations (employee_id, start_date, return_date)
    VALUES (?, ?, ?)
    """, (
        emp_id,
        start.strftime("%d-%m-%Y"),
        end.strftime("%d-%m-%Y")
    ))
    conn.commit()
    print(f"Vacation from {start.strftime('%d-%m-%Y')} to {end.strftime('%d-%m-%Y')}")

# -------------------- SALES --------------------
def sales_menu():
    cursor.execute("SELECT id, first_name, last_name FROM employees WHERE active=1")
    employees = cursor.fetchall()

    if not employees:
        print("No active employees.")
        return

    print("\n--- SALES MENU ---")
    for i, emp in enumerate(employees, start=1):
        print(f"{i} - {emp[1]} {emp[2]}")

    option = int(input("Select employee: "))
    if option < 1 or option > len(employees):
        print("Invalid option.")
        return

    employee_id = employees[option - 1][0]
    amount = float(input("Sale amount: "))
    date = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
    INSERT INTO sales (employee_id, amount, date)
    VALUES (?, ?, ?)
    """, (employee_id, amount, date))
    conn.commit()
    print("Sale recorded successfully.")

def sales_summary():
    emp_id = int(input("Employee ID: "))
    month = datetime.now().strftime("%m")
    year = datetime.now().strftime("%Y")

    cursor.execute("SELECT SUM(amount) FROM sales WHERE employee_id=?", (emp_id,))
    total = cursor.fetchone()[0] or 0

    cursor.execute("""
    SELECT SUM(amount) FROM sales
    WHERE employee_id=?
    AND strftime('%m', date)=?
    AND strftime('%Y', date)=?
    """, (emp_id, month, year))
    monthly = cursor.fetchone()[0] or 0

    print("\n--- SALES SUMMARY ---")
    print(f"Total sales: ${total:,.0f}")
    print(f"Monthly sales: ${monthly:,.0f}")
    print(f"Monthly commission (30%): ${monthly * 0.30:,.0f}")

# -------------------- EMPLOYEE HISTORY --------------------
def employee_history():
    emp_id = int(input("Employee ID: "))

    cursor.execute("SELECT * FROM employees WHERE id=?", (emp_id,))
    emp = cursor.fetchone()
    if not emp:
        print("Employee not found.")
        return

    print("\n--- EMPLOYEE DATA ---")
    print(f"ID: {emp[0]}")
    print(f"Name: {emp[1]} {emp[2]}")
    print(f"Department: {emp[3]} | Floor: {emp[4]}")
    print(f"Base salary: ${emp[5]:,.0f}")
    print("Status:", "Active" if emp[6] else "Inactive")

    cursor.execute("SELECT SUM(amount) FROM sales WHERE employee_id=?", (emp_id,))
    total_sales = cursor.fetchone()[0] or 0
    print(f"Total sales: ${total_sales:,.0f}")

    print("\n--- RAISE HISTORY ---")
    cursor.execute(
        "SELECT raise_amount, date FROM raise_history WHERE employee_id=?",
        (emp_id,)
    )
    for r in cursor.fetchall():
        print(f"Raise: ${r[0]:,.0f} - Date: {r[1]}")

    print("\n--- VACATIONS ---")
    cursor.execute(
        "SELECT start_date, return_date FROM vacations WHERE employee_id=?",
        (emp_id,)
    )
    for v in cursor.fetchall():
        print(f"From {v[0]} to {v[1]}")

# -------------------- MAIN MENU --------------------
while True:
    print("""
EMPLOYEE MANAGEMENT SYSTEM
1. Add employee
2. Increase salary
3. Promote employee
4. Deactivate employee
5. Vacation
6. Employee history
7. Register sale
8. Sales summary
9. Exit
""")

    option = input("Select option: ")

    if option == "1":
        add_employee()
    elif option == "2":
        increase_salary()
    elif option == "3":
        promote_employee()
    elif option == "4":
        deactivate_employee()
    elif option == "5":
        employee_vacation()
    elif option == "6":
        employee_history()
    elif option == "7":
        sales_menu()
    elif option == "8":
        sales_summary()
    elif option == "9":
        break
    else:
        print("Invalid option.")

conn.close()
