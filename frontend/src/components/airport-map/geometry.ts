// Normalized Web Mercator coordinates. Keep viewport maths independent of the DOM.
export type View = {x: number; y: number; zoom: number};
export type Extent = {width: number; height: number};

export function project([latitude, longitude]: number[]) {
  const radians = latitude * Math.PI / 180;
  return {
    x: (longitude + 180) / 360,
    y: (1 - Math.asinh(Math.tan(radians)) / Math.PI) / 2,
  };
}

export function fit(points: number[][], size: Extent): View {
  const projected = points.map(project);
  const xs = projected.map(p => p.x);
  const ys = projected.map(p => p.y);
  const left = Math.min(...xs), right = Math.max(...xs);
  const top = Math.min(...ys), bottom = Math.max(...ys);
  const width = Math.max(size.width - 195, 88);
  const height = Math.max(size.height - 161, 90);
  const fitZoom = Math.floor(Math.log2(Math.min(width / (right - left), height / (bottom - top)) / 256));
  return {x: (left + right) / 2, y: (top + bottom) / 2, zoom: Math.max(6, Math.min(16, fitZoom))};
}

export function pixel(point: number[], view: View, size: Extent) {
  const projected = project(point);
  const scale = 256 * 2 ** view.zoom;
  return {x: (projected.x - view.x) * scale + size.width / 2,
          y: (projected.y - view.y) * scale + size.height / 2};
}

export function visibleTiles(view: View, size: Extent) {
  const scale = 256 * 2 ** view.zoom;
  const x0 = view.x * scale - size.width / 2;
  const y0 = view.y * scale - size.height / 2;
  const tiles = [];
  for (let x = Math.floor(x0 / 256); x * 256 < x0 + size.width; x++) {
    for (let y = Math.floor(y0 / 256); y * 256 < y0 + size.height; y++) {
      tiles.push({x, y, left:Math.round(x * 256 - x0), top: Math.round(y * 256 - y0)});
    }
  }
  return tiles;
}

export function directKm(a: number[], b: number[]) {
  const rad = Math.PI / 180;
  const h = Math.sin((b[0] - a[0]) * rad / 2) ** 2 +
    Math.cos(a[0] * rad) * Math.cos(b[0] * rad) * Math.sin((b[1] - a[1]) * rad / 2) ** 2;
  return (12742 * Math.asin(Math.sqrt(h))).toFixed(1);
}
