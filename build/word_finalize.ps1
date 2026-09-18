$ErrorActionPreference = 'Stop'
$src = 'E:\mycode\CUGB-MS-thesis\build\ms_post.docx'
$dst = 'E:\mycode\CUGB-MS-thesis\第二章.docx'
$pdf = 'E:\mycode\CUGB-MS-thesis\build\ms_word_preview.pdf'

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($src, $false, $false)
    # 更新所有域与目录
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    $doc.Fields.Update() | Out-Null
    $doc.SaveAs2($dst, 16)  # wdFormatDocumentDefault (.docx)
    $doc.ExportAsFixedFormat($pdf, 17)  # wdExportFormatPDF
    $doc.Close($false)
    Write-Output "saved: $dst"
} finally {
    $word.Quit()
}
