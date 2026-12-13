@echo off
rem reset_database.bat - double-click to create (or reset) the database with the demo data.
cd /d "%~dp0"
set PY=py
where py >nul 2>nul || set PY=python
%PY% -m pip install -q -r requirements.txt
%PY% setup_db.py
pause
