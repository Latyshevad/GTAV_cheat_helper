$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildEnvironment = Join-Path $ProjectRoot ".venv-build"
$BuildPython = Join-Path $BuildEnvironment "Scripts\python.exe"
$ReleaseDirectory = Join-Path $ProjectRoot "release"
$BuildDirectory = Join-Path $ProjectRoot "build"
$AppDirectory = Join-Path $ReleaseDirectory "GTA V Cheat Helper Portable"
$ExecutablePath = Join-Path $ReleaseDirectory "GTA V Cheat Helper.exe"
$ArchivePath = Join-Path $ReleaseDirectory "GTA-V-Cheat-Helper-Windows-x64.zip"

if (-not (Test-Path -LiteralPath $BuildPython)) {
    & py -3 -m venv $BuildEnvironment
    if ($LASTEXITCODE -ne 0) { throw "Could not create the build environment." }
}

& $BuildPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Could not update pip in the build environment." }

& $BuildPython -m pip install -r (Join-Path $ProjectRoot "requirements-build.txt")
if ($LASTEXITCODE -ne 0) { throw "Could not install build dependencies." }

Push-Location $ProjectRoot
try {
    & $BuildPython -m PyInstaller `
        --noconfirm `
        --clean `
        --onefile `
        --windowed `
        --name "GTA V Cheat Helper" `
        --icon (Join-Path $ProjectRoot "icon.ico") `
        --add-data "$ProjectRoot\icon.png;." `
        --add-data "$ProjectRoot\icon.ico;." `
        --add-data "$ProjectRoot\config.json;." `
        --add-data "$ProjectRoot\cheats.csv;." `
        --collect-all pystray `
        --collect-all pynput `
        --distpath $ReleaseDirectory `
        --workpath $BuildDirectory `
        --specpath $BuildDirectory `
        (Join-Path $ProjectRoot "app.py")
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed to build the application." }
}
finally {
    Pop-Location
}

New-Item -ItemType Directory -Path $AppDirectory -Force | Out-Null
Copy-Item -LiteralPath $ExecutablePath -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "config.json") -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "cheats.csv") -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "icon.png") -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "icon.ico") -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "README.md") -Destination $AppDirectory -Force
Copy-Item -LiteralPath (Join-Path $ProjectRoot "LICENSE") -Destination $AppDirectory -Force
Compress-Archive -Path $AppDirectory -DestinationPath $ArchivePath -Force

Write-Host "Standalone release executable: $ExecutablePath"
Write-Host "Release archive:   $ArchivePath"
