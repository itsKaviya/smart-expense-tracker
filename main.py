import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime
import csv
from database import Database

BG = "#F3F5F9"
NAV = "#20243A"
ACCENT = "#6258D9"
TEXT = "#20243A"
MUTED = "#687086"
WHITE = "#FFFFFF"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Expense Tracker")
        self.root.geometry("1120x720")
        self.root.minsize(940, 620)
        self.root.configure(bg=BG)
        self.db = Database()
        self.selected_id = None
        self._style()
        self._build_shell()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10),
                        background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#E8EAF2", foreground=TEXT, relief="flat")
        style.map("Treeview", background=[("selected", "#DCD9FF")],
                  foreground=[("selected", TEXT)])
        style.configure("TCombobox", padding=6)

    def _build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=NAV, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="SMART\nEXPENSE", bg=NAV, fg="white",
                 font=("Segoe UI", 19, "bold"), justify="left").pack(anchor="w", padx=24, pady=(30, 34))
        nav_items = [
            ("Dashboard", self.show_dashboard),
            ("Add Expense", self.show_add),
            ("Transactions", self.show_transactions),
            ("Budget", self.show_budget),
            ("Analytics", self.show_analytics),
        ]
        for label, command in nav_items:
            tk.Button(self.sidebar, text=label, command=command, anchor="w",
                      bg="#303650", fg="white", activebackground=ACCENT,
                      activeforeground="white", relief="flat", bd=0,
                      font=("Segoe UI", 11), padx=18, pady=13,
                      cursor="hand2").pack(fill="x", padx=14, pady=5)
        tk.Label(self.sidebar, text="Personal finance, made simple",
                 bg=NAV, fg="#AEB4C9", font=("Segoe UI", 8)).pack(side="bottom", pady=18)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=28, pady=24)

    def clear(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle=""):
        tk.Label(self.content, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(self.content, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 18))
        else:
            tk.Frame(self.content, bg=BG, height=18).pack()

    def card(self, parent, title, value, color=TEXT):
        frame = tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground="#E4E7EF")
        tk.Label(frame, text=title, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", padx=17, pady=(15, 5))
        tk.Label(frame, text=value, bg=WHITE, fg=color,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=17, pady=(0, 15))
        return frame

    def show_dashboard(self):
        self.clear()
        self.heading("Dashboard", "Your spending at a glance")
        total, month_total, count = self.db.summary()
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x")
        for title, value, color in [
            ("ALL-TIME SPENDING", f"₹{total:,.2f}", TEXT),
            ("THIS MONTH", f"₹{month_total:,.2f}", ACCENT),
            ("TRANSACTIONS", str(count), "#18845B")
        ]:
            c = self.card(cards, title, value, color)
            c.pack(side="left", fill="x", expand=True, padx=(0, 12))
        budget = self.db.get_budget(datetime.now().strftime("%Y-%m"))
        spent = month_total
        remaining = max(budget - spent, 0)
        panel = tk.Frame(self.content, bg=WHITE, highlightthickness=1, highlightbackground="#E4E7EF")
        panel.pack(fill="x", pady=22)
        tk.Label(panel, text="Monthly budget overview", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
        tk.Label(panel, text=f"Budget: ₹{budget:,.2f}     Spent: ₹{spent:,.2f}     Remaining: ₹{remaining:,.2f}",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(0, 12))
        bar = ttk.Progressbar(panel, maximum=max(budget, 1), value=min(spent, max(budget, 1)))
        bar.pack(fill="x", padx=18, pady=(0, 18))
        if budget > 0 and spent > budget:
            tk.Label(panel, text="You've exceeded your monthly budget.", bg=WHITE,
                     fg="#C0392B", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(0, 12))
        tk.Label(self.content, text="Recent transactions", bg=BG, fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 9))
        self.make_table(self.content, self.db.list_expenses(limit=6), height=6)

    def make_table(self, parent, rows, height=12):
        cols = ("id", "date", "category", "description", "amount")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=height)
        labels = {"id":"ID", "date":"Date", "category":"Category",
                  "description":"Description", "amount":"Amount (₹)"}
        widths = {"id":55, "date":110, "category":130, "description":350, "amount":130}
        for col in cols:
            tree.heading(col, text=labels[col])
            tree.column(col, width=widths[col], anchor="w" if col in ("category","description") else "center")
        for row in rows:
            tree.insert("", "end", values=(row["id"], row["date"], row["category"],
                                           row["description"], f'{row["amount"]:,.2f}'))
        tree.pack(fill="both", expand=True)
        return tree

    def show_add(self, existing=None):
        self.clear()
        editing = existing is not None
        self.heading("Edit Expense" if editing else "Add Expense",
                     "Enter the transaction details below")
        form = tk.Frame(self.content, bg=WHITE, padx=24, pady=22,
                        highlightthickness=1, highlightbackground="#E4E7EF")
        form.pack(anchor="nw", fill="x")
        self.vars = {
            "amount": tk.StringVar(value=str(existing["amount"]) if editing else ""),
            "category": tk.StringVar(value=existing["category"] if editing else "Food"),
            "date": tk.StringVar(value=existing["date"] if editing else date.today().isoformat()),
            "description": tk.StringVar(value=existing["description"] if editing else ""),
        }
        fields = [
            ("Amount (₹)", "amount"),
            ("Category", "category"),
            ("Date (YYYY-MM-DD)", "date"),
            ("Description", "description"),
        ]
        for i, (label, key) in enumerate(fields):
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=10)
            if key == "category":
                widget = ttk.Combobox(form, textvariable=self.vars[key],
                    values=["Food", "Travel", "Shopping", "Bills", "Health", "Education",
                            "Entertainment", "Groceries", "Other"], state="readonly", width=37)
            else:
                widget = ttk.Entry(form, textvariable=self.vars[key], width=40)
            widget.grid(row=i, column=1, sticky="w", padx=(24, 0), pady=10, ipady=6)
        actions = tk.Frame(form, bg=WHITE)
        actions.grid(row=4, column=1, sticky="w", padx=(24, 0), pady=(18, 4))
        tk.Button(actions, text="Update Expense" if editing else "Save Expense",
                  command=lambda: self.save_expense(existing["id"] if editing else None),
                  bg=ACCENT, fg="white", activebackground="#5147C5",
                  relief="flat", padx=18, pady=10, font=("Segoe UI", 10, "bold"),
                  cursor="hand2").pack(side="left")
        tk.Button(actions, text="Clear", command=lambda: [v.set("") for k,v in self.vars.items() if k != "category"],
                  bg="#E8EAF2", fg=TEXT, relief="flat", padx=18, pady=10,
                  font=("Segoe UI", 10), cursor="hand2").pack(side="left", padx=10)

    def save_expense(self, expense_id=None):
        try:
            amount = float(self.vars["amount"].get().strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid amount", "Enter an amount greater than zero.")
            return
        try:
            parsed = datetime.strptime(self.vars["date"].get().strip(), "%Y-%m-%d")
            expense_date = parsed.date().isoformat()
        except ValueError:
            messagebox.showerror("Invalid date", "Enter the date in YYYY-MM-DD format.")
            return
        category = self.vars["category"].get().strip()
        description = self.vars["description"].get().strip()
        if not category:
            messagebox.showerror("Missing category", "Please select a category.")
            return
        if expense_id:
            self.db.update_expense(expense_id, amount, category, expense_date, description)
            messagebox.showinfo("Updated", "Expense updated successfully.")
        else:
            self.db.add_expense(amount, category, expense_date, description)
            messagebox.showinfo("Saved", "Expense saved successfully.")
        self.show_dashboard()

    def show_transactions(self):
        self.clear()
        self.heading("Transactions", "Search, edit, delete and export your expenses")
        tools = tk.Frame(self.content, bg=BG)
        tools.pack(fill="x", pady=(0, 12))
        search_var = tk.StringVar()
        tk.Entry(tools, textvariable=search_var, width=30, font=("Segoe UI", 10)).pack(side="left", ipady=7)
        tree = self.make_table(self.content, self.db.list_expenses(), height=15)
        def refresh():
            for item in tree.get_children():
                tree.delete(item)
            term = search_var.get().lower()
            rows = self.db.list_expenses()
            for r in rows:
                if term in " ".join([r["category"], r["description"], r["date"]]).lower():
                    tree.insert("", "end", values=(r["id"], r["date"], r["category"],
                                                   r["description"], f'{r["amount"]:,.2f}'))
        tk.Button(tools, text="Search", command=refresh, bg=ACCENT, fg="white",
                  relief="flat", padx=15, pady=8).pack(side="left", padx=8)
        tk.Button(tools, text="Show All", command=lambda: [search_var.set(""), refresh()],
                  bg="#E8EAF2", fg=TEXT, relief="flat", padx=15, pady=8).pack(side="left")
        actions = tk.Frame(self.content, bg=BG)
        actions.pack(anchor="w", pady=12)
        def selected():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Select transaction", "Select a transaction first.")
                return None
            return int(tree.item(sel[0], "values")[0])
        def edit():
            eid = selected()
            if eid is not None:
                row = self.db.get_expense(eid)
                self.show_add(row)
        def delete():
            eid = selected()
            if eid is not None and messagebox.askyesno("Confirm delete", "Delete this expense permanently?"):
                self.db.delete_expense(eid)
                self.show_transactions()
        tk.Button(actions, text="Edit selected", command=edit, bg="#E8EAF2",
                  fg=TEXT, relief="flat", padx=14, pady=9).pack(side="left", padx=(0,8))
        tk.Button(actions, text="Delete selected", command=delete, bg="#FCE8E8",
                  fg="#A12626", relief="flat", padx=14, pady=9).pack(side="left", padx=8)
        tk.Button(actions, text="Export CSV", command=self.export_csv, bg="#E3F4EB",
                  fg="#176B45", relief="flat", padx=14, pady=9).pack(side="left", padx=8)

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")], initialfile="expenses.csv")
        if not path:
            return
        rows = self.db.list_expenses()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Date", "Category", "Description", "Amount"])
            for r in rows:
                writer.writerow([r["id"], r["date"], r["category"], r["description"], r["amount"]])
        messagebox.showinfo("Export complete", f"Expenses exported to:\n{path}")

    def show_budget(self):
        self.clear()
        self.heading("Monthly Budget", "Set a spending limit for the current month")
        month = datetime.now().strftime("%Y-%m")
        current = self.db.get_budget(month)
        spent = self.db.month_total(month)
        panel = tk.Frame(self.content, bg=WHITE, padx=24, pady=22,
                         highlightthickness=1, highlightbackground="#E4E7EF")
        panel.pack(anchor="nw", fill="x")
        tk.Label(panel, text=f"Month: {month}", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(panel, text=f"Spent so far: ₹{spent:,.2f}", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=12)
        budget_var = tk.StringVar(value=str(current) if current else "")
        tk.Label(panel, text="Monthly budget (₹)", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Entry(panel, textvariable=budget_var, width=28).pack(anchor="w", pady=8, ipady=6)
        def save():
            try:
                value = float(budget_var.get())
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid budget", "Enter a budget greater than zero.")
                return
            self.db.set_budget(month, value)
            messagebox.showinfo("Budget saved", "Your monthly budget has been saved.")
            self.show_budget()
        tk.Button(panel, text="Save Budget", command=save, bg=ACCENT, fg="white",
                  relief="flat", padx=18, pady=10).pack(anchor="w", pady=8)
        if current and spent > current:
            tk.Label(panel, text=f"Alert: You are ₹{spent-current:,.2f} over budget.",
                     bg=WHITE, fg="#C0392B", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=8)
        elif current:
            tk.Label(panel, text=f"Remaining: ₹{current-spent:,.2f}",
                     bg=WHITE, fg="#18845B", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=8)

    def show_analytics(self):
        self.clear()
        self.heading("Analytics", "Category-wise spending for the current month")
        month = datetime.now().strftime("%Y-%m")
        data = self.db.category_totals(month)
        total = sum(data.values())
        panel = tk.Frame(self.content, bg=WHITE, padx=20, pady=18,
                         highlightthickness=1, highlightbackground="#E4E7EF")
        panel.pack(fill="both", expand=True)
        tk.Label(panel, text=f"Total this month: ₹{total:,.2f}", bg=WHITE,
                 fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w")
        if not data:
            tk.Label(panel, text="No expenses recorded this month yet.",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w", pady=25)
            return
        canvas = tk.Canvas(panel, bg=WHITE, height=300, highlightthickness=0)
        canvas.pack(fill="x", pady=15)
        colors = ["#6258D9", "#1C9A78", "#E7A23B", "#D65D73", "#4386C6",
                  "#9A6BC7", "#69A6A0", "#A0A4B2", "#C17C45"]
        max_val = max(data.values())
        y = 12
        for i, (category, amount) in enumerate(sorted(data.items(), key=lambda x: x[1], reverse=True)):
            canvas.create_text(8, y+10, text=category, anchor="w", fill=TEXT,
                               font=("Segoe UI", 10, "bold"))
            x0, x1 = 145, 145 + (amount / max_val) * 430
            canvas.create_rectangle(x0, y, x1, y+22, fill=colors[i % len(colors)], outline="")
            canvas.create_text(min(x1+8, 650), y+11, text=f"₹{amount:,.2f}",
                               anchor="w", fill=MUTED, font=("Segoe UI", 9))
            y += 38
        tk.Label(panel, text="Category totals", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(8,4))
        for category, amount in sorted(data.items(), key=lambda x: x[1], reverse=True):
            pct = amount / total * 100 if total else 0
            tk.Label(panel, text=f"{category}: ₹{amount:,.2f}  ({pct:.1f}%)",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
