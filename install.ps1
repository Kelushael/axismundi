$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
python -m pip install -e $Here
Write-Host "Installed. Run: accessmundi"
