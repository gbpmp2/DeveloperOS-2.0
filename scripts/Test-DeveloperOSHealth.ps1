#Requires -Version 7.0
param([switch]$Live)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    python -B template/factory/ecc.py health
    if ($LASTEXITCODE) { throw 'Configuration or catalog check failed' }
    $testRoot = Join-Path ([IO.Path]::GetTempPath()) ("devos-health-" + [guid]::NewGuid())
    & "$PSScriptRoot/Initialize-Product.ps1" -Name HealthCheck -Destination $testRoot
    python -B scripts/check_product.py $testRoot
    if ($LASTEXITCODE) { throw 'Product check failed' }
    & "$PSScriptRoot/Test-Plugins.ps1"
    git status -sb
    if ($Live) {
        . "$PSScriptRoot/AgentEnvironment.ps1"
        . "$PSScriptRoot/Plugins.ps1"
        & "$PSScriptRoot/Show-Status.ps1"
        foreach ($name in 'codex','claude') {
            try {
                $status = Get-SuperpowersStatus $name (Get-AgentCommand $name) (Get-AgentEnvironment -Agent $name -Account default)
                Write-Output "$name Superpowers = $status"
            } catch { Write-Output "$name plugin status unavailable" }
        }
        $remote = git ls-remote origin refs/heads/main
        if ($LASTEXITCODE) { throw 'Cannot reach main' }
        $head = git rev-parse HEAD
        Write-Output "HEAD matches remote main = $($remote.StartsWith($head))"
        if (Get-Command gh -ErrorAction SilentlyContinue) {
            gh auth status *> $null
            Write-Output "GitHub CLI authenticated = $($LASTEXITCODE -eq 0)"
            if (!$LASTEXITCODE) { gh run list --limit 5 --json status,conclusion,workflowName }
        }
    }
} finally { Pop-Location }
