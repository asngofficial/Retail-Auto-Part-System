-- This script resets and populates your database.
-- It can be run multiple times without causing errors.

-- 0. Temporarily disable safe update mode
SET SQL_SAFE_UPDATES = 0;

-- 1. Select the database to use
USE `auto_parts_db`;

-- 2. Delete existing data in the correct order (child tables first)
DELETE FROM `store_order`;
DELETE FROM `customer_order`;
DELETE FROM `employee`;
DELETE FROM `part`;
DELETE FROM `customer`;
DELETE FROM `store`;

-- 3. Reset AUTO_INCREMENT counters
ALTER TABLE `store` AUTO_INCREMENT = 1;
ALTER TABLE `customer` AUTO_INCREMENT = 1;
ALTER TABLE `employee` AUTO_INCREMENT = 1;
ALTER TABLE `customer_order` AUTO_INCREMENT = 1;
ALTER TABLE `store_order` AUTO_INCREMENT = 1;

-- 4. Insert sample data

-- STORE Table
INSERT INTO `store` (Store_Name, Store_Address, Store_Number) VALUES
('Denton Auto Parts', '123 University Dr, Denton, TX 76201', '940-555-0101'),
('Corinth Auto Supply', '456 Swisher Rd, Corinth, TX 76210', '940-555-0102');

-- CUSTOMER Table
INSERT INTO `customer` (Customer_Name, Phone_Number, Email, Password, Credit_Card_Number, Zip_Code, Billing_Address) VALUES
('John Doe', '111-222-3333', 'john.doe@email.com', 'password123', '1234-5678-9012-3456', '76201', '100 Main St, Denton, TX'),
('Jane Smith', '444-555-6666', 'jane.smith@email.com', 'securepass', '9876-5432-1098-7654', '76210', '200 Oak Ave, Corinth, TX');

-- PART Table
INSERT INTO `part` (Part_Number, SKU_Number, Quantity, Price, Description) VALUES
(1001, 'SKU-A1B2-C3D4', 50, 25.99, 'Brake Pad Set'),
(1002, 'SKU-E5F6-G7H8', 30, 45.50, 'Oil Filter'),
(2001, 'SKU-I9J0-K1L2', 100, 5.75, 'Spark Plug');

-- EMPLOYEE Table
INSERT INTO `employee` (Position, Name, Email, Password, Shift_Pattern_Code, Phone_Number, Address, Social_Security, Salary, Hire_Date, Store_ID) VALUES
('Manager', 'Alice Johnson', 'alice.j@autoparts.com', 'managerpass', 'M-F_9-5', '333-444-5555', '303 Eagle Dr, Denton, TX', '111-00-2222', 60000.00, '2023-01-15', 1),
('Sales Associate', 'Bob Williams', 'bob.w@autoparts.com', 'salespass', 'TUE-SAT_8-4', '666-777-8888', '404 Elm St, Corinth, TX', '333-00-4444', 40000.00, '2023-03-20', 2);

-- CUSTOMER_ORDER Table
INSERT INTO `customer_order` (Order_Date, Customer_ID, Store_ID, Part_Number, Total_Quantity, Subtotal, Taxes, Total_Price) VALUES
('2025-10-30', 1, 1, 1001, 2, 51.98, 4.29, 56.27);

-- STORE_ORDER Table
INSERT INTO `store_order` (Order_Date, Store_ID, Part_Number, Ordered_Quantity, Subtotal, Taxes, Total_Price) VALUES
('2025-10-28', 1, 2001, 200, 1150.00, 94.88, 1244.88);

-- 5. Re-enable safe update mode
SET SQL_SAFE_UPDATES = 1;
