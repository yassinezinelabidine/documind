@echo off
cd /d "%~dp0"
call npm.cmd install --save-exact @electric-sql/pglite @electric-sql/pglite-pgvector --no-audit --no-fund
if errorlevel 1 exit /b 1
node database.mjs check
