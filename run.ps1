# Run Vehicle Plate Recognition System
# This script starts the FastAPI server

Write-Host "Starting Vehicle Number Plate Recognition System..." -ForegroundColor Green
Write-Host ""

# Check if virtual environment is activated
if ($env:VIRTUAL_ENV) {
    Write-Host "Virtual environment is active" -ForegroundColor Green
} else {
    Write-Host "Virtual environment is not active" -ForegroundColor Yellow
    Write-Host "Attempting to activate..." -ForegroundColor Yellow
    
    if (Test-Path ".\venv\Scripts\Activate.ps1") {
        & ".\venv\Scripts\Activate.ps1"
        Write-Host "Virtual environment activated" -ForegroundColor Green
    } else {
        Write-Host "Virtual environment not found!" -ForegroundColor Red
        Write-Host "Please run: python -m venv venv" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host ""

# Check if requirements are installed
Write-Host "Checking dependencies..." -ForegroundColor Cyan

try {
    python -c "import fastapi, uvicorn, cv2, ultralytics" 2>$null
    Write-Host "All required packages are installed" -ForegroundColor Green
} catch {
    Write-Host "Some packages are missing" -ForegroundColor Yellow
    Write-Host "Installing requirements..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

Write-Host ""
Write-Host "------------------------------------------------" -ForegroundColor Cyan
Write-Host "  Vehicle Plate Recognition System - Server" -ForegroundColor Cyan
Write-Host "------------------------------------------------" -ForegroundColor Cyan
Write-Host ""
Write-Host "   Web Interface:    http://localhost:8000" -ForegroundColor Green
Write-Host "   API Docs:         http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "   Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""
Write-Host "------------------------------------------------" -ForegroundColor Cyan
Write-Host ""

# Navigate to backend directory and start server
Set-Location -Path "backend"
python main.py
