import sqlite3
import hashlib
import os
from datetime import date

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "nexus_erp.sqlite3")

MODULES = {
    "Customers": ("customers", [
        ("name","Customer Name","text",True),("phone","Phone","text",False),
        ("email","Email","text",False),("gstin","GSTIN","text",False),
        ("address","Address","text",False),("city","City","text",False),
        ("opening_balance","Opening Balance","number",False)]),
    "Suppliers": ("suppliers", [
        ("name","Supplier Name","text",True),("phone","Phone","text",False),
        ("email","Email","text",False),("gstin","GSTIN","text",False),
        ("address","Address","text",False),("city","City","text",False),
        ("opening_balance","Opening Balance","number",False)]),
    "Products & Services": ("products", [
        ("name","Product / Service","text",True),("sku","SKU / Code","text",False),
        ("category","Category","text",False),("unit","Unit","text",False),
        ("sale_price","Sale Price","number",False),("purchase_price","Purchase Price","number",False),
        ("stock_qty","Stock Quantity","number",False),("reorder_level","Reorder Level","number",False)]),
    "Employees": ("employees", [
        ("name","Employee Name","text",True),("phone","Phone","text",False),
        ("email","Email","text",False),("department","Department","text",False),
        ("designation","Designation","text",False),("joining_date","Joining Date (YYYY-MM-DD)","text",False),
        ("salary","Monthly Salary","number",False),("status","Status","text",False)]),
    "Sales Invoices": ("sales", [
        ("invoice_no","Invoice Number","text",True),("party_name","Customer","text",True),
        ("invoice_date","Invoice Date (YYYY-MM-DD)","text",False),("due_date","Due Date (YYYY-MM-DD)","text",False),
        ("description","Description","text",False),("subtotal","Subtotal","number",False),
        ("tax","Tax","number",False),("total","Total Amount","number",False),("status","Status","text",False)]),
    "Purchase Bills": ("purchases", [
        ("bill_no","Bill Number","text",True),("party_name","Supplier","text",True),
        ("bill_date","Bill Date (YYYY-MM-DD)","text",False),("description","Description","text",False),
        ("subtotal","Subtotal","number",False),("tax","Tax","number",False),
        ("total","Total Amount","number",False),("status","Status","text",False)]),
    "Expenses": ("expenses", [
        ("expense_date","Date (YYYY-MM-DD)","text",True),("category","Category","text",True),
        ("description","Description","text",False),("amount","Amount","number",True),
        ("payment_mode","Payment Mode","text",False)]),
    "Payments": ("payments", [
        ("payment_date","Date (YYYY-MM-DD)","text",True),("party_name","Party Name","text",True),
        ("payment_type","Receipt / Payment","text",True),("reference","Reference No.","text",False),
        ("mode","Mode","text",False),("amount","Amount","number",True),("notes","Notes","text",False)]),
    "Attendance": ("attendance", [
        ("employee_name","Employee","text",True),("work_date","Date (YYYY-MM-DD)","text",True),
        ("status","Present / Absent / Leave","text",True),("remarks","Remarks","text",False)]),
    "Bank Accounts": ("bank_accounts", [
        ("bank_name","Bank Name","text",True),("account_name","Account Holder","text",False),
        ("account_number","Account Number","text",False),("ifsc","IFSC","text",False),
        ("opening_balance","Opening Balance","number",False)]),
}

class Database:
    def __init__(self):
        os.makedirs(DB_DIR, exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.init_db()

    def init_db(self):
        self.conn.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, full_name TEXT, role TEXT DEFAULT 'Admin',
            active INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        for title, (table, fields) in MODULES.items():
            cols = ["id INTEGER PRIMARY KEY AUTOINCREMENT"]
            for key, label, kind, required in fields:
                typ = "REAL" if kind == "number" else "TEXT"
                cols.append(f'"{key}" {typ}')
            cols.append("created_at TEXT DEFAULT CURRENT_TIMESTAMP")
            self.conn.execute(f'CREATE TABLE IF NOT EXISTS "{table}" ({", ".join(cols)})')
        self.conn.commit()
        row = self.conn.execute("SELECT id FROM users LIMIT 1").fetchone()
        if not row:
            self.create_user("admin", "admin123", "System Administrator", "Admin")

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def create_user(self, username, password, full_name, role="Staff"):
        self.conn.execute("INSERT INTO users(username,password_hash,full_name,role) VALUES(?,?,?,?)",
                          (username, self.hash_password(password), full_name, role))
        self.conn.commit()

    def authenticate(self, username, password):
        row = self.conn.execute("SELECT * FROM users WHERE username=? AND password_hash=? AND active=1",
                                (username.strip(), self.hash_password(password))).fetchone()
        return dict(row) if row else None

    def list_rows(self, table, search="", fields=None):
        if fields:
            where = " OR ".join([f'CAST("{f}" AS TEXT) LIKE ?' for f in fields])
            return self.conn.execute(f'SELECT * FROM "{table}" WHERE {where} ORDER BY id DESC',
                                     tuple([f"%{search}%"] * len(fields))).fetchall()
        return self.conn.execute(f'SELECT * FROM "{table}" ORDER BY id DESC').fetchall()

    def save_row(self, table, fields, values, row_id=None):
        if row_id:
            assignments = ", ".join([f'"{k}"=?' for k in fields])
            self.conn.execute(f'UPDATE "{table}" SET {assignments} WHERE id=?',
                              [values[k] for k in fields] + [row_id])
        else:
            keys = ", ".join([f'"{k}"' for k in fields])
            marks = ", ".join(["?"] * len(fields))
            self.conn.execute(f'INSERT INTO "{table}" ({keys}) VALUES ({marks})',
                              [values[k] for k in fields])
        self.conn.commit()

    def delete_row(self, table, row_id):
        self.conn.execute(f'DELETE FROM "{table}" WHERE id=?', (row_id,))
        self.conn.commit()

    def scalar(self, sql):
        return self.conn.execute(sql).fetchone()[0]

    def close(self):
        self.conn.close()
