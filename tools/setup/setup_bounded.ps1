# Run one setup command with no console input, a heartbeat, and a time limit.
#
# The command's output goes to this window. Every 30 seconds it reports that the command is
# still running; when -Seconds runs out it stops the command and every process it started, then
# fails, so a hidden installer dialog cannot keep setup waiting. Exits with the command's code.
param(
    [Parameter(Mandatory = $true)][string]$Label,
    [Parameter(Mandatory = $true)][ValidateRange(1, 86400)][int]$Seconds,
    [Parameter(Mandatory = $true)][string]$FilePath,
    [Parameter(Mandatory = $true)][string]$Arguments
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'setup_console.ps1')
Disable-QuickEdit
$heartbeat = 30
$nul = Join-Path $env:TEMP ('serenda-empty-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType File -Path $nul | Out-Null
try {
    $process = Start-Process -FilePath $FilePath -ArgumentList $Arguments -NoNewWindow -PassThru -RedirectStandardInput $nul
    $handle = $process.Handle  # keeps the exit code readable after the process ends
    $started = Get-Date
    while (-not $process.WaitForExit($heartbeat * 1000)) {
        $elapsed = [int]((Get-Date) - $started).TotalSeconds
        if ($elapsed -ge $Seconds) {
            & taskkill.exe /T /F /PID $process.Id | Out-Null
            [Console]::Error.WriteLine("$Label did not finish within $([int]($Seconds / 60)) minutes and was stopped. Check for a window asking for attention, then rerun setup.cmd.")
            exit 1
        }
        [Console]::Error.WriteLine("  still working: $Label ($elapsed s of $Seconds s allowed)")
    }
    $process.WaitForExit()
    exit $process.ExitCode
} finally {
    Remove-Item -LiteralPath $nul -Force -ErrorAction SilentlyContinue
}
