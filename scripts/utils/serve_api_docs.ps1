# Serve API Documentation with HTTP Server
# This script starts a local web server to view the API docs

Write-Host "Starting API Documentation Server..." -ForegroundColor Cyan
Write-Host ""

$docsPath = Join-Path $PSScriptRoot "..\docs\api"

if (Test-Path $docsPath) {
    Write-Host "Server starting at: http://localhost:8080" -ForegroundColor Green
    Write-Host "Opening browser..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Magenta
    Write-Host ""
    
    # Open browser after 2 seconds
    Start-Job -ScriptBlock {
        Start-Sleep -Seconds 2
        Start-Process "http://localhost:8080"
    } | Out-Null
    
    # Start Python HTTP server
    Push-Location $docsPath
    python -m http.server 8080
    Pop-Location
} else {
    Write-Host "Error: docs/api folder not found" -ForegroundColor Red
    Read-Host "Press Enter to close"
}
