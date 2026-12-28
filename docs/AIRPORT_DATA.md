# Kochi map and arrival data

Kootu matches parties using the exact terminal and public drop selected in the booking form. A flight search never changes that selection without the passenger's confirmation. A road estimate, a flight result and the presence of a map are independent of whether a compatible rider or taxi exists.

## Configuration

| Mode | Road and flight access | Data boundary |
| --- | --- | --- |
| Guest laptop demo via python scripts/demo.py | Off by default. Shows a direct distance and links to the airport and Google Maps. | Disposable guest token. No provider keys required. |
| Guest demo with optional lookups | Start-Kootu.cmd enables these lookups. Alternatively set the PowerShell process variable `$env:KOOTU_DEMO_PROVIDERS="true"` before `python scripts/demo.py`. Restart with the variable unset to disable. | Explicitly permits provider consumption from backend/.env. 30 combined lookup attempts per rolling hour across tabs in that process. Never expose the guest service outside loopback. |
| Connected laptop pilot | Signed-in Clerk session. | Uses local limits in connected.py and server-only provider keys. |
| Deployed app | Clerk session and persistent backend request limits. | Never set guest mode or copy backend keys into the client. |

Use `GEOAPIFY_API_KEY` and `AVIATIONSTACK_API_KEY` in the backend environment. Check the providers' current terms, quotas, retention and commercial display rights before release. Each new map route selection can consume routing quota. The existing Geoapify adapter coalesces equivalent requests within a five-minute process cache. Flight retrieval is an explicit user action. Remove provider keys, passenger details and request bodies from logs, observability tools and crash reporting.

## Map behaviour

- The map uses Web Mercator with visible XYZ tiles and direct browser caching. It supports dragging, two-finger zoom, zoom buttons, fit, keyboard arrows, +/- and Home. It does not request device GPS.
- The default public [OpenStreetMap tile service](https://operations.osmfoundation.org/policies/tiles/) is for limited interactive use. Preserve the visible attribution and browser Referer. No offline packs or prefetching. Before a production rollout arrange a tile provider with capacity and a support agreement, or self-host. Set a compatible public HTTPS XYZ template in `NEXT_PUBLIC_MAP_TILE_URL` at build time with literal {z}, {x}, {y} placeholders. Add any required provider-specific attribution to the map before changing hosts. Never include a secret in that variable.
- A dotted segment and “km direct” show great-circle distance between reference points. There is no travel-time estimate in that state. If a tile fails the grid, markers, directions and a retry button remain usable.
- POST /airport/route accepts terminal and destination labels from the catalog. A solid line and approximate time require a validated [Geoapify drive route](https://apidocs.geoapify.com/docs/routing/) with a single leg. The API converts [longitude, latitude] to [latitude, longitude]. Do not treat the result as a traffic-aware ETA or a quote. The fleet's Google routing setting does not enable this overlay.
- [Google Maps directions URLs](https://developers.google.com/maps/documentation/urls/get-started) use the two reference coordinates. Google handles navigation after the passenger follows the link. Airport signage and licensed taxi staff determine where to board.
- Browser tile requests disclose the viewed area and network address to the tile provider. The route service receives two landmark coordinates. Flight searches disclose the flight identifier and airport to Aviationstack. Publish a clear privacy notice before accepting public traffic.

## Arrival behaviour

POST /airport/flight accepts the airline's flight identifier and the departure date on the ticket. The [Aviationstack](https://aviationstack.com/faq) adapter requests a current feed for COK and checks date, number and destination before returning a match. It does not offer complete historic or future coverage. The UI displays local Indian time including the day for overnight flights. Scheduled, estimated and actual times are kept separate. “Checked” refers to Kootu's lookup time, not the age of the source observation.

An absent or mismatched flight, invalid timestamp, unavailable subscription, quota limit or outage leaves the manual terminal choices and [official CIAL arrivals board](https://www.cial.aero/Flights/Arrivals) accessible. Unknown terminals and diverted, incident or cancelled flights cannot apply a terminal. CIAL lists [prepaid counters at both terminals](https://www.cial.aero/Transportation/Prepaid-Taxi). Confirm the exact public meeting point, accessibility and ride-sharing arrangements with operators before launch.

## Reference landmarks

Approximate WGS84 positions from OpenStreetMap and related public geographic records via Mapcarta. Geographic data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL where applicable. The links identify each source feature. These are station or building references, not surveyed entrances, pickup bays or guarantees of access.

| Label | Latitude | Longitude | Source feature |
| --- | ---: | ---: | --- |
| COK T1 | 10.15508 | 76.38979 | [Mapcarta](https://mapcarta.com/W254109738) |
| COK T3 | 10.15731 | 76.39591 | [Mapcarta](https://mapcarta.com/W452201953) |
| Aluva Metro | 10.1101 | 76.34952 | [Mapcarta](https://mapcarta.com/N4903755238) |
| Edappally Metro | 10.02549 | 76.30799 | [Mapcarta](https://mapcarta.com/N4903755243) |
| Vyttila Hub | 9.9688 | 76.32175 | [Mapcarta](https://mapcarta.com/N2923441825) |
| Thrissur Railway Station | 10.51602 | 76.20844 | [Mapcarta](https://mapcarta.com/W1321577656) |
| Angamaly Railway Station | 10.18357 | 76.37774 | [Mapcarta](https://mapcarta.com/W290146598) |
| Ernakulam Junction | 9.969 | 76.29095 | [Mapcarta](https://mapcarta.com/14889708) |
| Ernakulam Town | 9.99166 | 76.28636 | [Mapcarta](https://mapcarta.com/33602896) |
| Kalamassery Metro | 10.05854 | 76.32217 | [Mapcarta](https://mapcarta.com/N4903755245) |
| Fort Kochi Water Metro | 9.96834 | 76.24314 | [Mapcarta](https://mapcarta.com/39705984) |
| Kakkanad Water Metro | 9.99245 | 76.3513 | [Mapcarta](https://mapcarta.com/W1204847089) |

Update backend/app/airport_catalog.py, frontend/src/components/airport-map/points.json and this table together. Regenerate contracts with `python export_contracts.py` inside backend. The API test checks frontend and backend coordinate parity.

## Verification

Inside backend run `python -m pytest tests/test_airport.py`. Inside frontend run `npm test -- tests/airport-map.test.tsx`. Tests use synthetic responses and local stubs to exercise failed tiles, successful routes, session protection, exact catalog membership, direct-distance fallback, provider failures, quota, overnight flights, and explicit terminal selection. They do not validate live keys. Before launch test representative domestic, international and overnight arrivals against CIAL, compare each driving approach to actual road access, and verify attribution, tile coverage and fallback on a physical phone.

Thiruvananthapuram Central uses [Mapcarta / OpenStreetMap way 404121148](https://mapcarta.com/28023552) as a station landmark. Confirm the road drop with the taxi operator.
