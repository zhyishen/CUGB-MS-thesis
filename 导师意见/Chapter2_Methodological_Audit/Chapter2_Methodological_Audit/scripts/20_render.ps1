$ErrorActionPreference='Stop'
$base=Split-Path -Parent $PSScriptRoot
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
$word.AutomationSecurity=3
try {
 foreach($name in @('01_Chapter2_Audit_Report','11_Recommended_Analysis_Plan')){
  $file=Join-Path $base ($name+'.docx')
  if(Test-Path -LiteralPath $file){
   $doc=$word.Documents.Open($file,$false,$true,$false)
   try {
    $doc.Repaginate()
    Write-Output ($name+'  '+$doc.ComputeStatistics(2))
    $doc.ExportAsFixedFormat((Join-Path $base ('logs\'+$name+'.pdf')),17)
   } finally {$doc.Close(0)}
  }
 }
} finally {$word.Quit(0)}
