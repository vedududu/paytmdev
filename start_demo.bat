@echo off
REM BlindSpot - start the whole demo with one double-click.
REM Opens one app in the browser: 1 Counter (camera) / 2 Merchant / 3 Paytm view.
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo .venv not found. Run setup first - see README.md
    pause
    exit /b 1
)

title BlindSpot - keep this window open (close it to stop the demo)
echo Starting BlindSpot... the browser opens in a few seconds.
echo Keep this window open. Close it to stop everything.
.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
