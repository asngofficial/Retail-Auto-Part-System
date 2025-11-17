# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added
- Implemented full CRUD (Create, Read, Update, Delete) operations for Store Orders.
  - Added `/store_orders` route to display all store orders.
  - Added `/add_store_order` route and `add_store_order.html` for creating new store orders.
  - Added `/update_store_order/<int:order_number>` route and `update_store_order.html` for updating existing store orders.
  - Added `/delete_store_order/<int:order_number>` route for deleting store orders.
  - Updated `index.html` with a link to "View Store Orders".
- Implemented user authentication and role-based access control.
  - Added `user` table to the database for storing user credentials (username, hashed password, employee status).
  - Added `/register` route and `register.html` for new user registration (customers only).
  - Added `/login` route and `login.html` for user login.
  - Added `/logout` route for user logout.
  - Implemented `login_required` decorator to protect routes requiring authentication.
  - Implemented `employee_required` decorator to restrict access to employee-only functionalities.
  - Modified `add_employee` route to create a user account for new employees.
  - Removed password field from `add_customer` form.
  - Updated `add_employee.html` to include username and password fields for new employee accounts.
  - Conditionally displayed navigation links and action buttons based on user roles (`is_employee` status).
- Added Bootstrap-styled confirmation modals for all delete operations, providing informative messages about cascading deletions.

### Fixed
- Corrected currency formatting in all display tables (`employees.html`, `inventory.html`, `customer_orders.html`, `store_orders.html`) to use proper Jinja2 `format` filter.
- Resolved issue where price/salary updates were not reflecting due to incorrect formatting in update forms. Removed explicit formatting from `value` attributes in `update_part.html`, `update_employee.html`, `update_customer_order.html`, and `update_store_order.html`.
- Addressed `ProgrammingError: 1146 (42S02): Table 'auto_parts_db.user' doesn't exist` by providing a temporary `/init_db` route for database initialization.
- Added `autocomplete="off"` to username and password fields in `login.html` and `register.html` to prevent browser autofill issues.