import { useState } from "react";
import type { FlightPreview, RoadQuery } from "@/lib/api/generated";
import { apiRequest } from "@/lib/api/client";
import type { Access } from "./index";
import s from "./map.module.css";

const arrivalBoard = "https://www.cial.aero/Flights/Arrivals";
const localTime = new Intl.DateTimeFormat("en-IN", {
  timeZone:"Asia/Kolkata", month:"short", day:"numeric", hour:"2-digit", minute:"2-digit",
});

type Props = Access & {disabled?: boolean; onTerminal: (terminal: RoadQuery["terminal"])=>void};

export function FlightLookup({token, onTerminal, demo, disabled}: Props) {
  const offline = demo && process.env.NEXT_PUBLIC_DEMO_PROVIDERS !== "true";
  const [number, setNumber] = useState("");
  const [date, setDate] = useState("");
  const [data, show] = useState<FlightPreview | null>(null);
  const [busy, pending] = useState(false);
  const [error, warn] = useState("");

  async function check() {
    if (busy || !token) return;
    show(null);
    const flight = number.toUpperCase().replace(/[\s-]/g,"");
    if (!/^[A-Z0-9]{2,3}[0-9]{1,4}$/.test(flight) || !date) {
      warn("Enter your airline code, flight number and departure date.");
      return;
    }
    warn("");
    pending(true);
    try {
      const bearer = await token();
      if (!bearer) throw Error("Sign in again to look up this flight.");
      show(await apiRequest<FlightPreview>("/airport/flight",bearer,{
        method:"POST", body:{number:flight,flight_date:date}, timeout:18000,
      }));
    } catch (e) {
      warn(e instanceof Error ? e.message : "Flight lookup failed. Check the airport board.");
    } finally {pending(false);}
  }
  const terminal = data?.terminal;
  const disrupted = data && ["incident","diverted","cancelled"].includes(data.status);
  return <section className={s.flight} aria-label="Flight lookup">
    {token && !offline ? <>
      <div className={s.fields} onKeyDown={e=>{
        if (e.key==="Enter") {e.preventDefault();e.stopPropagation();void check();}
      }}>
        <label>Flight number<input value={number} disabled={busy} autoComplete="off"
          maxLength={10} placeholder="e.g. 6E 123" onChange={e=>{setNumber(e.target.value);show(null);warn("");}}/></label>
        <label>Departure date<input type="date" value={date} disabled={busy}
          onChange={e=>{setDate(e.target.value);show(null);warn("");}}/></label>
      </div>
      <div className={s.actions}><button type="button" disabled={busy} onClick={()=>void check()}>
        {busy?"Checking…":"Check arrival"}</button>
        <a href={arrivalBoard} target="_blank" rel="noopener noreferrer">COK arrivals board ↗</a>
      </div>
      {error && <p role="alert" className={s.error}>{error}</p>}
      {data && <div className={s.result} role="status">
        <strong>{data.number} · {data.origin && data.origin + " → "}COK · {data.status}</strong>
        {disrupted ? <p>Check with your airline before travelling.</p> : <>
          {data.scheduled && <p>Scheduled · {localTime.format(new Date(data.scheduled))} IST</p>}
          {data.actual ? <p>Arrived · {localTime.format(new Date(data.actual))} IST</p> :
           data.estimated && <p>Expected · {localTime.format(new Date(data.estimated))} IST</p>}
          {!terminal && <p>Confirm your terminal on the airport board.</p>}
        </>}
        <p>Aviationstack · Checked {localTime.format(new Date(data.checked_at))} IST</p>
        {terminal && <button type="button" disabled={disabled} onClick={()=>onTerminal(terminal)}>Use {terminal}</button>}
      </div>}
    </> : <>
      <a className={s.board} href={arrivalBoard} target="_blank" rel="noopener noreferrer">Open the COK arrivals board &nearr;</a>
      <p>{offline ? "Live lookup inside Kootu is off in this demo." : "Sign in to look up a flight inside Kootu."}</p>
    </>}
  </section>;
}
