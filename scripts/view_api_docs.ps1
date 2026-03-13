# Swagger UI - API Documentation Server
# Opens the API documentation in your browser

Write-Host "`n🔬 Forensic Platform - API Documentation`n" -ForegroundColor Cyan

$docsPath = Join-Path $PSScriptRoot "..\docs\api"

if (-not (Test-Path $docsPath)) {
    Write-Host "❌ docs/api folder not found at: $docsPath" -ForegroundColor Red
    Write-Host "Please ensure you are running this from the scripts/ directory" -ForegroundColor Yellow
    Read-Host "Press Enter to close"
    exit 1
}

Write-Host "Starting HTTP server on http://localhost:8080" -ForegroundColor Green
Write-Host "Opening browser in 2 seconds...`n" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop`n" -ForegroundColor Magenta

Start-Job -ScriptBlock {
    Start-Sleep -Seconds 2
    Start-Process "http://localhost:8080"
} | Out-Null

Push-Location $docsPath
try {
    python -m http.server 8080
} finally {
    Pop-Location
}
