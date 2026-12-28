"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest, ApiError } from "@/lib/api/client";
import type { Search, PoolState, Decision, ProfileResponse } from "@/lib/api/generated";
import { destinations } from "@/components/airport-map";
import { signInHref } from "@/lib/auth-navigation";

export const setup = "/onboarding?role=PASSENGER&return=pool";
const draftKey = "kootu-pool-draft";
const defaults: Search = { terminal: "COK T1", destination: "Aluva Metro", seats: 1, bags: 1 };
export type Token = () => Promise<string | null>;

export async function demoToken() {
  if (!["localhost", "127.0.0.1"].includes(location.hostname)) throw Error("Local demo only.");
  const id = sessionStorage.getItem("pool-guest") || crypto.randomUUID();
  sessionStorage.setItem("pool-guest", id);
  return id;
}

function restoreDraft(): Search | undefined {
  try {
    const draft = sessionStorage.getItem(draftKey);
    if (!draft) return;
    const d = JSON.parse(draft);
    sessionStorage.removeItem(draftKey);
    if (destinations.includes(d.destination) && ["COK T1", "COK T3"].includes(d.terminal)
        && [1, 2, 3].includes(d.seats) && [0, 1, 2, 3].includes(d.bags)) {
      return { terminal: d.terminal, destination: d.destination, seats: d.seats, bags: d.bags };
    }
  } catch { /* The form works without a saved route. */ }
}

export function usePool(token?: Token, practice = false) {
  const endpoint = practice && token === demoToken ? "/practice/pools" : "/pools";
  const router = useRouter();
  const [form, setForm] = useState(defaults);
  const [pool, setPool] = useState<PoolState>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [needsRole, setNeedsRole] = useState(false);
  const [notice, setNotice] = useState("");
  const [retry, setRetry] = useState(0);
  const version = useRef(0);
  const writing = useRef(false);
  const request = useRef({ id: "", key: "" });
  const active = !!pool.ticket;
  const route = pool.search || form;
  const refresh = useCallback(() => setRetry(x => x + 1), []);

  useEffect(() => {
    if (!token) return;
    const timer = setTimeout(() => {
      const draft = restoreDraft();
      if (draft) setForm(draft);
    }, 0);
    return () => clearTimeout(timer);
  }, [token]);

  useEffect(() => {
    if (!token) return;
    let closed = false;
    let loading = false;
    async function read() {
      if (!token || loading || writing.current || document.hidden) return;
      loading = true;
      const current = version.current;
      try {
        const bearer = await token();
        if (!bearer) throw Error("Sign in again to check your search.");
        const next = await apiRequest<PoolState>(endpoint, bearer);
        if (closed || current !== version.current) return;
        if (active && !next.ticket) {
          request.current.id = "";
          setNotice("The search ended or someone left. You can search again.");
        }
        setPool(next);
        setError("");
        setNeedsRole(false);
      } catch (e) {
        if (!closed && current === version.current) {
          if (e instanceof ApiError && e.status === 403) setNeedsRole(true);
          else setError(e instanceof Error ? e.message : "Unable to refresh.");
        }
      } finally { loading = false; }
    }
    void read();
    const timer = active ? setInterval(read, 4000) : undefined;
    document.addEventListener("visibilitychange", read);
    window.addEventListener("online", read);
    return () => {
      closed = true;
      clearInterval(timer);
      document.removeEventListener("visibilitychange", read);
      window.removeEventListener("online", read);
    };
  }, [token, active, retry, endpoint]);

  async function send(action?: Decision["action"], reason?: Decision["reason"]) {
    if (writing.current) return;
    if (!token || needsRole) {
      try { sessionStorage.setItem(draftKey, JSON.stringify(form)); } catch {}
      router.push(token ? setup : signInHref(setup));
      return;
    }
    writing.current = true;
    version.current++;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const bearer = await token();
      if (!bearer) throw Error("Sign in again to continue.");
      const key = JSON.stringify(form);
      if (!action && (key !== request.current.key || !request.current.id)) {
        request.current = { id: crypto.randomUUID(), key };
      }
      if (!action && form.women_only) {
        const profile = await apiRequest<ProfileResponse>("/me", bearer);
        if (!profile.women_only_eligible) {
          await apiRequest("/me", bearer, {
            method: "PATCH", body: { display_name: profile.display_name || "Passenger", women_only_eligible: true },
          });
        }
      }
      const next = await apiRequest<PoolState>(endpoint, bearer, action
        ? { method: "PATCH", body: { ticket: pool.ticket, action, proposal_id: pool.proposal_id, reason } }
        : { method: "POST", body: { ...form, request_id: request.current.id } });
      setPool(next);
      if (!next.ticket) request.current.id = "";
      if (action === "leave") setNotice("You left the search.");
      if (action === "report") setNotice("Report recorded. Your group has been closed.");
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        request.current.id = "";
        setNotice(e.message);
        refresh();
      } else setError(e instanceof Error ? e.message : "Could not update your search.");
    } finally { writing.current = false; setBusy(false); }
  }
  return { pool, form, route, setForm, error, notice, busy, needsRole, active, send, refresh };
}
