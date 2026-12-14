#Requires -Version 7.0
param(
    [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string] $Name,
    [Parameter(Mandatory)][string] $Destination
)
$ErrorActionPreference = 'Stop'
$target = [IO.Path]::GetFullPath($Destination)
if (Test-Path -LiteralPath $target) { throw 'Choose a new directory so existing product files are preserved.' }
$template = Join-Path (Split-Path $PSScriptRoot -Parent) 'template'
New-Item -ItemType Directory -Path $target | Out-Null
Get-ChildItem -LiteralPath $template -Force | Copy-Item -Destination $target -Recurse
foreach ($file in @('AGENTS.md', 'DESIGN.md')) {
    $instructions = Join-Path $target $file
    $content = [IO.File]::ReadAllText($instructions).Replace('{{PRODUCT_NAME}}', $Name)
    [IO.File]::WriteAllText($instructions, $content)
}
& git -C $target init --initial-branch=main
if ($LASTEXITCODE -ne 0) { throw 'Template copied but Git initialization failed.' }
Write-Output "Created $Name at $target. Fill in product context and commands before coding."
