# -*- coding: utf-8 -*-
# Build the whole thesis on this Windows machine.
# - xelatex needs openout_any=a because main.tex includes chapters whose .aux files live in sibling folders.
# - BibTeX cannot open this repository's Chinese paths reliably; build the .bbl in an ASCII staging directory, then copy it back.
param([string]$BibStage)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$template = Join-Path $root '通用\论文模板'
if (-not $BibStage) { $BibStage = Join-Path $root 'analysis_output\thesis_bibstage' }
$utf8 = [Text.UTF8Encoding]::new($false)
$texArgs = @('-cnf-line=openout_any=a', '-interaction=nonstopmode', '-halt-on-error', 'main.tex')

function Invoke-Xelatex([string]$log) {
    Push-Location -LiteralPath $template
    try {
        & xelatex @texArgs *> $log
        $code = $LASTEXITCODE
    } finally { Pop-Location }
    if ($code -ne 0) {
        if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 30 }
        throw "xelatex failed with exit code $code"
    }
}

$logs = Join-Path $root 'analysis_output\revision_20261220\build_logs'
New-Item -ItemType Directory -Path $logs -Force | Out-Null
New-Item -ItemType Directory -Path $BibStage -Force | Out-Null

Write-Output '[1/4] xelatex (first pass)'
Invoke-Xelatex (Join-Path $logs 'xelatex_pass1.log')
foreach ($pair in @(@((Join-Path $template 'main.aux'), 'main.aux'), @((Join-Path $root '第一章\01_论文稿\chap01.aux'), 'chap01.aux'), @((Join-Path $root '第二章\01_论文稿\chap02.aux'), 'chap02.aux'), @((Join-Path $root '通用\论文章节\ack.aux'), 'ack.aux'), @((Join-Path $root '通用\论文章节\appendix01.aux'), 'appendix01.aux'), @((Join-Path $root '通用\参考文献\ref\refs.bib'), 'refs.bib'), @((Join-Path $template 'cugthesis-numeric.bst'), 'cugthesis-numeric.bst'))) {
    if (-not (Test-Path -LiteralPath $pair[0])) { throw "Missing build input: $($pair[0])" }
    Copy-Item -LiteralPath $pair[0] -Destination (Join-Path $BibStage $pair[1]) -Force
}
$aux = [IO.File]::ReadAllText((Join-Path $BibStage 'main.aux'), $utf8)
$aux = $aux.Replace('../../第一章/01_论文稿/chap01.aux', 'chap01.aux').Replace('../../第二章/01_论文稿/chap02.aux', 'chap02.aux').Replace('../论文章节/ack.aux', 'ack.aux').Replace('../论文章节/appendix01.aux', 'appendix01.aux').Replace('../参考文献/ref/refs', 'refs')
[IO.File]::WriteAllText((Join-Path $BibStage 'main.aux'), $aux, $utf8)

Write-Output '[2/4] bibtex in ASCII staging directory'
Push-Location -LiteralPath $BibStage
try {
    & bibtex main *> (Join-Path $logs 'bibtex.log')
    $code = $LASTEXITCODE
} finally { Pop-Location }
if ($code -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $BibStage 'main.bbl'))) {
    Get-Content -LiteralPath (Join-Path $logs 'bibtex.log') -Tail 20
    throw "bibtex failed with exit code $code"
}
Copy-Item -LiteralPath (Join-Path $BibStage 'main.bbl') -Destination (Join-Path $template 'main.bbl') -Force

Write-Output '[3/4] xelatex (second pass)'
Invoke-Xelatex (Join-Path $logs 'xelatex_pass2.log')
Write-Output '[4/4] xelatex (third pass)'
Invoke-Xelatex (Join-Path $logs 'xelatex_pass3.log')
Write-Output "Built $(Join-Path $template 'main.pdf')"
