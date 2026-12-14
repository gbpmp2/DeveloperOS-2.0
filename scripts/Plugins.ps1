$pluginPins = Get-Content -Raw (Join-Path $PSScriptRoot 'plugins.json') | ConvertFrom-Json

function Get-PinnedPlugin {
    param([string]$Root, [string]$Name)
    $pin = $pluginPins.$Name
    if ($pin.sha -cnotmatch '^[a-f0-9]{40}$' -or $pin.repo -notmatch '^[\w.-]+/[\w.-]+$') { throw "Invalid pin for $Name" }
    $path = Join-Path $Root "$Name-$($pin.sha)"
    if (!(Test-Path -LiteralPath $path)) {
        $stage = Join-Path $Root ([guid]::NewGuid().ToString("N"))
        git -c core.longpaths=true init -q $stage
        if ($LASTEXITCODE) { throw "Cannot initialize $stage" }
        if ($IsWindows) { git -C $stage config core.longpaths true }
        git -C $stage fetch -q --depth=1 "https://github.com/$($pin.repo).git" $pin.sha
        if ($LASTEXITCODE) { throw "Cannot fetch $Name" }
        git -C $stage checkout -q --detach $pin.sha
        if ($LASTEXITCODE) { throw "Cannot check out $Name" }
        [IO.Directory]::Move($stage, $path)
    }
    $head = git -C $path rev-parse HEAD
    if ($LASTEXITCODE -or $head -cne $pin.sha) { throw "Wrong revision in $path" }
    $dirty = git -C $path status --porcelain --ignored
    if ($LASTEXITCODE -or $dirty) { throw "Review local changes in $path before installation" }
    return $path.Replace('\','/')
}

function Test-SuperpowersSource {
    param([string]$Root)
    foreach ($file in '.codex-plugin/plugin.json','.claude-plugin/plugin.json','.antigravity-plugin/plugin.json','gemini-extension.json') {
        $manifest = Get-Content -Raw (Join-Path $Root $file) | ConvertFrom-Json
        if ($manifest.name -ne 'superpowers' -or $manifest.version -ne $pluginPins.superpowers.version) { throw "Unexpected $file" }
    }
    foreach ($file in '.agents/plugins/marketplace.json','.claude-plugin/marketplace.json') {
        $market = Get-Content -Raw (Join-Path $Root $file) | ConvertFrom-Json
        if ($market.name -ne 'superpowers-dev' -or $market.plugins.name -notcontains 'superpowers') { throw "Unexpected $file" }
    }
    foreach ($skill in 'brainstorming','writing-plans','test-driven-development','executing-plans','systematic-debugging','requesting-code-review','receiving-code-review','verification-before-completion','finishing-a-development-branch') {
        if (!(Test-Path -LiteralPath (Join-Path $Root "skills/$skill/SKILL.md") -PathType Leaf)) { throw "Missing upstream skill $skill" }
    }
}

function Read-SuperpowersStatus {
    param([string]$Listing)
    $clean = $Listing -replace '\x1b\[[0-9;]*m',''
    $rows = @($clean -split '\r?\n' | Where-Object { $_ -notmatch 'not installed' })
    for ($i = 0; $i -lt $rows.Count; $i++) {
        if ($rows[$i] -notmatch '^[^a-z0-9./\\]*superpowers(?:@[\w.-]+|-[\da-f]+:)?(?:\s|$)') { continue }
        $block = $rows[$i]
        for ($j = $i+1; $j -lt $rows.Count -and $rows[$j] -match '^\s+(Version|Status|Scope|Enabled.*):'; $j++) { $block += ' ' + $rows[$j] }
        if ($block -match '\bdisabled\b|Enabled[^:]*:\s*false') { return 'disabled' }
        if ($block -notmatch '\benabled\b') { return 'present-unverified' }
        if ($block -notmatch '(?:Version:\s*|enabled\s+|\(v?)(\d+\.\d+\.\d+)(?=\s|\)|$)') { return 'present-unverified' }
        if ($Matches[1] -ne $pluginPins.superpowers.version) { return "mismatch ($($Matches[1]))" }
        return 'ready'
    }
    return 'not-detected'
}

function Get-SuperpowersStatus {
    param($Agent, $CommandPath, $ChildEnvironment)
    $start = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path)
    $start.UseShellExecute = $false
    $start.RedirectStandardOutput = $start.RedirectStandardError = $start.RedirectStandardInput = $true
    $start.WorkingDirectory = $PSScriptRoot
    $group = if ($Agent -eq 'gemini') { 'extensions' } else { 'plugin' }
    foreach ($arg in '-NoProfile','-File',(Join-Path $PSScriptRoot 'Invoke-Agent.ps1'),$CommandPath,$group,'list') { $start.ArgumentList.Add($arg) }
    if ($Agent -eq 'codex') {
        $start.ArgumentList.Add('--json')
        # Restrict known local registrations so a remote catalog timeout cannot hide them.
        $profileDir = $ChildEnvironment['CODEX_HOME'] ?? $env:CODEX_HOME ?? (Join-Path $HOME '.codex')
        $config = Join-Path $profileDir 'config.toml'
        if ((Test-Path -LiteralPath $config) -and (Select-String -LiteralPath $config -Quiet -Pattern '^\[marketplaces\.superpowers-dev\]')) {
            $start.ArgumentList.Add('--marketplace')
            $start.ArgumentList.Add('superpowers-dev')
        }
    }
    foreach ($entry in $ChildEnvironment.GetEnumerator()) { $start.Environment[$entry.Key] = $entry.Value }
    foreach ($key in 'OPENAI_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','GEMINI_API_KEY','GOOGLE_API_KEY','GOOGLE_APPLICATION_CREDENTIALS','XAI_API_KEY') { $start.Environment.Remove($key) | Out-Null }
    $proc = [Diagnostics.Process]::Start($start)
    try {
        $proc.StandardInput.Close()
        $output = $proc.StandardOutput.ReadToEndAsync()
        $errors = $proc.StandardError.ReadToEndAsync()
        if (!$proc.WaitForExit(10000)) { $proc.Kill($true); return 'unknown' }
        if ($proc.ExitCode -or !$output.Wait(1000)) { return 'unknown' }
        if ($Agent -eq 'codex') {
            try {
                $catalog = $output.Result | ConvertFrom-Json -ErrorAction Stop
                $found = @($catalog.installed | Where-Object { $_.name -eq 'superpowers' })
                if (!$found.Count) { return 'not-detected' }
                if ($found.Count -ne 1) { return 'present-unverified' }
                if (!$found[0].enabled) { return 'disabled' }
                if ($found[0].version -ne $pluginPins.superpowers.version) { return "mismatch ($($found[0].version))" }
                return 'ready'
            } catch { return 'unknown' }
        }
        return Read-SuperpowersStatus $output.Result
    } finally { $proc.Dispose() }
}
