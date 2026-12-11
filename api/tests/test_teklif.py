# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import teklif
from app.main import app

TEKLIF = {"ad": "Ali Yılmaz", "telefon": "0532 123 45 67", "il": "Kayseri", "guc_kw": 4.4,
          "yillik_uretim_kwh": 6800, "kvkk_onay": True}


@pytest.fixture(autouse=True)
def gecici_veritabani(tmp_path, monkeypatch):
    monkeypatch.setattr(teklif, "VERI_YOLU", tmp_path / "t.db")
    teklif._SON_ISTEKLER.clear()


def test_teklif_kaydedilir_ve_telefon_duzenlenir():
    y = TestClient(app).post("/api/teklif", json={**TEKLIF, "telefon": "+90 (532) 123-45-67"})
    assert y.status_code == 201 and y.json()["numara"] == 1
    satir = sqlite3.connect(teklif.VERI_YOLU).execute("SELECT ad, telefon, il FROM teklif").fetchone()
    assert satir == ("Ali Yılmaz", "05321234567", "Kayseri")


def test_kvkk_onayi_olmadan_kayit_yok():
    y = TestClient(app).post("/api/teklif", json={**TEKLIF, "kvkk_onay": False})
    assert y.status_code == 422
    assert not teklif.VERI_YOLU.exists()


@pytest.mark.parametrize("tel", ["123", "0212 123 45 67", "05321234"])
def test_gecersiz_telefon(tel):
    assert TestClient(app).post("/api/teklif", json={**TEKLIF, "telefon": tel}).status_code == 422


def test_hiz_siniri():
    c = TestClient(app)
    kodlar = [c.post("/api/teklif", json=TEKLIF).status_code for _ in range(6)]
    assert kodlar[:5] == [201] * 5 and kodlar[5] == 429


def test_bir_yildan_eski_kayit_silinir():
    teklif.kaydet(teklif.TeklifIstegi(**TEKLIF))
    with sqlite3.connect(teklif.VERI_YOLU) as b:
        b.execute("UPDATE teklif SET zaman = datetime('now', '-400 days')")
    teklif.kaydet(teklif.TeklifIstegi(**TEKLIF))
    assert sqlite3.connect(teklif.VERI_YOLU).execute("SELECT COUNT(*) FROM teklif").fetchone()[0] == 1
