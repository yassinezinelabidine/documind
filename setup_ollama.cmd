@echo off
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Programs\Ollama;%PATH%"
where ollama.exe >nul 2>&1
if errorlevel 1 (
 echo Install and open Ollama from https://ollama.com/download/windows then run this again.
 exit /b 1
)
set "OLLAMA_HOST=127.0.0.1:11434"
ollama pull qwen2.5:3b
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -c "from rag import generate; r=generate('What is the code?', [dict(content='The code is SKY42.',name='demo.pdf',page=1)]); print(r); assert r['answer'] and 'SKY42' in r['answer']; print('PASS: local answer and quote verified.')"
