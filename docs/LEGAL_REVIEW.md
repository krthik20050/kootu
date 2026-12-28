# Kerala launch review for Kootu

**Issue checklist for counsel and operators · 28 December 2026**

**Keep the service in restricted demonstration mode.** This research does not establish operating authority, a professional legal opinion or a completed safety audit. No regulator, airport, taxi operator, insurer or lawyer has approved the service through this work. Recheck the gazettes, notifications, court orders and provider terms immediately before a real deployment.

## Decide which service is being offered

Under the [Motor Vehicles Act 1988](https://www.indiacode.nic.in/bitstream/123456789/1798/1/aA1988-59.pdf), §2(1A) addresses a digital intermediary or marketplace connecting a passenger with a driver for transportation. Section 93(1) covers licensing of aggregators and separately covers agents and canvassers who solicit business for public service vehicles. Offering a free service, accepting no money or putting a disclaimer in a footer does not settle the classification.

| Proposed operation | Exposure to resolve | Evidence needed before enabling |
| --- | --- | --- |
| Local simulation with synthetic participants, no actual ride | Lowest operational exposure. Production identities and real passenger records would introduce privacy risks. | Verify loopback binding and disposable data. Keep the guest authentication override out of hosted services. |
| Passenger-only introduction | Two or more existing parties choose a common stop, agree to meet and arrange a taxi independently. The absence of a driver connection is material. Agent, canvasser, safety, privacy and airport issues remain. | Kerala transport counsel reviews the actual screens, API, revenue model and handoff. Obtain a written classification or appropriate clearance from the competent authority where needed. Confirm the taxi operator accepts a group formed this way. |
| Provider referral, affiliate deep link, kiosk or institutional contract | A paid lead, routing to a specific operator, a queue marshal or a purchase funnel may change the legal analysis. | Review the exact contract, commission, representations, data transfers and customer complaint ownership. An operator's licence may not extend to Kootu. |
| Driver registration, offers, acceptance, fare allocation or dispatch | Strong indicators of passenger-to-driver aggregation. The separate fleet flow in this repository reaches beyond introductions. | Disable public driver onboarding and trip creation until the licence or approved operating structure, operational controls, permits, insurance and written responsibilities are confirmed. Enforce restrictions on the server as well as the UI. |
| Private motorists selling seats, Kootu collecting fares, wallet balances or payouts | Different transport, payment, tax and liability questions. | Exclude these from the pilot. Obtain fresh advice before adding them. |

Ask specifically how §2(7) on contract carriages, the motor-cab provision about separate fares, §§66 and 74 and the vehicle permit apply. A pre-formed group, one departure, one shared public drop and no en-route recruitment simplify the facts. They do not authorise the platform to sell taxi seats. Confirm capacity, luggage, service area, pickup and fare conditions with the actual operator.

## Which Kerala instrument applies?

1. [Kerala G.O.(P) No. 8/2024/TRANS, 8 April 2024](https://document.kerala.gov.in/documents/governmentorders/govtorder0904202414%3A46%3A07.pdf) approved a state policy based on the central 2020 framework. Sections 2 and 4 address scope, entity, registered office in Kerala and licence requirements. Section 4(4) specifically addresses integrating drivers and representing oneself as an aggregator.
2. [Kerala Gazette, 1 August 2024, S.R.O. 671 and 672/2024](https://mvd.kerala.gov.in/sites/default/files/Downloads/Notification%20-%20AGgregatar%20policy.pdf) identifies the Transport Commissioner as licensing authority and the Transport Department Secretary as appellate authority.
3. [MoRTH Motor Vehicle Aggregator Guidelines, 1 July 2025](https://morth.nic.in/sites/default/files/circulars_document/MV-Aggregators-Guidelines-2025%20-%20English%20and%20Hindi.pdf) revised the central guidance and allow states to adopt it with additions. Check the state instrument actually in force. Do not assume central publication alone automatically displaced the Kerala policy.
4. A [third-party copy of a Kerala consultation dated 13 October 2026](https://ourgov.live/wp-content/uploads/2026/11/draft-kerala-state-motor-vehicles-aggregator-policy-2026.pdf) bears reference H2/49/2025-TC and describes a **draft**. We could not verify a final replacement notification in an official source. Ask for the authenticated latest order, applicable licence conditions, circulars and transition rules. Never treat the uploaded draft as operative law.

### What the 2024 state policy would mean for licensed pooling

Use the order to screen the licensed driver flow. Counsel should separately establish which provisions govern passenger introductions.

| Review item | Build and operating consequence |
| --- | --- |
| §11 rider details, KYC, virtual contract and prior consent | A Google session or telephone OTP demonstrates account access only. Obtain a counsel-approved verification process for each rider, a recorded agreement and fresh consent after material group changes. Ask whether a party lead can represent adult companions. Avoid collecting raw ID images by default. |
| §11 women-only option and non-discrimination under §12 | Review eligibility, accessibility, complaints and appeals. Never infer eligibility from a name, photo or voice. An unverified toggle should not promise verified membership. Never widen eligibility on timeout. |
| §11 routing and charges | The text includes a 4 km detour limit, proportional sharing by distance and a ₹20 additional charge per rider by the aggregator only. Review even the equal-split calculator if bundled with matching. Keep quotes in the browser and make arithmetic optional. Confirm treatment of identical stops, changes, exemptions, taxes and published fares. This does not authorise a passenger-matching startup to collect ₹20. |
| §§5–10 driver, vehicle and rider protections | Verify licences, police checks, training, permits, fitness, insurance, trip-by-trip driver identity and vehicle inspection. Validate emergency equipment and tracking obligations. A human clicking “approve” and an optional browser pin are insufficient evidence of compliance. |
| §§9–10 operations | Review Malayalam, English and Hindi access, independent security certification, website disclosures, driver photograph, rider trip sharing, 24-hour monitoring and grievance response. Test escalation and driver suspension procedures before availability is advertised. |
| §9 data | The policy calls for India-hosted app data and retention between 3 and 24 months, customer written consent for disclosure, and access to specified trip details for three months. Resolve the scope for foreign processors, browser telemetry, backups and short-lived search records. A displayed countdown does not establish compliant retention. |
| §§21–22 licensing budget | The fee table lists ₹5 lakh for grant and a ₹1 lakh security deposit for up to 1,000 vehicles. The application form also references ₹10 lakh in the fee field. Obtain a written fee schedule and security instrument requirements before budgeting. |

The 2025 central guidance separately lists a ₹5 lakh grant fee and ₹10 lakh security for the smallest vehicle tier, passenger insurance of at least ₹5 lakh, driver checks, CERT-In-empanelled security certification and round-the-clock support and monitoring. See §§5–6, 9, 11 and 13–14. **Do not add the competing deposit schedules together or select the cheaper one.** Establish the controlling regime first.

## Airport permission and a safe meeting point

[CIAL's transport information](https://www.cial.aero/Our-Facilities/Passenger-Facilities) describes CIALTOS, KMRL and KSRTC. [CIAL's prepaid taxi page](https://www.cial.aero/Transportation/Prepaid-Taxi) describes counters at both terminals. Those pages give travellers options. They do not provide Kootu a concession, permission to solicit, permission to place QR signs, endorsement or a designated commercial bay.

Before an airport pilot, obtain the following from [CIAL](https://www.cial.aero/Contact-Us), the selected operator and the appropriate transport and security authorities.

- Written guidance on passenger introductions, staff access, permitted recruitment, signage, use of the airport name, commercial activity, taxi queue rules and whether each proposed pickup is allowed.
- A daytime and overnight walk-through of each proposed public meeting point, with a dated photograph or written landmark description if allowed, an accessible route, a staffed backup and a named owner for changes. A terminal centroid or a historic floor plan cannot direct people across a restricted area.
- Confirmation that operator and insurer cover unrelated passengers travelling together, the permitted number of riders, luggage limits, operating hours, current tariff including extras, complaint escalation and breakdown or no-show arrangements.

**Safety protocol.** Do not reveal a caller's phone number or home address. Keep a visible leave and report option before and after agreement. Warn users against advance transfers, sharing credentials and meeting in isolated areas. In immediate danger, direct the person to airport staff or [Kerala Police emergency response on 112](https://keralapolice.gov.in/emergency-response-support-system). A report in the app does not dispatch emergency services. Do not claim continuous monitoring unless it is staffed and tested.

For each report, separate parties immediately, prevent rematching, preserve the minimum appropriate evidence under a documented hold, restrict access, assign a reviewer and log the outcome. A group report does not prove that every member offended. Provide an appeal process, avoid revealing the reporter and check that a reporter can still contact support after the group disappears. Drill a false report, harassment, coercion, stolen accounts and an unreachable traveller before activating public matches.

## Data protection and sign-in

**Dates matter.** The [Digital Personal Data Protection Act 2023](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf), [Gazette commencement notification G.S.R. 843(E)](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf) and [DPDP Rules 2025, rule 1](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf) use staggered commencement from November 2025. The one-year tranche includes §6(9), §27(1)(d) on Consent Manager registration, and rule 4. The broader data-processing obligations in §§3–17, subject to the stated exception, and rules 3, 5–16, 22 and 23 are scheduled for the 18-month stage in May 2027. Recheck the [ministry's rules and corrigendum index](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa?pageTitle=Digit) and subsequent changes. Do not treat every DPDP obligation as already in force in December 2026.

Review the existing [IT Act §43A sensitive-data rules of 2011](https://emb.mes.gov.in/Common/help/gsr3_10511.pdf) while applicable, including privacy notices, sensitive information, consent, transfers and security. Voice recordings, ticket images and notes can contain financial or health information even when the product never requests it. Minimise collection and assess each processor before using live data.

| Data flow | Required review and proposed controls |
| --- | --- |
| Google and phone | Use a production OAuth client, approved domains and exact redirect URLs. Request minimal identity information. Validate issuer, signature, intended audience where configured, session expiry and authorised origin server-side. Require proof of control before account linking. Handle recycled numbers, SIM changes, duplicate accounts and deletion. Test Indian mobile delivery and rate-limit resends. |
| SMS | [TRAI sender guidance](https://www.trai.gov.in/advice-to-senders/) covers bulk OTPs and other messages. Confirm with the provider who handles principal entity registration, header, message template, applicable consent, sender chain and delivery in India. Marketing needs its own analysis and opt-in. Never store or print OTPs. |
| Search and group | Display a concise purpose notice before submission. State what other parties see and when. Keep exact addresses, contact details and documents private. Capture policy version, time, purpose, group revision and withdrawals. Offer correction, cancellation, complaint, access and deletion channels. |
| Children | The DPDP Act defines a child as under 18. Start with adults only, covering all participating travellers. Before including minors, obtain advice on age assurance, parental consent, tracking restrictions, exemptions and safeguarding. Never assume an adult party leader can consent on everyone's behalf. |
| Maps and flights | A map provider may receive IP, viewport and coordinates. Send the minimum airport or public-stop data. Confirm attribution, caching, permitted redistribution and processor terms. Search by flight number and date without a boarding pass where possible. Suppress PNRs, names, barcodes and precise travel combinations in analytics. |
| Help, safety and retention | Separate operational state from restricted complaint, verification, consent and security records. Assign a purpose, legal basis, retention interval, purge job, backup expiry, processor region and access owner to each. Demonstrate deletion and legal holds. Assess DPDP Rules 6 and 8 on one-year retention for specified purposes when effective, alongside any transport schedule. Do not retain every ticket image just in case. |

**Breach handling.** For covered entities and incidents, [CERT-In's 2022 directions](https://www.cert-in.org.in/PDF/CERT-In_Directions_70B_28.04.2022.pdf) address reporting listed incidents within six hours of notice, a designated contact, time synchronisation and 180 days of ICT logs. Check [CERT-In FAQs, including Q35](https://www.cert-in.org.in/PDF/FAQs_on_CyberSecurityDirections_May2022.pdf) on log location and production. Keep an Indian log store pending review of stricter sector conditions. Under DPDP rule 7 when effective, prepare notifications without delay to affected people and the Board, followed by details to the Board within 72 hours unless extended. Keep these clocks distinct. Test alerting with fictional incidents, never real emergency calls.

## Consumer and intermediary duties

- Assess applicability of the [Consumer Protection (E-Commerce) Rules 2020](https://consumeraffairs.gov.in/public/upload/files/E%20commerce%20rules_1732703966.pdf), amendments and the operator's role. If covered, check entity and grievance disclosures, affirmative purchase consent, cancellation symmetry, complaint acknowledgement within 48 hours and redress within one month. Apply any shorter transport or platform deadlines. Clearly identify the party providing and charging for transport.
- Review the [CCPA dark-pattern guidelines](https://consumeraffairs.gov.in/public/upload/files/The%20Guidelines%20for%20Prevention%20and%20Regulation%20of%20Dark%20Patterns%2C%202023_1732705993.pdf). Use only server-backed expiry times, avoid fake nearby riders and guaranteed savings, disclose all charges before commitment and let people leave without manipulative prompts.
- Assess intermediary status separately under the [IT Rules 2021 as updated in 2026](https://www.meity.gov.in/static/uploads/2026/03/0b576f2071694b52e4cd6bb1b6dfab1e.pdf?v=20261013180947). Review published rules, grievance routing, reporting, lawful requests and preservation before offering chat, profile photos, public content or contact exchange. Preset signals reduce content collection but do not decide classification.

## Release decision record

Each row requires a named accountable person, dated evidence and the exact deployment version. All rows remain open pending human review.

| Owner | Evidence that closes the gate |
| --- | --- |
| Kerala transport counsel | Signed classification for each enabled flow, final Kerala instrument, permit and fee analysis, and licence or documented basis for proceeding. |
| Airport operations | Written operating terms, operator and insurance checks, accessible meeting point verification and fallback plan. |
| Privacy and security leads | Data map, notices, consent and retention tests, India-region assessment, processor agreements, access review, security audit and incident drill. |
| Safety lead | Staff rota, tested support channels, abuse and escalation procedures, emergency instructions, no-rematch and appeal tests. |
| Engineering | Separate hosted configuration, no demo bypass, endpoint restrictions tested with direct API requests, production auth and SMS checks, load and race tests, monitoring, backup recovery and rollback proof. |
| Commercial lead | Transparent terms and limitations, reviewed payment and tax position if charging, complaint owners and budget including ongoing compliance. |

Until these are closed, show a synthetic walkthrough to recruiters. Do not use real passengers to demonstrate a launch claim.
