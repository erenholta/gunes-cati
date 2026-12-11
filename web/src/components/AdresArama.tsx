// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { useEffect, useState } from "react";
import { adresAra, type AdresSonucu } from "../lib/adres";

export function AdresArama({ onSec }: { onSec: (s: AdresSonucu) => void }) {
  const [sorgu, setSorgu] = useState("");
  const [sonuclar, setSonuclar] = useState<AdresSonucu[]>([]);
  const [hata, setHata] = useState("");

  useEffect(() => {
    const iptal = new AbortController();
    const zamanlayici = setTimeout(() => {
      adresAra(sorgu, iptal.signal)
        .then((s) => { setSonuclar(s); setHata(""); })
        .catch((e) => { if (e.name !== "AbortError") setHata(e.message); });
    }, 600); // erenholta: Nominatim saniyede 1 istek kuralı, yazma bitince ara
    return () => { clearTimeout(zamanlayici); iptal.abort(); };
  }, [sorgu]);

  return (
    <div className="adres">
      <input
        value={sorgu}
        onChange={(e) => setSorgu(e.target.value)}
        placeholder="Adres, mahalle ya da sokak yaz…"
        aria-label="Adres ara"
      />
      {sorgu && (
        <button type="button" className="temizle" aria-label="Adresi temizle" title="Temizle"
          onClick={() => { setSorgu(""); setSonuclar([]); setHata(""); }}>×</button>
      )}
      {hata && <p className="hata">{hata}</p>}
      {sonuclar.length > 0 && (
        <ul className="sonuclar">
          {sonuclar.map((s) => (
            <li key={`${s.enlem},${s.boylam}`}>
              <button onClick={() => { onSec(s); setSonuclar([]); setSorgu(s.ad.split(",").slice(0, 2).join(",")); }}>
                {s.ad}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
