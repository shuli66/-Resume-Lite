@echo off
title Resume Design Backend

if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Failed. Make sure Python 3.10+ is installed.
        pause
        exit /b 1
    )
)

call venv\Scripts\activate.bat

python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo pip install failed.
        pause
        exit /b 1
    )
)

python -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); p.stop()" 2>nul
if errorlevel 1 (
    echo Installing Playwright Chromium...
    playwright install chromium
)

echo.
echo Backend running at http://localhost:3399
echo Press Ctrl+C to stop.
echo.

uvicorn main:app --reload --port 3399 --host 0.0.0.0
pause
