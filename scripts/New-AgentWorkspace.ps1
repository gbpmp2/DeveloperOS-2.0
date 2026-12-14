#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Repository,
    [Parameter(Mandatory)][ValidateSet('codex', 'claude', 'gemini', 'grok', 'agy')][string] $Agent,
    [Parameter(Mandatory)][ValidatePattern('^[a-z][a-z0-9-]{0,47}$')][string] $Task,
    [string] $Base = 'HEAD'
)
$ErrorActionPreference = 'Stop'
$repositoryPath = (Resolve-Path -LiteralPath $Repository).Path
$root = & git -C $repositoryPath rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { throw 'Repository is not a Git checkout.' }
$root = [IO.Path]::GetFullPath($root.Trim())
$branch = "agent/$Agent/$Task"
$parent = Join-Path (Split-Path $root -Parent) ((Split-Path $root -Leaf) + '-workspaces')
$target = Join-Path $parent "$Agent-$Task"
if (Test-Path -LiteralPath $target) { throw "Workspace already exists at $target. Reuse it or choose a different task." }
$baseCommit = & git -C $root rev-parse --verify --end-of-options "$Base^{commit}" 2>$null
if ($LASTEXITCODE -ne 0) { throw "Base revision does not exist: $Base" }
New-Item -ItemType Directory -Path $parent -Force | Out-Null
& git -C $root worktree add -b $branch $target $baseCommit.Trim() | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Git could not create the workspace. Existing branches and files were preserved.' }
[PSCustomObject]@{ Workspace = $target; Branch = $branch; Base = $Base }
