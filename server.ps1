# Keep the original PowerShell entry point for the Composer launcher.
& (Join-Path $PSScriptRoot 'tools\composer\launch_composer.ps1') @args
exit $LASTEXITCODE
