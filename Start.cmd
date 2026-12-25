@echo off
cd /d "%~dp0"
setlocal
set "VENV=.venv\Scripts\python.exe"
if not exist "%VENV%" goto setup
if not exist "node_modules\@electric-sql\pglite-pgvector" goto setup
if not exist "public\app.js" goto setup
"%VENV%" app.py
if not errorlevel 1 exit /b 0
:setup
echo Run Setup.cmd to install or repair DocuMind.
pause
exit /b 1
