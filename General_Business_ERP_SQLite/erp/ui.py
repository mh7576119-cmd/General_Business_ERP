import csv
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QWidget, QMainWindow, QFrame, QStackedWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QFormLayout, QDoubleSpinBox,
    QFileDialog, QAbstractItemView, QComboBox, QScrollArea
)
from .database import MODULES

STYLE = """
* { font-family: 'Segoe UI'; }
QWidget { background:#f4f7fb; color:#1c2b42; font-size:13px; }
QFrame#sidebar { background:#142b4a; border:0; }
QLabel#brand { color:white; font-size:20px; font-weight:800; padding:16px 12px; }
QLabel#sidehint { color:#9eb2ce; padding:0 14px 12px; font-size:11px; }
QPushButton#nav { background:transparent; color:#d7e3f3; text-align:left; padding:12px 16px; border:0; border-radius:8px; margin:2px 8px; font-weight:600; }
QPushButton#nav:hover { background:#23466f; color:white; }
QPushButton#nav[active="true"] { background:#2d65a2; color:white; }
QLabel#pageTitle { font-size:23px; font-weight:800; color:#18365c; }
QLabel#muted { color:#75869c; }
QFrame#panel, QFrame#kpi { background:white; border:1px solid #e3eaf2; border-radius:12px; }
QLabel#kpiValue { color:#173b70; font-size:25px; font-weight:800; }
QLabel#kpiLabel { color:#71839a; font-size:12px; font-weight:600; }
QLineEdit, QComboBox, QDoubleSpinBox { background:white; border:1px solid #d7e0eb; border-radius:7px; padding:9px; min-height:20px; }
QLineEdit:focus, QComboBox:focus { border:1px solid #3479bd; }
QPushButton { background:#2364a5; color:white; border:0; border-radius:7px; padding:9px 15px; font-weight:600; }
QPushButton:hover { background:#174d86; }
QPushButton#secondary { background:#eaf1f8; color:#24486e; }
QPushButton#danger { background:#c94b52; }
QTableWidget { background:white; border:1px solid #e2e9f1; border-radius:9px; gridline-color:#edf1f5; selection-background-color:#e4f0fc; selection-color:#18365c; }
QHeaderView::section { background:#edf3f9; color:#35516f; padding:10px; border:0; font-weight:700; }
QTableWidget::item { padding:6px; }
"""

class LoginWindow(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.username = ""
        self.setWindowTitle("Nexus Business ERP | Secure Login")
        self.setFixedSize(430, 390)
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36,30,36,28)
        layout.setSpacing(13)
        logo = QLabel("NEXUS")
        logo.setStyleSheet("font-size:27px;font-weight:900;color:#1e5c98;")
        sub = QLabel("BUSINESS ERP  •  WORKSPACE LOGIN")
        sub.setObjectName("muted")
        title = QLabel("Welcome back")
        title.setStyleSheet("font-size:22px;font-weight:800;margin-top:14px;")
        self.user = QLineEdit()
        self.user.setPlaceholderText("Username")
        self.user.setText("admin")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setText("admin123")
        btn = QPushButton("Sign in to ERP")
        btn.clicked.connect(self.login)
        hint = QLabel("First login: admin  /  admin123  •  Change this password after setup")
        hint.setWordWrap(True)
        hint.setStyleSheet("color:#8291a4;font-size:11px;")
        layout.addWidget(logo)
        layout.addWidget(sub)
        layout.addWidget(title)
        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.user)
        layout.addWidget(QLabel("Password"))
        layout.addWidget(self.password)
        layout.addSpacing(5)
        layout.addWidget(btn)
        layout.addWidget(hint)

    def login(self):
        record = self.db.authenticate(self.user.text(), self.password.text())
        if not record:
            QMessageBox.warning(self, "Login failed", "Username or password is incorrect, or user is inactive.")
            return
        self.username = record["username"]
        self.accept()

class Kpi(QFrame):
    def __init__(self, label, value, accent):
        super().__init__()
        self.setObjectName("kpi")
        self.setMinimumHeight(105)
        l = QVBoxLayout(self)
        l.setContentsMargins(17,13,17,13)
        cap = QLabel(label); cap.setObjectName("kpiLabel")
        val = QLabel(value); val.setObjectName("kpiValue")
        val.setStyleSheet(f"color:{accent};font-size:24px;font-weight:800;")
        l.addWidget(cap); l.addWidget(val)

