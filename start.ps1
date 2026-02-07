# Clean Start Script for Inventory Management System
# PowerShell version

Write-Host "Clearing Python cache..." -ForegroundColor Cyan
Get-ChildItem -Path . -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "✓ Cache cleared`n" -ForegroundColor Green

Write-Host "Starting application...`n" -ForegroundColor Cyan
python -B main.py
