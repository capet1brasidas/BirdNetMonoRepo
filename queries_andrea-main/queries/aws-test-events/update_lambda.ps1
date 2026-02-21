# PowerShell script to update the Lambda function with the latest code

# Set variables
$functionName = "queries"
$zipFile = "queries-lambda.zip"

# Create a temporary directory for the Lambda package
Write-Host "Creating temporary Lambda package..."
$tempDir = Join-Path $env:TEMP "lambda-package"
if (Test-Path $tempDir) {
    Remove-Item -Path $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir | Out-Null

# Copy only the specified files to the temp directory
$currentDir = Split-Path -Parent $PSScriptRoot

# Copy lambda_function.py
Copy-Item -Path "$currentDir\lambda_function.py" -Destination $tempDir -Force

# Create module directory and copy specific module files
New-Item -ItemType Directory -Path "$tempDir\module" | Out-Null
Copy-Item -Path "$currentDir\module\delet_file.py" -Destination "$tempDir\module\" -Force
Copy-Item -Path "$currentDir\module\file_operations.py" -Destination "$tempDir\module\" -Force
Copy-Item -Path "$currentDir\module\query_by_tags.py" -Destination "$tempDir\module\" -Force
Copy-Item -Path "$currentDir\module\tag_operations.py" -Destination "$tempDir\module\" -Force

# Copy the storage_utils folder
New-Item -ItemType Directory -Path "$tempDir\storeage_utils" | Out-Null
Copy-Item -Path "$currentDir\storeage_utils\*" -Destination "$tempDir\storeage_utils\" -Recurse -Force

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
Write-Host "To test, run: aws-test-events\debug_delete.ps1"

# Pause before exiting
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
