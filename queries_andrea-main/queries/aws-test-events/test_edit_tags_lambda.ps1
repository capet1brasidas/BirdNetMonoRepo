# PowerShell script to test the edit-tags Lambda function

# Set your Lambda function name
$lambdaName = "edit-tags"

# Function to parse JSON body if it's a string
function Parse-JsonBody {
    param (
        $response
    )
    if ($response.body -is [string]) {
        try {
            $response.body = $response.body | ConvertFrom-Json
        } catch {
            # If parsing fails, keep original string
        }
    }
    return $response
}

# Function to compare JSON objects and show differences
function Compare-JsonObjects {
    param (
        $actual,
        $expected
    )
    
    if ($null -eq $actual) {
        return $false
    }
    
    # Parse JSON body if it's a string
    $actual = Parse-JsonBody $actual
    $expected = Parse-JsonBody $expected
    
    $actualStr = $actual | ConvertTo-Json -Depth 10 -Compress
    $expectedStr = $expected | ConvertTo-Json -Depth 10 -Compress
    
    return $actualStr -eq $expectedStr
}

# Function to format JSON for display
function Format-Json {
    param (
        $json
    )
    if ($null -eq $json) {
        return "null"
    }
    # Parse JSON body if it's a string
    $json = Parse-JsonBody $json
    return ($json | ConvertTo-Json -Depth 10)
}

# Function to show differences between expected and actual
function Show-Differences {
    param (
        $actual,
        $expected
    )
    
    # Parse JSON body if it's a string
    $actual = Parse-JsonBody $actual
    $expected = Parse-JsonBody $expected
    
    Write-Host "Differences:" -ForegroundColor Yellow
    
    # Compare statusCode
    if ($actual.statusCode -ne $expected.statusCode) {
        Write-Host "StatusCode:" -ForegroundColor Red
        Write-Host "  Expected: $($expected.statusCode)" -ForegroundColor Green
        Write-Host "  Actual:   $($actual.statusCode)" -ForegroundColor Red
    }
    
    # Compare body
    $actualBody = $actual.body | ConvertTo-Json -Depth 10
    $expectedBody = $expected.body | ConvertTo-Json -Depth 10
    
    if ($actualBody -ne $expectedBody) {
        Write-Host "Body:" -ForegroundColor Red
        Write-Host "  Expected:" -ForegroundColor Green
        Write-Host $expectedBody -ForegroundColor Green
        Write-Host "  Actual:" -ForegroundColor Red
        Write-Host $actualBody -ForegroundColor Red
    }
}

# Get the test file path
$currentDir = Split-Path -Parent $PSScriptRoot
$testFilePath = "$currentDir\module\edit-tags\tag_operations.json"

# Test Results Summary
$totalTests = 0
$passedTests = 0
$failedTests = 0

Write-Host "`n[TEST FILE] Edit Tags Lambda Function" -ForegroundColor Blue
Write-Host "==============================="

$testData = Get-Content -Raw -Path $testFilePath | ConvertFrom-Json

# Loop through each test in the file
foreach ($test in $testData.tests) {
    $totalTests++
    
    Write-Host "`n[TEST CASE] $($test.description)" -ForegroundColor Cyan
    Write-Host "Input:" -ForegroundColor Yellow
    Write-Host (Format-Json $test.input) -ForegroundColor Gray
    
    try {
        # Create temporary payload file with properly formatted JSON
        $tempPayloadFile = [System.IO.Path]::GetTempFileName()
        $test.input | ConvertTo-Json -Compress -Depth 10 | Set-Content -Path $tempPayloadFile -NoNewline
        
        # Invoke Lambda using file-based payload
        $invokeResult = aws lambda invoke `
            --function-name $lambdaName `
            --payload file://$tempPayloadFile `
            --cli-binary-format raw-in-base64-out `
            response.json 2>&1

        # Clean up temp payload file
        Remove-Item $tempPayloadFile -ErrorAction SilentlyContinue

        if (-not (Test-Path response.json)) {
            Write-Host "[FAILED] Lambda invocation failed" -ForegroundColor Red
            Write-Host "Error: $invokeResult" -ForegroundColor DarkRed
            $failedTests++
            continue
        }

        $actual = Get-Content response.json -Raw | ConvertFrom-Json
        
        # Compare results
        if (Compare-JsonObjects $actual $test.expected) {
            Write-Host "[PASSED]" -ForegroundColor Green
            $passedTests++
        } else {
            Write-Host "[FAILED] Response mismatch" -ForegroundColor Red
            Show-Differences $actual $test.expected
            $failedTests++
        }

        # Clean up response file after each test
        if (Test-Path response.json) {
            Remove-Item response.json
        }
    } catch {
        Write-Host "[FAILED] Test execution error" -ForegroundColor Red
        Write-Host "Error: $_" -ForegroundColor DarkRed
        $failedTests++
        
        # Clean up files if they exist
        if (Test-Path response.json) {
            Remove-Item response.json
        }
    }
    
    Write-Host "`n-----------------------------"
}

# Display Summary
Write-Host "`n[TEST SUMMARY]" -ForegroundColor Cyan
Write-Host "Total Test Cases: $totalTests"
Write-Host "Passed: $passedTests" -ForegroundColor Green
Write-Host "Failed: $failedTests" -ForegroundColor Red

# Pause before exiting
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
