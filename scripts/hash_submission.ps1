param(
    [Parameter(Mandatory = $true)]
    [string]$ZipPath
)
$ErrorActionPreference = 'Stop'
$submission = Get-Item -LiteralPath $ZipPath
if ($submission.PSIsContainer -or $submission.Extension -ne '.zip') {
    throw 'Bitte eine vorhandene finale ZIP-Datei angeben.'
}
$digest = Get-FileHash -LiteralPath $submission.FullName -Algorithm SHA256
Write-Output "Datei: $($submission.Name)"
Write-Output "SHA-256: $($digest.Hash)"
Write-Output 'Diesen Hash separat übermitteln und genau diese ZIP-Datei hochladen. Nach Änderungen neu berechnen.'
