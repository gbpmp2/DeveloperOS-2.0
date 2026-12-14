#Requires -Version 7.0
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'AgentEnvironment.ps1')
foreach ($agent in @('codex', 'claude', 'gemini', 'grok', 'agy')) {
    try {
        $commandPath = Get-AgentCommand $agent
        $version = & $commandPath --version 2>$null | Select-Object -First 1
        [PSCustomObject]@{ Agent = $agent; Version = $version; Command = $commandPath }
    } catch {
        [PSCustomObject]@{ Agent = $agent; Version = 'Unavailable'; Command = '' }
    }
}
