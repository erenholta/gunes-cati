// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
export interface AdresSonucu {
  ad: string;
  enlem: number;
  boylam: number;
}

/** OpenStreetMap Nominatim ile Türkiye içinde adres arar (ücretsiz, saniyede en fazla 1 istek). */
export async function adresAra(sorgu: string, sinyal?: AbortSignal): Promise<AdresSonucu[]> {
  const q = sorgu.trim();
  if (q.length < 3) return [];
  const url = new URL("https://nominatim.openstreetmap.org/search");
  url.search = new URLSearchParams({ q, format: "jsonv2", countrycodes: "tr", limit: "6", "accept-language": "tr" }).toString();
  const yanit = await fetch(url, { signal: sinyal });
  if (!yanit.ok) throw new Error(`Adres servisi cevap vermedi (${yanit.status})`);
  const veri: { display_name: string; lat: string; lon: string }[] = await yanit.json();
  return veri.map((v) => ({ ad: v.display_name, enlem: Number(v.lat), boylam: Number(v.lon) }));
}
