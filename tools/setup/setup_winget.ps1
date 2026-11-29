$ErrorActionPreference = 'Stop'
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
        Add-AppxPackage -RegisterByFamilyName -MainPackage $family -ErrorAction SilentlyContinue | Out-Null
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
        Add-AppxPackage -Path $bundle -DependencyPath $packages | Out-Null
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
