@echo off
REM Starts the dashboard. Uses "python -m" so it works even when the
REM Python Scripts folder is not on PATH.
cd /d "%~dp0"
python -m streamlit run app.py
pause
