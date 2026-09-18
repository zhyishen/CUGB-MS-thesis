$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject KWPS.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open('E:\mycode\CUGB-MS-thesis\2025修改：正文.doc', $false, $true)
    $doc.SaveAs2('E:\mycode\CUGB-MS-thesis\build\zhengwen.docx', 12)  # wdFormatXMLDocument (.docx)
    $doc.Close($false)
    $doc2 = $word.Documents.Open('E:\mycode\CUGB-MS-thesis\2025修改：附件1-11.doc', $false, $true)
    $doc2.SaveAs2('E:\mycode\CUGB-MS-thesis\build\fujian.docx', 12)
    $doc2.Close($false)
    Write-Output 'CONVERT_OK'
} finally {
    $word.Quit()
}
