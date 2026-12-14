param(
    [Parameter(Mandatory=$true)][string]$InPath,
    [Parameter(Mandatory=$true)][string]$OutPath
)
$ErrorActionPreference = 'Stop'
$before = @(Get-Process -Name wps -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$app = New-Object -ComObject KWps.Application
$app.Visible = $false
$doc = $app.Documents.Open((Resolve-Path $InPath).Path, $false, $true)
$doc.ExportAsFixedFormat($OutPath, 17)
# WPS COM sometimes keeps a headless instance alive after export; stop only
# the WPS processes started by this export.
$after = Get-Process -Name wps -ErrorAction SilentlyContinue | Where-Object { $_.Id -notin $before }
foreach ($p in $after) { try { Stop-Process -Id $p.Id -Force } catch {} }
Write-Output ("WPS_PDF " + $OutPath)
