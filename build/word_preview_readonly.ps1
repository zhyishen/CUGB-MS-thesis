$ErrorActionPreference = 'Stop'
# 只读打开 ms.docx，导出预览 PDF，不保存、不修改原文档
$src = 'E:\mycode\CUGB-MS-thesis\ms.docx'
$pdf = 'E:\mycode\CUGB-MS-thesis\build\ms_preview_fig21.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($src, $false, $true)   # ReadOnly=true
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close($false)
    Write-Output "preview exported"
} finally {
    $word.Quit()
}
