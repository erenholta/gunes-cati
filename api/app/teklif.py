# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Teklif talepleri: KVKK açık rızası olmadan kayıt alınmaz; yalnızca gerekli alanlar saklanır."""
from __future__ import annotations

import os
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

VERI_YOLU = Path(os.environ.get("GUNES_CATI_VERI", Path(__file__).resolve().parent.parent / "veri" / "teklifler.db"))
_TEL = re.compile(r"^(?:\+?90|0)?5\d{9}$")
_SON_ISTEKLER: dict[str, list[float]] = {}  # basit kötüye kullanım koruması (IP başına)


class TeklifIstegi(BaseModel):
    ad: str = Field(min_length=2, max_length=80)
    telefon: str = Field(max_length=20)
    il: str = Field(min_length=2, max_length=40)
    guc_kw: float = Field(gt=0, le=100)
    yillik_uretim_kwh: float = Field(ge=0, le=500_000)
    kvkk_onay: bool

    @field_validator("telefon")
    @classmethod
    def telefon_gecerli(cls, v: str) -> str:
        sade = re.sub(r"[\s()-]", "", v)
        if not _TEL.match(sade):
            raise ValueError("Geçerli bir cep telefonu yaz (ör. 0532 123 45 67).")
        return "0" + sade[-10:]

    @field_validator("kvkk_onay")
    @classmethod
    def onay_sart(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Bilgilerinin paylaşılması için onay vermen gerekiyor.")
        return v


def _baglan() -> sqlite3.Connection:
    VERI_YOLU.parent.mkdir(parents=True, exist_ok=True)
    bag = sqlite3.connect(VERI_YOLU)
    bag.execute("""CREATE TABLE IF NOT EXISTS teklif (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        zaman TEXT NOT NULL DEFAULT (datetime('now')),
        ad TEXT NOT NULL, telefon TEXT NOT NULL, il TEXT NOT NULL,
        guc_kw REAL NOT NULL, yillik_uretim_kwh REAL NOT NULL)""")
    return bag


# erenholta: tek sunucu için yeterli; çok sunucuya geçilirse paylaşılan bir sayaç gerekir
def hiz_siniri_asildi(ip: str, sinir: int = 5, pencere_sn: int = 3600) -> bool:
    simdi = time.time()
    liste = [t for t in _SON_ISTEKLER.get(ip, []) if simdi - t < pencere_sn]
    _SON_ISTEKLER[ip] = liste + [simdi]
    return len(liste) >= sinir


SAKLAMA_GUN = 365


def kaydet(t: TeklifIstegi) -> int:
    with closing(_baglan()) as bag, bag:
        # Aydınlatma metnindeki süre: 1 yıldan eski kayıtlar silinir
        bag.execute("DELETE FROM teklif WHERE zaman < datetime('now', ?)", (f"-{SAKLAMA_GUN} days",))
        imlec = bag.execute(
            "INSERT INTO teklif (ad, telefon, il, guc_kw, yillik_uretim_kwh) VALUES (?, ?, ?, ?, ?)",
            (t.ad.strip(), t.telefon, t.il.strip(), t.guc_kw, t.yillik_uretim_kwh),
        )
        return int(imlec.lastrowid)
