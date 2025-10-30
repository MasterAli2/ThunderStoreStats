# Stop on error
$ErrorActionPreference = "Stop"

Write-Host "Creating virtual environment..."
python -m venv venv | Out-Null

Write-Host "Activating virtual environment..."
& "$PWD\venv\Scripts\Activate.ps1"

Write-Host "Installing dependencies..."
pip install --upgrade pip | Out-Null
pip install -r requirements.txt | Out-Null

Write-Host "Setup complete! You can now run the site with ./scripts/run_debug.ps1 or a WSGI server."
