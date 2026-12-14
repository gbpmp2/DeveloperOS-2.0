#Requires -Version 7.0
param([switch]$Fetch)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'Plugins.ps1')
$v = $pluginPins.superpowers.version
$cases = @(
    @("> superpowers@claude-plugins-official{NL}    Version: $v{NL}    Status: enabled", 'ready'),
    @("superpowers@superpowers-dev installed, enabled 0.0.1", 'mismatch (0.0.1)'),
    @('superpowers-158cd9f4: superpowers [local: path]', 'present-unverified'),
    @('- superpowers (enabled)', 'present-unverified'),
    @("superpowers (v$v){NL}  Enabled (user): false", 'disabled'),
    @("superpowers@dev installed, disabled $v", 'disabled'),
    @("superpowers@other not installed $v", 'not-detected'),
    @("other-superpowers enabled $v", 'not-detected')
)
foreach ($case in $cases) {
    $actual = Read-SuperpowersStatus ($case[0].Replace('{NL}',[Environment]::NewLine))
    if ($actual -ne $case[1]) { throw "Unexpected status $actual for $($case[0])" }
}
$root = Join-Path ([IO.Path]::GetTempPath()) ('devos-plugins-' + [guid]::NewGuid())
New-Item -ItemType Directory $root | Out-Null
$mock = Join-Path $root 'mock.ps1'
@(
    'if (($args -join " ") -ne "plugin list --json" -or $env:OPENAI_API_KEY) { exit 1 }'
    'Write-Output (@{ installed = @(@{ name = "superpowers"; enabled = $true; version = $env:TEST_VERSION }) } | ConvertTo-Json -Depth 4)'
    'exit 0'
) | Set-Content $mock
if ((Get-SuperpowersStatus codex $mock @{CODEX_HOME=$root; TEST_VERSION=$v; OPENAI_API_KEY='fake'}) -ne 'ready') { throw 'Codex JSON check failed' }
if ((Get-SuperpowersStatus codex $mock @{CODEX_HOME=$root; TEST_VERSION='0.1.2'}) -ne 'mismatch (0.1.2)') { throw 'Codex drift undetected' }
if ((Get-SuperpowersStatus claude $mock @{}) -ne 'unknown') { throw 'CLI errors must remain unknown' }
Write-Output 'Passed status, version drift, CLI failure and account environment checks.'
if ($Fetch) {
    $source = Get-PinnedPlugin $root superpowers
    Test-SuperpowersSource $source
    $economizer = Get-PinnedPlugin $root TokenEconomizer
    $bundle = Join-Path $root 'bundle'
    python -B (Join-Path $economizer 'scripts/build_plugin.py') --out $bundle
    if ($LASTEXITCODE -or !(Test-Path (Join-Path $bundle 'tokeneconomizer/lib/tokeneconomizer'))) { throw 'Plugin bundle failed' }
    Set-Content (Join-Path $source 'unexpected.txt') 'unexpected'
    $rejected = $false
    try { Get-PinnedPlugin $root superpowers | Out-Null } catch { $rejected = $_.Exception.Message -like 'Review local changes*' }
    if (!$rejected) { throw 'Modified vendor checkout accepted' }
    Write-Output "Verified Superpowers $v manifests, engineering skills, cache integrity and TokenEconomizer build."
}
