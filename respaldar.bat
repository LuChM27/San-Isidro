@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Primero abre iniciar.bat al menos una vez.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" respaldar.py
pause
