@echo off
REM Run Vehicle Plate Recognition System (Windows Command Prompt)

echo.
echo ========================================
echo  Vehicle Plate Recognition System
echo ========================================
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

echo.
echo Starting server...
echo.
echo Web Interface: http://localhost:8000
echo API Docs:      http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Navigate to backend and start server
cd backend
python main.py

pause
