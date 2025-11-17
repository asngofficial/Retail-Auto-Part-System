import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="samuel",
        password="SamuelAfon2003*",
        database="auto_parts_db"
    )
    cursor = db.cursor()

    # Add user_id to customer table
    try:
        cursor.execute("ALTER TABLE customer ADD COLUMN user_id INT UNIQUE")
        print("Added user_id to customer table.")
    except mysql.connector.Error as err:
        if err.errno == 1060: # Duplicate column name
            print("Column 'user_id' already exists in 'customer' table.")
        else:
            print(f"Error adding user_id to customer table: {err}")
    
    try:
        cursor.execute("ALTER TABLE customer ADD CONSTRAINT fk_customer_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE SET NULL")
        print("Added foreign key to customer table.")
    except mysql.connector.Error as err:
        if err.errno == 1061: # Duplicate key name
            print("Foreign key 'fk_customer_user' already exists in 'customer' table.")
        else:
            print(f"Error adding foreign key to customer table: {err}")

    # Add user_id to employee table
    try:
        cursor.execute("ALTER TABLE employee ADD COLUMN user_id INT UNIQUE")
        print("Added user_id to employee table.")
    except mysql.connector.Error as err:
        if err.errno == 1060: # Duplicate column name
            print("Column 'user_id' already exists in 'employee' table.")
        else:
            print(f"Error adding user_id to employee table: {err}")

    try:
        cursor.execute("ALTER TABLE employee ADD CONSTRAINT fk_employee_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE SET NULL")
        print("Added foreign key to employee table.")
    except mysql.connector.Error as err:
        if err.errno == 1061: # Duplicate key name
            print("Foreign key 'fk_employee_user' already exists in 'employee' table.")
        else:
            print(f"Error adding foreign key to employee table: {err}")

    db.commit()

except mysql.connector.Error as err:
    print(f"Database connection error: {err}")
finally:
    if 'db' in locals() and db.is_connected():
        cursor.close()
        db.close()
        print("Database connection closed.")