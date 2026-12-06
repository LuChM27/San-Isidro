@echo off
chcp 65001 >nul
title Tunel Cloudflare - Feria
cd /d "%~dp0"
where cloudflared >nul 2>nul
if errorlevel 1 (
  echo No se encontro cloudflared. Instalalo con:
  echo    winget install --id Cloudflare.cloudflared
  echo y vuelve a abrir este archivo.
  pause
  exit /b 1
)
echo Busca abajo una linea con https://....trycloudflare.com y abrela en el celular.
cloudflared tunnel --url http://localhost:5000
pause
