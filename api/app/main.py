# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Güneş Çatı API: ön yüzün çağıramadığı dış servisler (PVGIS) ve hesap motoru."""
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import hesap, pvgis, teklif

app = FastAPI(title="Güneş Çatı API", version="0.4.0", docs_url="/api/belgeler", openapi_url="/api/openapi.json")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class HesapIstegi(BaseModel):
    enlem: float = Field(ge=35.5, le=42.5, description="Türkiye sınırları içinde")
    boylam: float = Field(ge=25.5, le=45.0)
    guc_kw: float = Field(gt=0, le=100, description="Kurulu güç (kWp)")
    egim: float = Field(ge=0, le=90, description="Panel eğimi (derece)")
    yon: float = Field(ge=-180, le=180, description="0 = güney, -90 = doğu, 90 = batı")
    aylik_fatura_tl: float = Field(gt=0, le=1_000_000)
    birim_fiyat_tl: float = Field(default=3.24, gt=0, le=50)
    fazla_satis_orani: float = Field(default=0.70, ge=0, le=1)


@app.get("/api/saglik")
def saglik() -> dict:
    return {"durum": "hazır", "surum": app.version}


@app.post("/api/hesap")
def hesap_yap(istek: HesapIstegi) -> dict:
    try:
        uretim = pvgis.uretim_hesapla(istek.enlem, istek.boylam, istek.guc_kw, istek.egim, istek.yon)
    except pvgis.PvgisHatasi as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    v = hesap.Varsayimlar(birim_fiyat_tl=istek.birim_fiyat_tl, fazla_satis_orani=istek.fazla_satis_orani)
    aylik_tuketim = istek.aylik_fatura_tl / istek.birim_fiyat_tl
    sonuc = hesap.hesapla(istek.guc_kw, uretim.aylik_kwh, aylik_tuketim, v)
    return {
        "onerilen_guc_kw": hesap.onerilen_guc(istek.guc_kw, uretim.yillik_kwh, aylik_tuketim),
        "aylik_uretim_kwh": list(uretim.aylik_kwh),
        "aylik_tuketim_kwh": aylik_tuketim,
        **asdict(sonuc),
        "varsayimlar": asdict(v),
        "kaynak": "PVGIS 5.3 – Avrupa Komisyonu Ortak Araştırma Merkezi",
    }


@app.post("/api/teklif", status_code=201)
def teklif_iste(istek: teklif.TeklifIstegi, request: Request) -> dict:
    ip = request.client.host if request.client else "bilinmiyor"
    if teklif.hiz_siniri_asildi(ip):
        raise HTTPException(status_code=429, detail="Çok fazla talep gönderildi. Bir saat sonra tekrar dene.")
    numara = teklif.kaydet(istek)
    return {"numara": numara, "mesaj": "Talebin alındı. Bölgendeki kurulum firmaları seninle iletişime geçecek."}


# Derlenmiş arayüz (web/dist) varsa aynı adresten sunulur: tek komutla, sadece Python ile çalışır.
_ARAYUZ = Path(__file__).resolve().parents[2] / "web" / "dist"
if _ARAYUZ.is_dir():
    app.mount("/", StaticFiles(directory=_ARAYUZ, html=True), name="arayuz")
