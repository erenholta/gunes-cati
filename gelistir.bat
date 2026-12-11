@echo off
chcp 65001 >nul
title Gunes Cati - gelistirme
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\GunesCati\venv"
set "PY=%VENV%\Scripts\python.exe"

where python >nul 2>nul || (echo Python bulunamadi. & pause & exit /b)
where npm >nul 2>nul || (echo Node.js bulunamadi. nodejs.org adresinden LTS surumunu kur. & pause & exit /b)

if not exist "%PY%" (
  echo Python kutuphaneleri kuruluyor ^(OneDrive disina^)...
  python -m venv "%VENV%" || (pause & exit /b)
)
"%PY%" -m pip install -q --disable-pip-version-check -r api\requirements.txt || (pause & exit /b)

if not exist "web\node_modules" (
  echo Arayuz paketleri kuruluyor, ilk seferde 1-2 dakika surer...
  pushd web & call npm install --no-fund --no-audit & popd
)

start "Gunes Cati - API" cmd /k "cd /d "%~dp0api" && "%PY%" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
start "Gunes Cati - Arayuz" cmd /k "cd /d "%~dp0web" && npm run dev -- --open"
echo.
echo Iki pencere acildi: API ^(port 8000^) ve arayuz ^(http://localhost:5173^).
echo Kodda degisiklik yaptiginda sayfa kendiliginden yenilenir.
echo Kapatmak icin o iki pencereyi kapat.
timeout /t 8 >nul
