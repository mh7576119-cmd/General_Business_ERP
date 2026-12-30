# Nexus Business ERP — Windows Desktop

Professional starter ERP built with Python, PySide6 and SQLite.

## Included working modules
- Dashboard with live counts and financial totals
- Customers
- Suppliers
- Products & Services
- Employees
- Sales Invoices
- Purchase Bills
- Expenses
- Payments
- Attendance
- Bank Accounts

Every register includes Create, Read, Update, Delete, search and CSV export.
Data is stored locally in `data/nexus_erp.sqlite3` and the database is created automatically.

## Requirements
- Windows 10/11
- Python 3.11 or newer

## Run
Open PowerShell in this folder:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or double-click `run.bat`.

## First login
- Username: `admin`
- Password: `admin123`

Change the default password before using this with real business data. User management/password change screen, role permissions, GST calculations, invoice printing, ledger allocation, bank reconciliation and automated stock posting are not included in this first complete CRUD release; those require dedicated business workflows and validation.

## Database backup
Close the app and copy `data/nexus_erp.sqlite3` to a safe backup location.

## Important
This SQLite build is intended for one Windows computer. Do not put the database file on a shared network drive for simultaneous multi-PC writes. For multi-user LAN operation, use a central database server (PostgreSQL/MySQL) and an application service.
