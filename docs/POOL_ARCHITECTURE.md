# Immediate sharing at Kochi arrivals

This flow matches parties already at the airport. A match is an agreement to meet and independently arrange a taxi. It does not dispatch a vehicle, collect payment, identify a licensed driver, or guarantee a price. The separate fleet flow uses flight schedules, routing and driver offers. It does not automatically enroll a passenger in this queue.

## Request lifecycle

| State | Trigger | Deadline and exit |
| --- | --- | --- |
| Waiting | Passenger starts a search with terminal, shared stop, party size and bag count | Up to 20 minutes to find a compatible party |
| Proposed | Another party joins the same queue | Three minutes from the first proposal. The deadline stays fixed as others join |
| Connected | Every party accepts the same membership | 30 minutes for comparing the group code and sending optional updates |
| Idle | Expired, left, reported, or missing a party | No meeting code, signals or active search. A new request requires fresh consent |

Each party contains one to three people. A taxi group may contain two to four parties, up to four people and three bags combined. Large luggage and accessibility accommodations require checking with the provider. The shared drop is an exact public stop selected from the [airport catalog](../backend/app/airport_catalog.py). There is no distance-based guess across terminals or stops.

The oldest eligible search or proposal gets priority. Ties within a second use the group or ticket UUID. New parties can join only before the first acceptance and only if the proposal has more than one minute left. Each new member changes the proposal revision. A consent request for an older revision returns HTTP 409. The arriving party must review everyone again. The first acceptance freezes the list. Legacy two-party acceptance without a revision remains supported. New clients always send the revision.

This greedy rule favors early agreement over maximum occupancy. A group of two can depart without waiting to fill a car. A third eligible rider who arrives after the first acceptance begins a new queue entry.

## Interface and consistency

The web client sends a short-lived bearer token to FastAPI via the same-origin API proxy. The production service validates the Clerk session and server-owned passenger role. The disposable local guest launcher replaces only the passenger dependency. Its tab identities are unverified and its data disappears on restart. The connected loopback mode uses Clerk against a temporary local store. Neither local mode exposes operator report review.

- `POST /pools` accepts a lowercase client UUID in `request_id`. Reuse it across retries for the same intent. An identical active submission returns its existing ticket. A conflicting search returns 409. Used IDs remain unavailable for one hour, including after cancellation. Legacy callers without a request UUID only get duplicate protection while active. A passenger can start at most 12 searches per rolling hour. Excess starts return 429 with a retry interval.
- `GET /pools` returns a single consistent snapshot for the caller with server time and deadline in Unix seconds. The client polls while active. A delayed response should never be used to infer successful consent or boarding.
- `PATCH /pools` requires the caller's own ticket. Accept and report include the latest proposal ID. Replaying an acceptance cannot extend the deadline. Only connected parties can send walking, here or delayed. No movement is inferred before a party explicitly sends a signal. Leaving dissolves the whole group. A stale ticket cannot cancel a replacement search.
- A report also ends the group, with one reason from unsafe, spam or no-show. It blocks every other member from matching with the reporter in either direction, including within larger groups. It makes no finding about the other members. A user cannot select arbitrary profile IDs or see who reported them through the API.
- `GET /admin/pool-reports` is restricted to administrators. It supports status, offset and limit, up to 100 rows per request. The operator sees internal account IDs, report reason, timestamp and review state. `PATCH /admin/pool-reports/{report_id}` records the first reviewer's ID and timestamp. Review does not remove blocks.

The per-profile primary key prevents a second live entry. Each PostgreSQL mutation takes a transaction-scoped advisory lock for its owner, then one for terminal, destination and women-only preference. This order serializes races across devices and across app workers without waiting for unrelated routes. A hash collision can serialize unrelated queues. Exact SQL route predicates still apply. Candidate selection checks the whole group's capacity, frozen membership and bilateral blocks. There is no network provider call inside the lock. SQLite demo writes use a single immediate transaction.

All members share the expiry and private group key. A single SQL statement retrieves the caller and peers to prevent mixing snapshots. The expected party count invalidates incomplete groups, including after account deletion. The public proposal revision is independent of the private group key. Peers receive only anonymous counts, consent and optional signals. They never receive another party's account ID, ticket, phone number, flight or residential destination. The six-character code helps locate a group in public. It is neither a credential nor proof of identity.

## Deployment and operations

1. Apply the original taxi pool migration and the [consent migration](../database/migrations/202612280001_pool_consent.sql) using the migration owner. Use a maintenance window to avoid older writers during the schema change. Grant the trusted API role access using [the RLS instructions](database.md#server-role-and-rls). Never grant these tables to browser roles.
2. Deploy the matching API and operator routes before the client. Check database readiness, one authenticated group, expiry and report visibility with test identities. Some global readiness checks also depend on optional fleet providers.
3. The existing maintenance worker removes expired searches and attempt rows before polling flight feeds. Its interval defaults to 900 seconds. Expired records immediately stop being usable even if the worker is delayed. Monitor the worker and run a database cleanup schedule if the API sleeps. Reports and blocks have no automatic time-based deletion. Establish a retention policy, appeals process and staffing before enrolling real travelers.
4. Monitor aggregate searches, accepted groups, time to first proposal and expiry by time window. Keep route analytics coarse enough to avoid revealing individual trips. Do not log bearer tokens, search bodies, codes or passenger identifiers. Apply gateway limits to polling and authenticated traffic in addition to the database admission limit.

Women-only grouping is based on the passenger profile's self-declared eligibility for everyone in the party. It does not verify gender or screen taxi drivers. Anonymous demo guests cannot use this preference. An operator must evaluate safeguarding and eligibility policies before launch. Reporting currently applies to the entire live group. There is no post-expiry incident portal, staffed emergency service, or persistent identity in guest mode. Growth beyond the airport pilot requires measuring match density and cancellation behavior before changing the grouping policy.

## Reproducing the burst test

From the backend directory, after installing the development dependencies, put PostgreSQL client and server binaries on PATH. The test creates a temporary password-protected PostgreSQL cluster on a random loopback port. It ignores existing database URLs, creates only the profile table and pool migrations, and shuts down the cluster on exit.

```powershell
$env:KOOTU_POOL_POSTGRES = '1'
.\.venv\Scripts\python -m pytest -qs tests/test_pools.py -k postgres_pool_burst
Remove-Item Env:KOOTU_POOL_POSTGRES
```

The test sends 200 synthetic one-person requests with no luggage for a single stop from the same terminal, using 16 workers. It checks for 50 distinct four-person proposals, unanimous acceptance, reporting and review. These unusually compatible inputs test data integrity under contention. They cannot predict how many passengers on a real flight will want a shared ride. The full fleet suite separately requires a disposable PostGIS database.
