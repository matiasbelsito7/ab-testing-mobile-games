$ErrorActionPreference = "Stop"

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .

Write-Host "Setup completo. Activa el entorno con: .\.venv\Scripts\Activate.ps1"
