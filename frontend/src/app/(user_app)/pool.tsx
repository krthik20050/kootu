"use client";

import { useAuth } from "@clerk/nextjs";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { ArrowRight, BriefcaseBusiness, CarFront, ChevronRight, CircleHelp, IndianRupee,
  MapPin, Minus, PlaneLanding, Plus, ShieldCheck, UsersRound } from "lucide-react";
import { AirportMap, FlightLookup, destinations } from "@/components/airport-map";
import { HomeAccount } from "@/components/home-account";
import type { Search } from "@/lib/api/generated";
import { demoToken, usePool, type Token } from "./use-pool";
import { Fare } from "./fare";
import { Group } from "./group";
import s from "./home.module.css";

const tabs = [
  { label: "Share a taxi", icon: CarFront },
  { label: "Flights", icon: PlaneLanding },
  { label: "Split fare", icon: IndianRupee },
  { label: "Help", icon: CircleHelp },
];

export function Pool({auth, demo, practice}: {auth: boolean; demo: boolean; practice?: boolean}) {
  return auth ? <SignedPool/> : <Planner key={String(practice)} practice={demo && practice} demo={demo} token={demo ? demoToken : undefined} disabled={!demo}/>;
}

function SignedPool() {
  const { getToken, isLoaded, userId } = useAuth();
  return <Planner key={userId || "guest"} auth token={userId ? getToken : undefined} disabled={!isLoaded}/>;
}

function Counter({bags, value, change}: {bags?: boolean; value: number; change: (n: number) => void}) {
  const label = bags ? "Bags" : "People";
  return <div className={s.counter}>
    <div>{bags ? <BriefcaseBusiness size={18}/> : <UsersRound size={18}/>}{label}</div>
    <div><button type="button" aria-label={"Decrease " + label} disabled={value <= (bags ? 0 : 1)} onClick={() => change(value - 1)}><Minus size={16}/></button>
      <output aria-label={label}>{value}</output>
      <button type="button" aria-label={"Increase " + label} disabled={value >= 3} onClick={() => change(value + 1)}><Plus size={16}/></button></div>
  </div>;
}

