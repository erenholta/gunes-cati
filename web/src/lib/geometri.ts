// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import area from "@turf/area";
import type { Feature, Polygon } from "geojson";

/** Piyasadaki yaygın panel: ~2,28 m × 1,13 m, 550 W. */
export const PANEL = { alanM2: 2.58, gucKw: 0.55 } as const;

/** Kenar boşlukları, bacalar ve bakım yolları için çatının kullanılabilir oranı. */
// erenholta: kenar boşluğu, baca ve bakım yolu payı; gerekirse ayarlanabilir
export const KULLANILABILIR_ORAN = 0.7;

export type Koordinat = [number, number]; // [enlem, boylam]

export function cokgenAlani(noktalar: Koordinat[]): number {
  if (noktalar.length < 3) return 0;
  const halka = noktalar.map(([enlem, boylam]) => [boylam, enlem]);
  halka.push(halka[0]);
  const f: Feature<Polygon> = { type: "Feature", properties: {}, geometry: { type: "Polygon", coordinates: [halka] } };
  return area(f);
}

export interface CatiOzeti {
  toplamAlanM2: number;
  kullanilabilirM2: number;
  panelSayisi: number;
  kuruluGucKw: number;
}

export function catiOzeti(cokgenler: Koordinat[][]): CatiOzeti {
  const toplam = cokgenler.reduce((t, c) => t + cokgenAlani(c), 0);
  const kullanilabilir = toplam * KULLANILABILIR_ORAN;
  const panel = Math.floor(kullanilabilir / PANEL.alanM2);
  return {
    toplamAlanM2: toplam,
    kullanilabilirM2: kullanilabilir,
    panelSayisi: panel,
    kuruluGucKw: Math.round(panel * PANEL.gucKw * 100) / 100,
  };
}

/** Çizilen çatıların ağırlık merkezi (hesap bu noktanın güneş verisiyle yapılır). */
export function merkez(cokgenler: Koordinat[][]): Koordinat | null {
  const noktalar = cokgenler.flat();
  if (!noktalar.length) return null;
  const t = noktalar.reduce(([a, b], [e, bo]) => [a + e, b + bo], [0, 0]);
  return [t[0] / noktalar.length, t[1] / noktalar.length];
}
