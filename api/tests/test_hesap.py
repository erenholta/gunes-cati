# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import pytest

from app import hesap
from tests.conftest import AYLIK


def test_maliyet_aralik_noktalari_haberlerle_uyumlu():
    # 2026: 5 kW ≈ 150–210 bin TL, 10 kW ≈ 250–370 bin TL
    assert hesap.maliyet_araligi(5) == (150_000, 210_000)
    assert hesap.maliyet_araligi(10) == (250_000, 370_000)


def test_ara_guc_dogrusal():
    alt, ust = hesap.kw_basi_fiyat(7.5)
    assert 25_000 < alt < 30_000 and 37_000 < ust < 42_000


def test_aylik_mahsuplasma_fazlayi_ayri_fiyatlar():
    v = hesap.Varsayimlar(birim_fiyat_tl=3.0, fazla_satis_orani=0.5)
    tl, oz, fazla = hesap.yillik_tasarruf([100, 300], 200, v)
    assert oz == 300 and fazla == 100          # 1. ay 100 kullanıldı; 2. ay 200 kullanıldı + 100 fazla
    assert tl == pytest.approx(300 * 3.0 + 100 * 1.5)


def test_tuketim_uretimden_fazlaysa_hepsi_oz_tuketim():
    tl, oz, fazla = hesap.yillik_tasarruf(AYLIK, 10_000, hesap.Varsayimlar())
    assert fazla == 0 and oz == sum(AYLIK)


def test_geri_odeme_makul_aralikta():
    s = hesap.hesapla(5, AYLIK, aylik_tuketim_kwh=700)
    en_iyi, en_kotu = s.geri_odeme_yil
    assert 5 < en_iyi < en_kotu < 15
    assert s.yillik_uretim_kwh == sum(AYLIK)
    assert s.omur_boyu_net_kazanc_tl[0] < s.omur_boyu_net_kazanc_tl[1]


def test_cok_kucuk_tuketimde_geri_donmeyebilir():
    s = hesap.hesapla(10, AYLIK, aylik_tuketim_kwh=10, v=hesap.Varsayimlar(fazla_satis_orani=0))
    assert s.geri_odeme_yil == (None, None)


def test_negatif_tuketim_reddedilir():
    with pytest.raises(ValueError):
        hesap.hesapla(5, AYLIK, -1)


def test_onerilen_guc_tuketime_gore():
    # 5 kW çatı yılda 7.730 kWh üretiyor; aylık 300 kWh tüketim için ≈ 2,6 kW yeterli
    assert hesap.onerilen_guc(5, 7730, 300) == pytest.approx(5 * 300 * 12 * 1.1 / 7730, abs=0.01)


def test_onerilen_guc_catiyi_asmaz():
    assert hesap.onerilen_guc(3, 4600, 2000) == 3
