param(
  [string]$TargetDir = "$env:LOCALAPPDATA\Mixxx\skins\XDJ_RX3"
)

$ErrorActionPreference = "Stop"
$SkinSrc = Join-Path $PSScriptRoot "XDJ_RX3"

if (-not (Test-Path (Join-Path $SkinSrc "skin.xml"))) {
  Write-Error "skin.xml not found in $SkinSrc"
  exit 1
}

$Parent = Split-Path -Parent $TargetDir
if (-not (Test-Path $Parent)) {
  New-Item -ItemType Directory -Path $Parent -Force | Out-Null
}

if (Test-Path $TargetDir) {
  Remove-Item -Recurse -Force $TargetDir
}

Copy-Item -Recurse -Force $SkinSrc $TargetDir
Write-Host "Installed XDJ_RX3 skin -> $TargetDir"
Write-Host "Launch Mixxx and select 'XDJ_RX3' in Preferences -> Interface -> Skin."
