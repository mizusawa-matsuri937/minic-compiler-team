$ErrorActionPreference = 'Stop'
$reportRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$reportInput = Join-Path $reportRoot 'doc\Program_Design.docx'
$reportQa = Join-Path $reportRoot 'out\report-qa'
New-Item -ItemType Directory -Force -Path $reportQa | Out-Null
$reportRender = Join-Path $reportQa 'Program_Design.pdf'
$reportWord = $null
$reportDocument = $null
try {
    $reportWord = New-Object -ComObject Word.Application
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportDocument = $reportWord.Documents.Open($reportInput, $false, $false)
    $reportDocument.Fields.Update() | Out-Null
    foreach ($reportToc in $reportDocument.TablesOfContents) { $reportToc.Update() }
    $reportDocument.Repaginate()
    $reportDocument.Fields.Update() | Out-Null
    foreach ($reportToc in $reportDocument.TablesOfContents) { $reportToc.UpdatePageNumbers() }
    $reportDocument.Save()
    $reportDocument.ExportAsFixedFormat($reportRender, 17)
    $reportPages = $reportDocument.ComputeStatistics(2)
    $reportHeadings = @()
    foreach ($reportParagraph in $reportDocument.Paragraphs) {
        $reportLevel = $reportParagraph.OutlineLevel
        if ($reportLevel -le 2) {
            $reportHeadings += @{
                text = $reportParagraph.Range.Text.Trim()
                level = $reportLevel
                page = $reportParagraph.Range.Information(3)
                number = $reportParagraph.Range.ListFormat.ListString
            }
        }
    }
    $reportSummary = @{
        renderer = 'Microsoft Word 16.0, COM ExportAsFixedFormat'
        date = (Get-Date -Format 'yyyy-MM-ddTHH:mm:ssK')
        pages = $reportPages
        inline_images = $reportDocument.InlineShapes.Count
        tables = $reportDocument.Tables.Count
        toc_count = $reportDocument.TablesOfContents.Count
        headings = $reportHeadings
        toc_text = $reportDocument.TablesOfContents.Item(1).Range.Text
    }
    $reportSummary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $reportRoot 'doc\task2\evidence\word-render.json') -Encoding utf8
    Write-Output "Word rendered: $reportPages pages, $($reportDocument.InlineShapes.Count) images"
} finally {
    if ($null -ne $reportDocument) { $reportDocument.Close(0) }
    if ($null -ne $reportWord) { $reportWord.Quit(0) }
}
