// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { useCallback, useMemo, useState } from "react";
import { AdresArama } from "./components/AdresArama";
import { Harita } from "./components/Harita";
import { catiOzeti, type Koordinat } from "./lib/geometri";

const sayi = (n: number, basamak = 0) => n.toLocaleString("tr-TR", { maximumFractionDigits: basamak });

export default function App() {
  const [hedef, setHedef] = useState<[number, number] | null>(null);
  const [cokgenler, setCokgenler] = useState<Koordinat[][]>([]);
  const onDegis = useCallback((c: Koordinat[][]) => setCokgenler(c), []);
  const ozet = useMemo(() => catiOzeti(cokgenler), [cokgenler]);

  return (
    <div className="sayfa">
      <aside className="panel">
        <header>
          <h1>☀️ Güneş Çatı</h1>
          <p>Çatına güneş paneli koysan ne kadar elektrik üretir, kaç yılda kendini öder?</p>
        </header>

        <section>
          <h2><span>1</span> Adresini bul</h2>
          <AdresArama onSec={(s) => setHedef([s.enlem, s.boylam])} />
        </section>

        <section>
          <h2><span>2</span> Çatını çiz</h2>
          <p className="ipucu">Haritanın solundaki <b>çokgen</b> aracını seç, çatının köşelerine tek tek tıkla,
            ilk noktaya tıklayarak kapat. Birden fazla çatı parçası çizebilirsin.</p>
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

        <section className="sonraki">
          <h2><span>3</span> Üretim ve tasarruf</h2>
          <p className="bos">Bir sonraki aşamada eklenecek.</p>
        </section>
      </aside>
      <main>
        <Harita hedef={hedef} onDegis={onDegis} />
      </main>
    </div>
  );
}
