-- Sample Data for Retail Auto Parts System

-- STORE Table
INSERT INTO STORE (Store_Name, Store_Address, Store_Number) VALUES
('Denton Auto Parts', '123 University Dr, Denton, TX 76201', '940-555-0101'),
('Corinth Auto Supply', '456 Swisher Rd, Corinth, TX 76210', '940-555-0102');

-- CUSTOMER Table
INSERT INTO CUSTOMER (Customer_Name, Phone_Number, Email, Password, Credit_Card_Number, Zip_Code, Billing_Address) VALUES
('John Doe', '111-222-3333', 'john.doe@email.com', 'password123', '1234-5678-9012-3456', '76201', '100 Main St, Denton, TX'),
('Jane Smith', '444-555-6666', 'jane.smith@email.com', 'securepass', '9876-5432-1098-7654', '76210', '200 Oak Ave, Corinth, TX');

-- PART Table
INSERT INTO PART (Part_Number, SKU_Number, Quantity, Price, Description) VALUES
(1001, 'SKU-A1B2-C3D4', 50, 25.99, 'Brake Pad Set'),
(1002, 'SKU-E5F6-G7H8', 30, 45.50, 'Oil Filter'),
(2001, 'SKU-I9J0-K1L2', 100, 5.75, 'Spark Plug');

-- EMPLOYEE Table
-- Assuming Store_ID 1 is Denton and Store_ID 2 is Corinth
INSERT INTO EMPLOYEE (Position, Name, Email, Password, Shift_Pattern_Code, Phone_Number, Address, Social_Security, Salary, Hire_Date, Store_ID) VALUES
('Manager', 'Alice Johnson', 'alice.j@autoparts.com', 'managerpass', 'M-F_9-5', '333-444-5555', '303 Eagle Dr, Denton, TX', '111-00-2222', 60000.00, '2023-01-15', 1),
('Sales Associate', 'Bob Williams', 'bob.w@autoparts.com', 'salespass', 'TUE-SAT_8-4', '666-777-8888', '404 Elm St, Corinth, TX', '333-00-4444', 40000.00, '2023-03-20', 2);

-- CUSTOMER_ORDER Table
-- Assuming Customer_ID 1 (John Doe) orders Part_Number 1001 from Store_ID 1 (Denton)
INSERT INTO CUSTOMER_ORDER (Order_Date, Customer_ID, Store_ID, Part_Number, Total_Quantity, Subtotal, Taxes, Total_Price) VALUES
('2025-10-30', 1, 1, 1001, 2, 51.98, 4.29, 56.27);

-- STORE_ORDER Table
-- Assuming Store_ID 1 (Denton) orders more of Part_Number 2001
INSERT INTO STORE_ORDER (Order_Date, Store_ID, Part_Number, Ordered_Quantity, Subtotal, Taxes, Total_Price) VALUES
('2025-10-28', 1, 2001, 200, 1150.00, 94.88, 1244.88);
