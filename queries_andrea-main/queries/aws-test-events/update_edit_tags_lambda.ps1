# PowerShell script to update the edit-tags Lambda function with the latest code

# Set variables
$functionName = "edit-tags"
$zipFile = "edit-tags-lambda.zip"

# Create a temporary directory for the Lambda package
Write-Host "Creating temporary Lambda package..."
$tempDir = Join-Path $env:TEMP "edit-tags-lambda-package"
if (Test-Path $tempDir) {
    Remove-Item -Path $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

# Copy the required files to the temp directory
$currentDir = Split-Path -Parent $PSScriptRoot
$sourceDir = "$currentDir\module\edit-tags"

# Copy lambda_function.py
Copy-Item -Path "$sourceDir\lambda_function.py" -Destination $tempDir -Force

# Copy other required files
Copy-Item -Path "$sourceDir\tag_operations.py" -Destination $tempDir -Force
Copy-Item -Path "$sourceDir\s3_utils.py" -Destination $tempDir -Force
Copy-Item -Path "$sourceDir\dynamo_utils.py" -Destination $tempDir -Force


# Create the ZIP file
Write-Host "Creating ZIP package..."
$zipPath = Join-Path $PSScriptRoot $zipFile
if (Test-Path $zipPath) {
    Remove-Item -Path $zipPath -Force
}

# Use PowerShell to create the ZIP file
$compress = @{
    Path = "$tempDir\*"
    CompressionLevel = "Optimal"
    DestinationPath = $zipPath
}
Compress-Archive @compress

# Upload the ZIP file to Lambda
Write-Host "Updating Lambda function..."
aws lambda update-function-code --function-name $functionName --zip-file fileb://$zipPath

# Cleanup
Write-Host "Cleaning up..."
Remove-Item -Path $tempDir -Recurse -Force

Write-Host "Lambda function update complete!"
Write-Host "To test, run: aws-test-events\test_edit_tags_lambda.ps1"

# Pause before exiting
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
