# ☀️ Güneş Çatı

Ev sahipleri için çatı güneş enerjisi hesaplayıcısı: adresini bul, uydu haritasında çatını çiz,
panel sayısını, yıllık üretimi, tasarrufu ve yatırımın kaç yılda geri döneceğini gör.

> Rooftop solar estimator for homeowners in Türkiye: find your address, draw your roof on satellite imagery,
> and get panel count, annual yield, savings and payback period.

**Durum:** MVP tamam: harita, çatı çizimi, PVGIS üretim, finansal hesap, teklif formu, PDF rapor.

## Teknolojiler
- **Ön yüz:** React 19, TypeScript, Vite, Leaflet, Leaflet-Geoman (çizim), Turf (alan hesabı)
- **Arka uç:** Python, FastAPI
- **Veri:** OpenStreetMap Nominatim (adres), Esri World Imagery + yer adları (uydu), PVGIS – Avrupa Komisyonu (güneş ışınımı)
- **Test:** Vitest, pytest

## Mimari
```
uygulama.pyw → masaüstü başlatıcı (sunucu + Edge uygulama penceresi, kapanınca temizlik)
kur.py       → kurulum / kaldırma, kısayollar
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
Teklif formu yalnızca ad, cep telefonu, il ve sistem gücünü açık onayla kaydeder; adres ve konum saklanmaz. Kayıtlar 1 yıl sonra kendiliğinden silinir.

## Çalıştırma
**Masaüstü uygulaması (Windows):** `kur.bat` – kütüphaneleri OneDrive dışına kurar, masaüstüne ve Başlat menüsüne
**Güneş Çatı** simgesi ekler. Simge uygulamayı kendi penceresinde açar; pencere kapanınca arka plandaki sunucu da kapanır.
Sadece bu bilgisayarda çalışır (127.0.0.1), hesap ya da kayıt gerektirmez. Kaldırmak için `kaldir.bat`.

**Tek seferlik çalıştırma:** `baslat.bat`

**Geliştirme (Windows, tek tık):** `gelistir.bat` – API'yi ve arayüzü iki pencerede başlatır, değişiklikler anında yansır.

**Geliştirme (elle):**
```
cd api && pip install -r requirements.txt && uvicorn app.main:app --reload
cd web && npm install && npm run dev
```
Arayüz derlenince (`npm run build`) API aynı adresten arayüzü de sunar.

## Testler
```
cd web && npx vitest run
cd api && pytest -q
```

## Lisans
Tüm hakları saklıdır. Kod yalnızca incelenmek için açıktır; bkz. [LICENSE](LICENSE).
