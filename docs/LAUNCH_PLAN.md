# Kootu at Cochin International Airport

**Decision memo · 28 December 2026 · Kochi, India**

**Recommendation** — Test a single shared drop after a cluster of arrivals. Keep access free and restricted to supervised test users until the [launch gates](LEGAL_REVIEW.md) clear. This is desk research. No interviews or field trials took place. No partnerships, payments or permissions are confirmed.

## Route update on 29 December 2026

The selected long-distance pilot is now Thiruvananthapuram Central with Aluva Metro as the comparison. See [pilot readiness](PILOT_READINESS.md). Earlier Thrissur evidence below concerns a different route. Do not extrapolate its fares or demand.

## Original recommendation

Start with **COK T1 to Thrissur Railway Station**, with **T1 to Aluva Metro** as a comparison. The former tests whether a large taxi bill justifies meeting a stranger and paying for onward travel. The latter tests a shorter, potentially busier route where a cheap bus may already solve the problem. The station is a hypothesis. Someone going to Thrissur district may have little use for the station, especially after local services stop.

First recruit adults from one college, employer or conference with known arrival waves and opt-in communication channels. Ask the institution to distribute an invitation, never a passenger manifest. Do not promote on airport property without permission. Pick a staffed daytime window first. Research late-night demand separately before operating overnight. Keep T1 and T3 separate and count each group travelling together as one party. A party of three occupies three seats.

## What the evidence supports

