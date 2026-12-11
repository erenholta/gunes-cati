// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { useState } from "react";

export const YONLER = [
  { ad: "Güney", deger: 0 }, { ad: "Güneydoğu", deger: -45 }, { ad: "Güneybatı", deger: 45 },
  { ad: "Doğu", deger: -90 }, { ad: "Batı", deger: 90 },
] as const;

export interface FormDegeri {
  yon: number;
  egim: number;
  fatura: number;
  birimFiyat: number;
  fazlaOrani: number;
}

export const VARSAYILAN: FormDegeri = { yon: 0, egim: 30, fatura: 1500, birimFiyat: 3.24, fazlaOrani: 0.7 };

export function HesapFormu({ onHesapla, bekliyor, aktif, pasifMetni = "Önce çatını çiz" }: {
  onHesapla: (f: FormDegeri) => void; bekliyor: boolean; aktif: boolean; pasifMetni?: string;
}) {
  const [f, setF] = useState<FormDegeri>(VARSAYILAN);
  const degis = <K extends keyof FormDegeri>(k: K, v: FormDegeri[K]) => setF((o) => ({ ...o, [k]: v }));

  return (
    <form className="form yazdirma-yok" onSubmit={(e) => { e.preventDefault(); onHesapla(f); }}>
      <label>Çatının baktığı yön
        <div className="secenekler">
          {YONLER.map((y) => (
            <button type="button" key={y.ad} className={f.yon === y.deger ? "secili" : ""}
              onClick={() => degis("yon", y.deger)}>{y.ad}</button>
          ))}
        </div>
      </label>
      <label>Panel eğimi: <b>{f.egim}°</b> <small>(düz çatıda paneller genelde 30° kurulur)</small>
        <input type="range" min={0} max={60} step={5} value={f.egim} onChange={(e) => degis("egim", Number(e.target.value))} />
      </label>
      <label>Aylık ortalama elektrik faturan (TL)
        <input type="number" min={50} step={50} value={f.fatura} onChange={(e) => degis("fatura", Number(e.target.value))} required />
      </label>
      <details>
        <summary>Gelişmiş ayarlar</summary>
        <label>Elektrik birim fiyatı (TL/kWh)
          <input type="number" min={0.5} step={0.01} value={f.birimFiyat} onChange={(e) => degis("birimFiyat", Number(e.target.value))} />
        </label>
        <label>Fazla üretimin ödenme oranı: <b>%{Math.round(f.fazlaOrani * 100)}</b>
          <input type="range" min={0} max={1} step={0.05} value={f.fazlaOrani} onChange={(e) => degis("fazlaOrani", Number(e.target.value))} />
        </label>
      </details>
      <button className="ana" disabled={!aktif || bekliyor}>
        {bekliyor ? "Hesaplanıyor…" : aktif ? "Hesapla" : pasifMetni}
      </button>
    </form>
  );
}
