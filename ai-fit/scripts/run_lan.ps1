# Run from PowerShell: .\scripts\run_lan.ps1
# The GPU stays private on localhost; only the web application serves LAN clients.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$lanAdapters = @(Get-NetIPConfiguration | Where-Object {
    $_.IPv4DefaultGateway -and $_.InterfaceAlias -like '*Wi-Fi*'
})
if ($lanAdapters.Count -ne 1) {
    throw 'Cannot select one Wi-Fi adapter. Use run_local.py --lan-ip with the laptop private IPv4 address.'
}
$lanAddress = @($lanAdapters[0].IPv4Address.IPAddress | Where-Object { $_ -notlike '169.254.*' })
if ($lanAddress.Count -ne 1) { throw 'Cannot select one Wi-Fi IPv4 address.' }
& (Join-Path $projectRoot '.gpu-runtime\Scripts\python.exe') -u (Join-Path $PSScriptRoot 'run_local.py') --lan-ip $lanAddress[0]
exit $LASTEXITCODE
