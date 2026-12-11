# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import httpx
import pytest

from app import pvgis
from tests.conftest import AYLIK, pvgis_cevabi


def istemci(isleyici):
    return httpx.Client(transport=httpx.MockTransport(isleyici))


def test_dogru_parametrelerle_cagirir_ve_ayristirir():
    gelen = {}

    def isleyici(istek: httpx.Request):
        gelen.update(dict(istek.url.params))
        return httpx.Response(200, json=pvgis_cevabi())

    u = pvgis.uretim_hesapla(38.72051, 35.48263, 5.0, 30, 0, istemci(isleyici))
    assert u.yillik_kwh == sum(AYLIK)
    assert u.aylik_kwh == tuple(float(x) for x in AYLIK)
    assert gelen["lat"] == "38.7205" and gelen["peakpower"] == "5.0"
    assert gelen["aspect"] == "0" and gelen["loss"] == "14" and gelen["outputformat"] == "json"


def test_ayni_istek_onbellekten_gelir():
    sayac = {"n": 0}

    def isleyici(_):
        sayac["n"] += 1
        return httpx.Response(200, json=pvgis_cevabi())

    c = istemci(isleyici)
    pvgis.uretim_hesapla(38.72, 35.48, 5, 30, 0, c)
    pvgis.uretim_hesapla(38.72, 35.48, 5, 30, 0, c)
    assert sayac["n"] == 1


@pytest.mark.parametrize("kod, metin", [(429, "yoğun"), (500, "hata verdi")])
def test_servis_hatalari_anlasilir_mesaj_verir(kod, metin):
    with pytest.raises(pvgis.PvgisHatasi, match=metin):
        pvgis.uretim_hesapla(38.72, 35.48, 5, 30, 0, istemci(lambda _: httpx.Response(kod)))


def test_baglanti_hatasi():
    def isleyici(_):
        raise httpx.ConnectError("yok")

    with pytest.raises(pvgis.PvgisHatasi, match="ulaşılamadı"):
        pvgis.uretim_hesapla(38.72, 35.48, 5, 30, 0, istemci(isleyici))


def test_bozuk_cevap():
    with pytest.raises(pvgis.PvgisHatasi):
        pvgis.ayristir({"outputs": {}})


def test_sifir_guc_reddedilir():
    with pytest.raises(ValueError):
        pvgis.uretim_hesapla(38.72, 35.48, 0, 30, 0)
