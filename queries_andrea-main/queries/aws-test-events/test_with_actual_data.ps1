# PowerShell script to test file deletion with actual AWS data

# Change to the correct directory
cd $PSScriptRoot/..

# First, create a backup of the current AWS data
Write-Host "Creating backup of current AWS data..." -ForegroundColor Cyan
python $PSScriptRoot/fetch_aws_data.py
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
Copy-Item $PSScriptRoot/current_aws_data.json -Destination "$PSScriptRoot/backup_$timestamp.json" -Force

# Load the test file containing the URL to delete
$testData = Get-Content -Raw -Path $PSScriptRoot/delet_file.json | ConvertFrom-Json
$debugTest = $testData.tests | Where-Object { $_.description -eq "Debug test with detailed information" }
$testUrl = $debugTest.input.body.url

# Ask for confirmation before proceeding
Write-Host ""
Write-Host "This script will test file deletion on your actual AWS resources." -ForegroundColor Yellow
Write-Host "It will attempt to delete the file at: $testUrl" -ForegroundColor Yellow
Write-Host "A backup of your current data has been saved to: $PSScriptRoot/backup_$timestamp.json" -ForegroundColor Yellow
Write-Host ""
$confirmation = Read-Host "Do you want to proceed? (y/n)"

if ($confirmation -ne "y") {
    Write-Host "Operation cancelled." -ForegroundColor Red
    exit
}

# Update the Lambda function with the latest code
Write-Host "`nUpdating Lambda function with debugging code..." -ForegroundColor Cyan
& "$PSScriptRoot\update_lambda.ps1"

# Run the debug script
Write-Host "`nRunning debug script..." -ForegroundColor Cyan
python $PSScriptRoot/run_debug_test.py

# Show how to restore from backup if needed
Write-Host "`nTo restore from backup, you can run these commands:" -ForegroundColor Green
Write-Host "  aws s3 cp test-data/sample.jpg s3://5225birdtags3-01/originals/crows_1.jpg" -ForegroundColor Gray
Write-Host "  aws s3 cp test-data/sample.jpg s3://5225birdtags3-01/thumbnails/crows_1_thumbnail.jpg" -ForegroundColor Gray
Write-Host "  aws dynamodb put-item --table-name birdtag-medias --item '{\"file_id\":{\"S\":\"crows_1\"},\"media_type\":{\"S\":\"image/jpeg\"},\"image_url\":{\"S\":\"https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg\"},\"thumbnail_url\":{\"S\":\"https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_1_thumbnail.jpg\"},\"upload_time\":{\"S\":\"2025-06-06T04:27:08.496370\"},\"upload_by\":{\"S\":\"system\"}}'" -ForegroundColor Gray
Write-Host "  aws dynamodb put-item --table-name birdtag-tags --item '{\"file_id\":{\"S\":\"crows_1\"},\"tag\":{\"S\":\"crow\"},\"count\":{\"S\":\"7\"}}'" -ForegroundColor Gray

# Pause before exiting
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
