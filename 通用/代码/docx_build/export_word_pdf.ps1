param(
    [Parameter(Mandatory=$true)][string]$InPath,
    [Parameter(Mandatory=$true)][string]$OutPath
)
# Export a Word document to PDF with the locally installed Microsoft Word.
$ErrorActionPreference = 'Stop'
$inFull = (Resolve-Path -LiteralPath $InPath).Path
$outFull = [IO.Path]::GetFullPath((Join-Path (Get-Location) $OutPath))
$app = $null
$doc = $null
try {
    $app = New-Object -ComObject Word.Application
    $app.Visible = $false
    $app.DisplayAlerts = 0
    $doc = $app.Documents.Open($inFull, $false, $false)
    $doc.Repaginate()
    $doc.Fields.Update()
    # 17 = wdExportFormatPDF
    $doc.ExportAsFixedFormat($outFull, 17)
    Write-Output ("WORD_PAGES=" + $doc.ComputeStatistics(2))
    $doc.Close($false)
    $doc = $null
    $app.Quit()
    $app = $null
} finally {
    if ($doc -ne $null) { try { $doc.Close($false) } catch {} }
    if ($app -ne $null) { try { $app.Quit() } catch {} }
}
Write-Output ("PDF=" + $outFull)
