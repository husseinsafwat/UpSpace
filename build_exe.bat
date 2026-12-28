@echo off
REM Optional: builds dist\UpSpace\UpSpace.exe so the accountant's PC doesn't need Python.
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py
%PY% -m pip install -q -r requirements.txt pyinstaller
%PY% -m PyInstaller --noconfirm --windowed --name UpSpace --icon assets/upspace.ico --add-data "assets;assets" main.py
echo.
echo Done. Open dist\UpSpace\UpSpace.exe  (the database upspace.db is created next to it).
pause
