# Copies one reviewed persona into an existing named Hermes profile.
# Default is preview; -Apply explicitly permits replacement with a backup.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('developer', 'production', 'benchmark')]
    [string]$Role,
    [string]$ProfileName,
    [string]$ProfilesRoot,
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
$Role = $Role.ToLowerInvariant()
if (-not $ProfileName) { $ProfileName = "mom-$Role" }
if ($ProfileName -cnotmatch ("^mom-" + $Role + "(-[a-z0-9]+)*$")) {
    throw "Profile name must match the selected role (mom-$Role or mom-$Role-<suffix>)."
}
if (-not $ProfilesRoot) {
    if (-not $env:LOCALAPPDATA) { throw 'Supply -ProfilesRoot with the actual Hermes profiles directory.' }
    $ProfilesRoot = Join-Path $env:LOCALAPPDATA 'hermes/profiles'
}
$root = Get-Item -LiteralPath $ProfilesRoot
if (-not $root.PSIsContainer) { throw 'ProfilesRoot must be a directory.' }
$homePath = Join-Path $root.FullName $ProfileName
$homeDir = Get-Item -LiteralPath $homePath
if (-not $homeDir.PSIsContainer -or ($homeDir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Profile must be an existing real directory, not a link.'
}
if (-not (Test-Path -LiteralPath (Join-Path $homeDir.FullName 'config.yaml') -PathType Leaf)) {
    throw 'Existing Hermes config.yaml not found. Create/configure the profile first.'
}
$source = Join-Path $PSScriptRoot "$Role/SOUL.md"
$target = Join-Path $homeDir.FullName 'SOUL.md'
$sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$exists = Test-Path -LiteralPath $target
if ($exists) {
    $item = Get-Item -LiteralPath $target -Force
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'SOUL.md must be a normal file, not a directory or link.'
    }
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -eq $sourceHash) {
        Write-Output "Already current: $target"
        return
    }
}
Write-Output "Profile: $ProfileName"
Write-Output "Template: $source"
Write-Output "Destination: $target"
if (-not $Apply) {
    if ($exists) { Write-Output 'Preview: existing SOUL.md will be backed up before replacement.' }
    else { Write-Output 'Preview: SOUL.md will be created.' }
    Write-Output 'No changes made. Re-run with -Apply to install.'
    return
}
$stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
$id = [Guid]::NewGuid().ToString('N')
$temp = Join-Path $homeDir.FullName ".mom-soul-$id.tmp"
$backup = Join-Path $homeDir.FullName "SOUL.md.backup-$stamp-$id"
try {
    [IO.File]::Copy($source, $temp, $false)
    if ($exists) {
        [IO.File]::Replace($temp, $target, $backup)
        Write-Output "Backup: $backup"
    } else {
        [IO.File]::Move($temp, $target)
    }
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $sourceHash) {
        throw 'Installed file hash mismatch; inspect destination and backup.'
    }
    Write-Output "Installed: $target"
    Write-Output 'Start a fresh Hermes session in this profile and check /context if supported.'
} finally {
    if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp }
}
