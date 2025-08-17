# Create virtual environment with Python 3.10
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

# Create .env file if it doesn't exist
if (-not (Test-Path .env)) {
    if (Test-Path .env.example) {
        Copy-Item .env.example -Destination .env
        Write-Host "Created .env file from .env.example"
    } else {
        Write-Host "Warning: .env.example not found. Please create a .env file manually."
    }
}

Write-Host "Virtual environment setup complete. Run '.\venv\Scripts\Activate.ps1' to activate it."
