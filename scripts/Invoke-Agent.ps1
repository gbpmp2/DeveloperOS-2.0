#Requires -Version 7.0
param([string] $CommandPath)
$ErrorActionPreference = 'Stop'
& $CommandPath @args
exit $LASTEXITCODE
