# Blue360 dev loop over XBDM (the XDK debug monitor, what Xbox 360 Neighborhood uses). Works from any title, no Aurora FTP.
# Uso: .\tools\xbdm.ps1 <accion> [-Ip 192.168.10.15] [-Lines 40] [-Every 2]
#   log      baja hdd:\bt360.log a logs\ y muestra las ultimas -Lines lineas
#   follow   muestra las lineas nuevas del log cada -Every segundos (Ctrl+C para salir)
#   shot     captura la pantalla de la consola en build\shots\
#   deploy   sube build\bt360.xex y build\bt360_manager.xex (respaldo previo en build\console_prev\)
#   plugin   sube solo el plugin (por FTP de Aurora: XBDM no puede reemplazar el plugin cargado);  manager  solo el Manager
#   launch   abre el Manager (cierra lo que este abierto)
param(
    [Parameter(Mandatory)][ValidateSet("log", "follow", "shot", "deploy", "plugin", "manager", "launch")]
    [string]$Action,
    [string]$Ip = "192.168.10.15",
    [int]$Lines = 40,
    [int]$Every = 2
)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$bin  = Join-Path $env:XEDK "bin\win32"
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$PLUGIN  = "xhdd:\bt360.xex"
$MANAGER = "xhdd:\Apps\BT360\default.xex"
$LOG     = "xhdd:\bt360.log"

function Invoke-Xb([string]$tool, [string[]]$xbArgs) {
    $out = & "$bin\$tool.exe" "/X:$Ip" @xbArgs 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { throw "$tool fallo ($LASTEXITCODE): $($out -join ' | ')" }
    $out
}

function Send-File([string]$local, [string]$remote) {
    if (-not (Test-Path $local)) { throw "No existe ${local}: compila primero" }
    $prev = Join-Path $root "build\console_prev"
    New-Item -ItemType Directory -Force $prev | Out-Null
    $bak = Join-Path $prev ((Split-Path $remote -Leaf) -replace '\.xex$', "_$stamp.xex")
    try { Invoke-Xb xbcp @("/Y", "/Q", $remote, $bak) | Out-Null; Write-Host "Respaldo -> $bak" }
    catch { Write-Host "Sin respaldo (no habia archivo en la consola)" }
    Invoke-Xb xbcp @("/Y", "/Q", "/T", $local, $remote) | Out-Null
    Write-Host "Subido $local -> $remote"
}

function Send-PluginFtp {
    # The loaded plugin is locked for XBDM writes; Aurora's FTP can replace it (needs Aurora running).
    $local = Join-Path $root "build\bt360.xex"
    $prev = Join-Path $root "build\console_prev"
    New-Item -ItemType Directory -Force $prev | Out-Null
    Invoke-Xb xbcp @("/Y", "/Q", $PLUGIN, (Join-Path $prev "bt360_$stamp.xex")) | Out-Null
    $w = New-Object Net.WebClient
    $w.Credentials = (Import-Clixml "$env:LOCALAPPDATA\bt360\xbox_ftp.cred.xml").GetNetworkCredential()
    $w.UploadFile("ftp://$Ip/Hdd1/bt360.xex", $local) | Out-Null
    Write-Host "Plugin subido por FTP (respaldo en build\console_prev). Carga al reiniciar la consola a mano."
}

function Get-Log {
    $dir = Join-Path $root "logs"
    New-Item -ItemType Directory -Force $dir | Out-Null
    $dst = Join-Path $dir "bt360_$stamp.log"
    Invoke-Xb xbcp @("/Y", "/Q", $LOG, $dst) | Out-Null
    $dst
}

switch ($Action) {
    "log" {
        $f = Get-Log
        Get-Content $f -Tail $Lines
        Write-Host "`nLog completo -> $f"
    }
    "follow" {
        $tmp = Join-Path $env:TEMP "bt360_follow.log"
        $seen = 0
        while ($true) {
            Invoke-Xb xbcp @("/Y", "/Q", $LOG, $tmp) | Out-Null
            $all = Get-Content $tmp
            if ($all.Count -lt $seen) { $seen = 0 }  # log rotated / truncated on boot
            if ($all.Count -gt $seen) { $all[$seen..($all.Count - 1)] | Write-Host; $seen = $all.Count }
            Start-Sleep -Seconds $Every
        }
    }
    "shot" {
        $dir = Join-Path $root "build\shots"
        New-Item -ItemType Directory -Force $dir | Out-Null
        $bmp = Join-Path $dir "shot_$stamp.bmp"
        Invoke-Xb xbcapture @($bmp) | Out-Null
        $png = [IO.Path]::ChangeExtension($bmp, ".png")
        python -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2])" $bmp $png
        Remove-Item $bmp
        Write-Host "Captura -> $png"
    }
    "deploy" {
        Send-PluginFtp
        Send-File (Join-Path $root "build\bt360_manager.xex") $MANAGER
        Write-Host "Listo. El plugin nuevo carga al reiniciar la consola a mano (xbreboot /C la congelo en esta RGH)."
    }
    "plugin"  { Send-PluginFtp }
    "manager" { Send-File (Join-Path $root "build\bt360_manager.xex") $MANAGER }
    "launch"  { Invoke-Xb xbreboot @($MANAGER) | Out-Null; Write-Host "Abriendo el Manager" }
}
