// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
export interface HesapIstegi {
  enlem: number;
  boylam: number;
  guc_kw: number;
  egim: number;
  yon: number;
  aylik_fatura_tl: number;
  birim_fiyat_tl: number;
  fazla_satis_orani: number;
}

export interface HesapSonucu {
  aylik_uretim_kwh: number[];
  aylik_tuketim_kwh: number;
  yillik_uretim_kwh: number;
  oz_tuketim_kwh: number;
  fazla_kwh: number;
  yillik_tasarruf_tl: number;
  maliyet_alt_tl: number;
  maliyet_ust_tl: number;
  geri_odeme_yil: [number | null, number | null];
  omur_boyu_net_kazanc_tl: [number, number];
  karsilama_orani: number;
  onerilen_guc_kw: number;
  kaynak: string;
}

export async function hesapla(istek: HesapIstegi, sinyal?: AbortSignal): Promise<HesapSonucu> {
  const yanit = await fetch("/api/hesap", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(istek),
    signal: sinyal,
  });
  if (!yanit.ok) {
    const govde = await yanit.json().catch(() => ({}));
    const detay = typeof govde.detail === "string" ? govde.detail : "Hesap yapılamadı. Bilgileri kontrol edip tekrar dene.";
    throw new Error(detay);
  }
  return yanit.json();
}
