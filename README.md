# ☀️ Güneş Çatı

Ev sahipleri için çatı güneş enerjisi hesaplayıcısı: adresini bul, uydu haritasında çatını çiz,
panel sayısını, yıllık üretimi, tasarrufu ve yatırımın kaç yılda geri döneceğini gör.

> Rooftop solar estimator for homeowners in Türkiye: find your address, draw your roof on satellite imagery,
> and get panel count, annual yield, savings and payback period.

**Durum:** geliştirme aşamasında (MVP 3/4: harita, çatı çizimi, PVGIS üretim, finansal hesap, teklif formu ve PDF rapor tamam).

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
  src/components/  HesapFormu, Sonuc (aylık grafik)
api/   → FastAPI
  app/pvgis.py     PVGIS istemcisi (önbellek, hata yönetimi)
  app/hesap.py     maliyet aralığı, aylık mahsuplaşma, geri ödeme, önerilen güç
  app/teklif.py    teklif talepleri (KVKK onayı zorunlu, SQLite, kötüye kullanım sınırı)
  app/main.py      /api/hesap, /api/teklif uç noktaları (girdi doğrulama)
```

## Hesap yöntemi
- **Üretim:** PVGIS 5.3, konum + kurulu güç + eğim + yön, %14 sistem kaybı.
- **Maliyet:** 2026 Türkiye piyasası bataryasız kurulum aralıkları (3 / 5 / 10 / 20 kW noktaları arasında doğrusal).
- **Tasarruf:** Mesken aylık mahsuplaşması; ay içinde tüketimi aşan üretim tarifenin altında bir oranla satılır.
- **Geri ödeme ve 25 yıllık kazanç:** Yılda %0,5 panel verim kaybı ile.
- **Önerilen güç:** Yıllık tüketimin %110'unu karşılayan güç (çatı kapasitesiyle sınırlı).

## Gizlilik
Teklif formu yalnızca ad, cep telefonu, il ve sistem gücünü açık onayla kaydeder; adres ve konum saklanmaz.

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
