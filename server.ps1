# Serenda lab launcher — frees the port, starts the server, verifies it.
# Run from anywhere: powershell -ExecutionPolicy Bypass -File server.ps1

$port = 8765
$root = $PSScriptRoot

# Kill exactly the process holding the port (old lab instance) — not
# every pythonw on the machine.
Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
Start-Sleep -Milliseconds 500

Start-Process pythonw -ArgumentList "tools/lab/serve.py", "--port", "$port" -WorkingDirectory $root

# Health check: poll up to ~5 s for the API to answer.
$ok = $false
foreach ($i in 1..10) {
    Start-Sleep -Milliseconds 500
    try {
        $r = Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$port/api/meta" -TimeoutSec 2
        if ($r.StatusCode -eq 200) { $ok = $true; break }
    } catch {}
}
if ($ok) {
    Write-Host "Serenda lab running: http://127.0.0.1:$port/" -ForegroundColor Green
} else {
    Write-Host "Server did not answer on port $port - run 'python tools/lab/serve.py' in a console to see the error." -ForegroundColor Red
}
