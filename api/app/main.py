# Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
"""Güneş Çatı API: ön yüzün çağıramadığı dış servisler (PVGIS) ve hesap motoru."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Güneş Çatı API", version="0.1.0", docs_url="/api/belgeler", openapi_url="/api/openapi.json")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/saglik")
def saglik() -> dict:
    return {"durum": "hazır", "surum": app.version}
