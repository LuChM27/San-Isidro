@echo off
chcp 65001 >nul
title Feria de San Isidro
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (set PY=py -3) else (set PY=python)

if not exist ".venv\Scripts\python.exe" (
  echo Preparando por primera vez, espera un momento...
  %PY% -m venv .venv
  if errorlevel 1 (
    echo.
    echo No se encontro Python. Instalalo desde https://www.python.org/downloads/
    echo y marca la casilla "Add Python to PATH". Luego vuelve a abrir este archivo.
    pause
    exit /b 1
  )
)

".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo No se pudieron instalar los requisitos. Revisa la conexion a internet.
  pause
  exit /b 1
)

start "" http://localhost:5000
".venv\Scripts\python.exe" run.py
pause
