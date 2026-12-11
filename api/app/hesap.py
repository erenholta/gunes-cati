# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Finansal hesap: maliyet aralığı, mesken aylık mahsuplaşmasıyla tasarruf, geri ödeme süresi.

Varsayımlar (2026, Türkiye):
- Bataryasız kurulum: 3 kW ≈ 90–130 bin TL, 5 kW ≈ 150–210 bin TL, 10 kW ≈ 250–370 bin TL.
- Mesken aboneleri aylık mahsuplaşmaya tabidir: bir ay içinde üretilen enerji o ayın tüketimini karşılar,
  fazlası şebekeye satılır. Fazla enerji tarife fiyatının altında bir fiyattan alındığı için ayrı oranla hesaplanır.
- Panel verimi yılda %0,5 düşer; hesap 25 yıllık ömür üzerinden yapılır.
"""
from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass

# kW başı (en düşük, en yüksek) TL – piyasa haberlerinden derlenen 2026 aralıkları
_FIYAT_NOKTALARI = [(3, 30_000, 43_300), (5, 30_000, 42_000), (10, 25_000, 37_000), (20, 23_000, 34_000)]
OMUR_YIL = 25
YILLIK_VERIM_KAYBI = 0.005


@dataclass(frozen=True)
class Varsayimlar:
    birim_fiyat_tl: float = 3.24           # TL/kWh, mesken düşük kademe (Nisan 2026 tarifesi)
    fazla_satis_orani: float = 0.70        # fazla enerjinin, tarife fiyatına göre ödenme oranı (tahmini)
    yillik_fiyat_artisi: float = 0.0       # reel hesap için 0; enflasyonlu senaryo için artırılabilir


def kw_basi_fiyat(guc_kw: float) -> tuple[float, float]:
    """Kurulu güce göre kW başı maliyet aralığı (doğrusal ara değer)."""
    noktalar = _FIYAT_NOKTALARI
    if guc_kw <= noktalar[0][0]:
        return noktalar[0][1], noktalar[0][2]
    if guc_kw >= noktalar[-1][0]:
        return noktalar[-1][1], noktalar[-1][2]
    i = bisect_left([n[0] for n in noktalar], guc_kw)
    (g0, a0, b0), (g1, a1, b1) = noktalar[i - 1], noktalar[i]
    t = (guc_kw - g0) / (g1 - g0)
    return a0 + t * (a1 - a0), b0 + t * (b1 - b0)


def maliyet_araligi(guc_kw: float) -> tuple[float, float]:
    alt, ust = kw_basi_fiyat(guc_kw)
    return guc_kw * alt, guc_kw * ust


@dataclass(frozen=True)
class Sonuc:
    yillik_uretim_kwh: float
    oz_tuketim_kwh: float
    fazla_kwh: float
    yillik_tasarruf_tl: float
    maliyet_alt_tl: float
    maliyet_ust_tl: float
    geri_odeme_yil: tuple[float | None, float | None]  # (en iyi, en kötü)
    omur_boyu_net_kazanc_tl: tuple[float, float]
    karsilama_orani: float  # üretimin tüketimi karşılama yüzdesi


# erenholta: mesken için aylık mahsuplaşma; saatlik modele geçilirse burası değişecek
def yillik_tasarruf(aylik_uretim: list[float] | tuple[float, ...], aylik_tuketim_kwh: float,
                    v: Varsayimlar) -> tuple[float, float, float]:
    """Aylık mahsuplaşma: (tasarruf TL, tüketime giden kWh, şebekeye satılan kWh)."""
    oz = sum(min(u, aylik_tuketim_kwh) for u in aylik_uretim)
    fazla = sum(max(u - aylik_tuketim_kwh, 0.0) for u in aylik_uretim)
    tl = oz * v.birim_fiyat_tl + fazla * v.birim_fiyat_tl * v.fazla_satis_orani
    return tl, oz, fazla


def _geri_odeme(maliyet: float, ilk_yil_tl: float, v: Varsayimlar) -> float | None:
    birikim = 0.0
    for yil in range(1, OMUR_YIL + 1):
        bu_yil = ilk_yil_tl * (1 - YILLIK_VERIM_KAYBI) ** (yil - 1) * (1 + v.yillik_fiyat_artisi) ** (yil - 1)
        if birikim + bu_yil >= maliyet:
            return round(yil - 1 + (maliyet - birikim) / bu_yil, 1)
        birikim += bu_yil
    return None  # ömür içinde geri dönmüyor


def _omur_boyu(ilk_yil_tl: float, v: Varsayimlar) -> float:
    return sum(ilk_yil_tl * (1 - YILLIK_VERIM_KAYBI) ** (y - 1) * (1 + v.yillik_fiyat_artisi) ** (y - 1)
               for y in range(1, OMUR_YIL + 1))


def hesapla(guc_kw: float, aylik_uretim: list[float] | tuple[float, ...], aylik_tuketim_kwh: float,
            v: Varsayimlar = Varsayimlar()) -> Sonuc:
    if aylik_tuketim_kwh < 0:
        raise ValueError("Tüketim negatif olamaz.")
    tl, oz, fazla = yillik_tasarruf(aylik_uretim, aylik_tuketim_kwh, v)
    alt, ust = maliyet_araligi(guc_kw)
    toplam = _omur_boyu(tl, v)
    yillik_tuketim = aylik_tuketim_kwh * 12
    return Sonuc(
        yillik_uretim_kwh=sum(aylik_uretim),
        oz_tuketim_kwh=oz,
        fazla_kwh=fazla,
        yillik_tasarruf_tl=tl,
        maliyet_alt_tl=alt,
        maliyet_ust_tl=ust,
        geri_odeme_yil=(_geri_odeme(alt, tl, v), _geri_odeme(ust, tl, v)),
        omur_boyu_net_kazanc_tl=(toplam - ust, toplam - alt),
        karsilama_orani=min(sum(aylik_uretim) / yillik_tuketim, 9.99) if yillik_tuketim else 0.0,
    )


# erenholta: %10 pay, kış aylarındaki düşük üretimi dengelemek için
def onerilen_guc(cati_guc_kw: float, yillik_uretim_kwh: float, aylik_tuketim_kwh: float) -> float:
    """Tüketimi karşılayacak kadar güç (%10 pay ile); çatının alabileceğinden fazla olamaz.

    Mesken GES'te tüketimin çok üstünde kurulum, fazlası düşük fiyattan satıldığı için verimsizdir.
    """
    if yillik_uretim_kwh <= 0 or cati_guc_kw <= 0:
        return 0.0
    kw_basi_uretim = yillik_uretim_kwh / cati_guc_kw
    gereken = aylik_tuketim_kwh * 12 * 1.1 / kw_basi_uretim
    return round(min(cati_guc_kw, max(gereken, 1.0)), 2)
