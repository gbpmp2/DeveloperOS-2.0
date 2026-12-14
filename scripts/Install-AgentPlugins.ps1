#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('codex', 'claude', 'gemini', 'grok', 'agy')][string] $Agent,
    [ValidateSet('default', 'work', 'personal')][string] $Account = 'default',
    [switch] $SuperpowersOnly
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'AgentEnvironment.ps1')
$stateRoot = Join-Path $env:USERPROFILE '.local/share/developer-os'
$vendor = Join-Path $stateRoot 'vendor'
. (Join-Path $PSScriptRoot 'Plugins.ps1')
$commandPath = Get-AgentCommand $Agent
$childEnvironment = Get-AgentEnvironment -Agent $Agent -Account $Account
$status = Get-SuperpowersStatus $Agent $commandPath $childEnvironment
Write-Output "Superpowers for $Agent/$Account is $status. Target $($pluginPins.superpowers.version)."
if ($status -eq 'ready' -and ($SuperpowersOnly -or $Agent -eq 'gemini')) { return }
if ($status -notin 'ready','not-detected') {
    throw 'Check the account plugin list. Resolve disabled, conflicting or unverifiable installations before retrying. See README.md.'
}
$superpowers = Get-PinnedPlugin $vendor 'superpowers'
Test-SuperpowersSource $superpowers
$bundle = Join-Path $stateRoot "bundles/tokeneconomizer-$($pluginPins.TokenEconomizer.sha)"
if (!$SuperpowersOnly -and $Agent -ne 'gemini') {
    $economizer = Get-PinnedPlugin $vendor 'TokenEconomizer'
    if (!(Test-Path -LiteralPath (Join-Path $bundle 'tokeneconomizer/lib/tokeneconomizer'))) {
        $stage = "$bundle-$([guid]::NewGuid())"
        & python -B (Join-Path $economizer 'scripts/build_plugin.py') --out $stage
        if ($LASTEXITCODE) { throw 'TokenEconomizer bundle build failed.' }
        [IO.Directory]::Move($stage, $bundle)
    }
}
foreach ($entry in $childEnvironment.GetEnumerator()) {
    if ($entry.Key -in @('CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'GEMINI_CLI_HOME', 'GROK_HOME', 'TOKENECONOMIZER_HOME')) {
        New-Item -ItemType Directory -Force -Path $entry.Value | Out-Null
    }
}
switch ($Agent) {
    'codex' {
        $commands = @(
            ,@('plugin', 'marketplace', 'add', $superpowers)
            ,@('plugin', 'add', 'superpowers@superpowers-dev')
            ,@('plugin', 'marketplace', 'add', $bundle.Replace('\', '/'))
            ,@('plugin', 'add', 'tokeneconomizer@tokeneconomizer')
            ,@('plugin', 'list')
        )
    }
    'claude' {
        $commands = @(
            ,@('plugin', 'marketplace', 'add', $superpowers)
            ,@('plugin', 'install', 'superpowers@superpowers-dev')
            ,@('plugin', 'marketplace', 'add', $bundle.Replace('\', '/'))
            ,@('plugin', 'install', 'tokeneconomizer@tokeneconomizer')
            ,@('plugin', 'list')
        )
    }
    'grok' {
        $commands = @(
            ,@('plugin', 'install', $superpowers, '--trust')
            ,@('plugin', 'enable', 'superpowers')
            ,@('plugin', 'marketplace', 'add', $bundle.Replace('\', '/'))
            ,@('plugin', 'install', 'tokeneconomizer', '--trust')
            ,@('plugin', 'enable', 'tokeneconomizer')
            ,@('plugin', 'list')
        )
    }
    'gemini' {
        $commands = @(,@('extensions', 'install', $superpowers, '--consent'))
        Write-Output 'TokenEconomizer has no documented Gemini CLI adapter. Superpowers will be installed.'
    }
    'agy' {
        $commands = @(
            ,@('plugin', 'install', $superpowers)
            ,@('plugin', 'install', (Join-Path $bundle 'tokeneconomizer'))
            ,@('plugin', 'list')
        )
    }
}
foreach ($arguments in $commands) {
    if ($status -eq 'ready' -and ($arguments -join ' ') -match 'superpowers') { continue }
    if ($SuperpowersOnly -and ($arguments -join ' ') -match 'tokeneconomizer') { continue }
    $start = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path)
    $start.UseShellExecute = $false
    $start.WorkingDirectory = Split-Path $PSScriptRoot -Parent
    foreach ($argument in @('-NoLogo', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'Invoke-Agent.ps1'), $commandPath) + $arguments) {
        $start.ArgumentList.Add($argument)
    }
    foreach ($entry in $childEnvironment.GetEnumerator()) { $start.Environment[$entry.Key] = $entry.Value }
    if ($Account -ne 'default') {
        foreach ($key in 'OPENAI_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','GEMINI_API_KEY','GOOGLE_API_KEY','GOOGLE_APPLICATION_CREDENTIALS','XAI_API_KEY') { $start.Environment.Remove($key) | Out-Null }
    }
    if ($Agent -eq 'gemini') {
        # Consent is scoped to installation from the known upstream clone.
        $start.Environment['GEMINI_CLI_TRUST_WORKSPACE'] = 'true'
    }
    $process = [Diagnostics.Process]::Start($start)
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) { throw "$Agent plugin command failed. Inspect the output above before retrying." }
}
$after = Get-SuperpowersStatus $Agent $commandPath $childEnvironment
if ($after -in 'unknown','present-unverified') { Write-Warning "Verify Superpowers manually for $Agent/$Account ($after)." }
elseif ($after -ne 'ready') { throw "Superpowers check failed after installation ($after)." }
else { Write-Output 'Superpowers is enabled at the pinned version.' }
