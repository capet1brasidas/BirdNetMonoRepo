# PowerShell script to run the deletion debug tool

# Change to the correct directory
cd $PSScriptRoot/..

# Run the debug script
python aws-test-events/run_debug_test.py

# Pause before exiting
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
