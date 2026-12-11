# ☀️ Güneş Çatı

Ev sahipleri için çatı güneş enerjisi hesaplayıcısı: adresini bul, uydu haritasında çatını çiz,
panel sayısını, yıllık üretimi, tasarrufu ve yatırımın kaç yılda geri döneceğini gör.

> Rooftop solar estimator for homeowners in Türkiye: find your address, draw your roof on satellite imagery,
> and get panel count, annual yield, savings and payback period.

**Durum:** geliştirme aşamasında (MVP 1/4: harita ve çatı çizimi tamam).

## Teknolojiler
- **Ön yüz:** React 19, TypeScript, Vite, Leaflet, Leaflet-Geoman (çizim), Turf (alan hesabı)
- **Arka uç:** Python, FastAPI
- **Veri:** OpenStreetMap Nominatim (adres), Esri World Imagery (uydu), PVGIS – Avrupa Komisyonu (güneş ışınımı)
- **Test:** Vitest, pytest

## Mimari
```
web/   → React + TypeScript arayüz
  src/components/  Harita, adres arama
  src/lib/         geometri (alan → panel → kWp), adres servisi
api/   → FastAPI: PVGIS bağlantısı ve hesap motoru
```

## Çalıştırma
```
cd api && pip install -r requirements.txt && uvicorn app.main:app --reload
cd web && npm install && npm run dev
```

## Testler
```
cd web && npx vitest run
cd api && pytest -q
```

## Lisans
Tüm hakları saklıdır. Kod yalnızca incelenmek için açıktır; bkz. [LICENSE](LICENSE).
