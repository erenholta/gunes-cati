// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import { describe, expect, it } from "vitest";
import { catiOzeti, cokgenAlani, KULLANILABILIR_ORAN, PANEL } from "./geometri";

// Kayseri'de yaklaşık 10 m × 10 m'lik bir kare (enlemde 1 m ≈ 0,000009°)
const enlem = 38.7205, boylam = 35.4826;
const dE = 10 / 111_320, dB = 10 / (111_320 * Math.cos((enlem * Math.PI) / 180));
const kare: [number, number][] = [[enlem, boylam], [enlem + dE, boylam], [enlem + dE, boylam + dB], [enlem, boylam + dB]];

describe("çatı geometrisi", () => {
  it("10 m × 10 m kare ≈ 100 m²", () => {
    expect(cokgenAlani(kare)).toBeGreaterThan(99);
    expect(cokgenAlani(kare)).toBeLessThan(101);
  });

  it("3 noktadan az çizim alan üretmez", () => {
    expect(cokgenAlani(kare.slice(0, 2))).toBe(0);
  });

  it("panel sayısı kullanılabilir alana göre hesaplanır", () => {
    const o = catiOzeti([kare]);
    expect(o.panelSayisi).toBe(Math.floor((o.toplamAlanM2 * KULLANILABILIR_ORAN) / PANEL.alanM2));
    expect(o.kuruluGucKw).toBeCloseTo(o.panelSayisi * PANEL.gucKw, 2);
  });

  it("birden fazla çatı parçası toplanır", () => {
    expect(catiOzeti([kare, kare]).toplamAlanM2).toBeCloseTo(2 * cokgenAlani(kare), 6);
  });
});

import { merkez } from "./geometri";

describe("merkez", () => {
  it("çizim yoksa boş döner", () => expect(merkez([])).toBeNull());
  it("karenin ortasını bulur", () => {
    const m = merkez([kare])!;
    expect(m[0]).toBeCloseTo(enlem + dE / 2, 9);
    expect(m[1]).toBeCloseTo(boylam + dB / 2, 9);
  });
});
