"use client";

import { useState } from "react";
import type { PoolReportView } from "@/lib/api/generated";
import { type Api, message, readable } from "./shared";

export function PoolReports({api}: {api: Api}) {
  const [reports, setReports] = useState<PoolReportView[]>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function review(id?: string) {
    setBusy(true);
    setError("");
    try {
      if (id) await api("/admin/pool-reports/" + encodeURIComponent(id) as `/${string}`, {
        method: "PATCH", body: { status: "reviewed" },
      });
      setReports(await api<PoolReportView[]>("/admin/pool-reports?status=open&limit=50"));
    } catch (e) { setError(message(e)); }
    finally { setBusy(false); }
  }
  return <section aria-label="Group safety">
    <button className="action" disabled={busy} onClick={() => void review()}>
      {busy ? "Updating…" : reports ? "Refresh open reports" : "Open group reports"}
    </button>
    {error && <p role="alert">{error}</p>}
    {reports && !reports.length && <p>No open reports.</p>}
    {reports?.length === 50 && <p>Showing the latest 50 open reports.</p>}
    {reports?.map(report => <article key={report.id} className="ride-entry">
      <strong>{readable(report.reason)} · {report.parties} parties</strong>
      <p>{new Date(report.created_at * 1000).toLocaleString("en-IN")} · {report.id}</p>
      <details><summary>Participant references</summary>
        <p>Reporter {report.reporter_id}</p>
        <p>Other parties {report.reported_ids.join(", ")}</p>
      </details>
      <button disabled={busy} className="text-button" onClick={() => void review(report.id)}>Mark reviewed</button>
    </article>)}
  </section>;
}
