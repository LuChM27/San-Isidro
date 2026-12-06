@echo off
cd /d "%~dp0"
if not exist respaldos mkdir respaldos
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmm"') do set FECHA=%%i
copy "instance\feria.db" "respaldos\feria-%FECHA%.db" >nul && echo Respaldo guardado en respaldos\feria-%FECHA%.db
pause
