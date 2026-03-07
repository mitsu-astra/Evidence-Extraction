# Quick Start - View API Documentation
# This script starts a local web server and opens the Swagger UI

Write-Host "Starting API Documentation Server..." -ForegroundColor Cyan
Write-Host ""

$docsPath = Join-Path $PSScriptRoot "..\docs\api"

if (Test-Path $docsPath) {
    Write-Host "Server available at: http://localhost:8080" -ForegroundColor Green
    Write-Host "Opening browser in 2 seconds..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Features:" -ForegroundColor Cyan
    Write-Host "  - 20 REST API endpoints documented" -ForegroundColor White
    Write-Host "  - Interactive Try it out functionality" -ForegroundColor White
    Write-Host "  - Request/response examples" -ForegroundColor White
    Write-Host "  - Schema definitions" -ForegroundColor White
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Magenta
    Write-Host ""
    
    # Open browser after 2 seconds
    Start-Job -ScriptBlock {
        Start-Sleep -Seconds 2
        Start-Process "http://localhost:8080"
    } | Out-Null
    
    # Start Python HTTP server in the docs/api directory
    Push-Location $docsPath
    try {
        python -m http.server 8080
    } finally {
        Pop-Location
    }
} else {
    Write-Host "Error: docs/api folder not found at: $docsPath" -ForegroundColor Red
    Write-Host "Please ensure you are running this from the scripts/ directory" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to close"
}
