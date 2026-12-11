# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import pytest

from app import pvgis

# Kayseri, 5 kWp, 30° güney için PVGIS biçiminde örnek cevap (değerler gerçekçi, test için sabit)
AYLIK = [390, 470, 640, 720, 820, 880, 930, 900, 760, 610, 430, 360]


def pvgis_cevabi(aylik=AYLIK):
    return {
        "outputs": {
            "monthly": {"fixed": [{"month": i + 1, "E_m": e} for i, e in enumerate(aylik)]},
            "totals": {"fixed": {"E_y": sum(aylik)}},
        }
    }


@pytest.fixture(autouse=True)
def onbellegi_temizle():
    pvgis._onbellekli.cache_clear()
    yield
    pvgis._onbellekli.cache_clear()
