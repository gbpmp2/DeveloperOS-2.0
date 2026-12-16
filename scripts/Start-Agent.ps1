#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('codex', 'claude', 'gemini', 'grok', 'agy')][string] $Agent,
    [ValidateSet('default', 'work', 'personal')][string] $Account = 'default',
    [Parameter(Mandatory)][string] $Workspace,
    [string[]] $CliArguments = @(),
    [switch] $VerifySession,
    [switch] $CheckOnly
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'AgentEnvironment.ps1')

$workspacePath = (Resolve-Path -LiteralPath $Workspace).Path
$gitRoot = & git -C $workspacePath rev-parse --show-toplevel 2>$null
if ($LASTEXITCODE -ne 0 -or -not $gitRoot) { throw 'Workspace must be an existing Git checkout.' }
$workspacePath = [IO.Path]::GetFullPath($gitRoot.Trim())
$gitDirectory = Join-Path $workspacePath '.git'
if (-not (Test-Path -LiteralPath $gitDirectory -PathType Leaf)) {
    throw 'Choose a linked Git worktree. Create one with New-AgentWorkspace.ps1.'
}

$commandPath = Get-AgentCommand $Agent
$childEnvironment = Get-AgentEnvironment -Agent $Agent -Account $Account
. (Join-Path $PSScriptRoot 'Plugins.ps1')
$spStatus = Get-SuperpowersStatus $Agent $commandPath $childEnvironment
if ($spStatus -ne 'ready') {
    Write-Warning "Superpowers $spStatus for $Agent/$Account. Expected $($pluginPins.superpowers.version). Follow AGENTS.md manually. See Install-AgentPlugins.ps1 -Agent $Agent -Account $Account -SuperpowersOnly."
}
if ($CheckOnly) {
    [PSCustomObject]@{ Agent = $Agent; Account = $Account; Workspace = $workspacePath; Command = $commandPath; Environment = $childEnvironment; Superpowers = $spStatus }
    return
}

foreach ($entry in $childEnvironment.GetEnumerator()) {
    if ($entry.Key -in @('CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'GEMINI_CLI_HOME', 'GROK_HOME', 'TOKENECONOMIZER_HOME')) {
        New-Item -ItemType Directory -Path $entry.Value -Force | Out-Null
    }
}

$start = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path)
$start.UseShellExecute = $false
$start.WorkingDirectory = $workspacePath
$start.ArgumentList.Add('-NoLogo')
$start.ArgumentList.Add('-NoProfile')
$start.ArgumentList.Add('-File')
$start.ArgumentList.Add((Join-Path $PSScriptRoot 'Invoke-Agent.ps1'))
$start.ArgumentList.Add($commandPath)
foreach ($argument in $CliArguments) { $start.ArgumentList.Add($argument) }
foreach ($entry in $childEnvironment.GetEnumerator()) { $start.Environment[$entry.Key] = $entry.Value }
if ($Account -ne 'default') {
    # Avoid falling back to an inherited API key or the parent agent's account.
    foreach ($key in @('OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'GEMINI_API_KEY', 'GOOGLE_API_KEY', 'GOOGLE_APPLICATION_CREDENTIALS', 'XAI_API_KEY')) {
        $start.Environment.Remove($key) | Out-Null
    }
}
$gitPath = & git -C $workspacePath rev-parse --absolute-git-dir
if ($LASTEXITCODE -ne 0) { throw 'Unable to determine the worktree state directory.' }
$lockPath = Join-Path $gitPath.Trim() 'developer-os-session.lock'
try {
    $workspaceLock = [IO.File]::Open($lockPath, 'OpenOrCreate', 'ReadWrite', 'None')
} catch {
    throw 'Another Developer OS session is using this worktree. Choose a separate workspace.'
}
try {
    if ($VerifySession) {
        python -B "$PSScriptRoot/../template/factory/ecc.py" scan --checkout $workspacePath
        if ($LASTEXITCODE) { throw 'Agent configuration review required' }
        git -C $workspacePath status -sb
    }
    $process = [Diagnostics.Process]::Start($start)
    $process.WaitForExit()
    $exitCode = $process.ExitCode
    if ($VerifySession) {
        git -C $workspacePath status -sb
        git -C $workspacePath diff --check HEAD
        if ($LASTEXITCODE -and !$exitCode) { $exitCode = 1 }
        python -B "$PSScriptRoot/../template/factory/ecc.py" scan --checkout $workspacePath
        if ($LASTEXITCODE -and !$exitCode) { $exitCode = 1 }
    }
} finally {
    $workspaceLock.Dispose()
}
exit $exitCode
