import sqlite3
import sys
from pathlib import Path
from datetime import datetime

# When running as a PyInstaller EXE, store the database beside the EXE.
# When running from source, store it beside this Python file.
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
DB_PATH = APP_DIR / "expenses.db"

class Database:
    def __init__(self, path=DB_PATH):
        self.path = str(path)
        self.create_tables()

    def connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con

    def create_tables(self):
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL CHECK(amount > 0),
                    category TEXT NOT NULL,
                    date TEXT NOT NULL,
                    description TEXT DEFAULT ''
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT PRIMARY KEY,
                    amount REAL NOT NULL CHECK(amount > 0)
                )
            """)

    def add_expense(self, amount, category, expense_date, description):
        with self.connect() as con:
            con.execute("INSERT INTO expenses(amount,category,date,description) VALUES(?,?,?,?)",
                        (amount, category, expense_date, description))

    def update_expense(self, eid, amount, category, expense_date, description):
        with self.connect() as con:
            con.execute("UPDATE expenses SET amount=?, category=?, date=?, description=? WHERE id=?",
                        (amount, category, expense_date, description, eid))

    def delete_expense(self, eid):
        with self.connect() as con:
            con.execute("DELETE FROM expenses WHERE id=?", (eid,))

    def get_expense(self, eid):
        with self.connect() as con:
            row = con.execute("SELECT * FROM expenses WHERE id=?", (eid,)).fetchone()
            return dict(row) if row else None

    def list_expenses(self, limit=None):
        sql = "SELECT * FROM expenses ORDER BY date DESC, id DESC"
        if limit:
            sql += " LIMIT ?"
            params = (limit,)
        else:
            params = ()
        with self.connect() as con:
            return [dict(r) for r in con.execute(sql, params).fetchall()]

    def month_total(self, month):
        with self.connect() as con:
            row = con.execute("SELECT COALESCE(SUM(amount),0) total FROM expenses WHERE substr(date,1,7)=?",
                              (month,)).fetchone()
            return float(row["total"])

    def summary(self):
        with self.connect() as con:
            total = con.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
            count = con.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        month = datetime.now().strftime("%Y-%m")
        return float(total), self.month_total(month), int(count)

    def get_budget(self, month):
        with self.connect() as con:
            row = con.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
            return float(row["amount"]) if row else 0.0

    def set_budget(self, month, amount):
        with self.connect() as con:
            con.execute("INSERT INTO budgets(month,amount) VALUES(?,?) "
                        "ON CONFLICT(month) DO UPDATE SET amount=excluded.amount",
                        (month, amount))

    def category_totals(self, month):
        with self.connect() as con:
            rows = con.execute(
                "SELECT category, SUM(amount) total FROM expenses "
                "WHERE substr(date,1,7)=? GROUP BY category ORDER BY total DESC",
                (month,)).fetchall()
            return {r["category"]: float(r["total"]) for r in rows}
