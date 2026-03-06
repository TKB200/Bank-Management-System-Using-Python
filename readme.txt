Online Bank Management System
=============================

Description
-----------
This is a desktop-based Online Bank Management System application built using Python (Tkinter) and SQLite for the Windows platform. It allows a Bank Admin to manage user accounts and loans, while regular Bank Users can perform transactions like money transfers and loan payments.

Features
--------
Admin Role:
- Open new bank accounts with an initial deposit.
- Manage existing user accounts (update usernames and passwords).
- Approve or reject loan applications submitted by users.

User Role:
- View current account balance summary.
- Transfer money to other accounts within the same bank.
- Apply for loans with a specified amount and installment plan (months).
- View active loan details, payment analysis, and pay installments.
- View transaction history containing records of sent and received money.

Default Admin Credentials
-------------------------
Upon the first run, the database is automatically created along with a default admin account:
- Username: Bank1234
- Password: 1234

Prerequisites
-------------
- Python 3.x must be installed on your system.
- The `tkinter` and `sqlite3` libraries (which usually come pre-installed with standard Python distributions).

Installation & Execution
------------------------
1. Open your Command Prompt or PowerShell.
2. Navigate to the directory containing the project:
   cd "c:\xampp\htdocs\Bank Management System"
3. Run the main script using Python:
   python main.py

Database
--------
The application automatically creates an SQLite database file (`bank_system.db`) in the same directory upon launch. It contains three tables: `users`, `transactions`, and `loans`.
