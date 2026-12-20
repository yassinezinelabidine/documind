@echo off
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
 echo Python 3.12 is required.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" python -m venv .venv
set "VENV=.venv\Scripts\python.exe"
if not exist "%VENV%" exit /b 1
"%VENV%" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
if not exist "node_modules\@electric-sql\pglite" call npm.cmd ci
if errorlevel 1 exit /b 1
call npm.cmd run build
if errorlevel 1 exit /b 1
"%VENV%" app.py
if errorlevel 1 pause
