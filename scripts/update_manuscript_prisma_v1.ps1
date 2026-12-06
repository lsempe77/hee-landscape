param(
    [string]$Manuscript = "data/HEE_manuscript-Nov-30-2026.docx"
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$source = [IO.Path]::GetFullPath((Join-Path $root $Manuscript))
$backupDir = Join-Path $root "data/backups"
$backup = Join-Path $backupDir "HEE_manuscript-Nov-30-2026-before-PRISMA-20261203.docx"
$workDir = Join-Path $root "tmp/prisma_update"
[IO.Directory]::CreateDirectory($backupDir) | Out-Null
[IO.Directory]::CreateDirectory($workDir) | Out-Null
if (-not [IO.File]::Exists($backup)) { [IO.File]::Copy($source, $backup) }
$working = Join-Path $workDir "updated_manuscript.docx"
[IO.File]::Copy($backup, $working, $true)
$zip = [IO.Compression.ZipFile]::Open($working, [IO.Compression.ZipArchiveMode]::Update)
try {
    $reader = New-Object IO.StreamReader($zip.GetEntry("word/document.xml").Open())
    $xmlText = $reader.ReadToEnd(); $reader.Dispose()
    $xml = New-Object Xml.XmlDocument
    $xml.PreserveWhitespace = $true
    $xml.LoadXml($xmlText)
    $ns = New-Object Xml.XmlNamespaceManager($xml.NameTable)
    $w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    $ns.AddNamespace("w", $w)
    $ns.AddNamespace("a", "http://schemas.openxmlformats.org/drawingml/2006/main")
    $ns.AddNamespace("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing")
    $ns.AddNamespace("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")
    $script:RevisionId = 1000000
    $edits = New-Object Collections.Generic.List[object]

    function Visible-Text($node) {
        return (($node.SelectNodes(".//w:t[not(ancestor::w:del)]", $ns) | ForEach-Object { $_.InnerText }) -join "")
    }
    function Text-Run($original, [string]$text, [string]$tag = "t") {
        $run = $xml.CreateElement("w", "r", $w)
        $properties = $original.SelectSingleNode("w:rPr", $ns)
        if ($properties) { $run.AppendChild($properties.CloneNode($true)) | Out-Null }
        $t = $xml.CreateElement("w", $tag, $w)
        $t.SetAttribute("space", "http://www.w3.org/XML/1998/namespace", "preserve") | Out-Null
        $t.InnerText = $text
        $run.AppendChild($t) | Out-Null
        return ,$run
    }
    function Replace-Tracked($paragraph, [string]$old, [string]$new) {
        $matches = @($paragraph.SelectNodes(".//w:t[not(ancestor::w:del)]", $ns) | Where-Object { $_.InnerText.Contains($old) })
        if ($matches.Count -ne 1) { throw "Expected one visible occurrence of '$old', found $($matches.Count)" }
        $t = $matches[0]; $run = $t.ParentNode; $parent = $run.ParentNode
        if ($parent.LocalName -ne "p") { throw "Refusing nested revisions for '$old'" }
        $at = $t.InnerText.IndexOf($old)
        $before = $t.InnerText.Substring(0, $at)
        $after = $t.InnerText.Substring($at + $old.Length)
        if ($before.Length) { $parent.InsertBefore((Text-Run $run $before), $run) | Out-Null }
        foreach ($kind in @("del", "ins")) {
            $change = $xml.CreateElement("w", $kind, $w)
            $script:RevisionId++
            $change.SetAttribute("id", $w, [string]$script:RevisionId) | Out-Null
            $change.SetAttribute("author", $w, "Codex (PRISMA update)") | Out-Null
            $change.SetAttribute("date", $w, [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")) | Out-Null
            $value = if ($kind -eq "del") { $old } else { $new }
            $tag = if ($kind -eq "del") { "delText" } else { "t" }
            $change.AppendChild((Text-Run $run $value $tag)) | Out-Null
            $parent.InsertBefore($change, $run) | Out-Null
        }
        if ($after.Length) { $parent.InsertBefore((Text-Run $run $after), $run) | Out-Null }
        $parent.RemoveChild($run) | Out-Null
        $edits.Add(@{old=$old;new=$new})
    }
    $paragraphs = @($xml.SelectNodes("/w:document/w:body/w:p", $ns))
    foreach ($p in $paragraphs) {
        $text = Visible-Text $p
        if ($text.StartsWith("We identified 56,373") -or $text.StartsWith("To our knowledge, this is the first global map") -or $text.StartsWith("Of 56,373 publications")) {
            if ($text.Contains("56,373")) { Replace-Tracked $p "56,373" "56,349" }
            if ($text.Contains("46,285")) { Replace-Tracked $p "46,285" "46,261" }
        }
        if ($text.StartsWith("The searches returned 1,625,938")) {
            Replace-Tracked $p "3,525" "3,549"
            Replace-Tracked $p "45 with no usable evaluation type" "69 with no usable evaluation type"
            Replace-Tracked $p "56,373" "56,349"
        }
    }
    if ($edits.Count -ne 8) { throw "Expected eight targeted numeric replacements; found $($edits.Count)" }

    $blip = $xml.SelectSingleNode("//a:blip[@r:embed='rId15']", $ns)
    if (-not $blip) { throw "Figure 1 image relationship not found" }
    $drawing = $blip
    while ($drawing.LocalName -ne "drawing") { $drawing = $drawing.ParentNode }
    $figureParagraph = $drawing
    while ($figureParagraph.LocalName -ne "p") { $figureParagraph = $figureParagraph.ParentNode }
    $table = $figureParagraph
    while ($table -and $table.LocalName -ne "tbl") { $table = $table.ParentNode }
    if (-not $table) { throw "Expected the existing single-cell Figure 1 table" }
    $cell = $table.SelectSingleNode("w:tr/w:tc", $ns)
    $cellParagraphs = @($cell.SelectNodes("w:p", $ns))
    if ($cellParagraphs.Count -ne 2) { throw "Unexpected Figure 1 container" }
    $body = $table.ParentNode
    foreach ($p in $cellParagraphs) { $body.InsertBefore($p, $table) | Out-Null }
    foreach ($end in @($table.SelectNodes(".//w:bookmarkEnd", $ns))) { $cellParagraphs[1].AppendChild($end) | Out-Null }
    $body.RemoveChild($table) | Out-Null

    function Set-Paragraph-Property($p, [string]$name, [hashtable]$values) {
        $pr = $p.SelectSingleNode("w:pPr", $ns)
        if (-not $pr) { $pr=$xml.CreateElement("w","pPr",$w); $p.PrependChild($pr) | Out-Null }
        $node=$pr.SelectSingleNode("w:$name",$ns)
        if (-not $node) { $node=$xml.CreateElement("w",$name,$w); $pr.AppendChild($node) | Out-Null }
        foreach ($key in $values.Keys) { $node.SetAttribute($key,$w,[string]$values[$key]) | Out-Null }
    }
    Set-Paragraph-Property $figureParagraph "pageBreakBefore" @{val="0"}
    Set-Paragraph-Property $figureParagraph "keepNext" @{val="1"}
    Set-Paragraph-Property $figureParagraph "spacing" @{before="0";after="0";line="240";lineRule="auto"}
    Set-Paragraph-Property $cellParagraphs[1] "keepNext" @{val="1"}
    Set-Paragraph-Property $cellParagraphs[1] "spacing" @{before="0";after="0"}
    $note=$cellParagraphs[1].NextSibling
    if ((Visible-Text $note) -notlike "Note: adapted from*") { throw "PRISMA source note not found" }
    $following = $note.NextSibling
    # Keep the caption and PRISMA citation together instead of orphaning the note.
    $breakRun=$xml.CreateElement("w","r",$w)
    $breakRun.AppendChild($xml.CreateElement("w","br",$w)) | Out-Null
    $cellParagraphs[1].AppendChild($breakRun) | Out-Null
    foreach ($child in @($note.ChildNodes)) {
        if ($child.LocalName -ne "pPr") { $cellParagraphs[1].AppendChild($child) | Out-Null }
    }
    $body.RemoveChild($note) | Out-Null
    Set-Paragraph-Property $cellParagraphs[1] "keepNext" @{val="0"}
    Set-Paragraph-Property $cellParagraphs[1] "spacing" @{before="0";after="0";line="240";lineRule="exact"}
    Set-Paragraph-Property $following "pageBreakBefore" @{val="0"}

    # A dedicated portrait figure section has half-inch margins. Other sections
    # retain the manuscript's original page geometry and all header/footer links.
    $template = $xml.SelectSingleNode("/w:document/w:body/w:sectPr", $ns)
    foreach ($pair in @(@($figureParagraph.PreviousSibling,$false),@($cellParagraphs[1],$true))) {
        $paragraph = $pair[0]; $figureSection = $pair[1]
        $properties = $paragraph.SelectSingleNode("w:pPr", $ns)
        if (-not $properties) { $properties=$xml.CreateElement("w","pPr",$w);$paragraph.PrependChild($properties) | Out-Null }
        $section = $template.CloneNode($true)
        $kind=$section.SelectSingleNode("w:type",$ns)
        if (-not $kind) {
            $kind=$xml.CreateElement("w","type",$w)
            $section.InsertBefore($kind,$section.SelectSingleNode("w:pgSz",$ns)) | Out-Null
        }
        $kind.SetAttribute("val",$w,"nextPage") | Out-Null
        if ($figureSection) {
            $margins=$section.SelectSingleNode("w:pgMar",$ns)
            foreach ($edge in @("top","bottom","left","right")) { $margins.SetAttribute($edge,$w,"720") | Out-Null }
            foreach ($edge in @("header","footer")) { $margins.SetAttribute($edge,$w,"180") | Out-Null }
            $numbering=$section.SelectSingleNode("w:pgNumType",$ns)
            if ($numbering) { $numbering.RemoveAttribute("start",$w) }
        }
        $properties.AppendChild($section) | Out-Null
    }

    # Full available page width, preserving the new image's aspect ratio.
    $cx = 5989320 # 6.55 inches on the dedicated figure page
    $cy = [long][Math]::Round($cx * 9.30 / 6.40)
    foreach ($extent in $drawing.SelectNodes(".//wp:extent | .//a:xfrm/a:ext", $ns)) {
        $extent.SetAttribute("cx", [string]$cx); $extent.SetAttribute("cy", [string]$cy)
    }
    $drawing.SelectSingleNode(".//wp:docPr",$ns).SetAttribute("descr","Updated PRISMA-style study-selection flow: 56,349 publications, larger text, corrected final exclusions and recovery box.")
    $settings=New-Object Xml.XmlWriterSettings
    $settings.Encoding=New-Object Text.UTF8Encoding($false)
    $settings.Indent=$false
    $settings.NewLineHandling=[Xml.NewLineHandling]::None
    $zip.GetEntry("word/document.xml").Delete()
    $entry=$zip.CreateEntry("word/document.xml")
    $writer=[Xml.XmlWriter]::Create($entry.Open(),$settings)
    $xml.Save($writer);$writer.Dispose()
    $zip.GetEntry("word/media/image1.png").Delete()
    [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,(Join-Path $root "exports/manuscript_figure1_v1/figure1_prisma.png"),"word/media/image1.png") | Out-Null
} finally { $zip.Dispose() }
$deliverable=Join-Path $root "data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx"
[IO.File]::Copy($working,$deliverable,$true)
$updatedOriginal=$true
try {[IO.File]::Copy($working,$source,$true)} catch [IO.IOException] {$updatedOriginal=$false}
$log=@{manuscript=$Manuscript;deliverable=$deliverable;updated_original=$updatedOriginal;backup=$backup;numeric_edits=$edits;figure_width_inches=$cx/914400;figure_height_inches=$cy/914400;previous_figure_height_inches=7000522/914400;existing_comments_and_revisions_preserved=$true}
$log | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $workDir "edit_log.json") -Encoding UTF8
Write-Output "Saved updated manuscript; backup preserved; eight tracked numeric edits; Figure 1 replaced and enlarged. Updated original: $updatedOriginal"
