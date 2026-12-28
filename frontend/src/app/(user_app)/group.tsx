"use client";

import { useEffect, useState } from "react";
import { ArrowRight, Clock3, Flag, MapPin, UsersRound } from "lucide-react";
import type { PoolState, Decision } from "@/lib/api/generated";
import s from "./home.module.css";

const signals = { walking: "On the way", here: "At the meeting point", delayed: "Running late" };
const reasons = { unsafe: "Unsafe behaviour", spam: "Spam or misuse", no_show: "No show" };

function Timer({pool}: {pool: PoolState}) {
  const [remaining, setRemaining] = useState<number | undefined>();
  useEffect(() => {
    const start = Date.now();
    const seconds = (pool.expires ?? 0) - (pool.server_time ?? Math.floor(start / 1000));
    const tick = () => setRemaining(Math.max(0, seconds - Math.floor((Date.now() - start) / 1000)));
    const first = setTimeout(tick, 0);
    const clock = setInterval(tick, 1000);
    return () => { clearInterval(clock); clearTimeout(first); };
  }, [pool.expires, pool.server_time]);
  return <span className={s.timer}><Clock3 size={15}/> {remaining ?
    Math.floor(remaining / 60) + ":" + String(remaining % 60).padStart(2, "0") + " left" : "Checking…"}</span>;
}

export function Group({pool, send, busy, stale, demo, practice, split}: {
  pool: PoolState; busy: boolean; stale: boolean; demo: boolean; practice?: boolean; split: () => void;
  send: (action: Decision["action"], reason?: Decision["reason"]) => Promise<void>;
}) {
  const [confirm, setConfirm] = useState<"leave" | "report" | null>(null);
  const [reason, setReason] = useState<NonNullable<Decision["reason"]>>("unsafe");
  const connected = pool.status === "connected";
  const waiting = pool.status === "waiting";
  const party = pool.search;
  if (!party) return null;
  return <div className={s.section}>
    <div className={s.row}><span className={s.eyebrow}>COK · {party.terminal.slice(-2)}</span><Timer pool={pool}/></div>
    <h1 role="status">{waiting ? "Looking for riders" : connected ? (practice ? "Practice match" : "Meet your group") : "Share this taxi?"}</h1>
    <div className={s.routeSummary}><MapPin size={19}/>{party.destination}</div>
    {waiting && <><p>We’ll look for people leaving your terminal for this stop. Keep this tab open.</p>
      <div className={s.beacon}><UsersRound size={34}/></div>
      {demo && <p>To try matching, open this address in a fresh tab and choose the same route.</p>}</>}
    {!waiting && <p>{pool.total_seats} people · {pool.total_bags} {pool.total_bags === 1 ? "bag" : "bags"} · {pool.accepted_parties} of {pool.parties} parties agreed</p>}
    {connected && !stale && <>
      <div className={s.code}><span>Compare this group code</span><strong>{pool.meeting_code}</strong></div>
      {!practice && <p>Meet in public near the {party.terminal.slice(-2)} prepaid taxi counter. Compare codes and agree on the cab and price. The code only identifies your group.</p>}
    </>}
    <div className={s.line}><strong>Your party</strong><span>{party.seats} travelling · {party.bags} {party.bags === 1 ? "bag" : "bags"}</span></div>
    {pool.peers?.map((peer, i) => <div className={s.line} key={i}>
      <span><strong>{practice ? "Simulated partner" : "Party " + (i + 2)}</strong><small>{peer.seats} travelling · {peer.bags} {peer.bags === 1 ? "bag" : "bags"}</small></span>
      <b>{stale ? "Check status" : connected && peer.signal ? signals[peer.signal] : peer.accepted ? "Agreed" : "Deciding"}</b>
    </div>)}
    {!connected && !waiting && (pool.accepted ? <p>Waiting for everyone to agree.</p> : <>
      <p>Only party size, luggage and arrival updates are shared. Kootu doesn’t verify identities or book a taxi.</p>
      <button className={s.primary} disabled={busy || stale} onClick={() => void send("accept")}>Agree to meet <ArrowRight/></button>
    </>)}
    {connected && !stale && <>
      <h3>Update your party’s status</h3>
      <div className={s.buttons}>{(Object.keys(signals) as Array<keyof typeof signals>).map(key =>
        <button key={key} disabled={busy} aria-pressed={pool.signal === key} onClick={() => void send(key)}>{signals[key]}</button>)}</div>
      <button className={s.primary} onClick={split}>Split the fare <ArrowRight/></button>
    </>}
    {!confirm ? <div className={s.row}>
      <button className={s.danger} disabled={busy} onClick={() => waiting ? void send("leave") : setConfirm("leave")}>{waiting ? "Leave search" : "End group"}</button>
      {!waiting && <button className={s.link} onClick={() => setConfirm("report")}><Flag size={14}/> Report</button>}
    </div> : <div className={s.confirm}>
      {confirm === "report" && <>
        <label>Report this group<select value={reason} onChange={e => setReason(e.target.value as typeof reason)}>
          {Object.entries(reasons).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select></label>
        <p>This blocks future matches with the other parties. {demo || process.env.NEXT_PUBLIC_LOCAL_PILOT === "true" ? "Local reports are temporary and aren’t sent to an operator." : "An operator can review the report."}</p>
      </>}
      <p>This ends the group for everyone.</p>
      <div className={s.row}><button disabled={busy} onClick={() => setConfirm(null)}>Go back</button>
        <button className={s.danger} disabled={busy} onClick={() => void send(confirm, confirm === "report" ? reason : undefined)}>
          {confirm === "report" ? "Report and leave" : "End for everyone"}
        </button></div>
    </div>}
  </div>;
}
