<#
.SYNOPSIS
  Schickt ein per USB angeschlossenes Teelicht (XIAO nRF52840, ESPHome mit
  `nrf52: dfu: true`) in den Bootloader – ohne Reset-Taster.

.DESCRIPTION
  Öffnet den COM-Port des Teelichts kurz mit einer bestimmten Baudrate:
    1200 Baud -> Bootloader im UF2-Modus, das Laufwerk (z. B. XIAO-SENSE) erscheint
    2001 Baud -> normaler Neustart in die Firmware
  Ohne -Port werden die COM-Ports mit der ESPHome/Zephyr-Kennung
  USB\VID_2FE3&PID_0100 gesucht. Alle Teelichter haben dieselbe Kennung –
  sind mehrere angeschlossen, fragt das Skript, welches gemeint ist.

.EXAMPLE
  .\teelicht-bootloader.ps1                 # Bootloader, Port automatisch
.EXAMPLE
  .\teelicht-bootloader.ps1 -Neustart       # nur neu starten
.EXAMPLE
  .\teelicht-bootloader.ps1 -Port COM12     # bestimmten Port verwenden
#>
param(
    [string]$Port,
    [switch]$Neustart
)

$baud = if ($Neustart) { 2001 } else { 1200 }
$aktion = if ($Neustart) { "Neustart" } else { "Bootloader (UF2-Laufwerk)" }

if ($Port) {
    $ports = @($Port)
} else {
    # Jedes Teelicht meldet zwei COM-Ports (USB-Schnittstellen MI_00 und MI_02).
    # Beide gehören zum selben Gerät, wenn ihre Instanz-ID bis auf die letzte
    # Stelle gleich ist -> danach gruppieren, damit mehrere Teelichter auseinander
    # gehalten werden.
    $eintraege = Get-CimInstance Win32_PnPEntity |
        Where-Object { $_.PNPDeviceID -like 'USB\VID_2FE3&PID_0100*' -and $_.Name -match '\((COM\d+)\)' } |
        ForEach-Object {
            $null = $_.Name -match '\((COM\d+)\)'
            $com = $Matches[1]
            $inst = ($_.PNPDeviceID -split '\\')[-1] -replace '&\d{4}$', ''
            [pscustomobject]@{ Geraet = $inst; Port = $com }
        }

    $geraete = @($eintraege | Group-Object Geraet | Sort-Object Name)

    if ($geraete.Count -eq 0) {
        Write-Host "Kein Teelicht gefunden (USB\VID_2FE3&PID_0100)." -ForegroundColor Yellow
        Write-Host "USB-Kabel (Datenkabel!) prüfen oder Port angeben: -Port COM12"
        exit 1
    }

    if ($geraete.Count -eq 1) {
        $wahl = $geraete[0]
    } else {
        Write-Host "Mehrere Teelichter angeschlossen:"
        for ($i = 0; $i -lt $geraete.Count; $i++) {
            $p = ($geraete[$i].Group.Port | Sort-Object) -join ', '
            Write-Host ("  [{0}] {1}" -f ($i + 1), $p)
        }
        $nr = Read-Host "Welches? (Nummer)"
        if (-not ($nr -match '^\d+$') -or [int]$nr -lt 1 -or [int]$nr -gt $geraete.Count) {
            Write-Host "Abgebrochen." -ForegroundColor Yellow
            exit 1
        }
        $wahl = $geraete[[int]$nr - 1]
        Write-Host "Tipp: Welches Teelicht welches ist, siehst du, wenn nur eins angesteckt ist."
    }
    $ports = @($wahl.Group.Port | Sort-Object -Unique)
}

Write-Host "$aktion -> versuche: $($ports -join ', ')"
foreach ($p in $ports) {
    try {
        $sp = New-Object System.IO.Ports.SerialPort $p, $baud
        $sp.Open()
        Start-Sleep -Milliseconds 200
        $sp.Close()
        Write-Host "  $p mit $baud Baud geöffnet." -ForegroundColor Green
    } catch {
        # Nach dem ersten Treffer startet der XIAO neu, der zweite Port ist dann weg.
        Write-Host "  $p nicht (mehr) erreichbar – ok, falls das Teelicht schon neu startet." -ForegroundColor DarkGray
    }
}

if (-not $Neustart) {
    Write-Host ""
    Write-Host "Gleich sollte das UF2-Laufwerk erscheinen -> zephyr.uf2 draufziehen." -ForegroundColor Cyan
}
