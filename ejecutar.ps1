# Script para ejecutar el servidor UniBus
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Iniciando servidor UniBus" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Cambiar al directorio del script
Set-Location $PSScriptRoot

# Activar entorno virtual
Write-Host "Activando entorno virtual..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

Write-Host ""
Write-Host "Ejecutando servidor Django..." -ForegroundColor Yellow
Write-Host ""
Write-Host "El servidor estara disponible en:" -ForegroundColor Green
Write-Host "  - Frontend: http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "  - Admin: http://127.0.0.1:8000/admin/" -ForegroundColor Green
Write-Host ""
Write-Host "Presiona Ctrl+C para detener el servidor" -ForegroundColor Yellow
Write-Host ""

# Ejecutar servidor
python manage.py runserver


