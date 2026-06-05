import type { Feature, FeatureCollection, Polygon } from "geojson";
import type { SolarPanel } from "@/types";

// Standard residential panel dimensions in meters.
const PANEL_W = 1.0; // width (m)
const PANEL_H = 1.65; // height (m)

const TIER_COLORS: Record<string, string> = {
  top: "#16A34A", // green — best producers
  mid: "#FACC15", // yellow
  bottom: "#F97316", // orange — lowest producers
};

/**
 * Convert a panel center + azimuth into a rotated rectangle Polygon.
 * Meters are converted to degrees; the rectangle is rotated by the roof
 * segment azimuth (degrees clockwise from north).
 */
export function panelToFeature(panel: SolarPanel): Feature<Polygon> {
  const { latitude: lat, longitude: lng, azimuth_degrees, orientation } = panel;

  const [w, h] =
    orientation === "LANDSCAPE" ? [PANEL_H, PANEL_W] : [PANEL_W, PANEL_H];

  const mPerDegLat = 111_320;
  const mPerDegLng = 111_320 * Math.cos((lat * Math.PI) / 180);

  const halfW = w / 2;
  const halfH = h / 2;
  const theta = (azimuth_degrees * Math.PI) / 180;
  const cos = Math.cos(theta);
  const sin = Math.sin(theta);

  // Local corners (east, north) in meters, then rotated.
  const corners: [number, number][] = [
    [-halfW, -halfH],
    [halfW, -halfH],
    [halfW, halfH],
    [-halfW, halfH],
  ];

  const ring = corners.map(([x, y]) => {
    const rx = x * cos - y * sin;
    const ry = x * sin + y * cos;
    return [lng + rx / mPerDegLng, lat + ry / mPerDegLat];
  });
  ring.push(ring[0]); // close the ring

  const tier = panel.energy_tier ?? "mid";
  return {
    type: "Feature",
    geometry: { type: "Polygon", coordinates: [ring] },
    properties: {
      color: TIER_COLORS[tier],
      panel_index: panel.panel_index,
      yearly: panel.yearly_energy_dc_kwh,
      segment: panel.segment_index,
      azimuth: panel.azimuth_degrees,
    },
  };
}

export function panelsToFeatureCollection(panels: SolarPanel[]): FeatureCollection {
  return {
    type: "FeatureCollection",
    features: panels.map(panelToFeature),
  };
}
