// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { useCallback, useMemo, useState } from "react";
import { HesapFormu, type FormDegeri } from "./components/HesapFormu";
import { Sonuc } from "./components/Sonuc";
import { hesapla, type HesapSonucu } from "./lib/api";
import { AdresArama } from "./components/AdresArama";
import { Harita } from "./components/Harita";
import { catiOzeti, merkez, type Koordinat } from "./lib/geometri";

const sayi = (n: number, basamak = 0) => n.toLocaleString("tr-TR", { maximumFractionDigits: basamak });

export default function App() {
  const [hedef, setHedef] = useState<[number, number] | null>(null);
  const [cokgenler, setCokgenler] = useState<Koordinat[][]>([]);
  const onDegis = useCallback((c: Koordinat[][]) => { setCokgenler(c); setSonuc(null); }, []);
  const ozet = useMemo(() => catiOzeti(cokgenler), [cokgenler]);
  const [sonuc, setSonuc] = useState<HesapSonucu | null>(null);
  const [bekliyor, setBekliyor] = useState(false);
  const [hata, setHata] = useState("");

  const [sonForm, setSonForm] = useState<FormDegeri | null>(null);
  const [gucKw, setGucKw] = useState(0);

  const hesapYap = async (f: FormDegeri, guc = ozet.kuruluGucKw) => {
    const m = merkez(cokgenler);
    if (!m || guc <= 0) return;
    setSonForm(f); setGucKw(guc);
    setBekliyor(true); setHata("");
    try {
      setSonuc(await hesapla({
        enlem: m[0], boylam: m[1], guc_kw: guc, egim: f.egim, yon: f.yon,
        aylik_fatura_tl: f.fatura, birim_fiyat_tl: f.birimFiyat, fazla_satis_orani: f.fazlaOrani,
      }));
    } catch (e) {
      setSonuc(null); setHata((e as Error).message);
    } finally {
      setBekliyor(false);
    }
  };

  return (
    <div className="sayfa">
      <aside className="panel">
        <header>
          <p className="rapor-basligi">Güneş Çatı – Çatı güneş enerjisi ön hesap raporu · {new Date().toLocaleDateString("tr-TR")}</p>
          <h1>☀️ Güneş Çatı</h1>
          <p>Çatına güneş paneli koysan ne kadar elektrik üretir, kaç yılda kendini öder?</p>
        </header>

        <section className="yazdirma-yok">
          <h2><span>1</span> Adresini bul</h2>
          <AdresArama onSec={(s) => setHedef([s.enlem, s.boylam])} />
        </section>

        <section>
          <h2><span>2</span> Çatını çiz</h2>
          <div className="cizim-dugmeleri yazdirma-yok">
            <button type="button" className="ciz" onClick={() => window.dispatchEvent(new Event("cati:ciz"))}>✏️ Çatıyı çizmeye başla</button>
            {cokgenler.length > 0 && (
              <button type="button" onClick={() => window.dispatchEvent(new Event("cati:sil"))}>Sil</button>
            )}
          </div>
          <ol className="ipucu yazdirma-yok">
            <li>Adresini seç; harita çatına yakınlaşır. Gerekirse haritayı sürükleyip çatıyı ortala.</li>
            <li>Yukarıdaki düğmeye bas, sonra çatının <b>köşelerine sırayla tıkla</b>.</li>
            <li>Bitirmek için <b>ilk köşeye tekrar tıkla</b>. Alan hemen hesaplanır. Çizdikten sonra uzaklaşmanda sakınca yok.</li>
          </ol>
          {cokgenler.length === 0 ? (
            <p className="bos">Henüz çatı çizilmedi.</p>
          ) : (
            <>
            {ozet.toplamAlanM2 > 3000 && (
              <p className="uyari">Bu alan bir ev çatısı için çok büyük. Haritada çatına iyice yakınlaşıp yeniden çiz.</p>
            )}
            <dl className="ozet">
              <div><dt>Çatı alanı</dt><dd>{sayi(ozet.toplamAlanM2)} m²</dd></div>
              <div><dt>Panele uygun alan</dt><dd>{sayi(ozet.kullanilabilirM2)} m²</dd></div>
              <div><dt>Panel sayısı</dt><dd>{sayi(ozet.panelSayisi)} adet</dd></div>
              <div><dt>Kurulu güç</dt><dd>{sayi(ozet.kuruluGucKw, 2)} kWp</dd></div>
            </dl>
            </>
          )}
        </section>

        <section>
          <h2><span>3</span> Üretim ve tasarruf</h2>
          <HesapFormu onHesapla={(f) => hesapYap(f)} bekliyor={bekliyor} aktif={ozet.panelSayisi > 0 && ozet.toplamAlanM2 <= 3000}
            pasifMetni={ozet.toplamAlanM2 > 3000 ? "Çizim çok büyük, çatına yakınlaşıp yeniden çiz" : "Önce çatını çiz"} />
          {hata && <p className="uyari">{hata}</p>}
          {sonuc && <Sonuc s={sonuc} gucKw={gucKw} onOnerilen={(kw) => sonForm && hesapYap(sonForm, kw)} />}
        </section>
        <footer className="alt yazdirma-yok">
          Güneş Çatı v0.4 · Veri: PVGIS (Avrupa Komisyonu), Esri, OpenStreetMap ·{" "}
          <a href="https://github.com/erenholta/gunes-cati" target="_blank" rel="noreferrer">Kaynak kod</a>
        </footer>
      </aside>
      <main>
        <Harita hedef={hedef} onDegis={onDegis} />
      </main>
    </div>
  );
}
