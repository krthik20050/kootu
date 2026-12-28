@echo off
setlocal
cd /d "%~dp0"
title Kootu - signed-in pilot
echo Starting Kootu with Clerk. Leave this window open.
"backend\.venv\Scripts\python.exe" "scripts\demo.py" --connected --open
if errorlevel 1 pause
