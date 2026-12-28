@echo off
setlocal
cd /d "%~dp0"
set "KOOTU_DEMO_PROVIDERS=true"
title Kootu local demo - keep this window open
echo Starting Kootu. Keep this window open while using the demo.
"backend\.venv\Scripts\python.exe" "scripts\demo.py" --built --open
if errorlevel 1 pause