| Evidence checked on 28 December 2026 | Decision it supports | Important limit |
| --- | --- | --- |
| [CIAL annual report, FY 2025–26, pp. 15–16](https://www.cial.aero/ckeditor/upload/CIAL_Annual_Report_2025_2026.pdf) records 11,442,583 passenger movements and 73,134 aircraft movements. | There is enough total traffic to study specific arrival waves. | The count includes both directions. It does not measure destination, distinct people, solo travellers or taxi demand. |
| [A public Kochi discussion](https://www.reddit.com/r/Kochi/comments/1xu2rb0/best_way_to_get_from_kochi_airport_to_thrissur/) asks about reaching Thrissur after an 11 pm landing. One reply suggests roughly ₹1,800 by intercity cab and another reports paying about ₹2,000 by airport taxi. | Investigate late-night long-distance fares and safety concerns in interviews. | Anecdotes from one thread. Neither a current quote to the railway station nor evidence that anyone would pay Kootu. |
| [CIAL prepaid taxi information](https://www.cial.aero/Transportation/Prepaid-Taxi) describes staffed counters at both terminals operating around the clock. Its table effective 5 May 2022 lists ordinary ₹36/km, 15 km minimum billing, ₹540.42 minimum and an additional ₹35.70 charge. | Staffed prepaid taxis are a meaningful alternative when matching fails. | Historical published figures. Verify current operator rates, actual route, fees and pooling policy in person before quoting. |
| [CIAL transport options](https://www.cial.aero/Our-Facilities/Passenger-Facilities) include KMRL and KSRTC. The [KMRL fare sheet](https://kochimetro.org/kmrl_content/uploads/2022/07/FARE_CHART_for_KMRL.pdf) lists ₹60 for the Aluva airport link, while [Metro Connect reporting in January 2025](https://timesofindia.indiatimes.com/city/kochi/metro-connect-records-15500-riders-in-1st-week/articleshow/117561030.cms) lists ₹80. | Show a link to [bus information](https://www.cial.aero/Transportation/Bus-Informations) and encourage checking onward connections. | The figures disagree. Do not treat either as a guaranteed fare or assume a late-night departure. |

**A rider's decision.** If a solo taxi quote to the same endpoint is ₹1,800, two solo travellers splitting the same total evenly would each pay ₹900. If one would instead take a ₹250 bus combination, sharing costs that person ₹650 more before any further travel. The bus amount is a hypothetical comparison. Ask what people actually planned to take and what the last leg costs. Avoid advertising a fixed percentage saved.

## What competitors teach us

These are public product behaviours and marketing claims. No private system design, live inventory or partnerships were verified.

| Product | Observed pattern | Kootu decision |
| --- | --- | --- |
| [Ola airport T2 guide, Bengaluru](https://blog.olacabs.com/now-boarding-your-smooth-ride-out-of-kial-terminal-2-airport/) and [Ola Share guidance](https://blog.olacabs.com/the-right-way-to-olashare/) | A defined pickup area, assigned vehicle and trip OTP. Shared riders are told to expect delays and use support. | Name a verified public meeting landmark and give an exit route. Keep the group reference distinct from a cab-start OTP. Bengaluru directions do not apply to COK. |
| [Uber at COK](https://www.uber.com/global/en/r/airports/cok/pickup/) | Separates reserving ahead from requesting on arrival. Provides airport-specific instructions. | Flight information can prepare a request. Start the short search clock only after the passenger says they are ready. |
| [Quick Ride TaxiPool](https://quickride.in/taxipool-help.php) and [Kochi airport taxi page](https://quickride.in/airport-taxi-kochi.php) | Pool confirmation depends on the chosen group size. Published Kochi airport taxi prices start around ₹350, with indicative examples for city-to-airport trips. | Show the difference between a proposal and agreement. City-to-airport prices do not establish a COK outbound pool fare or local supply. |
| [GoPool on Google Play](https://play.google.com/store/apps/details?hl=en_IN&id=com.cherryco.gopool.android) and [founder interview, May 2024](https://www.moneycontrol.com/technology/meet-the-startup-that-turns-airport-rides-into-cheap-ola-uber-carpools-article-12720323.html) | Airport travellers find each other, coordinate and choose a cab. The founder described the service as free and pre-revenue at that time. | The underlying idea already exists. Aim to beat an unstructured chat on minutes to agreement, baggage fit and ease of leaving. Downloads cannot prove local match rates. |
| [Syinq Quick Cabpool](https://syinq.com/cabpool) | Community members coordinate by route and time and arrange a taxi externally. | A trusted community can concentrate people at the right time. Verify whether community affiliation affects participation. |
| [QuicReach and GoPool interviews, April 2025](https://www.moneycontrol.com/news/india/b-luru-carpooling-firms-to-cash-in-amid-bike-taxi-ban-metro-bus-fare-hikes-12990807.html) | QuicReach described scheduled, managed airport rides around Bengaluru for ₹500–550. GoPool reported average savings of ₹750. | These are founder claims in another market. A managed seat price and a matching fee buy different things. |

## Does a plane with 200 passengers produce five matches?

Assume 200 independent solo travellers in one arrival wave. Pick **one stop in advance** and assume 2.5% of people want it. Five is the expected number heading there. The chance of at least five is **56.2%**. That still says nothing about whether they will use the app. The pilot also caps a group at four people, so five willing people would need multiple vehicles or a fallback.

For a thought experiment, let `p = stop share × adoption × remaining eligibility`. Remaining eligibility includes passengers who are ready in the same time window and can consider sharing. If X is binomial with 200 trials and probability p, then `P(X ≥ 2) = 1 − (1−p)^200 − 200p(1−p)^199`. For the final column, condition on one willing searcher and compute `1 − (1−p)^199`.

| Adoption among people for this stop | Remaining eligibility | Expected eligible people per wave | Wave has at least two | Searcher has at least one possible peer |
| ---: | ---: | ---: | ---: | ---: |
| 100% | 100% | 5.00 | 96.1% | 99.4% |
| 10% | 50% | 0.25 | 2.6% | 22.0% |
| 20% | 50% | 0.50 | 9.0% | 39.2% |
| 40% | 50% | 1.00 | 26.4% | 63.1% |
| 60% | 50% | 1.50 | 44.3% | 77.6% |

These are hypothetical scenarios. Actual conversion remains unmeasured. Availability does not guarantee mutual consent, capacity or boarding. Real families, flights and campus groups create correlations. With field data, replay actual party timestamps by terminal, destination, seats, bags and eligibility. Simulate 10-, 15- and 20-minute windows, then compare waiting times and completed groups. Never silently loosen a safety preference to increase matches.

## How a traveller should connect

1. **Before landing** — Let the traveller select a flight or enter details manually. Show the source and timestamp when available. A delayed flight changes an estimate, never a passenger's consent. Do not require a ticket image or PNR to search.
2. **After baggage claim** — Confirm terminal, public drop, party size, bags and preferences. Offer the staffed taxi or transit fallback immediately. Make the proposed data disclosure clear before starting.
3. **Proposal** — Show only the aggregate information needed to decide. Require all parties to agree to the same group. A changed group needs fresh consent. No phone number, email, home address, live location or full flight itinerary appears to peers.
4. **Meeting** — Use brief status updates and a temporary group reference at a staffed public landmark agreed with the airport. Never share login credentials, payment PINs or a driver's trip OTP with co-travellers. Leave and report should be available throughout.
5. **Taxi** — If permitted, the group independently chooses a licensed taxi, confirms capacity, destination, full quote and cost division before boarding, and pays the operator directly. Kootu does not hold the money. The equal-share calculator is private arithmetic on a group's own quote for identical stops. It cannot set a tariff, confirm transport or settle a payment.
6. **Outcome** — Separately ask each party if they met and boarded. Count a jointly reported boarding only when all parties confirm. Track negative and unknown outcomes separately. A shared code or an expired session cannot establish a completed journey.

## What people might pay

There is evidence for taxi spend and competing offers. We found no credible measured willingness to pay for a **Kochi matching fee**. Keep the rider price at ₹0 in the pilot. Test an institutional contract for recurring staff or event arrivals first. A partner should receive only aggregate outcomes, with small groups suppressed. For example, withhold breakdowns involving fewer than 10 parties and related totals that could reveal those counts by subtraction. Do not monetise passenger data.

**Interview protocol.** Recruit 60 unrelated adult parties across weekdays, weekends, domestic and international arrivals, including people who refuse to share. Recruit off-site unless authorised. Record broad time, intended stop, party and bag counts, planned alternative, actual all-in spend and maximum acceptable wait. Ask what changed their last transfer decision before describing Kootu. Then show one randomly assigned hypothetical scenario with the same gross taxi quote and a ₹0, ₹10 or ₹20 matching fee. State that no money will be taken. Ask whether they would still share and why. These are research prices only. A stated yes does not validate revenue. Test an actual paid offer only after the fee and payment structure are cleared.

**Partner test.** Ask five campus, hotel or event coordinators for their current pickup workload and cancellation costs. Offer a written trial scope with a real renewal price and ask who can approve it. A signed paid renewal is stronger evidence than an expression of interest. A flat fee also needs review if the underlying service connects passengers to drivers.

## Economics under explicit assumptions

Model a month with 1,000 party searches, 400 boarding parties, two parties per completed taxi and 200 jointly confirmed trips. All figures below are illustrative, pre-tax and editable. They exclude transport licensing, deposits, insurance, staffed control rooms, legal fees, salaries, commercial map contracts and acquisition costs. Obtain quotes before committing.

| Item | Assumption | Monthly amount |
| --- | --- | ---: |
| API, database and monitoring | Budget placeholder | ₹3,000 |
| Commercial flight lookup | [Aviationstack Basic](https://aviationstack.com/pricing/), US$49.99 monthly × assumed ₹85/US$, rounded | ₹4,249 |
| OTP, routes and traffic | Blended test allowance of ₹3 per search, including unsuccessful ones | ₹3,000 |
| Helpdesk handling | Five cases per 100 searches at ₹50 per case | ₹2,500 |
| **Direct cost floor** | ₹12,749 / 200 trips | **₹63.75 per trip** |
| Potential institutional revenue | Two contracts at a hypothetical ₹8,000 each | ₹16,000 |
| **Remainder before excluded costs** | ₹16,000 − ₹12,749 | **₹3,251** |

A hypothetical ₹20 per solo boarding passenger would yield only ₹8,000 for 400 passengers, leaving a ₹4,749 shortfall. Do not charge it. The Kerala policy discusses a specific charge for authorised aggregators. If only 200 parties board at unchanged search and support cost, cost per trip doubles to ₹127.49. Under the partner scenario the remaining budget is only ₹3.25 per acquired search before the excluded costs. Broad paid acquisition is hard to justify.

The [Clerk pricing page](https://clerk.com/pricing) quotes international SMS at market rates. The ₹3 variable allowance is an assumption. Obtain the actual Indian SMS price, mandatory plan cost, retry rate and fraud controls. Aviationstack lists 100 free requests for non-commercial use and 10,000 in Basic. A 15-minute interval for a single airport query would consume 2,880 requests in 30 days before pagination, lookups or retries. Cache only as licensed, deduplicate flight/date requests, cap requests, and preserve manual entry on stale or unavailable data.

## Pilot and decision rules

| Stage | Deliverable and owner | Decision |
| --- | --- | --- |
| 1. Research | Product lead gathers 60 opt-in interviews and five partner interviews. Obtain comparable current quotes on three weekdays and two weekend days, with fare inclusions and timestamp. | Select one stop and a bounded arrival window based on observed demand. If most respondents already have family pickups, move to a more concentrated cohort. |
| 2. Rehearsal | Engineering and operations run scripted party arrivals with synthetic identities. Include a flight delay, terminal mismatch, full luggage, refusal, report, poor connectivity, cancellation and a provider outage. | Every scenario must permit safe exit. Check all [legal and operational gates](LEGAL_REVIEW.md) before live recruitment. |
| 3. Authorised pilot | Staff one terminal and one destination. Observe at least 200 distinct eligible party searches over at least two weeks with weekday and weekend coverage. | Expand only after independently reviewing each threshold below. More data is needed for safety or seasonal claims. |
| 4. Commercial decision | Finance obtains real vendor quotes, includes staff and licensing costs and secures partner terms. | Expand to the next stop only if a partner will pay enough to support the service or another approved model covers full costs. |

**Proposed internal thresholds.** At least 50% of unique eligible parties see a compatible proposal within 10 minutes and at least 35% of all eligible parties confirm boarding with their full group. Median boarding-party saving should exceed ₹150 after the last leg and fees, versus a contemporaneous feasible alternative. Show outcome coverage and report unknowns. Review negative savings and results by route and time. Pause immediately for a credible serious safety issue, exposed contact details, an ineffective block or a request from airport authorities. A low incident count in 200 searches cannot establish safety.

**Counting rule.** Deduplicate repeated attempts by the same party in one arrival window. Record search, first proposal, unanimous consent, departure, report and timeout separately. Count parties and distinct shared taxis separately. Strip personal identifiers from analytical exports, suppress small cells, and have counsel approve retention. Time-to-proposal excludes no-match searches only in explicitly labelled percentiles. Include those failures in every conversion denominator.
