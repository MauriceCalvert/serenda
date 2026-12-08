$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'setup_console.ps1')
Disable-QuickEdit
$ProgressPreference = 'SilentlyContinue'
$family = 'Microsoft.DesktopAppInstaller_8wekyb3d8bbwe'
$release = 'https://github.com/microsoft/winget-cli/releases/download/v1.29.380'

function Find-WinGetDirectory {
    $package = Get-AppxPackage -Name Microsoft.DesktopAppInstaller | Select-Object -First 1
    if ($package -and $package.InstallLocation) {
        $exe = Join-Path $package.InstallLocation 'winget.exe'
        if (Test-Path -LiteralPath $exe -PathType Leaf) {
            & $exe --version | Out-Null
            if ($LASTEXITCODE -eq 0) { return $package.InstallLocation }
        }
    }
}

# Run an App Installer registration in a job, so a stuck deployment cannot hold setup forever.
function Invoke-Bounded([string]$Label, [int]$Seconds, [scriptblock]$Block, [object[]]$Arguments) {
    $job = Start-Job -ScriptBlock $Block -ArgumentList $Arguments
    try {
        $started = Get-Date
        while (-not (Wait-Job -Job $job -Timeout 30)) {
            $elapsed = [int]((Get-Date) - $started).TotalSeconds
            if ($elapsed -ge $Seconds) { throw "$Label did not finish within $([int]($Seconds / 60)) minutes." }
            [Console]::Error.WriteLine("  still working: $Label ($elapsed s of $Seconds s allowed)")
        }
        Receive-Job -Job $job | Out-Null
    } finally {
        Remove-Job -Job $job -Force
    }
}

function Get-VerifiedAsset([string]$Name, [string]$Digest, [string]$Directory) {
    $file = Join-Path $Directory $Name
    [Console]::Error.WriteLine("Downloading Microsoft $Name")
    & curl.exe --fail --location --silent --show-error --retry 2 --connect-timeout 20 --max-time 240 --output $file "$release/$Name"
    if ($LASTEXITCODE) { throw "Download failed for $Name (curl exit $LASTEXITCODE)." }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $Digest) {
        throw "Microsoft release checksum mismatch for $Name."
    }
    return $file
}

try {
    $path = Find-WinGetDirectory
    if ($path) { Write-Output $path; exit 0 }
    if ((Get-Command Add-AppxPackage).Parameters.ContainsKey('RegisterByFamilyName')) {
        Invoke-Bounded 'Registering App Installer' 300 {
            param($Family) Add-AppxPackage -RegisterByFamilyName -MainPackage $Family -ErrorAction SilentlyContinue
        } @($family)
        $path = Find-WinGetDirectory
        if ($path) { Write-Output $path; exit 0 }
    }
    $nativeArchitecture = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    $architecture = switch ($nativeArchitecture) {
        'AMD64' { 'x64' }
        'ARM64' { 'arm64' }
        default { throw "Unsupported Windows architecture: $nativeArchitecture." }
    }
    $tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
    $staging = Join-Path $tempRoot ('serenda-winget-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $staging | Out-Null
    try {
        $bundle = Get-VerifiedAsset "$family.msixbundle" '65DEA9C01CE08EE7B763366B27C0E651F97DB857C11CA9B9C301826C10092F2E' $staging
        $archive = Get-VerifiedAsset 'DesktopAppInstaller_Dependencies.zip' 'BA875AFE9D190F61218985AC0292A99D1DB710BF93E13C68944CA9D89F0D82D1' $staging
        $dependencies = Join-Path $staging 'dependencies'
        Expand-Archive -LiteralPath $archive -DestinationPath $dependencies
        $packages = @(Get-ChildItem -LiteralPath (Join-Path $dependencies $architecture) -File |
            Where-Object Extension -in '.appx','.msix' | Select-Object -ExpandProperty FullName)
        if (!$packages.Count) { throw "Microsoft did not supply App Installer dependencies for $architecture." }
        [Console]::Error.WriteLine('Installing Microsoft App Installer (WinGet).')
        Invoke-Bounded 'Installing App Installer' 600 {
            param($Bundle, $Packages) Add-AppxPackage -Path $Bundle -DependencyPath $Packages
        } @($bundle, $packages)
    } finally {
        $resolved = Get-Item -LiteralPath $staging
        if ($resolved.Parent.FullName -eq $tempRoot -and $resolved.Name -match '^serenda-winget-[a-f0-9]{32}$') {
            Remove-Item -LiteralPath $resolved.FullName -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
    $path = Find-WinGetDirectory
    if (!$path) { throw 'App Installer was installed but WinGet could not start.' }
    Write-Output $path
} catch {
    [Console]::Error.WriteLine("WinGet setup failed: $_")
    [Console]::Error.WriteLine('Install or repair Microsoft App Installer, then rerun setup.cmd.')
    exit 1
}