class MainWindow(QMainWindow):
    def __init__(self, db, username):
        super().__init__()
        self.db, self.username = db, username
        self.setWindowTitle("Nexus Business ERP")
        self.resize(1420, 880)
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(STYLE)
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central); root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        side = QFrame(); side.setObjectName("sidebar"); side.setFixedWidth(235)
        sl = QVBoxLayout(side); sl.setContentsMargins(0,12,0,14); sl.setSpacing(3)
        brand = QLabel("NEXUS ERP"); brand.setObjectName("brand")
        hint = QLabel("BUSINESS MANAGEMENT"); hint.setObjectName("sidehint")
        sl.addWidget(brand); sl.addWidget(hint)
        self.stack = QStackedWidget()
        self.pages = {}
        nav_items = ["Dashboard"] + list(MODULES.keys())
        for name in nav_items:
            b = QPushButton(("▦  " if name=="Dashboard" else "•  ") + name)
            b.setObjectName("nav")
            b.setProperty("active", name=="Dashboard")
            b.clicked.connect(lambda checked=False, n=name: self.open_page(n))
            sl.addWidget(b)
        sl.addStretch()
        user = QLabel(f"  Signed in as  {username}")
        user.setStyleSheet("color:#c6d5e7;padding:12px;font-size:11px;")
        sl.addWidget(user)
        logout = QPushButton("↪  Logout"); logout.setObjectName("nav")
        logout.clicked.connect(self.close)
        sl.addWidget(logout)
        root.addWidget(side); root.addWidget(self.stack,1)
        self.open_page("Dashboard")

    def header(self, title, subtitle):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(0,0,0,12)
        t = QLabel(title); t.setObjectName("pageTitle")
        s = QLabel(subtitle); s.setObjectName("muted")
        l.addWidget(t); l.addWidget(s)
        return w

    def open_page(self, name):
        if name == "Dashboard":
            page = self.dashboard()
        else:
            page = CrudPage(self.db, name)
        self.stack.addWidget(page)
        self.stack.setCurrentWidget(page)

    def dashboard(self):
        page = QWidget(); layout = QVBoxLayout(page); layout.setContentsMargins(28,24,28,24); layout.setSpacing(16)
        layout.addWidget(self.header("Business Overview", "A live snapshot of your business operations"))
        row = QHBoxLayout(); row.setSpacing(12)
        metrics = [
            ("Customers", self.db.scalar("SELECT COUNT(*) FROM customers"), "#2364a5"),
            ("Suppliers", self.db.scalar("SELECT COUNT(*) FROM suppliers"), "#14856c"),
            ("Products", self.db.scalar("SELECT COUNT(*) FROM products"), "#8757b5"),
            ("Employees", self.db.scalar("SELECT COUNT(*) FROM employees"), "#d27b2c"),
        ]
        for label, value, color in metrics: row.addWidget(Kpi(label, str(value), color))
        layout.addLayout(row)
        row2 = QHBoxLayout(); row2.setSpacing(12)
        total_sales = self.db.scalar("SELECT COALESCE(SUM(total),0) FROM sales")
        total_purchase = self.db.scalar("SELECT COALESCE(SUM(total),0) FROM purchases")
        total_exp = self.db.scalar("SELECT COALESCE(SUM(amount),0) FROM expenses")
        for label, value, color in [("Sales Invoices",total_sales,"#2364a5"),("Purchase Bills",total_purchase,"#14856c"),("Recorded Expenses",total_exp,"#c94b52")]:
            row2.addWidget(Kpi(label, f"₹ {value:,.2f}", color))
        layout.addLayout(row2)
        panel = QFrame(); panel.setObjectName("panel")
        pl = QVBoxLayout(panel); pl.setContentsMargins(20,18,20,18)
        title = QLabel("Getting started"); title.setStyleSheet("font-size:17px;font-weight:800;color:#18365c;")
        body = QLabel("Use the left navigation to manage your customers, suppliers, products, employees, sales, purchases, expenses, payments, attendance and bank accounts. Each register supports Add, Edit, Delete, Search and CSV export.")
        body.setWordWrap(True); body.setStyleSheet("color:#63768d;line-height:1.5;")
        pl.addWidget(title); pl.addWidget(body)
        layout.addWidget(panel); layout.addStretch()
        return page

