// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
// Leaflet-Geoman eklentisi Leaflet'i global "L" olarak bekliyor; eklentiden önce içe aktarılmalı.
import L from "leaflet";

(window as unknown as { L: typeof L }).L = L;
