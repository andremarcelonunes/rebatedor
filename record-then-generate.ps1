# WireMock Recording Workflow
# Step 1: Record, Step 2: Stop, Step 3: Generate Tests

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('record', 'stop', 'generate')]
    [string]$Action = "",
    [string]$BaseUrl = "https://jsonplaceholder.typicode.com",
    [string]$OutputDir = "./tests"
)

function Show-Usage {
    Write-Host ""
    Write-Host "WireMock Record → Stop → Generate Workflow" -ForegroundColor Cyan
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\record-then-generate.ps1 record    - Start recording API calls" -ForegroundColor White
    Write-Host "  .\record-then-generate.ps1 stop      - Stop recording" -ForegroundColor White
    Write-Host "  .\record-then-generate.ps1 generate  - Generate pytest tests" -ForegroundColor White
    Write-Host ""
    Write-Host "Workflow:" -ForegroundColor Yellow
    Write-Host "  1. .\record-then-generate.ps1 record     # Start WireMock" -ForegroundColor Green
    Write-Host "  2. Make your API calls                   # curl, Postman, etc" -ForegroundColor Green
    Write-Host "  3. .\record-then-generate.ps1 stop       # Stop WireMock" -ForegroundColor Green
    Write-Host "  4. .\record-then-generate.ps1 generate   # Create tests" -ForegroundColor Green
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "  -BaseUrl    Base URL for tests (default: https://jsonplaceholder.typicode.com)" -ForegroundColor White
    Write-Host "  -OutputDir  Output directory (default: ./tests)" -ForegroundColor White
    Write-Host ""
    Write-Host "Examples:" -ForegroundColor Yellow
    Write-Host "  .\record-then-generate.ps1 record" -ForegroundColor White
    Write-Host "  .\record-then-generate.ps1 generate -BaseUrl 'https://api.myservice.com'" -ForegroundColor White
    Write-Host ""
}

function Start-Recording {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "  Starting WireMock Recording Mode" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host ""

    # Check if already running
    $running = docker ps --filter "name=rebatedor-wiremock-record" --format "{{.Names}}"
    if ($running -eq "rebatedor-wiremock-record") {
        Write-Host "WireMock is already running!" -ForegroundColor Yellow
        Write-Host "Use '.\record-then-generate.ps1 stop' to stop it first." -ForegroundColor Yellow
        return
    }

    Write-Host "Starting WireMock container..." -ForegroundColor Yellow
    docker-compose -f docker-compose-record.yml up -d

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✓ WireMock started successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Ready to record API calls:" -ForegroundColor White
        Write-Host "  Proxy: http://localhost:8080" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Make your API calls now (using curl, Postman, etc.)" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "When done, run:" -ForegroundColor White
        Write-Host "  .\record-then-generate.ps1 stop" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "✗ Failed to start WireMock!" -ForegroundColor Red
    }
}

function Stop-Recording {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "  Stopping WireMock Recording" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host ""

    # Check if running
    $running = docker ps --filter "name=rebatedor-wiremock-record" --format "{{.Names}}"
    if ($running -ne "rebatedor-wiremock-record") {
        Write-Host "WireMock is not running." -ForegroundColor Yellow
        return
    }

    Write-Host "Stopping WireMock container..." -ForegroundColor Yellow
    docker-compose -f docker-compose-record.yml down

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✓ WireMock stopped successfully!" -ForegroundColor Green
        Write-Host ""

        # Count recorded mappings
        $mappingCount = (Get-ChildItem -Path ".\wiremock\mappings\mapping-*.json" -ErrorAction SilentlyContinue).Count

        if ($mappingCount -gt 0) {
            Write-Host "Recorded $mappingCount API call(s)" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "Next step - Generate tests:" -ForegroundColor White
            Write-Host "  .\record-then-generate.ps1 generate" -ForegroundColor Green
        } else {
            Write-Host "No API calls were recorded." -ForegroundColor Yellow
            Write-Host "Check if you made calls to http://localhost:8080" -ForegroundColor Yellow
        }
        Write-Host ""
    } else {
        Write-Host "✗ Failed to stop WireMock!" -ForegroundColor Red
    }
}

function Generate-Tests {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "  Generating Pytest Tests" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host ""

    # Check if mappings exist
    $mappings = Get-ChildItem -Path ".\wiremock\mappings\mapping-*.json" -ErrorAction SilentlyContinue

    if ($mappings.Count -eq 0) {
        Write-Host "✗ No mappings found!" -ForegroundColor Red
        Write-Host ""
        Write-Host "You need to record API calls first:" -ForegroundColor Yellow
        Write-Host "  1. .\record-then-generate.ps1 record" -ForegroundColor White
        Write-Host "  2. Make API calls to http://localhost:8080" -ForegroundColor White
        Write-Host "  3. .\record-then-generate.ps1 stop" -ForegroundColor White
        Write-Host "  4. .\record-then-generate.ps1 generate" -ForegroundColor White
        Write-Host ""
        return
    }

    Write-Host "Found $($mappings.Count) recorded mapping(s)" -ForegroundColor Cyan
    Write-Host "Base URL: $BaseUrl" -ForegroundColor White
    Write-Host "Output: $OutputDir" -ForegroundColor White
    Write-Host ""

    # Create output directory
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

    Write-Host "Generating tests..." -ForegroundColor Yellow
    python test_generator.py `
        --mappings-dir "./wiremock/mappings" `
        --output-dir $OutputDir `
        --base-url $BaseUrl

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✓ Tests generated successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Generated tests are in: $OutputDir" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Run tests with:" -ForegroundColor White
        Write-Host "  pytest $OutputDir -v" -ForegroundColor Green
        Write-Host ""
        Write-Host "Or with Poetry:" -ForegroundColor White
        Write-Host "  poetry run pytest $OutputDir -v" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "✗ Failed to generate tests!" -ForegroundColor Red
    }
}

# Main script logic
if ($Action -eq "") {
    Show-Usage
    exit 0
}

switch ($Action) {
    "record" {
        Start-Recording
    }
    "stop" {
        Stop-Recording
    }
    "generate" {
        Generate-Tests
    }
    default {
        Show-Usage
    }
}
