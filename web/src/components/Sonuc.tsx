// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import type { HesapSonucu } from "../lib/api";
import { TeklifFormu } from "./TeklifFormu";

const AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"];
const tl = (n: number) => n >= 1_000_000
  ? `${(n / 1_000_000).toLocaleString("tr-TR", { maximumFractionDigits: 2 })} milyon TL`
  : `${Math.round(n / 1000).toLocaleString("tr-TR")} bin TL`;
const sayi = (n: number) => Math.round(n).toLocaleString("tr-TR");

function yilAraligi([iyi, kotu]: [number | null, number | null]) {
  if (iyi === null) return "25 yılda geri dönmüyor";
  if (kotu === null || kotu === iyi) return `${iyi.toLocaleString("tr-TR")} yıl`;
  return `${iyi.toLocaleString("tr-TR")} – ${kotu.toLocaleString("tr-TR")} yıl`;
}

export function Sonuc({ s, gucKw, onOnerilen }: { s: HesapSonucu; gucKw: number; onOnerilen: (kw: number) => void }) {
  const enBuyuk = Math.max(...s.aylik_uretim_kwh, s.aylik_tuketim_kwh);
  return (
    <div className="sonuc">
      {s.onerilen_guc_kw < gucKw * 0.8 && (
        <div className="oneri">
          Çatın <b>{gucKw.toLocaleString("tr-TR")} kWp</b> alıyor ama tüketimin için yaklaşık
          {" "}<b>{s.onerilen_guc_kw.toLocaleString("tr-TR")} kWp</b> yeterli. Fazla üretim düşük fiyattan satıldığı için
          küçük sistem daha kârlı olur.
          <button type="button" onClick={() => onOnerilen(s.onerilen_guc_kw)}>Önerilen güçle hesapla</button>
        </div>
      )}
      <p className="sistem">Hesaplanan sistem: <b>{gucKw.toLocaleString("tr-TR")} kWp</b>
        {" "}(yaklaşık {Math.round(gucKw / 0.55)} panel)</p>
      <dl className="ozet">
        <div><dt>Yıllık üretim</dt><dd>{sayi(s.yillik_uretim_kwh)} kWh</dd></div>
        <div><dt>Tüketimini karşılama</dt><dd>%{sayi(s.karsilama_orani * 100)}</dd></div>
        <div><dt>Yıllık tasarruf</dt><dd>{tl(s.yillik_tasarruf_tl)}</dd></div>
        <div><dt>Kurulum maliyeti</dt><dd className="kucuk">{tl(s.maliyet_alt_tl)} – {tl(s.maliyet_ust_tl)}</dd></div>
        <div className="vurgu"><dt>Kendini ödeme süresi</dt><dd>{yilAraligi(s.geri_odeme_yil)}</dd></div>
        <div className="vurgu"><dt>25 yılda net kazanç</dt><dd className="kucuk">{tl(s.omur_boyu_net_kazanc_tl[0])} – {tl(s.omur_boyu_net_kazanc_tl[1])}</dd></div>
      </dl>

      <h3>Aylık üretim ve tüketim</h3>
      <div className="grafik" role="img" aria-label="Aylık üretim ve tüketim grafiği">
        <div className="alan">
          {s.aylik_uretim_kwh.map((u, i) => (
            <div key={AYLAR[i]} className="cubuk" title={`${AYLAR[i]}: ${sayi(u)} kWh üretim`}
              style={{ height: `${(u / enBuyuk) * 100}%` }} />
          ))}
          <div className="tuketim-cizgi" style={{ bottom: `${(s.aylik_tuketim_kwh / enBuyuk) * 100}%` }}>
            <span>tüketimin: {sayi(s.aylik_tuketim_kwh)} kWh/ay</span>
          </div>
        </div>
        <div className="etiketler">{AYLAR.map((a) => <span key={a}>{a}</span>)}</div>
      </div>

      <div className="eylemler yazdirma-yok">
        <button type="button" onClick={() => window.print()}>📄 Raporu indir (PDF)</button>
      </div>
      <p className="not">
        Tahmindir, teklif değildir. Fiyatlar 2026 piyasa aralığıdır (bataryasız). Fazla üretim, aylık mahsuplaşma ile
        tarife fiyatının altında bir fiyattan şebekeye satılır. Güneş verisi: {s.kaynak}.
      </p>
      <div className="yazdirma-yok"><TeklifFormu gucKw={gucKw} yillikUretim={s.yillik_uretim_kwh} /></div>
    </div>
  );
}
