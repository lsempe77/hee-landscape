param([string]$Manuscript="data/HEE_manuscript-Nov-30-2026-PRISMA-updated-Dec-03-2026.docx")
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$source=Join-Path $root $Manuscript
$backup=Join-Path $root "data/backups/HEE_manuscript-before-consolidated-PRISMA-20261203.docx"
if (-not [IO.File]::Exists($backup)) {[IO.File]::Copy($source,$backup)}
$working=Join-Path $root "tmp/prisma_update/consolidated_manuscript.docx"
[IO.File]::Copy($backup,$working,$true)
$zip=[IO.Compression.ZipFile]::Open($working,[IO.Compression.ZipArchiveMode]::Update)
try {
    $reader=New-Object IO.StreamReader($zip.GetEntry("word/document.xml").Open())
    $text=$reader.ReadToEnd();$reader.Dispose()
    $xml=New-Object Xml.XmlDocument;$xml.PreserveWhitespace=$true;$xml.LoadXml($text)
    $ns=New-Object Xml.XmlNamespaceManager($xml.NameTable)
    $w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    $ns.AddNamespace("w",$w);$ns.AddNamespace("a","http://schemas.openxmlformats.org/drawingml/2006/main")
    $ns.AddNamespace("wp","http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing")
    $ns.AddNamespace("r","http://schemas.openxmlformats.org/officeDocument/2006/relationships")
    function Visible-Text($node) {return (($node.SelectNodes(".//w:t[not(ancestor::w:del)]",$ns) | ForEach-Object {$_.InnerText}) -join "")}
    $targets=@($xml.SelectNodes("/w:document/w:body/w:p",$ns) | Where-Object {(Visible-Text $_).StartsWith("The searches returned 1,625,938")})
    if ($targets.Count -ne 1) {throw "Expected one Results flow paragraph"}
    $p=$targets[0];$old=Visible-Text $p
    $new="The searches returned 1,625,938 records, of which 1,154,050 remained after duplicate records and records published before 2010 were removed (Figure 1). The LLM screened 417,894 records and retained 68,577. Following eligibility checks, 57,026 records were retained. After removal of 677 duplicate publications, 56,349 publications were included in the map."
    if ($p.SelectNodes(".//w:commentRangeStart | .//w:commentRangeEnd | .//w:bookmarkStart | .//w:bookmarkEnd",$ns).Count) {throw "Unexpected range anchors inside the Results paragraph"}
    $rpr=$p.SelectSingleNode("w:r/w:rPr",$ns).CloneNode($true)
    # Replace the requested paragraph as a tracked revision. Existing historical
    # deletions in this paragraph and all other paragraphs/comments are retained.
    foreach ($child in @($p.ChildNodes)) {
        if ($child.LocalName -notin @("pPr","del")) {$p.RemoveChild($child) | Out-Null}
    }
    $revision=1000100
    foreach ($kind in @("del","ins")) {
        $revision++
        $change=$xml.CreateElement("w",$kind,$w)
        $change.SetAttribute("id",$w,[string]$revision) | Out-Null
        $change.SetAttribute("author",$w,"Codex (consolidated PRISMA)") | Out-Null
        $change.SetAttribute("date",$w,[DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")) | Out-Null
        $run=$xml.CreateElement("w","r",$w);$run.AppendChild($rpr.CloneNode($true)) | Out-Null
        $tag=if ($kind -eq "del") {"delText"} else {"t"}
        $node=$xml.CreateElement("w",$tag,$w)
        $node.SetAttribute("space","http://www.w3.org/XML/1998/namespace","preserve") | Out-Null
        $node.InnerText=if ($kind -eq "del") {$old} else {$new}
        $run.AppendChild($node) | Out-Null;$change.AppendChild($run) | Out-Null;$p.AppendChild($change) | Out-Null
    }
    $blip=$xml.SelectSingleNode("//a:blip[@r:embed='rId15']",$ns)
    $drawing=$blip
    while ($drawing.LocalName -ne "drawing") {$drawing=$drawing.ParentNode}
    $cx=5989320;$cy=[long][Math]::Round($cx*8.90/6.40)
    foreach ($e in $drawing.SelectNodes(".//wp:extent | .//a:xfrm/a:ext",$ns)) {$e.SetAttribute("cx",[string]$cx);$e.SetAttribute("cy",[string]$cy)}
    $drawing.SelectSingleNode(".//wp:docPr",$ns).SetAttribute("descr","PRISMA-style flow with one combined eligibility exclusion total of 15,254 and 56,349 included publications.")
    $zip.GetEntry("word/document.xml").Delete();$entry=$zip.CreateEntry("word/document.xml")
    $settings=New-Object Xml.XmlWriterSettings;$settings.Encoding=New-Object Text.UTF8Encoding($false);$settings.Indent=$false
    $writer=[Xml.XmlWriter]::Create($entry.Open(),$settings);$xml.Save($writer);$writer.Dispose()
    $zip.GetEntry("word/media/image1.png").Delete()
    [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,(Join-Path $root "exports/manuscript_figure1_v1/figure1_prisma.png"),"word/media/image1.png") | Out-Null
} finally {$zip.Dispose()}
[IO.File]::Copy($working,$source,$true)
[IO.File]::Copy($working,(Join-Path $root "data/HEE_manuscript-Nov-30-2026.docx"),$true)
@{combined_exclusions=15254;included=56349;results_paragraph=$new;previous_version_backup=$backup;manuscript=$source} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root "tmp/prisma_update/consolidated_edit_log.json") -Encoding UTF8
Write-Output "Updated Results paragraph and embedded figure: combined exclusions 15,254; included 56,349."
