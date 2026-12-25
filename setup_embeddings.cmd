@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run Setup.cmd first.
 exit /b 1
)
".venv\Scripts\python.exe" check_embeddings.py