function Planner({token, disabled, demo = false, practice = false, auth = false}: {
  token?: Token; disabled: boolean; demo?: boolean; practice?: boolean; auth?: boolean;
}) {
  const [tab, setTab] = useState(0);
  const {pool, form, route, setForm, error, notice, busy, needsRole, active, send, refresh} = usePool(token, practice);
  const panel = useRef<HTMLElement>(null);
  useEffect(() => {
    if (panel.current) panel.current.scrollTop = 0;
    if (window.scrollY > 0) window.scrollTo(0, 0);
  }, [tab, active]);
  const local = process.env.NEXT_PUBLIC_LOCAL_PILOT === "true";
  const fleet = auth && !local;
  const label = busy ? "Checking…" : disabled ? auth ? "Loading account…" : "Sign-in unavailable" :
    !token || needsRole ? "Continue as passenger" : !pool.status ? "Checking your search…" : "Find a travel partner";
  return <div className={s.home}>
    <a className="skip-link" href="#main">Skip to booking</a>
    <header className={s.header}>
      <button className={s.logo} aria-label="Kootu home" onClick={() => setTab(0)}>
        <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
          <path d="M3 28V4h7v10L21 4h9L17 16l13 12H20L10 18v10Z" fill="currentColor"/>
        </svg>kootu
      </button>
      <nav aria-label="Passenger tools">{tabs.map(({ label, icon: Icon }, i) =>
        <button key={label} aria-current={tab === i ? "page" : undefined} onClick={() => setTab(i)}>
          <Icon size={19}/>{i === 0 && active ? "My group" : label}
        </button>)}</nav>
      <div className={s.account}>{auth ? <HomeAccount/> : <span>{demo ? "Local demo" : "Offline"}</span>}</div>
    </header>
    <main id="main" className={s.main} data-tool={tab}>
      <section ref={panel} className={s.panel} aria-label="Airport taxi sharing">
        {tab !== 0 && active && <button className={s.return} onClick={() => setTab(0)}>
          {pool.status === "proposed" ? "Match found · Review now" : "Return to your group"} <ChevronRight size={18}/>
        </button>}
        {error && <div className={s.error} role="alert">{error} <button onClick={refresh}>Retry</button></div>}
        {practice && active && <p className={s.notice} role="status">Practice only · Your partner is simulated. No pickup is arranged.</p>}
        {notice && <p className={s.notice} role="status">{notice}</p>}
        {tab === 0 && (active ?
          <Group key={pool.proposal_id || pool.ticket} pool={pool} send={send} busy={busy} stale={!!error} demo={demo} practice={practice} split={() => setTab(2)}/> :
          <div className={s.section}>
            <div className={s.row}><span className={s.eyebrow}><PlaneLanding size={16}/> KOCHI AIRPORT</span><span className={s.tag}>COK</span></div>
            <h1>Where to?</h1>
            <p>{practice ? "Try a random simulated partner on this route. No real trip." : "Share one taxi with people going to the same stop."}</p>
            <form onSubmit={e => {e.preventDefault(); void send();}}>
              <fieldset disabled={busy} className={s.fields}>
                <div className={s.stops}>
                  <label><i/><span>From<select value={form.terminal} onChange={e => setForm({...form, terminal: e.target.value as Search["terminal"]})}>
                    <option value="COK T1">Terminal 1 · Domestic</option><option value="COK T3">Terminal 3 · International</option>
                  </select></span></label>
                  <label><i/><span>Shared drop<select value={form.destination} onChange={e => setForm({...form, destination: e.target.value as Search["destination"]})}>
                    {destinations.map(name => <option key={name}>{name}</option>)}
                  </select></span></label>
                </div>
                <button type="button" className={s.link} onClick={() => setTab(1)}><PlaneLanding size={16}/> Check my flight <ChevronRight size={15}/></button>
                <h3>Your party</h3>
                <Counter value={form.seats} change={seats => setForm({...form, seats})}/>
                <Counter bags value={form.bags} change={bags => setForm({...form, bags})}/>
                {auth && token && !needsRole && <label className={s.women}>
                  <input type="checkbox" checked={!!form.women_only} onChange={e => setForm({...form, women_only:e.target.checked})}/>
                  <span>Women-only group<small>By selecting this, I confirm my party is all women and agree to save my eligibility. Self-declared.</small></span>
                </label>}
              </fieldset>
              <button className={s.primary} disabled={disabled || busy || (!!token && !pool.status && !needsRole)}>
                {label}<ArrowRight size={21}/>
              </button>
              {demo ? <a className={s.extra} href={practice ? "/?shared=1" : "/"}>
                {practice ? "Match across two tabs instead" : "Try a simulated partner"} <ChevronRight size={17}/>
              </a> : <small>Search for up to 20 minutes. You book the taxi together.</small>}
            </form>
            {fleet && <Link className={s.extra} href="/request">Schedule a driver pickup <ChevronRight size={17}/></Link>}
          </div>)}
        <div className={s.section} hidden={tab !== 1}>
          <span className={s.eyebrow}><PlaneLanding size={16}/> COK · ARRIVALS</span><h1>Flight status</h1>
          <p>Check your terminal and arrival time before you search.</p>
          <FlightLookup disabled={active} token={token} demo={demo} onTerminal={terminal => {
            if (!active) setForm({...form, terminal});
            setTab(0);
          }}/>
          {active && <small>Leave your current group before changing terminals.</small>}
          <button className={s.extra} onClick={() => setTab(0)}>Back to taxi sharing <ChevronRight size={17}/></button>
        </div>
        <div hidden={tab !== 2}><Fare total={pool.status === "connected" ? pool.total_seats ?? undefined : undefined}/></div>
        {tab === 3 && <div className={s.section}>
          <span className={s.eyebrow}><ShieldCheck size={17}/> TRAVEL HELP</span>
          <h1>At the airport</h1>
          <h3>Where should we meet?</h3>
          <p>Meet near the public prepaid taxi counter at your terminal. Check the group code together. Never share a login OTP.</p>
          <h3>Who books the cab?</h3>
          <p>Your group arranges one taxi. Confirm seats, luggage, price and permission to share with the provider before paying.</p>
          <h3>Can’t find a match?</h3>
          <p>Choose another stop only if you can get home from there. You can also use the airport counter directly.</p>
          <h3>Feeling unsafe?</h3>
          <p>Move to a staffed area. You can report and leave a group. For an emergency in India, call <a href="tel:112">112</a>.</p>
          <a className={s.extra} href="https://www.cial.aero/Transportation/Prepaid-Taxi" target="_blank" rel="noreferrer"><MapPin size={17}/> CIAL taxi information <ChevronRight size={16}/></a>
          {fleet && <><Link className={s.extra} href="/dashboard">Passenger dashboard <ChevronRight size={16}/></Link>
            <Link className={s.extra} href="/driver">Driver portal <ChevronRight size={16}/></Link></>}
          {(demo || local) && <small>{demo ? "Guest demo. Open a new tab for each rider." : "Local Clerk pilot. Use separate accounts in different browser profiles."} Local matches and reports disappear when the server stops.</small>}
        </div>}
      </section>
      <div className={s.map}><AirportMap terminal={route.terminal} destination={route.destination} token={token} demo={demo}/></div>
    </main>
  </div>;
}
