"use client";
import { useEffect, useRef } from "react";
import mapboxgl from "mapbox-gl";
import type { SolarPanel } from "@/types";
import { panelsToFeatureCollection } from "./panelGeometry";

const TOKEN = process.env.NEXT_PUBLIC_MAPBOX_TOKEN || "";
const SRC = "panels";

interface Props {
  latitude: number;
  longitude: number;
  panels: SolarPanel[];
}

export function SolarMap({ latitude, longitude, panels }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<mapboxgl.Map | null>(null);
  const loadedRef = useRef(false);

  // Initialize the map once.
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    if (!TOKEN) return; // no token: show fallback (handled in render)
    mapboxgl.accessToken = TOKEN;

    const map = new mapboxgl.Map({
      container: containerRef.current,
      style: "mapbox://styles/mapbox/satellite-streets-v12",
      center: [longitude || -98.5, latitude || 39.8],
      zoom: latitude ? 19 : 4,
      pitch: 0,
    });
    map.addControl(new mapboxgl.NavigationControl(), "top-right");

    map.on("load", () => {
      loadedRef.current = true;
      map.addSource(SRC, {
        type: "geojson",
        data: panelsToFeatureCollection(panels),
      });
      map.addLayer({
        id: "panels-fill",
        type: "fill",
        source: SRC,
        paint: { "fill-color": ["get", "color"], "fill-opacity": 0.75 },
      });
      map.addLayer({
        id: "panels-line",
        type: "line",
        source: SRC,
        paint: { "line-color": "#0f172a", "line-width": 0.6 },
      });

      const popup = new mapboxgl.Popup({ closeButton: false, closeOnClick: false });
      map.on("mouseenter", "panels-fill", (e) => {
        map.getCanvas().style.cursor = "pointer";
        const f = e.features?.[0];
        if (!f) return;
        const p = f.properties as Record<string, unknown>;
        popup
          .setLngLat(e.lngLat)
          .setHTML(
            `<strong>Panel #${p.panel_index}</strong><br/>` +
              `Yearly: ${Math.round(Number(p.yearly))} kWh<br/>` +
              `Segment ${p.segment} · ${Math.round(Number(p.azimuth))}°`
          )
          .addTo(map);
      });
      map.on("mouseleave", "panels-fill", () => {
        map.getCanvas().style.cursor = "";
        popup.remove();
      });
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
      loadedRef.current = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Update panel data + recenter when inputs change.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !loadedRef.current) return;
    const src = map.getSource(SRC) as mapboxgl.GeoJSONSource | undefined;
    if (src) src.setData(panelsToFeatureCollection(panels));
    if (latitude && longitude) {
      map.easeTo({ center: [longitude, latitude], zoom: 19 });
    }
  }, [panels, latitude, longitude]);

  if (!TOKEN) {
    return (
      <div className="flex h-full items-center justify-center bg-navy/5 text-center text-sm text-gray-500">
        <div>
          <p className="font-medium text-ink">Map unavailable</p>
          <p>Set NEXT_PUBLIC_MAPBOX_TOKEN to render the satellite view.</p>
          <p className="mt-2">{panels.length} panels in current design.</p>
        </div>
      </div>
    );
  }

  return <div ref={containerRef} className="h-full w-full" />;
}
