@echo off
echo ============================================
echo  Study Material Generator - Starting...
echo ============================================
echo.

REM Check if we're in the right directory
if not exist "app\main.py" (
    echo ERROR: Cannot find app\main.py
    echo Please run this script from d:\BFS_Session\
    pause
    exit /b 1
)

REM Try to find and activate virtual environment
if exist "app\.venv\Scripts\activate.bat" (
    echo Found venv in app folder
    call app\.venv\Scripts\activate.bat
) else if exist ".venv\Scripts\activate.bat" (
    echo Found venv in root folder
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    echo Found venv in root folder
    call venv\Scripts\activate.bat
) else (
    echo WARNING: Virtual environment not found!
    echo Please create one: python -m venv .venv
    pause
    exit /b 1
)

echo.
echo Virtual environment activated
echo.

REM Check if .env exists
if not exist ".env" (
    if not exist "app\.env" (
        echo WARNING: .env file not found!
        echo Please copy .env.example to .env and configure it
        pause
        exit /b 1
    )
)

REM Create logs directory if it doesn't exist
if not exist "logs" (
    echo Creating logs directory...
    mkdir logs
)

echo Starting server...
echo.
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.
python -m app.main

pause
