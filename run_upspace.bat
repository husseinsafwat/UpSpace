@echo off
cd /d "%~dp0"
REM Use the "py" launcher when it exists; plain "python" can open the Microsoft Store on Windows.
where py >nul 2>nul
if %errorlevel%==0 (
    py -m pip install -q -r requirements.txt
    start "" pyw main.py
) else (
    python -m pip install -q -r requirements.txt
    start "" pythonw main.py
)
