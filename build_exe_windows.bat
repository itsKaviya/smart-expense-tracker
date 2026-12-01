@echo off
python -m pip install --upgrade pip
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name SmartExpenseTracker main.py
echo.
echo EXE created in the dist folder.
pause
