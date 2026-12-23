# Sync local pov/ with the remote investigation tree.
#   .\pov\sync.ps1           # push (default)
#   .\pov\sync.ps1 -Push
#   .\pov\sync.ps1 -Pull
[CmdletBinding()]
param(
    [switch]$Push,
    [switch]$Pull
)

$ErrorActionPreference = 'Stop'
$Remote = 'karminski@10.0.6.21'
$SshArgs = @('-o', 'BatchMode=yes')
$RemoteRoot = '/hc550x10rz2-01/tmp/ds-can-pov'
$RemotePov = "$RemoteRoot/code/pov"
$LocalPov = $PSScriptRoot
$Workspace = Split-Path -Parent $LocalPov

function Assert-Exit {
    param([string]$What)
    if ($LASTEXITCODE -ne 0) {
        throw "$What failed with exit code $LASTEXITCODE"
    }
}

function Invoke-RemoteBash {
    param([string]$Script)
    $clean = $Script -replace "`r", ""
    $clean | & ssh.exe @SshArgs $Remote "tr -d '\015' | bash -s"
    Assert-Exit "remote bash"
}

function Invoke-Push {
    if (-not (Test-Path -LiteralPath $LocalPov)) {
        throw "local pov directory not found: $LocalPov"
    }

    $files = @(Get-ChildItem -LiteralPath $LocalPov -Recurse -File -Force | Where-Object {
        $rel = $_.FullName.Substring($LocalPov.Length).TrimStart('\', '/')
        ($rel -notmatch '(^|[\\/])__pycache__([\\/]|$)') -and ($_.Name -notlike '.env*')
    })
    Write-Output "PUSH files=$($files.Count) from $LocalPov"

    $dirs = New-Object System.Collections.Generic.List[string]
    [void]$dirs.Add($RemotePov)
    foreach ($file in $files) {
        $rel = $file.FullName.Substring($LocalPov.Length).TrimStart('\', '/') -replace '\\', '/'
        $remoteFile = "$RemotePov/$rel"
        $remoteDir = $remoteFile -replace '/[^/]+$', ''
        if (-not $dirs.Contains($remoteDir)) {
            [void]$dirs.Add($remoteDir)
        }
    }

    $mkdir = "set -eu`n"
    foreach ($dir in $dirs) {
        $mkdir += "mkdir -p '$dir'`n"
    }
    Invoke-RemoteBash $mkdir

    foreach ($file in $files) {
        $rel = $file.FullName.Substring($LocalPov.Length).TrimStart('\', '/') -replace '\\', '/'
        $remoteFile = "$RemotePov/$rel"
        & scp.exe @SshArgs -- $file.FullName "${Remote}:${remoteFile}"
        Assert-Exit "scp $rel"
        Write-Output "PUSH $rel"
    }

    $fix = @'
set -eu
root=/hc550x10rz2-01/tmp/ds-can-pov/code/pov
find "$root" -type f -name '*.sh' -print0 | while IFS= read -r -d '' f; do
  sed -i 's/\r$//' "$f"
  chmod +x "$f"
done
echo PUSH_CHMOD_OK
'@
    Invoke-RemoteBash $fix
    Write-Output "PUSH ok -> $RemotePov"
}

function Invoke-Pull {
    $localResults = Join-Path $Workspace 'results\remote'
    New-Item -ItemType Directory -Force -Path $localResults | Out-Null

    $countRaw = & ssh.exe @SshArgs $Remote "find '$RemoteRoot/results' -type f | wc -l"
    Assert-Exit "count remote results"
    $countText = ($countRaw | Select-Object -Last 1).ToString().Trim()
    $count = 0
    [void][int]::TryParse($countText, [ref]$count)
    if ($count -le 0) {
        Write-Output "PULL nothing: remote results has no files"
        return
    }

    $stage = Join-Path $env:TEMP ("ds-can-pov-pull-" + $PID)
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
    New-Item -ItemType Directory -Path $stage | Out-Null
    & scp.exe @SshArgs -r "${Remote}:${RemoteRoot}/results" $stage
    Assert-Exit "scp pull results"
    $src = Join-Path $stage 'results'
    Copy-Item -Path (Join-Path $src '*') -Destination $localResults -Recurse -Force
    Remove-Item -LiteralPath $stage -Recurse -Force
    Write-Output "PULL ok -> $localResults ($count files)"
}

$doPush = $Push.IsPresent -or (-not $Pull.IsPresent)
$doPull = $Pull.IsPresent

if ($doPush) {
    Invoke-Push
}
if ($doPull) {
    Invoke-Pull
}
