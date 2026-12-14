#Requires -Version 7.0
param([string] $Workspace)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Split-Path $PSScriptRoot -Parent
foreach ($file in @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.ps1') + @(Get-Item (Join-Path $root 'DeveloperOS.psm1'))) {
    $tokens = $null
    $parseErrors = $null
    [Management.Automation.Language.Parser]::ParseFile($file.FullName, [ref] $tokens, [ref] $parseErrors) | Out-Null
    if ($parseErrors) { throw "PowerShell syntax failed in $($file.Name): $parseErrors" }
}
. (Join-Path $PSScriptRoot 'AgentEnvironment.ps1')
foreach ($agent in @('codex', 'claude', 'gemini', 'grok')) {
    $work = Get-AgentEnvironment -Agent $agent -Account work
    $personal = Get-AgentEnvironment -Agent $agent -Account personal
    if ($work['TOKENECONOMIZER_HOME'] -eq $personal['TOKENECONOMIZER_HOME']) { throw 'Learning state collided.' }
    $key = @{ codex = 'CODEX_HOME'; claude = 'CLAUDE_CONFIG_DIR'; gemini = 'GEMINI_CLI_HOME'; grok = 'GROK_HOME' }[$agent]
    if ($work[$key] -eq $personal[$key]) { throw 'Account state collided.' }
    if ((Get-AgentEnvironment -Agent $agent -Account default).ContainsKey($key)) { throw 'Default account was overridden.' }
}
$rejected = $false
try { Get-AgentEnvironment -Agent agy -Account work | Out-Null } catch { $rejected = $true }
if (-not $rejected) { throw 'Unverified Antigravity account isolation was enabled.' }
foreach ($file in @('AGENTS.md', 'STATUS.md', 'HANDOFF.md', 'factory/context.py', 'factory/handoff.py', 'factory/worker_tools.py', 'DOMAIN.md', 'DESIGN.md', 'docs/operating-principles.md', 'CLAUDE.md', 'GEMINI.md', '.gitignore')) {
    if (-not (Test-Path -LiteralPath (Join-Path $root "template/$file"))) { throw "Missing template file $file" }
}
Write-Output 'Passed syntax, independent account state, default-account preservation, and template checks.'

if ($Workspace) {
    $temporaryRoot = Join-Path ([IO.Path]::GetTempPath()) ('developer-os-' + [guid]::NewGuid().ToString('N'))
    $mockDirectory = Join-Path $temporaryRoot 'mock cli'
    New-Item -ItemType Directory -Path $mockDirectory -Force | Out-Null
    try {
        $mock = @'
if ($env:ANTHROPIC_API_KEY) { throw 'Inherited API key reached isolated account.' }
if ($env:CLAUDE_CONFIG_DIR -notlike '*/profiles/claude/work' -and $env:CLAUDE_CONFIG_DIR -notlike '*\profiles\claude\work') { throw 'Incorrect account directory.' }
if ($args[0] -eq 'plugin' -and $args[1] -eq 'list') { exit 0 }
if ($args[0] -cne 'argument with spaces & $()') { throw 'CLI arguments changed.' }
Write-Output 'Child account and argument forwarding verified.'
exit 0
'@
        [IO.File]::WriteAllText((Join-Path $mockDirectory 'claude.ps1'), $mock)
        $before = [Environment]::GetEnvironmentVariable('CLAUDE_CONFIG_DIR', 'Process')
        $start = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path)
        $start.UseShellExecute = $false
        foreach ($argument in @('-NoProfile', '-File', (Join-Path $PSScriptRoot 'Start-Agent.ps1'), '-Agent', 'claude', '-Account', 'work', '-Workspace', $Workspace, '-CliArguments', 'argument with spaces & $()')) {
            $start.ArgumentList.Add($argument)
        }
        $start.Environment['PATH'] = $mockDirectory + [IO.Path]::PathSeparator + $start.Environment['PATH']
        $start.Environment['ANTHROPIC_API_KEY'] = 'test-only-placeholder'
        $process = [Diagnostics.Process]::Start($start)
        $process.WaitForExit()
        if ($process.ExitCode -ne 0) { throw 'Integrated launcher verification failed.' }
        if ([Environment]::GetEnvironmentVariable('CLAUDE_CONFIG_DIR', 'Process') -cne $before) { throw 'Parent shell environment changed.' }
    } finally {
        $resolvedRoot = [IO.Path]::GetFullPath($temporaryRoot)
        $expectedParent = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
        if ((Split-Path $resolvedRoot -Parent).TrimEnd('\') -eq $expectedParent.TrimEnd('\') -and (Split-Path $resolvedRoot -Leaf) -match '^developer-os-[a-f0-9]{32}$') {
            Remove-Item -LiteralPath $resolvedRoot -Recurse -Force
        }
    }
}
