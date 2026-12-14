Set-StrictMode -Version Latest

function Get-AgentEnvironment {
    param(
        [ValidateSet('codex', 'claude', 'gemini', 'grok', 'agy')][string] $Agent,
        [ValidateSet('default', 'work', 'personal')][string] $Account,
        [string] $StateRoot = (Join-Path $env:USERPROFILE '.local/share/developer-os')
    )

    if ($Agent -eq 'agy' -and $Account -ne 'default') {
        throw 'Antigravity account isolation needs a documented provider mechanism. Use Gemini with an isolated account, or a separate Windows user for Antigravity.'
    }

    $variables = @{}
    $profileRoot = Join-Path $StateRoot "profiles/$Agent/$Account"
    if ($Account -ne 'default') {
        $configVariable = @{
            codex = 'CODEX_HOME'
            claude = 'CLAUDE_CONFIG_DIR'
            gemini = 'GEMINI_CLI_HOME'
            grok = 'GROK_HOME'
        }[$Agent]
        $variables[$configVariable] = $profileRoot
    }
    $variables['TOKENECONOMIZER_HOME'] = Join-Path $StateRoot "learning/$Agent/$Account"
    $variables['TE_MICROSKILLS'] = 'envfacts'
    $variables['TE_TOOLPRUNE'] = 'propose'
    $variables['TE_LOOPGUARD'] = 'off'
    return $variables
}

function Get-AgentCommand {
    param([string] $Agent)

    # The standalone Codex installer has its own location beside the desktop app.
    $standaloneCodex = Join-Path $env:USERPROFILE '.local/bin/codex.exe'
    if ($Agent -eq 'codex' -and (Test-Path -LiteralPath $standaloneCodex)) {
        return $standaloneCodex
    }
    $command = Get-Command $Agent -CommandType Application, ExternalScript -ErrorAction Stop | Select-Object -First 1
    return $command.Source
}
