"use client";

import { ArrowUpRight, Crosshair, Minus, Plane, Plus } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { apiRequest } from "@/lib/api/client";
import type { RoadPreview, RoadQuery } from "@/lib/api/generated";
import { directKm, fit, pixel, project, visibleTiles, type View } from "./geometry";
import points from "./points.json";
import s from "./map.module.css";

export { FlightLookup } from "./flight";

export const destinations = Object.keys(points).filter(
  (name): name is RoadQuery["destination"] => !name.startsWith("COK "),
) as readonly RoadQuery["destination"][];

export type Access = { token?: () => Promise<string | null>; demo?: boolean };
type MapProps = RoadQuery & Access;

const tilesUrl = process.env.NEXT_PUBLIC_MAP_TILE_URL || "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
const worldWest = project([0, 74]).x, worldEast = project([0, 79]).x;
const north = project([13, 0]).y, south = project([7, 0]).y;

export function AirportMap(props: MapProps) {
  return <MapPanel key={props.terminal + props.destination + !!props.token} {...props} />;
}

function MapPanel({terminal, destination, token, demo}: MapProps) {
  const frame = useRef<HTMLDivElement>(null);
  const touches = useRef(new Map<number,{x:number; y:number}>());
  const pinch = useRef<{distance:number; zoom:number} | null>(null);
  const [size, resize] = useState({width:0,height:0});
  const [manual, move] = useState<View | null>(null);
  const [road, setRoad] = useState<RoadPreview | null>(null);
  const [unavailable, fail] = useState(false);
  const [tilesFailed, tileError] = useState(false);
  const start = points[terminal], end = points[destination];

  useEffect(() => {
    const element = frame.current;
    if (!element || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(([entry]) => {
      resize({width:entry.contentRect.width, height:entry.contentRect.height});
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!token || (demo && process.env.NEXT_PUBLIC_DEMO_PROVIDERS !== "true")) return;
    let cancelled = false;
    const timer = setTimeout(async () => {
      try {
        const bearer = await token();
        if (!bearer || cancelled) return;
        const result = await apiRequest<RoadPreview>("/airport/route", bearer, {
          method:"POST", body:{terminal,destination}, timeout:18000,
        });
        if (!cancelled) setRoad(result);
      } catch {
        if (!cancelled) fail(true);
      }
    }, 470);
    return () => {cancelled = true; clearTimeout(timer);};
  }, [demo,token,terminal,destination]);

  const path = road?.path ?? [start,end];
  const view = manual ?? fit(path,size);
  const marker = (location: number[], name: string, origin: boolean) => {
    const {x,y} = pixel(location,view,size);
    if (x < 0 || x > size.width || y < 0 || y > size.height) return null;
    const maxX = size.width - (origin ? 103 : y < 176 ? 145 : 90);
    const alignX = Math.max(92, Math.min(x, maxX)) - x;
    return <span className={origin ? s.pickup : s.stop} style={{left:x, top:y}}>
      <b style={{left:alignX}}>{origin && <Plane size={14} aria-hidden/>}{name}</b>
    </span>;
  };
  const directions = "https://www.google.com/maps/dir/?" + new URLSearchParams({
    api:"1", origin:start.join(","), destination:end.join(","), travelmode:"driving",
  });
  function pan(base: View, dx: number, dy: number) {
    const scale = 256 * 2 ** base.zoom;
    move({zoom:base.zoom,
      x:Math.max(worldWest, Math.min(worldEast, base.x + dx / scale)),
      y:Math.max(north, Math.min(south, base.y + dy / scale))});
  }

  return <div className={s.map} ref={frame} role="region" aria-label={`Map from ${terminal} to ${destination}`}>
    <div className={s.surface} tabIndex={0}
      aria-label="Map. Drag or use arrow keys to pan. Use plus and minus to zoom."
      onKeyDown={e=>{
        switch(e.key) {
          case "ArrowRight": pan(view,80,0); break;
          case "ArrowLeft": pan(view,-80,0); break;
          case "ArrowUp": pan(view,0,-80); break;
          case "ArrowDown": pan(view,0,80); break;
          case "+": case "=": move({...view,zoom:Math.min(18,view.zoom+1)}); break;
          case "-": move({...view,zoom:Math.max(6,view.zoom-1)}); break;
          case "Home": move(null); break;
          default: return;
        }
        e.preventDefault();
      }}
      onPointerDown={e=>{
        if (e.button!==0 || touches.current.size>=2) return;
        e.currentTarget.setPointerCapture(e.pointerId);
        touches.current.set(e.pointerId, {x:e.clientX,y:e.clientY});
        const [a,b] = touches.current.values();
        if (b) pinch.current = {distance:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)), zoom:view.zoom};
      }}
      onPointerMove={e=>{
        const previous = touches.current.get(e.pointerId);
        if (!previous) return;
        touches.current.set(e.pointerId, {x:e.clientX,y:e.clientY});
        const [a,b] = touches.current.values();
        if (b && pinch.current) {
          const ratio = Math.hypot(a.x-b.x,a.y-b.y) / pinch.current.distance;
          const zoom = Math.min(18,Math.max(6,pinch.current.zoom + Math.round(Math.log2(ratio))));
          if (zoom!==view.zoom) move({...view,zoom});
        } else {
          pan(view,previous.x-e.clientX,previous.y-e.clientY);
        }
      }}
      onLostPointerCapture={e=>{touches.current.delete(e.pointerId);pinch.current=null;}}>
      {size.width>0 && <>
        {!tilesFailed && <div className={s.tiles}>{visibleTiles(view,size).map(tile=>{
          const url=tilesUrl.replace("{z}",String(view.zoom)).replace("{x}",String(tile.x)).replace("{y}",String(tile.y));
          // Browser caching and the request Referer must reach the tile host directly.
          // eslint-disable-next-line @next/next/no-img-element
          return <img key={url} width="256" height="256" src={url} alt="" draggable={false}
            style={{left:tile.left,top:tile.top}} onError={()=>tileError(true)}/>;
        })}</div>}
        <svg aria-hidden width="100%" height="100%" className={s.line}>
          <polyline points={path.map(point=>{
            const p=pixel(point,view,size);return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
          }).join(" ")} fill="none" stroke="#161b16" strokeWidth={road?5:3}
            strokeDasharray={road?undefined:"5 8"} strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
        {marker(start,terminal,true)}{marker(end,destination,false)}
      </>}
    </div>
    <div className={s.tools}>
      <button type="button" aria-label="Zoom in" disabled={view.zoom>=18}
        onClick={()=>move({...view,zoom:view.zoom+1})}><Plus/></button>
      <button type="button" aria-label="Zoom out" disabled={view.zoom<=6}
        onClick={()=>move({...view,zoom:view.zoom-1})}><Minus/></button>
      <button type="button" aria-label="Fit both stops" onClick={()=>move(null)}><Crosshair/></button>
    </div>
    {tilesFailed && <button type="button" className={s.retry} onClick={()=>tileError(false)}>Street map unavailable · Retry</button>}
    <div className={s.bottom}>
      <span aria-live="polite">{road ? <>{(road.distance_metres/1000).toFixed(1)} km · ~{Math.ceil(road.duration_seconds/60)} min</> :
        <>{directKm(start,end)} km direct{unavailable && " · No ETA"}</>}</span>
      <a href={directions} target="_blank" rel="noopener noreferrer">Directions <ArrowUpRight size={15}/></a>
    </div>
    <div className={s.credit}>
      {road && <a href="https://www.geoapify.com/" target="_blank" rel="noreferrer">Powered by Geoapify · </a>}
      <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">© OpenStreetMap contributors</a>
    </div>
  </div>;
}
