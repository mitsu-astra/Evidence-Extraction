# Virtual Environment Setup Script for Evidence Extraction
# =========================================================
# This script creates and configures a virtual environment for the project

Write-Host "`n╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Virtual Environment Setup - Evidence Extraction             ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python first." -ForegroundColor Red
    Write-Host "   Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Step 1: Create virtual environment
Write-Host "`n[Step 1/5] Creating virtual environment..." -ForegroundColor Cyan
if (Test-Path ".venv") {
    $overwrite = Read-Host ".venv already exists. Recreate? (y/n)"
    if ($overwrite -eq 'y') {
        Write-Host "Removing old .venv..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force .venv
    } else {
        Write-Host "Using existing .venv" -ForegroundColor Yellow
        & .\.venv\Scripts\Activate.ps1
        Write-Host "✅ Virtual environment activated" -ForegroundColor Green
        
        # Skip to step 3
        goto :UpgradePip
    }
}

python -m venv .venv
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# Step 2: Activate virtual environment
Write-Host "`n[Step 2/5] Activating virtual environment..." -ForegroundColor Cyan
try {
    & .\.venv\Scripts\Activate.ps1
    Write-Host "✅ Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to activate. You may need to enable script execution:" -ForegroundColor Red
    Write-Host "   Run as Administrator: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
    exit 1
}

:UpgradePip
# Step 3: Upgrade pip
Write-Host "`n[Step 3/5] Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -eq 0) {
    $pipVersion = pip --version
    Write-Host "✅ pip upgraded: $pipVersion" -ForegroundColor Green
} else {
    Write-Host "⚠️  pip upgrade failed, continuing anyway..." -ForegroundColor Yellow
}

# Step 4: Install requirements
Write-Host "`n[Step 4/5] Installing dependencies from requirements.txt..." -ForegroundColor Cyan
Write-Host "This may take 5-10 minutes (downloading ~2GB of packages)..." -ForegroundColor Yellow

pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Core dependencies installed" -ForegroundColor Green
} else {
    Write-Host "❌ Some dependencies failed to install" -ForegroundColor Red
    Write-Host "   Check the error messages above" -ForegroundColor Yellow
}

# Step 5: Install optional OpenAI library
Write-Host "`n[Step 5/5] Installing OpenAI library (for LLM features)..." -ForegroundColor Cyan
pip install openai --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ OpenAI library installed" -ForegroundColor Green
} else {
    Write-Host "⚠️  OpenAI installation failed (optional feature)" -ForegroundColor Yellow
}

# Verify installation
Write-Host "`n╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Verifying Installation                                      ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Test core dependencies
Write-Host "Testing core dependencies..." -ForegroundColor Cyan

$tests = @(
    @{Name="ChromaDB"; Import="chromadb"},
    @{Name="Sentence Transformers"; Import="sentence_transformers"},
    @{Name="NumPy"; Import="numpy"},
    @{Name="Flask"; Import="flask"},
    @{Name="OpenAI"; Import="openai"}
)

$failed = 0
foreach ($test in $tests) {
    try {
        python -c "import $($test.Import)" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✅ $($test.Name)" -ForegroundColor Green
        } else {
            Write-Host "  ❌ $($test.Name)" -ForegroundColor Red
            $failed++
        }
    } catch {
        Write-Host "  ❌ $($test.Name)" -ForegroundColor Red
        $failed++
    }
}

# Summary
Write-Host "`n╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Setup Complete!                                             ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

if ($failed -eq 0) {
    Write-Host "🎉 All dependencies installed successfully!`n" -ForegroundColor Green
    Write-Host "📋 Next steps:" -ForegroundColor Yellow
    Write-Host "   1. Reload VS Code (Ctrl+Shift+P → 'Developer: Reload Window')" -ForegroundColor White
    Write-Host "   2. Open a new terminal (should auto-activate .venv)" -ForegroundColor White
    Write-Host "   3. Get Groq API key: https://console.groq.com" -ForegroundColor White
    Write-Host "   4. Test setup: python test_groq.py`n" -ForegroundColor White
} else {
    Write-Host "⚠️  Setup completed with $failed failed package(s)" -ForegroundColor Yellow
    Write-Host "   Some features may not work. Check error messages above.`n" -ForegroundColor Yellow
}

Write-Host "💡 The virtual environment is now activated." -ForegroundColor Cyan
Write-Host "   Run 'deactivate' to exit the virtual environment.`n" -ForegroundColor Cyan

# Show environment info
Write-Host "📊 Environment info:" -ForegroundColor Cyan
Write-Host "   Python: $(python --version)" -ForegroundColor White
Write-Host "   Location: $(Get-Command python | Select-Object -ExpandProperty Source)" -ForegroundColor White
Write-Host "   Packages installed: $(pip list --format=freeze | Measure-Object -Line | Select-Object -ExpandProperty Lines)" -ForegroundColor White
Write-Host ""
