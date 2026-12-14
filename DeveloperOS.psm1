$script:Launcher = Join-Path $PSScriptRoot 'scripts/Start-Agent.ps1'

function codex-work { & $script:Launcher -Agent codex -Account work -Workspace $PWD.Path -CliArguments $args }
function codex-personal { & $script:Launcher -Agent codex -Account personal -Workspace $PWD.Path -CliArguments $args }
function claude-work { & $script:Launcher -Agent claude -Account work -Workspace $PWD.Path -CliArguments $args }
function claude-personal { & $script:Launcher -Agent claude -Account personal -Workspace $PWD.Path -CliArguments $args }
function gemini-work { & $script:Launcher -Agent gemini -Account work -Workspace $PWD.Path -CliArguments $args }
function gemini-personal { & $script:Launcher -Agent gemini -Account personal -Workspace $PWD.Path -CliArguments $args }
function grok-work { & $script:Launcher -Agent grok -Account work -Workspace $PWD.Path -CliArguments $args }
function grok-personal { & $script:Launcher -Agent grok -Account personal -Workspace $PWD.Path -CliArguments $args }

Export-ModuleMember -Function codex-work, codex-personal, claude-work, claude-personal, gemini-work, gemini-personal, grok-work, grok-personal
