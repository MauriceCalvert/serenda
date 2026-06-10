# Launch Claude Code with full permissions
# Permissions configured in: C:\Users\Momo\.claude\settings.json
# Launch Claude Code (find latest version automatically)
$claudeExe = Get-ChildItem "$env:APPDATA\Claude\claude-code\*\claude.exe" -ErrorAction SilentlyContinue |
    Sort-Object { [version]$_.Directory.Name } -Descending |
    Select-Object -First 1

if ($claudeExe) {
    & $claudeExe.FullName --model "opus[1m]"
} else {
    Write-Error "Claude Code not found in $env:APPDATA\Claude\claude-code"
    pause
}
