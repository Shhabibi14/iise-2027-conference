# Rebuilds the Word (.docx) and PDF versions of every journal document from its Markdown source.
# Usage, from a PowerShell prompt:
#     Set-ExecutionPolicy -Scope Process Bypass; & 'paper\journal\build.ps1'
# Requires: pandoc on PATH and Microsoft Word (driven through COM for styling and PDF export).
# Word runs in a background job with a timeout, so a stuck Word dialog cannot hang the build;
# only Word instances started by automation (/Automation) are ever stopped, never your open Word windows.
param(
    [string[]]$Docs = @('manuscript', 'supplementary', 'title-page', 'highlights', 'cover-letter'),
    [int]$TimeoutSeconds = 300
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

$present = @()
foreach ($d in $Docs) {
    $md = Join-Path $here "$d.md"
    if (-not (Test-Path $md)) { Write-Host "skip $d (no $d.md)"; continue }
    Push-Location $here
    & pandoc "$d.md" -o "$d.docx" --resource-path=.
    $code = $LASTEXITCODE
    Pop-Location
    if ($code -ne 0) { throw "pandoc failed for $d (is $d.docx open in Word? close it and rerun)" }
    # pandoc could overwrite the .docx, so no Word window holds it: any owner file (~$xx.docx)
    # left by a crashed automation run is stale and would make Word wait on a hidden dialog.
    $owner = Join-Path $here ('~$' + $(if ($d.Length -gt 6) { $d.Substring(2) } else { $d }) + '.docx')
    if (Test-Path -LiteralPath $owner) { Remove-Item -LiteralPath $owner -Force }
    $present += $d
}

function Get-AutomationWord {
    Get-CimInstance Win32_Process -Filter "Name='WINWORD.EXE'" | Where-Object { $_.CommandLine -like '*/Automation*' }
}
# A new automation session can attach to an automation Word that is still shutting down and hang.
$deadline = (Get-Date).AddSeconds(20)
while ((Get-AutomationWord) -and ((Get-Date) -lt $deadline)) { Start-Sleep -Milliseconds 500 }
Get-AutomationWord | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Seconds 1

$log = Join-Path $env:TEMP 'journal-build.log'
Set-Content -LiteralPath $log -Value "build started $(Get-Date -Format s)"
$job = Start-Job -ArgumentList $here, $present, $log -ScriptBlock {
    param($here, $docs, $log)
    function Log($m) { Add-Content -LiteralPath $log -Value ("{0} {1}" -f (Get-Date -Format HH:mm:ss), $m) }
    $wdColorAutomatic = -16777216
    $reviewDocs = @('manuscript', 'supplementary')   # double-spaced, line-numbered for peer review
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    Log "word started"
    try {
        foreach ($d in $docs) {
            # Work on a uniquely named temp copy: Word can refuse (with a hidden dialog) to reopen a
            # file it was processing when an earlier automation run was killed.
            $tmp = Join-Path $env:TEMP ("jbuild-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
            New-Item -ItemType Directory -Path $tmp | Out-Null
            $work = Join-Path $tmp "$d.docx"
            Copy-Item -LiteralPath (Join-Path $here "$d.docx") -Destination $work
            Log "open $d"
            $doc = $word.Documents.Open($work)
            Log "opened $d"
            $review = $reviewDocs -contains $d
            foreach ($name in @('Normal', 'Body Text', 'First Paragraph', 'Compact', 'Title', 'Subtitle',
                                'Heading 1', 'Heading 2', 'Heading 3', 'Heading 4', 'Table Caption',
                                'Image Caption', 'Captioned Figure', 'Bibliography', 'Abstract', 'Block Text')) {
                try { $s = $doc.Styles.Item($name); $s.Font.Name = 'Times New Roman'; $s.Font.Color = $wdColorAutomatic } catch { }
            }
            foreach ($name in @('Normal', 'Body Text', 'First Paragraph', 'Compact', 'Bibliography')) {
                try {
                    $s = $doc.Styles.Item($name); $s.Font.Size = 12
                    if ($review) { $s.ParagraphFormat.LineSpacingRule = 2 }   # double
                } catch { }
            }
            $sizes = @{ 'Title' = 16; 'Heading 1' = 14; 'Heading 2' = 12; 'Heading 3' = 12 }
            foreach ($k in $sizes.Keys) { try { $doc.Styles.Item($k).Font.Size = $sizes[$k]; $doc.Styles.Item($k).Font.Bold = $true } catch { } }
            foreach ($name in @('Table Caption', 'Image Caption')) {
                try { $doc.Styles.Item($name).Font.Size = 10; $doc.Styles.Item($name).Font.Italic = $false } catch { }
            }
            try { $st = $doc.Styles.Item('Subtitle'); $st.Font.Spacing = 0; $st.Font.Size = 13; $st.Font.Bold = $true } catch { }
            try { $sc = $doc.Styles.Item('Source Code'); $sc.Font.Size = 9.5; $sc.ParagraphFormat.LineSpacingRule = 0 } catch { }
            $ps = $doc.PageSetup
            $ps.TopMargin = 72; $ps.BottomMargin = 72; $ps.LeftMargin = 72; $ps.RightMargin = 72
            if ($review) { $ps.LineNumbering.Active = $true; $ps.LineNumbering.RestartMode = 2; $ps.LineNumbering.CountBy = 1 }
            try { [void]$doc.Sections.Item(1).Footers.Item(1).PageNumbers.Add(1, $true) } catch { }
            foreach ($t in $doc.Tables) {
                $t.Range.Font.Size = 9
                $t.Range.Font.Name = 'Times New Roman'
                $t.Range.ParagraphFormat.LineSpacingRule = 0   # single
                $t.Range.ParagraphFormat.SpaceAfter = 0
                $t.Borders.Enable = $true
                $t.AutoFitBehavior(2)                          # fit to page width
            }
            Log "formatted $d"
            $doc.Save()
            Log "saved $d"
            $doc.SaveAs2([ref](Join-Path $tmp "$d.pdf"), [ref]17)
            Log "pdf $d"
            $doc.Close($false)
            Copy-Item -LiteralPath $work -Destination (Join-Path $here "$d.docx") -Force
            Copy-Item -LiteralPath (Join-Path $tmp "$d.pdf") -Destination (Join-Path $here "$d.pdf") -Force
            Remove-Item -LiteralPath $tmp -Recurse -Force
            "built $d.docx and $d.pdf"
        }
    } finally {
        $word.Quit()
        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    }
}

if (Wait-Job $job -Timeout $TimeoutSeconds) {
    Receive-Job $job
} else {
    Write-Warning "Word step timed out after $TimeoutSeconds s; stopping automation instances of Word. Log:"
    Get-Content -LiteralPath $log
    Receive-Job $job
    Stop-Job $job
    Get-AutomationWord | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    throw 'Word step timed out'
}
Remove-Job $job -Force
