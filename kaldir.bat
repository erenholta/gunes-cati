@echo off
cd /d "%~dp0"
choice /c EH /m "Gunes Cati simgeleri ve kutuphaneleri kaldirilsin mi? E=Evet, H=Hayir"
if errorlevel 2 exit /b
where py >nul 2>nul && (py -3 kur.py --kaldir) || (python kur.py --kaldir)
pause
