# Import Path Fixer
# Updates Python imports after codebase reorganization

Write-Host "`nImport Path Update Script" -ForegroundColor Cyan
Write-Host "=========================" -ForegroundColor Cyan
Write-Host ""

$filesUpdated = 0

function Update-File {
    param($path, $old, $new)
    if (Test-Path $path) {
        $content = Get-Content $path -Raw
        if ($content -match [regex]::Escape($old)) {
            $content = $content -replace [regex]::Escape($old), $new
            Set-Content $path -Value $content -NoNewline
            Write-Host "  Updated: $(Split-Path $path -Leaf)" -ForegroundColor Green
            $script:filesUpdated++
        }
    }
}

Write-Host "Updating import paths..." -ForegroundColor Yellow
Write-Host ""

# Test files
Get-ChildItem "tests\*.py" -ErrorAction SilentlyContinue | ForEach-Object {
    Update-File $_.FullName "from rag_engine import" "from backend.rag.rag_engine import"
    Update-File $_.FullName "from forensic_pipeline import" "from backend.core.forensic_pipeline import"
}

# Backend core
Get-ChildItem "backend\core\*.py" -ErrorAction SilentlyContinue | ForEach-Object {
    Update-File $_.FullName "from rag_engine import" "from backend.rag.rag_engine import"
    Update-File $_.FullName "from email_service import" "from backend.services.email_service import"
}

# Backend web
Get-ChildItem "backend\web\*.py" -ErrorAction SilentlyContinue | ForEach-Object {
    Update-File $_.FullName "from forensic_pipeline import" "from backend.core.forensic_pipeline import"
    Update-File $_.FullName "from rag_engine import" "from backend.rag.rag_engine import"
}

# Backend rag (excluding rag_engine.py itself)
Get-ChildItem "backend\rag\*.py" -ErrorAction SilentlyContinue | Where-Object { $_.Name -ne "rag_engine.py" } | ForEach-Object {
    Update-File $_.FullName "from rag_engine import" "from backend.rag.rag_engine import"
}

Write-Host ""
Write-Host "Complete! Updated $filesUpdated file(s)" -ForegroundColor Green
Write-Host ""
