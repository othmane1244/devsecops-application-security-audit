# Met à jour la table des matières dans Word, puis exporte le PDF.
#   powershell -ExecutionPolicy Bypass -File exporter_pdf.ps1
# Word travaille sur une copie dans %TEMP% (chemin court), qui remplace ensuite
# le .docx d'origine : les chemins très longs font parfois bloquer l'export.
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$docx = Join-Path $ici "Rapport_Audit_JuiceShop.docx"
$pdf = Join-Path $ici "Rapport_Audit_JuiceShop.pdf"
[string]$copie = [System.IO.Path]::Combine($env:TEMP, "rapport_" + (Get-Date -Format "HHmmss") + ".docx")
[string]$tmpPdf = [System.IO.Path]::ChangeExtension($copie, ".pdf")
Copy-Item $docx $copie

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    # Open(FileName, ConfirmConversions, ReadOnly, AddToRecentFiles)
    $doc = $word.Documents.Open($copie, $false, $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Save()
    "pages : " + $doc.ComputeStatistics(2)
    $doc.SaveAs2($tmpPdf, 17)   # 17 = wdFormatPDF
    $doc.Close($false)
}
finally {
    $word.Quit()
}
Move-Item -Force $copie $docx
Move-Item -Force $tmpPdf $pdf
"écrit : $docx"
"écrit : $pdf"
