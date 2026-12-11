# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Geliştirme ortamını başlatır: Python sanal ortamı + arayüz paketleri + API ve arayüz sunucuları.

Her adım gelistir.log dosyasına yazılır; bir şey ters giderse sebep oradadır.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

KOK = Path(__file__).resolve().parent
LOG = KOK / "gelistir.log"
VENV = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "GunesCati" / "venv"
WINDOWS = os.name == "nt"
VENV_PY = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")
YENI_PENCERE = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)


def yaz(metin: str) -> None:
    print(metin)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {metin}\n")


def calistir(komut: list[str], cwd: Path) -> None:
    yaz(f"$ {' '.join(map(str, komut))}  (klasör: {cwd.name})")
    sonuc = subprocess.run(komut, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if sonuc.stdout.strip():
        yaz(sonuc.stdout.strip()[-2000:])
    if sonuc.returncode != 0:
        yaz(sonuc.stderr.strip()[-3000:])
        raise SystemExit(f"Komut başarısız oldu (kod {sonuc.returncode}). Ayrıntı: {LOG}")


def main() -> None:
    LOG.write_text("", encoding="utf-8")
    yaz(f"Python {sys.version.split()[0]}  |  {sys.executable}")
    npm = shutil.which("npm.cmd" if WINDOWS else "npm") or shutil.which("npm")
    if not npm:
        raise SystemExit("Node.js (npm) bulunamadı. nodejs.org adresinden LTS sürümünü kur, bilgisayarı yeniden başlat.")
    yaz(f"npm: {npm}")
    node = shutil.which("node")
    if node:
        surum = subprocess.run([node, "-v"], capture_output=True, text=True).stdout.strip()
        yaz(f"node: {surum}")
        ana, ara = (int(x) for x in surum.lstrip("v").split(".")[:2])
        if (ana, ara) < (20, 19):
            raise SystemExit(f"Node.js {surum} eski. Arayüz için en az 20.19 gerekiyor: nodejs.org adresinden LTS sürümünü kur.")

    if not VENV_PY.exists():
        yaz("Python sanal ortamı oluşturuluyor (OneDrive dışında)...")
        calistir([sys.executable, "-m", "venv", str(VENV)], KOK)
    calistir([str(VENV_PY), "-m", "pip", "install", "-q", "--disable-pip-version-check",
              "-r", str(KOK / "api" / "requirements.txt")], KOK)

    web = KOK / "web"
    if not (web / "node_modules").exists():
        yaz("Arayüz paketleri kuruluyor (ilk seferde 1-2 dakika)...")
        calistir([npm, "install", "--no-fund", "--no-audit"], web)

    yaz("API başlatılıyor: http://127.0.0.1:8000")
    subprocess.Popen([str(VENV_PY), "-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000"],
                     cwd=KOK / "api", creationflags=YENI_PENCERE)
    yaz("Arayüz başlatılıyor: http://localhost:5173")
    # cmd /k: arayüz sunucusu hata verirse pencere kapanmaz, hata okunabilir
    komut = ["cmd", "/k", npm, "run", "dev", "--", "--open"] if WINDOWS else [npm, "run", "dev", "--", "--open"]
    subprocess.Popen(komut, cwd=web, creationflags=YENI_PENCERE)
    yaz("Hazır. İki yeni pencere açıldı; kapatmak için onları kapat.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            yaz(f"HATA: {e.code}")
            raise
    except Exception:
        yaz("HATA:\n" + traceback.format_exc())
        raise
