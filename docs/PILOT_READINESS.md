# COK passenger matching pilot

This branch is a deployment preparation checkpoint. The local passenger app and its December migrations are pending transfer. Do not deploy this checkpoint as the pilot.

## Routes and evidence

Compare COK Terminal 1 to [Thiruvananthapuram Central railway station](https://mapcarta.com/28023552) with Terminal 1 to Aluva Metro. Use the station landmark at 8.48664, 76.95214 for the route preview. Confirm a permitted vehicle stop separately. The long route tests whether travellers can save enough to justify a wait. Aluva tests whether taxi sharing is useful where onward transit is available. Measure each route separately across comparable arrival waves.

Use simulated parties only in an isolated practice queue. Exclude practice sessions, duplicate searches and staff from demand metrics. Track eligible arrivals approached, voluntary searches, mutually accepted groups, median wait, departures confirmed by each party, per-person outlay including onward transport and complaints. Compare outlay with a contemporaneous solo quote for the same drop. Keep denominators and sample sizes visible. A synthetic load test cannot estimate adoption.

## Approval and launch sequence

1. Ask [CIAL](https://www.cial.aero/contact-us) about consent-based introductions, permitted meeting areas, operator consent, recruitment, insurance and single-drop shared taxi rules. Obtain written permission before airport activity. Seek a Kerala advocate's written review of licensing, liability, safety, privacy, retention and separate fleet operations. No approval has been received.
2. Use a dedicated staging environment with no real passenger data. Keep fleet dispatch and payment outside this pilot. Verify that deployment has no public path to out-of-scope services. Review the hosting region before provisioning.
3. Set FRONTEND_URL and CLERK_ISSUER explicitly in the backend. Use production credentials from the same Clerk tenant, enable [Google OAuth](https://clerk.com/docs/guides/configure/auth-strategies/social-connections/google) and phone sign-in, confirm India on the [SMS allowlist](https://clerk.com/docs/reference/types/phone-number) and verify cost and abuse controls. Test sign-in, account linking, expired codes and logout with consenting test accounts. Keep secrets out of Git and the browser bundle.
4. Back up the database, rehearse restore and all migrations on disposable PostGIS, then compare the migration ledger against deployed checksums. Run database/check_pilot.sql in a fresh session with the API role. Check extension, unique index, table availability, permissions, RLS and missing columns. Review direct grants and policies separately. The migration ledger may be owner-only. The SQL is a read-only metadata check and cannot prove access isolation or recovery.
5. Verify /ready and test concurrent searches, unanimous consent, status updates, expiration, reporting and cancellation through two independent accounts. Confirm that reports reach a staffed queue. Deploy only after recording operator, security and legal sign-off.
