@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "ECHONET_PYTHON=python"
if exist "..\.venv\Scripts\python.exe" (
    "..\.venv\Scripts\python.exe" -B -c "from streamlit import iframe; import networkx, pandas, scipy, defusedxml" >nul 2>&1
    if not errorlevel 1 set "ECHONET_PYTHON=..\.venv\Scripts\python.exe"
)
"%ECHONET_PYTHON%" -m streamlit run "..\app.py" --server.address 127.0.0.1 --browser.gatherUsageStats false
if errorlevel 1 (
    echo Check Python and install dependencies with python -m pip install -r requirements.txt
    pause
)
