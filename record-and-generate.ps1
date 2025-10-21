# WireMock Recording with Automatic Test Generation
# This script starts WireMock in recording mode and automatically generates tests

param(
    [string]$BaseUrl = "https://jsonplaceholder.typicode.com",
    [string]$OutputDir = "./tests",
    [int]$WatchInterval = 2
)

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "WireMock Recording + Auto Test Gen" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Create tests directory if it doesn't exist
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

# Start WireMock in recording mode
Write-Host "Starting WireMock in recording mode..." -ForegroundColor Yellow
docker-compose -f docker-compose-record.yml up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to start WireMock!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ WireMock started on http://localhost:8080" -ForegroundColor Green
Write-Host ""

# Wait a moment for WireMock to be ready
Start-Sleep -Seconds 3

# Start the auto test generator
Write-Host "Starting automatic test generator..." -ForegroundColor Yellow
Write-Host "  Base URL: $BaseUrl" -ForegroundColor White
Write-Host "  Output: $OutputDir" -ForegroundColor White
Write-Host "  Watch Interval: ${WatchInterval}s" -ForegroundColor White
Write-Host ""

Write-Host "Ready! Make API calls to http://localhost:8080" -ForegroundColor Green
Write-Host "Tests will be automatically generated in: $OutputDir" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop recording and test generation" -ForegroundColor Yellow
Write-Host ""

try {
    python auto_test_generator.py `
        --mappings-dir "./wiremock/mappings" `
        --output-dir $OutputDir `
        --base-url $BaseUrl `
        --interval $WatchInterval
}
finally {
    Write-Host ""
    Write-Host "Stopping WireMock..." -ForegroundColor Yellow
    docker-compose -f docker-compose-record.yml down

    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Recording Complete!" -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Generated tests are in: $OutputDir" -ForegroundColor White
    Write-Host ""
    Write-Host "To run the tests:" -ForegroundColor Yellow
    Write-Host "  pytest $OutputDir -v" -ForegroundColor White
}