class CrudPage(QWidget):
    def __init__(self, db, module):
        super().__init__()
        self.db, self.module = db, module
        self.table_name, self.fields = MODULES[module]
        self.selected_id = None
        layout = QVBoxLayout(self); layout.setContentsMargins(28,24,28,24); layout.setSpacing(14)
        title = QLabel(module); title.setObjectName("pageTitle")
        subtitle = QLabel("Manage records • Add, edit, delete, search and export")
        subtitle.setObjectName("muted")
        layout.addWidget(title); layout.addWidget(subtitle)
        toolbar = QHBoxLayout()
        self.search = QLineEdit(); self.search.setPlaceholderText("Search records...")
        self.search.textChanged.connect(self.refresh)
        toolbar.addWidget(self.search,1)
        add = QPushButton("+ Add New"); add.clicked.connect(self.add_record)
        edit = QPushButton("Edit"); edit.setObjectName("secondary"); edit.clicked.connect(self.edit_record)
        delete = QPushButton("Delete"); delete.setObjectName("danger"); delete.clicked.connect(self.delete_record)
        export = QPushButton("Export CSV"); export.setObjectName("secondary"); export.clicked.connect(self.export_csv)
        for b in [add,edit,delete,export]: toolbar.addWidget(b)
        layout.addLayout(toolbar)
        self.grid = QTableWidget()
        self.grid.setColumnCount(len(self.fields)+1)
        self.grid.setHorizontalHeaderLabels(["ID"]+[f[1] for f in self.fields])
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.grid.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.grid.setSelectionMode(QAbstractItemView.SingleSelection)
        self.grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.grid.verticalHeader().setVisible(False)
        self.grid.doubleClicked.connect(self.edit_record)
        layout.addWidget(self.grid,1)
        self.status = QLabel("")
        self.status.setObjectName("muted")
        layout.addWidget(self.status)
        self.refresh()

    def refresh(self):
        rows = self.db.list_rows(self.table_name, self.search.text(), [f[0] for f in self.fields])
        self.grid.setRowCount(len(rows))
        for r, row in enumerate(rows):
            values = [row["id"]] + [row[f[0]] for f in self.fields]
            for c, value in enumerate(values):
                item = QTableWidgetItem("" if value is None else str(value))
                if c == 0:
                    item.setForeground(QColor("#7b8ca1"))
                self.grid.setItem(r,c,item)
        self.status.setText(f"{len(rows)} record(s)")

    def current_id(self):
        row = self.grid.currentRow()
        if row < 0: return None
        return int(self.grid.item(row,0).text())

    def add_record(self):
        self.record_dialog()

    def edit_record(self):
        rid = self.current_id()
        if rid is None:
            QMessageBox.information(self,"Select record","Please select a record to edit.")
            return
        data = self.db.conn.execute(f'SELECT * FROM "{self.table_name}" WHERE id=?',(rid,)).fetchone()
        self.record_dialog(rid, data)

    def delete_record(self):
        rid = self.current_id()
        if rid is None:
            QMessageBox.information(self,"Select record","Please select a record to delete.")
            return
        if QMessageBox.question(self,"Confirm delete","Delete selected record? This cannot be undone.") == QMessageBox.Yes:
            self.db.delete_row(self.table_name,rid); self.refresh()

    def record_dialog(self, rid=None, data=None):
        dlg = QDialog(self); dlg.setWindowTitle(("Edit " if rid else "Add ")+self.module); dlg.setMinimumWidth(470); dlg.setStyleSheet(STYLE)
        outer = QVBoxLayout(dlg); outer.setContentsMargins(22,20,22,20)
        heading = QLabel(("Update " if rid else "Create ")+self.module+" record")
        heading.setStyleSheet("font-size:18px;font-weight:800;color:#18365c;")
        outer.addWidget(heading)
        form = QFormLayout(); form.setSpacing(10)
        inputs = {}
        for key,label,kind,required in self.fields:
            if kind == "number":
                widget = QDoubleSpinBox(); widget.setRange(-999999999,999999999); widget.setDecimals(2); widget.setValue(float(data[key] or 0) if data else 0)
            else:
                widget = QLineEdit(str(data[key] or "") if data else "")
                widget.setPlaceholderText(label + (" *" if required else ""))
            inputs[key] = widget
            form.addRow(label+(" *" if required else ""),widget)
        outer.addLayout(form)
        actions = QHBoxLayout()
        cancel = QPushButton("Cancel"); cancel.setObjectName("secondary"); cancel.clicked.connect(dlg.reject)
        save = QPushButton("Save Record")
        actions.addStretch(); actions.addWidget(cancel); actions.addWidget(save)
        outer.addLayout(actions)
        def commit():
            vals = {}
            for key,label,kind,required in self.fields:
                widget = inputs[key]
                value = widget.value() if kind=="number" else widget.text().strip()
                if required and (value == "" or value is None):
                    QMessageBox.warning(dlg,"Required field",f"{label} is required."); return
                vals[key] = value
            try:
                self.db.save_row(self.table_name,[f[0] for f in self.fields],vals,rid)
                dlg.accept(); self.refresh()
            except Exception as e:
                QMessageBox.critical(dlg,"Save failed",str(e))
        save.clicked.connect(commit)
        dlg.exec()

    def export_csv(self):
        path,_ = QFileDialog.getSaveFileName(self,"Export register",f"{self.table_name}.csv","CSV Files (*.csv)")
        if not path: return
        rows = self.db.list_rows(self.table_name,self.search.text(),[f[0] for f in self.fields])
        with open(path,"w",newline="",encoding="utf-8-sig") as fp:
            writer=csv.writer(fp)
            writer.writerow(["ID"]+[f[1] for f in self.fields])
            for row in rows: writer.writerow([row["id"]]+[row[f[0]] for f in self.fields])
        QMessageBox.information(self,"Export complete",f"Exported {len(rows)} records.")
