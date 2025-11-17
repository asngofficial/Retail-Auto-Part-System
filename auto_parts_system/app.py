from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import sys
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key

# --- Database Connection ---
# IMPORTANT: Replace with your actual database credentials and consider using environment variables for security.
try:
    db = mysql.connector.connect(
        host="localhost",
        user="samuel",
        password="SamuelAfon2003*", # WARNING: Do not hardcode passwords in production code.
        database="auto_parts_db"
    )
    cursor = db.cursor(dictionary=True)
except mysql.connector.Error as err:
    print(f"Error: {err}", file=sys.stderr)
    # If the database doesn't exist, you might want to guide the user to create it.
    if err.errno == 1049: # Error code for "Unknown database"
        print("Database 'auto_parts_db' not found. Please create it using your final_script.sql.", file=sys.stderr)
    sys.exit(1)

# --- Decorators ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def employee_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_employee'):
            flash('You must be an employee to access this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# --- Authentication Routes ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        is_employee = 'is_employee' in request.form

        hashed_password = generate_password_hash(password)

        try:
            cursor.execute("INSERT INTO user (username, password, is_employee) VALUES (%s, %s, %s)", (username, hashed_password, is_employee))
            db.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            db.rollback()
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM user WHERE username = %s", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['is_employee'] = user['is_employee']
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# --- Main Routes ---
@app.route('/')
@login_required
def home():
    """Renders the home page, which displays a list of stores."""
    try:
        cursor.execute("SELECT * FROM store")
        stores = cursor.fetchall()
        return render_template('index.html', stores=stores)
    except mysql.connector.Error as err:
        print(f"Error fetching stores: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# --- CRUD Operations for Parts (Example) ---

# READ all parts
@app.route('/inventory')
@login_required
def inventory():
    """Displays the list of all parts in the inventory."""
    try:
        cursor.execute("SELECT * FROM part")
        parts = cursor.fetchall()
        return render_template('inventory.html', parts=parts)
    except mysql.connector.Error as err:
        print(f"Error fetching parts: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# CREATE a new part
@app.route('/add_part', methods=['GET', 'POST'])
@login_required
@employee_required
def add_part():
    """Handles adding a new part to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            part_number = request.form['part_number']
            sku_number = request.form['sku_number']
            description = request.form['description']
            price = request.form['price']
            quantity = request.form['quantity']

            # Execute an INSERT SQL query
            query = "INSERT INTO part (Part_Number, SKU_Number, Description, Price, Quantity) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (part_number, sku_number, description, price, quantity))
            db.commit()

            # Redirect to the inventory page
            return redirect(url_for('inventory'))
        except mysql.connector.Error as err:
            print(f"Error adding part: {err}", file=sys.stderr)
            db.rollback()
            return "Error adding part to the database.", 500
    
    # For GET request, just render the form
    return render_template('add_part.html')

# UPDATE a part
@app.route('/update_part/<int:part_id>', methods=['GET', 'POST'])
@login_required
@employee_required
def update_part(part_id):
    """Handles updating an existing part's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            sku_number = request.form['sku_number']
            description = request.form['description']
            price = request.form['price']
            quantity = request.form['quantity']

            # Execute an UPDATE SQL query
            query = "UPDATE part SET SKU_Number = %s, Description = %s, Price = %s, Quantity = %s WHERE Part_Number = %s"
            cursor.execute(query, (sku_number, description, price, quantity, part_id))
            db.commit()

            # Redirect to the inventory page
            return redirect(url_for('inventory'))
        except mysql.connector.Error as err:
            print(f"Error updating part: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating part in the database.", 500
    
    # For GET request, fetch the existing part data
    try:
        cursor.execute("SELECT * FROM part WHERE Part_Number = %s", (part_id,))
        part = cursor.fetchone()
        if part:
            return render_template('update_part.html', part=part)
        else:
            return "Part not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching part: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# DELETE a part
@app.route('/delete_part/<int:part_id>', methods=['POST'])
@login_required
@employee_required
def delete_part(part_id):
    """Handles deleting a part from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM customer_order WHERE Part_Number = %s", (part_id,))
        cursor.execute("DELETE FROM store_order WHERE Part_Number = %s", (part_id,))
        cursor.execute("DELETE FROM part WHERE Part_Number = %s", (part_id,))
        db.commit()
        # Redirect to the inventory page
        return redirect(url_for('inventory'))
    except mysql.connector.Error as err:
        print(f"Error deleting part: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting part from the database.", 500


# --- CRUD Operations for Customers ---

# READ all customers
@app.route('/customers')
@login_required
@employee_required
def customers():
    """Displays the list of all customers."""
    try:
        cursor.execute("SELECT * FROM customer")
        customers = cursor.fetchall()
        return render_template('customers.html', customers=customers)
    except mysql.connector.Error as err:
        print(f"Error fetching customers: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# CREATE a new customer
@app.route('/add_customer', methods=['GET', 'POST'])
@login_required
def add_customer():
    """Handles adding a new customer to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            customer_name = request.form['customer_name']
            phone_number = request.form['phone_number']
            email = request.form['email']
            credit_card_number = request.form['credit_card_number']
            zip_code = request.form['zip_code']
            billing_address = request.form['billing_address']

            # Execute an INSERT SQL query
            query = "INSERT INTO customer (Customer_Name, Phone_Number, Email, Credit_Card_Number, Zip_Code, Billing_Address) VALUES (%s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (customer_name, phone_number, email, credit_card_number, zip_code, billing_address))
            db.commit()

            # Redirect to the customers page
            return redirect(url_for('customers'))
        except mysql.connector.Error as err:
            print(f"Error adding customer: {err}", file=sys.stderr)
            db.rollback()
            return "Error adding customer to the database.", 500
    
    # For GET request, just render the form
    return render_template('add_customer.html')

# UPDATE a customer
@app.route('/update_customer/<int:customer_id>', methods=['GET', 'POST'])
@login_required
def update_customer(customer_id):
    """Handles updating an existing customer's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            customer_name = request.form['customer_name']
            phone_number = request.form['phone_number']
            email = request.form['email']
            zip_code = request.form['zip_code']
            billing_address = request.form['billing_address']

            # Execute an UPDATE SQL query
            query = "UPDATE customer SET Customer_Name = %s, Phone_Number = %s, Email = %s, Zip_Code = %s, Billing_Address = %s WHERE Customer_ID = %s"
            cursor.execute(query, (customer_name, phone_number, email, zip_code, billing_address, customer_id))
            db.commit()

            # Redirect to the customers page
            return redirect(url_for('customers'))
        except mysql.connector.Error as err:
            print(f"Error updating customer: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating customer in the database.", 500
    
    # For GET request, fetch the existing customer data
    try:
        cursor.execute("SELECT * FROM customer WHERE Customer_ID = %s", (customer_id,))
        customer = cursor.fetchone()
        if customer:
            return render_template('update_customer.html', customer=customer)
        else:
            return "Customer not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching customer: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# DELETE a customer
@app.route('/delete_customer/<int:customer_id>', methods=['POST'])
@login_required
@employee_required
def delete_customer(customer_id):
    """Handles deleting a customer from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM customer_order WHERE Customer_ID = %s", (customer_id,))
        cursor.execute("DELETE FROM customer WHERE Customer_ID = %s", (customer_id,))
        db.commit()
        # Redirect to the customers page
        return redirect(url_for('customers'))
    except mysql.connector.Error as err:
        print(f"Error deleting customer: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting customer from the database.", 500

# --- CRUD Operations for Employees ---

# READ all employees
@app.route('/employees')
@login_required
@employee_required
def employees():
    """Displays the list of all employees."""
    try:
        cursor.execute("SELECT * FROM employee")
        employees = cursor.fetchall()
        return render_template('employees.html', employees=employees)
    except mysql.connector.Error as err:
        print(f"Error fetching employees: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# CREATE a new employee
@app.route('/add_employee', methods=['GET', 'POST'])
@login_required
@employee_required
def add_employee():
    """Handles adding a new employee to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            name = request.form['name']
            position = request.form['position']
            email = request.form['email']
            username = request.form['username']
            password = request.form['password']
            phone_number = request.form['phone_number']
            address = request.form['address']
            social_security = request.form['social_security']
            salary = request.form['salary']
            hire_date = request.form['hire_date']
            store_id = request.form['store_id']
            shift_pattern_code = request.form.get('shift_pattern_code') # .get for optional field

            # Hash the password
            hashed_password = generate_password_hash(password)

            # Create user account for the employee
            cursor.execute("INSERT INTO user (username, password, is_employee) VALUES (%s, %s, %s)", (username, hashed_password, True))
            db.commit()
            
            # Get the user_id of the newly created user
            user_id = cursor.lastrowid

            # Execute an INSERT SQL query for employee details
            query = """INSERT INTO employee (Name, Position, Email, Phone_Number, Address, Social_Security, Salary, Hire_Date, Store_ID, Shift_Pattern_Code) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, position, email, phone_number, address, social_security, salary, hire_date, store_id, shift_pattern_code))
            db.commit()

            # Redirect to the employees page
            return redirect(url_for('employees'))
        except mysql.connector.Error as err:
            db.rollback()
            if err.errno == 1062: # Duplicate entry for primary key or unique constraint
                flash('Username already exists. Please choose a different username.', 'danger')
            else:
                flash(f'Error adding employee: {err}', 'danger')
            return redirect(url_for('add_employee'))
    
    # For GET request, just render the form
    return render_template('add_employee.html')

# UPDATE a employee
@app.route('/update_employee/<int:employee_id>', methods=['GET', 'POST'])
@login_required
@employee_required
def update_employee(employee_id):
    """Handles updating an existing employee's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            name = request.form['name']
            position = request.form['position']
            email = request.form['email']
            phone_number = request.form['phone_number']
            address = request.form['address']
            salary = request.form['salary']
            hire_date = request.form['hire_date']
            store_id = request.form['store_id']
            shift_pattern_code = request.form.get('shift_pattern_code')

            # Execute an UPDATE SQL query
            query = """UPDATE employee SET Name = %s, Position = %s, Email = %s, Phone_Number = %s, Address = %s, 
                         Salary = %s, Hire_Date = %s, Store_ID = %s, Shift_Pattern_Code = %s
                         WHERE Employee_ID = %s"""
            cursor.execute(query, (name, position, email, phone_number, address, salary, hire_date, store_id, shift_pattern_code, employee_id))
            db.commit()

            # Redirect to the employees page
            return redirect(url_for('employees'))
        except mysql.connector.Error as err:
            print(f"Error updating employee: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating employee in the database.", 500
    
    # For GET request, fetch the existing employee data
    try:
        cursor.execute("SELECT * FROM employee WHERE Employee_ID = %s", (employee_id,))
        employee = cursor.fetchone()
        if employee:
            # Convert date to string to pre-fill the form
            employee['Hire_Date'] = employee['Hire_Date'].strftime('%Y-%m-%d')
            return render_template('update_employee.html', employee=employee)
        else:
            return "Employee not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching employee: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# DELETE a employee
@app.route('/delete_employee/<int:employee_id>', methods=['POST'])
@login_required
@employee_required
def delete_employee(employee_id):
    """Handles deleting an employee from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM employee WHERE Employee_ID = %s", (employee_id,))
        db.commit()
        # Redirect to the employees page
        return redirect(url_for('employees'))
    except mysql.connector.Error as err:
        print(f"Error deleting employee: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting employee from the database.", 500

# --- CRUD Operations for Stores ---

# CREATE a new store
@app.route('/add_store', methods=['GET', 'POST'])
@login_required
@employee_required
def add_store():
    """Handles adding a new store to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            store_name = request.form['store_name']
            store_address = request.form['store_address']
            store_number = request.form['store_number']

            # Execute an INSERT SQL query
            query = "INSERT INTO store (Store_Name, Store_Address, Store_Number) VALUES (%s, %s, %s)"
            cursor.execute(query, (store_name, store_address, store_number))
            db.commit()

            # Redirect to the home page (which lists stores)
            return redirect(url_for('home'))
        except mysql.connector.Error as err:
            print(f"Error adding store: {err}", file=sys.stderr)
            db.rollback()
            return "Error adding store to the database.", 500
    
    # For GET request, just render the form
    return render_template('add_store.html')

# UPDATE a store
@app.route('/update_store/<int:store_id>', methods=['GET', 'POST'])
@login_required
@employee_required
def update_store(store_id):
    """Handles updating an existing store's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            store_name = request.form['store_name']
            store_address = request.form['store_address']
            store_number = request.form['store_number']

            # Execute an UPDATE SQL query
            query = "UPDATE store SET Store_Name = %s, Store_Address = %s, Store_Number = %s WHERE Store_ID = %s"
            cursor.execute(query, (store_name, store_address, store_number, store_id))
            db.commit()

            # Redirect to the home page
            return redirect(url_for('home'))
        except mysql.connector.Error as err:
            print(f"Error updating store: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating store in the database.", 500
    
    # For GET request, fetch the existing store data
    try:
        cursor.execute("SELECT * FROM store WHERE Store_ID = %s", (store_id,))
        store = cursor.fetchone()
        if store:
            return render_template('update_store.html', store=store)
        else:
            return "Store not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching store: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# DELETE a store
@app.route('/delete_store/<int:store_id>', methods=['POST'])
@login_required
@employee_required
def delete_store(store_id):
    """Handles deleting a store from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM store_order WHERE Store_ID = %s", (store_id,))
        cursor.execute("DELETE FROM customer_order WHERE Store_ID = %s", (store_id,))
        cursor.execute("DELETE FROM employee WHERE Store_ID = %s", (store_id,))
        cursor.execute("DELETE FROM store WHERE Store_ID = %s", (store_id,))
        db.commit()
        # Redirect to the home page
        return redirect(url_for('home'))
    except mysql.connector.Error as err:
        print(f"Error deleting store: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting store from the database.", 500

# --- CRUD Operations for Customer Orders ---

# READ all customer orders
@app.route('/customer_orders')
@login_required
def customer_orders():
    """Displays the list of all customer orders."""
    try:
        cursor.execute("SELECT * FROM customer_order")
        customer_orders = cursor.fetchall()
        return render_template('customer_orders.html', customer_orders=customer_orders)
    except mysql.connector.Error as err:
        print(f"Error fetching customer orders: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# CREATE a new customer order
@app.route('/add_customer_order', methods=['GET', 'POST'])
@login_required
def add_customer_order():
    """Handles adding a new customer order to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            order_date = request.form['order_date']
            customer_id = request.form['customer_id']
            store_id = request.form['store_id']
            part_number = request.form['part_number']
            total_quantity = request.form['total_quantity']
            subtotal = request.form['subtotal']
            taxes = request.form['taxes']
            total_price = request.form['total_price']

            # Execute an INSERT SQL query
            query = """INSERT INTO customer_order (Order_Date, Customer_ID, Store_ID, Part_Number, Total_Quantity, Subtotal, Taxes, Total_Price) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (order_date, customer_id, store_id, part_number, total_quantity, subtotal, taxes, total_price))
            db.commit()

            # Redirect to the customer orders page
            return redirect(url_for('customer_orders'))
        except mysql.connector.Error as err:
            print(f"Error adding customer order: {err}", file=sys.stderr)
            db.rollback()
            return "Error adding customer order to the database.", 500
    
    # For GET request, fetch customers, stores, and parts for dropdowns
    try:
        cursor.execute("SELECT Customer_ID, Customer_Name FROM customer")
        customers = cursor.fetchall()
        cursor.execute("SELECT Store_ID, Store_Name FROM store")
        stores = cursor.fetchall()
        cursor.execute("SELECT Part_Number, Description FROM part")
        parts = cursor.fetchall()
        return render_template('add_customer_order.html', customers=customers, stores=stores, parts=parts)
    except mysql.connector.Error as err:
        print(f"Error fetching data for add customer order form: {err}", file=sys.stderr)
        return "Error loading form data.", 500

# UPDATE a customer order
@app.route('/update_customer_order/<int:order_number>', methods=['GET', 'POST'])
@login_required
def update_customer_order(order_number):
    """Handles updating an existing customer order's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            order_date = request.form['order_date']
            customer_id = request.form['customer_id']
            store_id = request.form['store_id']
            part_number = request.form['part_number']
            total_quantity = request.form['total_quantity']
            subtotal = request.form['subtotal']
            taxes = request.form['taxes']
            total_price = request.form['total_price']

            # Execute an UPDATE SQL query
            query = """UPDATE customer_order SET Order_Date = %s, Customer_ID = %s, Store_ID = %s, Part_Number = %s, 
                         Total_Quantity = %s, Subtotal = %s, Taxes = %s, Total_Price = %s WHERE Order_Number = %s"""
            cursor.execute(query, (order_date, customer_id, store_id, part_number, total_quantity, subtotal, taxes, total_price, order_number))
            db.commit()

            # Redirect to the customer orders page
            return redirect(url_for('customer_orders'))
        except mysql.connector.Error as err:
            print(f"Error updating customer order: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating customer order in the database.", 500
    
    # For GET request, fetch the existing customer order data and data for dropdowns
    try:
        cursor.execute("SELECT * FROM customer_order WHERE Order_Number = %s", (order_number,))
        order = cursor.fetchone()
        if order:
            # Convert date to string to pre-fill the form
            order['Order_Date'] = order['Order_Date'].strftime('%Y-%m-%d')

            cursor.execute("SELECT Customer_ID, Customer_Name FROM customer")
            customers = cursor.fetchall()
            cursor.execute("SELECT Store_ID, Store_Name FROM store")
            stores = cursor.fetchall()
            cursor.execute("SELECT Part_Number, Description FROM part")
            parts = cursor.fetchall()
            return render_template('update_customer_order.html', order=order, customers=customers, stores=stores, parts=parts)
        else:
            return "Customer Order not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching data for update customer order form: {err}", file=sys.stderr)
        return "Error loading form data.", 500

# DELETE a customer order
@app.route('/delete_customer_order/<int:order_number>', methods=['POST'])
@login_required
def delete_customer_order(order_number):
    """Handles deleting a customer order from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM customer_order WHERE Order_Number = %s", (order_number,))
        db.commit()
        # Redirect to the customer orders page
        return redirect(url_for('customer_orders'))
    except mysql.connector.Error as err:
        print(f"Error deleting customer order: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting customer order from the database.", 500

# --- CRUD Operations for Store Orders ---

# READ all store orders
@app.route('/store_orders')
@login_required
def store_orders():
    """Displays the list of all store orders."""
    try:
        cursor.execute("SELECT * FROM store_order")
        store_orders = cursor.fetchall()
        return render_template('store_orders.html', store_orders=store_orders)
    except mysql.connector.Error as err:
        print(f"Error fetching store orders: {err}", file=sys.stderr)
        return "Error fetching data from the database.", 500

# CREATE a new store order
@app.route('/add_store_order', methods=['GET', 'POST'])
@login_required
@employee_required
def add_store_order():
    """Handles adding a new store order to the database."""
    if request.method == 'POST':
        try:
            # Get data from the form
            order_date = request.form['order_date']
            store_id = request.form['store_id']
            part_number = request.form['part_number']
            ordered_quantity = request.form['ordered_quantity']
            subtotal = request.form['subtotal']
            taxes = request.form['taxes']
            total_price = request.form['total_price']

            # Execute an INSERT SQL query
            query = """INSERT INTO store_order (Order_Date, Store_ID, Part_Number, Ordered_Quantity, Subtotal, Taxes, Total_Price) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (order_date, store_id, part_number, ordered_quantity, subtotal, taxes, total_price))
            db.commit()

            # Redirect to the store orders page
            return redirect(url_for('store_orders'))
        except mysql.connector.Error as err:
            print(f"Error adding store order: {err}", file=sys.stderr)
            db.rollback()
            return "Error adding store order to the database.", 500
    
    # For GET request, fetch stores and parts for dropdowns
    try:
        cursor.execute("SELECT Store_ID, Store_Name FROM store")
        stores = cursor.fetchall()
        cursor.execute("SELECT Part_Number, Description FROM part")
        parts = cursor.fetchall()
        return render_template('add_store_order.html', stores=stores, parts=parts)
    except mysql.connector.Error as err:
        print(f"Error fetching data for add store order form: {err}", file=sys.stderr)
        return "Error loading form data.", 500

# UPDATE a store order
@app.route('/update_store_order/<int:order_number>', methods=['GET', 'POST'])
@login_required
@employee_required
def update_store_order(order_number):
    """Handles updating an existing store order's information."""
    if request.method == 'POST':
        try:
            # Get updated data from the form
            order_date = request.form['order_date']
            store_id = request.form['store_id']
            part_number = request.form['part_number']
            ordered_quantity = request.form['ordered_quantity']
            subtotal = request.form['subtotal']
            taxes = request.form['taxes']
            total_price = request.form['total_price']

            # Execute an UPDATE SQL query
            query = """UPDATE store_order SET Order_Date = %s, Store_ID = %s, Part_Number = %s, 
                         Ordered_Quantity = %s, Subtotal = %s, Taxes = %s, Total_Price = %s WHERE Order_Number = %s"""
            cursor.execute(query, (order_date, store_id, part_number, ordered_quantity, subtotal, taxes, total_price, order_number))
            db.commit()

            # Redirect to the store orders page
            return redirect(url_for('store_orders'))
        except mysql.connector.Error as err:
            print(f"Error updating store order: {err}", file=sys.stderr)
            db.rollback()
            return "Error updating store order in the database.", 500
    
    # For GET request, fetch the existing store order data and data for dropdowns
    try:
        cursor.execute("SELECT * FROM store_order WHERE Order_Number = %s", (order_number,))
        order = cursor.fetchone()
        if order:
            # Convert date to string to pre-fill the form
            order['Order_Date'] = order['Order_Date'].strftime('%Y-%m-%d')

            cursor.execute("SELECT Store_ID, Store_Name FROM store")
            stores = cursor.fetchall()
            cursor.execute("SELECT Part_Number, Description FROM part")
            parts = cursor.fetchall()
            return render_template('update_store_order.html', order=order, stores=stores, parts=parts)
        else:
            return "Store Order not found.", 404
    except mysql.connector.Error as err:
        print(f"Error fetching data for update store order form: {err}", file=sys.stderr)
        return "Error loading form data.", 500

# DELETE a store order
@app.route('/delete_store_order/<int:order_number>', methods=['POST'])
@login_required
@employee_required
def delete_store_order(order_number):
    """Handles deleting a store order from the database."""
    try:
        # Execute a DELETE SQL query
        cursor.execute("DELETE FROM store_order WHERE Order_Number = %s", (order_number,))
        db.commit()
        # Redirect to the store orders page
        return redirect(url_for('store_orders'))
    except mysql.connector.Error as err:
        print(f"Error deleting store order: {err}", file=sys.stderr)
        db.rollback()
        return "Error deleting store order from the database.", 500

if __name__ == "__main__":
    app.run(debug=True)
