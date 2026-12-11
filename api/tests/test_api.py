# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
from fastapi.testclient import TestClient

from app import pvgis
from app.main import app
from tests.conftest import AYLIK

istemci = TestClient(app)
ISTEK = {"enlem": 38.72, "boylam": 35.48, "guc_kw": 5, "egim": 30, "yon": 0, "aylik_fatura_tl": 2000}


def test_hesap_uctan_uca(monkeypatch):
    monkeypatch.setattr(pvgis, "uretim_hesapla",
                        lambda *a, **k: pvgis.Uretim(sum(AYLIK), tuple(float(x) for x in AYLIK)))
    y = istemci.post("/api/hesap", json=ISTEK)
    assert y.status_code == 200
    d = y.json()
    assert len(d["aylik_uretim_kwh"]) == 12
    assert d["maliyet_alt_tl"] == 150_000 and d["maliyet_ust_tl"] == 210_000
    assert d["aylik_tuketim_kwh"] == 2000 / 3.24
    assert "PVGIS" in d["kaynak"]


def test_turkiye_disi_konum_reddedilir():
    assert istemci.post("/api/hesap", json={**ISTEK, "enlem": 51.5}).status_code == 422


def test_servis_hatasi_502_doner(monkeypatch):
    def hata(*a, **k):
        raise pvgis.PvgisHatasi("Güneş verisi servisi şu an yoğun.")

    monkeypatch.setattr(pvgis, "uretim_hesapla", hata)
    y = istemci.post("/api/hesap", json=ISTEK)
    assert y.status_code == 502 and "yoğun" in y.json()["detail"]
