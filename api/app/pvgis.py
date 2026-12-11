# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""PVGIS (Avrupa Komisyonu JRC) istemcisi: verilen konum ve panel düzeni için aylık/yıllık üretim.

Ücretsiz, anahtar gerektirmez; sınır saniyede 30 istek. Tarayıcıdan doğrudan çağrılamadığı için
ön yüz bu servisi arka uç üzerinden kullanır.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import httpx

PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"
SISTEM_KAYBI = 14  # %: kablo, inverter, kirlenme vb. (PVGIS varsayılanı)


class PvgisHatasi(Exception):
    """Servis cevap vermedi ya da beklenmeyen veri döndü."""


@dataclass(frozen=True)
class Uretim:
    yillik_kwh: float
    aylik_kwh: tuple[float, ...]  # Ocak..Aralık


def _istek_parametreleri(enlem: float, boylam: float, guc_kw: float, egim: float, yon: float) -> dict:
    return {
        "lat": round(enlem, 4), "lon": round(boylam, 4),
        "peakpower": round(guc_kw, 2), "loss": SISTEM_KAYBI,
        "angle": round(egim), "aspect": round(yon),  # PVGIS: 0 = güney, -90 = doğu, 90 = batı
        "mountingplace": "building", "outputformat": "json",
    }


def ayristir(veri: dict) -> Uretim:
    try:
        aylar = sorted(veri["outputs"]["monthly"]["fixed"], key=lambda a: a["month"])
        aylik = tuple(float(a["E_m"]) for a in aylar)
        yillik = float(veri["outputs"]["totals"]["fixed"]["E_y"])
    except (KeyError, TypeError, ValueError) as e:
        raise PvgisHatasi("Güneş verisi servisinden beklenmeyen cevap geldi.") from e
    if len(aylik) != 12:
        raise PvgisHatasi("Güneş verisi servisi 12 aylık veri döndürmedi.")
    return Uretim(yillik_kwh=yillik, aylik_kwh=aylik)


def uretim_hesapla(enlem: float, boylam: float, guc_kw: float, egim: float, yon: float,
                   istemci: httpx.Client | None = None) -> Uretim:
    if guc_kw <= 0:
        raise ValueError("Kurulu güç sıfırdan büyük olmalı.")
    # Aynı çatı tekrar hesaplanırsa servise yeniden gidilmez.
    return _onbellekli(round(enlem, 4), round(boylam, 4), round(guc_kw, 2), round(egim), round(yon), istemci)


# erenholta: koordinat 4 haneye yuvarlanıyor (~10 m), aynı çatı için servise tekrar gidilmesin
@lru_cache(maxsize=512)
def _onbellekli(enlem, boylam, guc_kw, egim, yon, istemci) -> Uretim:
    sahip = istemci is None
    istemci = istemci or httpx.Client(timeout=25, headers={"User-Agent": "GunesCati/0.3 (github.com/erenholta/gunes-cati)"})
    try:
        yanit = None
        for deneme in range(2):  # geçici ağ hatasında bir kez daha dener
            try:
                yanit = istemci.get(PVGIS_URL, params=_istek_parametreleri(enlem, boylam, guc_kw, egim, yon))
                break
            except httpx.HTTPError as e:
                if deneme == 1:
                    raise PvgisHatasi("Güneş verisi servisine ulaşılamadı. İnternet bağlantını kontrol edip tekrar dene.") from e
    finally:
        if sahip:
            istemci.close()
    if yanit.status_code == 429:
        raise PvgisHatasi("Güneş verisi servisi şu an yoğun. Birkaç saniye sonra tekrar dene.")
    if yanit.status_code != 200:
        raise PvgisHatasi(f"Güneş verisi servisi hata verdi ({yanit.status_code}).")
    return ayristir(yanit.json())
