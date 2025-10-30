# Stop script on error
$ErrorActionPreference = "Stop"

# Activate virtual environment
$venvActivate = Join-Path $PWD "venv\Scripts\Activate.ps1"
if (-Not (Test-Path $venvActivate)) {
    Write-Error "Failed to activate virtual environment: Activate.ps1 not found!"
    exit 1
}
Write-Host "Activating virtual environment..."
& "$venvActivate"

# Set environment variables
$env:FLASK_APP = "tss.py"
$env:FLASK_ENV = "development"
$env:FLASK_DEBUG = "1"
$env:FLASK_RUN_PORT = "8080"
$env:FLASK_RUN_HOST = "0.0.0.0"

# Run Flask
Write-Host "Starting Flask..."
flask run

# Keep the window open after exit
Read-Host -Prompt "Press Enter to exit"
