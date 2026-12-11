@echo off
chcp 65001 >nul
title Gunes Cati
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\GunesCati\venv"
set "PY=%VENV%\Scripts\python.exe"

where python >nul 2>nul || (echo Python bulunamadi. python.org adresinden Python 3.11+ kur, "Add python.exe to PATH" kutusunu isaretle. & pause & exit /b)
if not exist "web\dist\index.html" (echo Arayuz dosyalari eksik: web\dist klasoru bulunamadi. & pause & exit /b)

if not exist "%PY%" (
  echo Ilk kurulum yapiliyor, kutuphaneler OneDrive disina kuruluyor...
  python -m venv "%VENV%" || (pause & exit /b)
  "%PY%" -m pip install -q --disable-pip-version-check -r api\requirements.txt || (pause & exit /b)
)

echo Gunes Cati aciliyor: http://127.0.0.1:8600
echo Kapatmak icin bu pencereyi kapat.
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep 3; Start-Process msedge '--app=http://127.0.0.1:8600'"
cd api
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8600 --log-level warning
pause
