# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Güneş Çatı kurulumu: kütüphaneler OneDrive dışına kurulur, masaüstü ve Başlat menüsüne simge eklenir.

Kullanım:  kur.bat           (kurar / günceller)
           kaldir.bat        (simgeleri ve kütüphaneleri kaldırır; kod ve kayıtlar kalır)
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
HEDEF = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "GunesCati"
VENV = HEDEF / "venv"
PYW = VENV / "Scripts" / "pythonw.exe"
PY = VENV / "Scripts" / "python.exe"
POWERSHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")


def adim(n: int, toplam: int, metin: str) -> None:
    print(f"[{n}/{toplam}] {metin}")


def calistir(komut: list[str], cwd: Path = KOK) -> None:
    sonuc = subprocess.run(komut, cwd=cwd)
    if sonuc.returncode != 0:
        raise SystemExit(f"Adım başarısız oldu: {' '.join(map(str, komut[:3]))} …")


def kisayollar(sil: bool = False) -> None:
    komut = [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(KOK / "kisayol.ps1"),
             "-Hedef", str(PYW), "-Klasor", str(KOK)]
    calistir(komut + (["-Sil"] if sil else []))


def kur() -> None:
    print("Güneş Çatı kurulumu\nKütüphaneler buraya kurulur (OneDrive dışı):", HEDEF, "\n")
    adim(1, 4, "Python ortamı hazırlanıyor...")
    if not PY.exists():
        calistir([sys.executable, "-m", "venv", str(VENV)])
    calistir([str(PY), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(KOK / "api" / "requirements.txt")])

    adim(2, 4, "Arayüz dosyaları kontrol ediliyor...")
    if not (KOK / "web" / "dist" / "index.html").exists():
        npm = shutil.which("npm.cmd") or shutil.which("npm")
        if not npm:
            raise SystemExit("web\\dist bulunamadı ve Node.js yok. Node.js'i kurup tekrar dene.")
        calistir([npm, "install", "--no-fund", "--no-audit"], KOK / "web")
        calistir([npm, "run", "build"], KOK / "web")

    adim(3, 4, "İndirme önbelleği temizleniyor (yer açmak için)...")
    subprocess.run([str(PY), "-m", "pip", "cache", "purge"], capture_output=True)

    adim(4, 4, "Masaüstü ve Başlat menüsü simgesi oluşturuluyor...")
    kisayollar()
    print("\nKurulum bitti. Masaüstündeki \"Güneş Çatı\" simgesine çift tıkla.")


def kaldir() -> None:
    kisayollar(sil=True)
    shutil.rmtree(HEDEF, ignore_errors=True)
    print("Simgeler ve kütüphaneler kaldırıldı. Kod ve kayıtlar yerinde duruyor.")


if __name__ == "__main__":
    try:
        kaldir() if "--kaldir" in sys.argv else kur()
    except SystemExit as e:
        if e.code not in (None, 0):
            print("\nHATA:", e.code)
            sys.exit(1)
