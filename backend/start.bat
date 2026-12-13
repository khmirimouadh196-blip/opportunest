@echo off
rem start.bat - double-click to install the Python libraries and start OpportuNest (Windows).
cd /d "%~dp0"
set PY=py
where py >nul 2>nul || set PY=python
%PY% --version >nul 2>nul || (
  echo Python is not installed. Install it from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH" during the install.
  pause
  exit /b 1
)
echo Installing the Python libraries (Flask, PyMySQL)...
%PY% -m pip install -q -r requirements.txt
echo.
echo Make sure MySQL is started (green) in the XAMPP Control Panel.
echo OpportuNest opens at http://localhost:3000 - close this window to stop the server.
start "" cmd /c "timeout /t 3 >nul & start http://localhost:3000"
%PY% app.py
pause
