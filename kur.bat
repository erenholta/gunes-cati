@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 kur.py) || (python kur.py)
echo.
pause
