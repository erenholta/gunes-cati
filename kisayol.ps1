param([string]$Hedef, [string]$Klasor, [switch]$Sil)
# Masaüstü ve Başlat menüsü kısayolu oluşturur (ya da -Sil ile kaldırır).
$yerler = @([Environment]::GetFolderPath('Desktop'),
            (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))
foreach ($yer in $yerler) {
    $lnk = Join-Path $yer 'Güneş Çatı.lnk'
    if ($Sil) { if (Test-Path -LiteralPath $lnk) { Remove-Item -LiteralPath $lnk -Force }; continue }
    $w = New-Object -ComObject WScript.Shell
    $s = $w.CreateShortcut($lnk)
    $s.TargetPath = $Hedef
    $s.Arguments = '"' + (Join-Path $Klasor 'uygulama.pyw') + '"'
    $s.WorkingDirectory = $Klasor
    $s.IconLocation = (Join-Path $Klasor 'simge.ico')
    $s.Description = 'Güneş Çatı - çatı güneş enerjisi hesaplayıcı'
    $s.Save()
}
