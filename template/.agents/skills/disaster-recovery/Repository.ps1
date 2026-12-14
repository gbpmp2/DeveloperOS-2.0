#Requires -Version 7.0
param(
    [Parameter(Mandatory,Position=0)][ValidateSet('Backup','Restore')][string]$Mode,
    [Parameter(Mandatory,Position=1)][string]$Source,
    [Parameter(Mandatory,Position=2)][string]$Destination,
    [Parameter(Position=3)][string]$Digest
)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $Destination) { throw 'Choose a new destination.' }
if ($Source -match '^https?://[^/]*@') { throw 'Use a credential helper.' }
if ($Mode -eq 'Restore' -and (!$Digest -or !(Test-Path -LiteralPath $Source -PathType Container))) {
    throw 'Restore requires a local snapshot and trusted digest.'
}
git clone --mirror --no-local -- $Source $Destination
if ($LASTEXITCODE) { throw 'Mirror clone failed.' }
git -C $Destination config --remove-section remote.origin
if ($LASTEXITCODE) { throw 'Failed to detach mirror from source.' }
git -C $Destination fsck --full --strict
if ($LASTEXITCODE) { throw 'Object validation failed.' }
$head = git -C $Destination rev-parse --verify HEAD
if ($LASTEXITCODE) { throw 'Missing HEAD.' }
$refs = git -C $Destination show-ref --head
if ($LASTEXITCODE) { throw 'Cannot list refs.' }
$bytes = [Text.Encoding]::UTF8.GetBytes(($refs -join [char]10))
$hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes))
if ($Mode -eq 'Restore' -and $hash -ne $Digest) { throw 'Ref digest mismatch.' }
[pscustomobject]@{ Head = $head; Digest = $hash }
