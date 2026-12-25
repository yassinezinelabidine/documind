@echo off
setlocal
cd /d "%~dp0"
set "VENV=.venv\Scripts\python.exe"
where node >nul 2>&1 || goto failed
where npm.cmd >nul 2>&1 || goto failed
if not exist "%VENV%" (
 py -3.12 -m venv .venv || python -m venv .venv || goto failed
)
"%VENV%" -m pip --version >nul 2>&1 || "%VENV%" -m ensurepip --upgrade || goto failed
"%VENV%" -m pip install -r requirements.txt || goto failed
call npm.cmd ci || goto failed
call npm.cmd run build || goto failed
call setup_embeddings.cmd || goto failed
call setup_database.cmd || goto failed
echo Ready. Run setup_ollama.cmd for Ask AI, then Start.cmd.
exit /b 0

:failed
echo Setup failed. Check Python 3.12, Node.js with npm, and the error above.
pause
exit /b 1
