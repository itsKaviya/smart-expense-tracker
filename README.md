# Smart Expense Tracker

A desktop expense management app built with Python, Tkinter and SQLite.

## Features
- Add, view, edit and delete expenses
- Categorize expenses and validate amounts/dates
- Monthly budget setting and overspending alerts
- Dashboard with all-time and current-month totals
- Category-wise analytics
- Search transactions and export them to CSV
- Local SQLite database; no internet connection required

## Requirements
- Python 3.10 or newer
- Tkinter (included with most standard Windows Python installations)

## Run from source (Windows)
1. Extract the project ZIP.
2. Open the extracted folder in VS Code or Command Prompt.
3. Run:

```bash
python --version
python main.py
```

The database `expenses.db` is created automatically in the project folder.

## Build a Windows EXE
Build the executable on Windows:

```bash
python -m pip install --upgrade pip
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name SmartExpenseTracker main.py
```

The executable will be created at:

`dist\SmartExpenseTracker.exe`

Keep `SmartExpenseTracker.exe` in a writable folder. The SQLite database is created beside the executable when the app starts from that folder.

## Project structure
- `main.py` - Tkinter user interface and application logic
- `database.py` - SQLite database operations
- `expenses.db` - created automatically on first run
