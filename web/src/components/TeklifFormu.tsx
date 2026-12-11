// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { useState } from "react";
import { teklifGonder } from "../lib/api";

export function TeklifFormu({ gucKw, yillikUretim }: { gucKw: number; yillikUretim: number }) {
  const [ad, setAd] = useState("");
  const [telefon, setTelefon] = useState("");
  const [il, setIl] = useState("Kayseri");
  const [onay, setOnay] = useState(false);
  const [durum, setDurum] = useState<{ tur: "tamam" | "hata"; metin: string } | null>(null);
  const [bekliyor, setBekliyor] = useState(false);

  const gonder = async (e: React.FormEvent) => {
    e.preventDefault();
    setBekliyor(true);
    try {
      const mesaj = await teklifGonder({ ad, telefon, il, guc_kw: gucKw, yillik_uretim_kwh: yillikUretim, kvkk_onay: onay });
      setDurum({ tur: "tamam", metin: mesaj });
    } catch (err) {
      setDurum({ tur: "hata", metin: (err as Error).message });
    } finally {
      setBekliyor(false);
    }
  };

  if (durum?.tur === "tamam") return <p className="basari">✅ {durum.metin}</p>;

  return (
    <form className="form teklif" onSubmit={gonder}>
      <h3>Ücretsiz teklif iste</h3>
      <label>Adın soyadın<input value={ad} onChange={(e) => setAd(e.target.value)} required minLength={2} maxLength={80} autoComplete="name" /></label>
      <label>Cep telefonun<input value={telefon} onChange={(e) => setTelefon(e.target.value)} required inputMode="tel" placeholder="05xx xxx xx xx" autoComplete="tel" /></label>
      <label>İl<input value={il} onChange={(e) => setIl(e.target.value)} required maxLength={40} /></label>
      <label className="onay">
        <input type="checkbox" checked={onay} onChange={(e) => setOnay(e.target.checked)} />
        <span>Adımın, telefonumun ve hesap sonucumun teklif vermesi için bölgemdeki kurulum firmalarıyla
          paylaşılmasına izin veriyorum. <details><summary>Aydınlatma metni</summary>
            Toplanan veriler: ad soyad, cep telefonu, il ve hesaplanan sistem gücü. Amaç: güneş enerjisi kurulum teklifi
            iletmek. Veriler yalnızca bu amaçla, en fazla 1 yıl saklanır; konum ve adres bilgisi saklanmaz. KVKK 11. madde
            kapsamındaki haklarını (bilgi alma, düzeltme, silme) GitHub sayfasındaki iletişim adresinden kullanabilirsin.
          </details></span>
      </label>
      {durum?.tur === "hata" && <p className="uyari">{durum.metin}</p>}
      <button className="ana" disabled={!onay || bekliyor}>{bekliyor ? "Gönderiliyor…" : "Teklif iste"}</button>
    </form>
  );
}
