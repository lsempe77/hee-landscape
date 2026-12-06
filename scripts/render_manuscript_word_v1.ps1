param(
    [Parameter(Mandatory=$true)][string]$InputDocx,
    [Parameter(Mandatory=$true)][string]$OutputPdf
)
$ErrorActionPreference="Stop"
$inputPath=[IO.Path]::GetFullPath($InputDocx)
$outputPath=[IO.Path]::GetFullPath($OutputPdf)
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($outputPath)) | Out-Null
$wordTask=$null;$documentTask=$null
$existingWordPids=@(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object {$_.Id})
$renderPid=0
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class WordRenderWindow { [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid); }'
try {
    $wordTask=New-Object -ComObject Word.Application
    $wordTask.DisplayAlerts=0
    $wordTask.AutomationSecurity=3
    $documentTask=$wordTask.Documents.Open($inputPath,$false,$true,$false)
    $processNumber=[uint32]0
    [WordRenderWindow]::GetWindowThreadProcessId([IntPtr]$wordTask.ActiveWindow.Hwnd,[ref]$processNumber) | Out-Null
    $renderPid=[int]$processNumber
    if (-not $renderPid -or $existingWordPids -contains $renderPid) {throw "Refusing to automate a pre-existing or unidentified Word process"}
    $wordTask.Visible=$false
    $documentTask.PrintRevisions=$false
    $documentTask.ShowRevisions=$false
    $documentTask.ExportAsFixedFormat($outputPath,17,$false,0,0,1,1,0)
    Write-Output ("Rendered with Microsoft Word: " + $outputPath)
} finally {
    if ($documentTask) {try {$documentTask.Close(0)} catch {Write-Verbose $_.Exception.Message}}
    if ($wordTask -and $renderPid -and $existingWordPids -notcontains $renderPid) {
        try {$wordTask.Quit()} catch {Write-Verbose $_.Exception.Message}
    }
    if ($documentTask) {try {[Runtime.InteropServices.Marshal]::FinalReleaseComObject($documentTask) | Out-Null} catch {Write-Verbose $_.Exception.Message}}
    if ($wordTask) {try {[Runtime.InteropServices.Marshal]::FinalReleaseComObject($wordTask) | Out-Null} catch {Write-Verbose $_.Exception.Message}}
    # Word can leave an invisible automation server holding the read-only file.
    # Only our newly created process can be stopped, never an existing user session.
    if ($renderPid -and $existingWordPids -notcontains $renderPid) {
        $ownProcess=Get-Process -Id $renderPid -ErrorAction SilentlyContinue
        if ($ownProcess -and $ownProcess.ProcessName -eq "WINWORD") {Stop-Process -Id $renderPid}
    }
}
