$ErrorActionPreference = "Stop"

$out = Join-Path $PSScriptRoot "..\data\raw\cookie_cats.csv"
$out = [System.IO.Path]::GetFullPath($out)
$dir = Split-Path $out -Parent
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

if (Test-Path $out) {
    Write-Host "Dataset ya existe: $out"
    Get-Item $out | Select-Object Name, Length, LastWriteTime
    exit 0
}

$url = "https://raw.githubusercontent.com/ryanschaub/Mobile-Games-A-B-Testing-with-Cookie-Cats/master/cookie_cats.csv"
Write-Host "Descargando $url ..."
Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing
Write-Host "Descargado en $out"
Get-Item $out | Select-Object Name, Length, LastWriteTime
