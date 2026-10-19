$ErrorActionPreference = 'Stop'
# 规范定稿：分节 + 奇偶页眉 + 页码 + 图/表清单 + 目录更新
# 输入 build/ms_final.docx -> 输出根目录 第二章.docx
$src = 'E:\mycode\CUGB-MS-thesis\build\ms_finalB.docx'
$dst = 'E:\mycode\CUGB-MS-thesis\第二章.docx'
$pdf = 'E:\mycode\CUGB-MS-thesis\build\ms_word_preview.pdf'

$wdSectionBreakNextPage = 2
$wdHeaderFooterPrimary  = 1
$wdHeaderFooterEvenPages = 3
$wdAlignCenter = 1; $wdAlignRight = 2; $wdAlignLeft = 0
$wdPageNumberStyleArabic = 0; $wdPageNumberStyleUppercaseRoman = 1
$wdBorderBottom = -3
$wdLineStyleSingle = 1
$wdActiveEndPageNumber = 3
$wdFieldEmpty = -1
$wdPageBreak = 7
$wdLineSpaceExactly = 4

$HEADER_ODD  = '中国地质大学硕士专业学位论文（全日制）'
$HEADER_EVEN = '谌昌毅：基于多模型比较的湖泊水质时空演变分析与预测研究'

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0  # wdAlertsNone，避免模态对话框挂起
try {
    $doc = $word.Documents.Open($src, $false, $false)
    Write-Output 'step: opened'

    # ---------- 1. 定位“第一章”正文标题（排除目录条目）与分节 ----------
    $chap1 = $null
    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text.Trim()
        if (-not $t.StartsWith('第一章')) { continue }
        $sn = ''
        try { $sn = $p.Style.NameLocal } catch {}
        if ($sn -eq 'Heading 1' -or $sn -eq '标题 1') { $chap1 = $p; break }
    }
    if ($null -eq $chap1) { throw '第一章 heading not found' }

    $r = $chap1.Range.Duplicate
    $r.Collapse(1)  # wdCollapseStart
    $r.InsertBreak($wdSectionBreakNextPage)
    Write-Output 'step: section break'

    # ---------- 2. 奇偶页不同 ----------
    foreach ($sec in $doc.Sections) {
        $sec.PageSetup.OddAndEvenPagesHeaderFooter = $true
    }
    Write-Output 'step: oddeven done'
    $s1 = $doc.Sections.Item(1)   # 前置部分
    $s2 = $doc.Sections.Item(2)   # 正文起

    # ---------- 3. 前置部分：无页眉，页脚居中罗马页码 ----------
    foreach ($fk in @($wdHeaderFooterPrimary, $wdHeaderFooterEvenPages)) {
        $h = $s1.Headers.Item($fk)
        $h.LinkToPrevious = $false
        $h.Range.Text = ''
        $f = $s1.Footers.Item($fk)
        $f.LinkToPrevious = $false
        $fr = $f.Range; $fr.Text = ''
        $align = $wdAlignCenter
        $f.PageNumbers.NumberStyle = $wdPageNumberStyleUppercaseRoman
        $f.PageNumbers.RestartNumberingAtSection = $true
        $f.PageNumbers.StartingNumber = 1
        $doc.Fields.Add($fr, $wdFieldEmpty, 'PAGE') | Out-Null
        $fr2 = $f.Range
        $fr2.ParagraphFormat.Alignment = $align
        $fr2.Font.Name = '宋体'; $fr2.Font.Size = 10.5
    }

    Write-Output 'step: front hf done'
    # ---------- 4. 正文节：页眉奇偶不同 + 下划线；页码外侧、阿拉伯 ----------
    foreach ($fk in @($wdHeaderFooterPrimary, $wdHeaderFooterEvenPages)) {
        $s2.Headers.Item($fk).LinkToPrevious = $false
        $s2.Footers.Item($fk).LinkToPrevious = $false
    }
    $ho = $s2.Headers.Item($wdHeaderFooterPrimary).Range
    $ho.Text = $HEADER_ODD
    $ho.ParagraphFormat.Alignment = $wdAlignCenter
    $ho.Font.Name = '宋体'; $ho.Font.Size = 10.5
    $ho.Borders.Item($wdBorderBottom).LineStyle = $wdLineStyleSingle

    $he = $s2.Headers.Item($wdHeaderFooterEvenPages).Range
    $he.Text = $HEADER_EVEN
    $he.ParagraphFormat.Alignment = $wdAlignCenter
    $he.Font.Name = '宋体'; $he.Font.Size = 10.5
    $he.Borders.Item($wdBorderBottom).LineStyle = $wdLineStyleSingle

    foreach ($fk in @($wdHeaderFooterPrimary, $wdHeaderFooterEvenPages)) {
        $f = $s2.Footers.Item($fk)
        $fr = $f.Range; $fr.Text = ''
        $align = $(if ($fk -eq $wdHeaderFooterPrimary) { $wdAlignRight } else { $wdAlignLeft })
        $f.PageNumbers.NumberStyle = $wdPageNumberStyleArabic
        $f.PageNumbers.RestartNumberingAtSection = $true
        $f.PageNumbers.StartingNumber = 1
        $doc.Fields.Add($fr, $wdFieldEmpty, 'PAGE') | Out-Null
        $fr2 = $f.Range
        $fr2.ParagraphFormat.Alignment = $align
        $fr2.Font.Name = '宋体'; $fr2.Font.Size = 10.5
    }

    Write-Output 'step: body hf done'
    # ---------- 5. 收集图表条目（按 Caption 样式识别，正文节阿拉伯页码 = 物理页 - 偏移） ----------
    $chap1 = $null; $idx = 0; $chapIdx = -1
    foreach ($p in $doc.Paragraphs) {
        $idx++
        $t = $p.Range.Text.Trim()
        if (-not $t.StartsWith('第一章')) { continue }
        $sn = ''
        try { $sn = $p.Style.NameLocal } catch {}
        if ($sn -eq 'Heading 1' -or $sn -eq '标题 1') { $chap1 = $p; $chapIdx = $idx; break }
    }
    $prePara = $doc.Paragraphs.Item($chapIdx - 1)
    $offset = $chap1.Range.Information($wdActiveEndPageNumber) - 1

    $figs = @(); $tabs = @()
    foreach ($p in $doc.Paragraphs) {
        if ($p.Range.Information(12)) { continue }  # 表格内的子图题跳过
        $sn = ''
        try { $sn = $p.Style.NameLocal } catch {}
        if ($sn -ne 'Image Caption' -and $sn -ne 'Table Caption') { continue }
        $t = $p.Range.Text.Trim()
        $pg = $p.Range.Information($wdActiveEndPageNumber) - $offset
        if ($sn -eq 'Image Caption') { $figs += ($t + "`t" + $pg) } else { $tabs += ($t + "`t" + $pg) }
    }

    Write-Output ('step: captions collected figs=' + $figs.Count + ' tabs=' + $tabs.Count)
    # ---------- 6. 在分节符段落之前插入 图清单/表清单（一次性连续插入，表清单靠 H1 样式的另起页分页） ----------
    $ins = $prePara.Range.Duplicate
    $ins.Collapse(1)  # 段首 -> 内容进入前置节
    $full = "图清单`r" + ($figs -join "`r") + "`r" + "表清单`r" + ($tabs -join "`r") + "`r"
    $ins.InsertAfter($full)

    Write-Output 'step: lists inserted'
    # ---------- 7. 清单格式：标题=章标题样式；条目按位置（两标题之间/表清单到第一章之间） ----------
    $h1 = $doc.Styles.Item(-2)
    $body = $doc.Styles.Item(-67)
    $idx = 0; $iFig = -1; $iTab = -1; $iChap = -1
    foreach ($p in $doc.Paragraphs) {
        $idx++
        $t = $p.Range.Text.Trim()
        if ($t -eq '图清单') { $iFig = $idx; $p.Style = $h1; continue }
        if ($t -eq '表清单') { $iTab = $idx; $p.Style = $h1; continue }
        $sn2 = ''
        try { $sn2 = $p.Style.NameLocal } catch {}
        if (($sn2 -eq 'Heading 1' -or $sn2 -eq '标题 1') -and $t.StartsWith('第一章') -and $iChap -lt 0) { $iChap = $idx }
    }
    if ($iFig -lt 0 -or $iTab -lt 0 -or $iChap -lt 0) { throw 'list anchors not found' }
    $idx = 0
    foreach ($p in $doc.Paragraphs) {
        $idx++
        if (($idx -gt $iFig -and $idx -lt $iTab) -or ($idx -gt $iTab -and $idx -lt $iChap)) {
            $t = $p.Range.Text.Trim()
            if ($t -eq '') { continue }
            $p.Style = $body
            $p.Range.ParagraphFormat.CharacterUnitFirstLineIndent = 0
            $p.Range.ParagraphFormat.TabStops.ClearAll()
            $p.Range.ParagraphFormat.TabStops.Add(425.2, 2) | Out-Null  # 15cm 右对齐
        }
    }

    Write-Output 'step: list styles done'
    # ---------- 8. 更新目录与全部域，另存 ----------
    # 文本表格交给 Word 内容自适应列宽（含图片的子图布局表跳过）
    foreach ($t in $doc.Tables) {
        if ($t.Range.InlineShapes.Count -eq 0) {
            try { $t.AutoFitBehavior(1) } catch {}   # wdAutoFitContent
        }
    }
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
    Write-Output 'step: toc updated'
    try { $doc.Fields.Update() | Out-Null } catch { }
    Write-Output 'step: fields updated'
    $doc.SaveAs2($dst, 16)
    $doc.ExportAsFixedFormat($pdf, 17)
    $doc.Close($false)
    Write-Output "saved: $dst"
} finally {
    $word.Quit()
}
