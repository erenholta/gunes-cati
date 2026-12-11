// Yazar: erenholta (github.com/erenholta) · 2026 · Tüm hakları saklıdır.
import "leaflet/dist/leaflet.css";
import "../lib/leafletGlobal";
import "@geoman-io/leaflet-geoman-free";
import "@geoman-io/leaflet-geoman-free/dist/leaflet-geoman.css";
import L from "leaflet";
import { useEffect } from "react";
import { MapContainer, TileLayer, useMap } from "react-leaflet";
import type { Koordinat } from "../lib/geometri";

const UYDU = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";

function CizimAraci({ onDegis }: { onDegis: (c: Koordinat[][]) => void }) {
  const harita = useMap();

  useEffect(() => {
    harita.pm.setLang("tr");
    harita.pm.addControls({
      position: "topleft",
      drawPolygon: true,
      editMode: true,
      removalMode: true,
      drawMarker: false, drawCircleMarker: false, drawPolyline: false, drawRectangle: false,
      drawCircle: false, drawText: false, dragMode: false, cutPolygon: false, rotateMode: false,
    });
    harita.pm.setPathOptions({ color: "#f59e0b", fillColor: "#fbbf24", fillOpacity: 0.35, weight: 2 });

    const yayinla = () => {
      const cokgenler: Koordinat[][] = [];
      harita.eachLayer((k) => {
        if (k instanceof L.Polygon && (k as L.Polygon & { pm?: unknown }).pm) {
          const halka = (k.getLatLngs()[0] as L.LatLng[]).map((p) => [p.lat, p.lng] as Koordinat);
          if (halka.length >= 3) cokgenler.push(halka);
        }
      });
      onDegis(cokgenler);
    };
    const katmanDinle = (e: { layer: L.Layer }) => {
      e.layer.on("pm:edit", yayinla);
      yayinla();
    };
    harita.on("pm:create", katmanDinle);
    harita.on("pm:remove", yayinla);

    // Paneldeki düğmelerden gelen komutlar
    const cizmeyeBasla = () => harita.pm.enableDraw("Polygon", { snappable: true, continueDrawing: false });
    const hepsiniSil = () => {
      harita.pm.disableDraw();
      harita.pm.getGeomanLayers().forEach((k) => k.remove());
      yayinla();
    };
    window.addEventListener("cati:ciz", cizmeyeBasla);
    window.addEventListener("cati:sil", hepsiniSil);
    return () => {
      window.removeEventListener("cati:ciz", cizmeyeBasla);
      window.removeEventListener("cati:sil", hepsiniSil);
      harita.off("pm:create", katmanDinle);
      harita.off("pm:remove", yayinla);
      harita.pm.removeControls();
    };
  }, [harita, onDegis]);

  return null;
}

function Odak({ hedef }: { hedef: [number, number] | null }) {
  const harita = useMap();
  useEffect(() => { if (hedef) harita.flyTo(hedef, 20, { duration: 1.2 }); }, [harita, hedef]);
  return null;
}

export function Harita({ hedef, onDegis }: { hedef: [number, number] | null; onDegis: (c: Koordinat[][]) => void }) {
  return (
    <MapContainer center={[38.7205, 35.4826]} zoom={13} maxZoom={21} className="harita">
      <TileLayer url={UYDU} maxNativeZoom={19} maxZoom={21}
        attribution="Uydu görüntüsü © Esri, Maxar, Earthstar Geographics" />
      <CizimAraci onDegis={onDegis} />
      <Odak hedef={hedef} />
    </MapContainer>
  );
}
