# Composer launcher for Windows. Run from any working directory.
# powershell -ExecutionPolicy Bypass -File server.ps1

$port = 8793
$root = $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    Write-Error "Composer needs the checkout's virtual environment. Run setup.cmd in $root."
    exit 1
}

# Stop the previous instance listening on the Composer port.
Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique |
    ForEach-Object { Stop-Process -Id $_ -Force }
Start-Sleep -Milliseconds 500

Start-Process -FilePath $python -ArgumentList 'tools/composer/serve.py', '--port', "$port" `
    -WorkingDirectory $root -WindowStyle Hidden -ErrorAction Stop

$url = "http://127.0.0.1:$port"
foreach ($i in 1..10) {
    Start-Sleep -Milliseconds 500
    try {
        $response = Invoke-WebRequest -UseBasicParsing "$url/genres" -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            Write-Host "Composer running: $url/" -ForegroundColor Green
            exit 0
        }
    } catch {}
}

Write-Error "Composer did not answer on port $port. From '$root', run '.\.venv\Scripts\python.exe tools\composer\serve.py' in a console."
exit 1
