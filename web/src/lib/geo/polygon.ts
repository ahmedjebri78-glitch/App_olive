export type LatLng = [number, number];

const R = 6_371_008.8;
const rad = (d: number) => (d * Math.PI) / 180;

/** Area in hectares of a small lat/lng polygon (same formula as the backend). */
export function areaHectares(points: LatLng[]): number {
  if (points.length < 3) return 0;
  const lat0 = rad(points.reduce((s, p) => s + p[0], 0) / points.length);
  const xy = points.map(([lat, lng]) => [rad(lng) * R * Math.cos(lat0), rad(lat) * R]);
  let a = 0;
  xy.forEach(([x1, y1], i) => {
    const [x2, y2] = xy[(i + 1) % xy.length];
    a += x1 * y2 - x2 * y1;
  });
  return Math.abs(a) / 2 / 10_000;
}

/** Haversine distance in metres. */
export function distanceM(a: LatLng, b: LatLng): number {
  const dLat = rad(b[0] - a[0]);
  const dLng = rad(b[1] - a[1]);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(rad(a[0])) * Math.cos(rad(b[0])) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

export function perimeterM(points: LatLng[]): number {
  if (points.length < 2) return 0;
  return points.reduce((s, p, i) => s + (i === points.length - 1 && points.length < 3 ? 0 : distanceM(p, points[(i + 1) % points.length])), 0);
}

/** Axis-aligned rectangle from two opposite corners, as 4 points (NW, NE, SE, SW). */
export function rectangle(a: LatLng, b: LatLng): LatLng[] {
  const north = Math.max(a[0], b[0]);
  const south = Math.min(a[0], b[0]);
  const west = Math.min(a[1], b[1]);
  const east = Math.max(a[1], b[1]);
  return [
    [north, west],
    [north, east],
    [south, east],
    [south, west],
  ];
}

export function centroid(points: LatLng[]): LatLng {
  return [points.reduce((s, p) => s + p[0], 0) / points.length, points.reduce((s, p) => s + p[1], 0) / points.length];
}

/** Square of `sideM` metres centred on a point (NW, NE, SE, SW). */
export function squareAround(center: LatLng, sideM = 120): LatLng[] {
  const dLat = sideM / 2 / 111_320;
  const dLng = sideM / 2 / (111_320 * Math.cos(rad(center[0])));
  return rectangle([center[0] + dLat, center[1] - dLng], [center[0] - dLat, center[1] + dLng]);
}

/** Index of the side (i → i+1) closest to p: a click there inserts a new corner after i. */
export function nearestEdge(points: LatLng[], p: LatLng): number {
  let best = 0;
  let bestD = Infinity;
  points.forEach((a, i) => {
    const b = points[(i + 1) % points.length];
    // project in a local flat frame
    const k = Math.cos(rad(p[0]));
    const ax = a[1] * k, ay = a[0], bx = b[1] * k, by = b[0], px = p[1] * k, py = p[0];
    const dx = bx - ax, dy = by - ay;
    const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1)));
    const d = (ax + t * dx - px) ** 2 + (ay + t * dy - py) ** 2;
    if (d < bestD) {
      bestD = d;
      best = i;
    }
  });
  return best;
}
