import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { AirportMap, FlightLookup, destinations } from "@/components/airport-map";
import { directKm, fit, pixel, visibleTiles } from "@/components/airport-map/geometry";
import points from "@/components/airport-map/points.json";

const api = vi.hoisted(() => vi.fn());
vi.mock("@/lib/api/client", () => ({ apiRequest: api }));

it("keeps both COK landmarks within the mobile and desktop map bounds", () => {
  expect(destinations.length).toBeGreaterThanOrEqual(8);
  for (const terminal of ["COK T1","COK T3"] as const) {
    for (const name of destinations) {
      const pair = [points[terminal],points[name]];
      for (const size of [{width:320,height:260},{width:980,height:850}]) {
        const view = fit(pair,size);
        for (const point of pair) {
          const {x,y} = pixel(point,view,size);
          expect(x).toBeGreaterThan(75);
          expect(x).toBeLessThan(size.width-75);
          expect(y).toBeGreaterThan(74);
          expect(y).toBeLessThan(size.height-74);
        }
        for (const tile of visibleTiles(view,size)) {
          expect(tile.left).toBeLessThanOrEqual(size.width);
          expect(tile.top).toBeLessThanOrEqual(size.height);
          expect(tile.left).toBeGreaterThanOrEqual(-256);
          expect(tile.top).toBeGreaterThanOrEqual(-256);
        }
      }
    }
  }
  expect(Number(directKm(points["COK T1"],points["Aluva Metro"]))).toBeCloseTo(6.7,0);
});

it("supplies keyless directions and no misleading ETA if routing is disabled", () => {
  vi.stubEnv("NEXT_PUBLIC_DEMO_PROVIDERS","false");
  render(<AirportMap demo token={async()=>"demo"} terminal="COK T3" destination="Vyttila Hub"/>);
  const directions = screen.getByRole("link",{name:/Directions/}) as HTMLAnchorElement;
  const url = new URL(directions.href);
  expect(url.searchParams.get("origin")).toBe(points["COK T3"].join(","));
  expect(url.searchParams.get("destination")).toBe(points["Vyttila Hub"].join(","));
  expect(screen.getByText(/km direct/)).toBeTruthy();
  expect(screen.queryByText(/ min/)).toBeNull();
});

it("shows the official board in guest mode without contacting a paid provider", () => {
  vi.stubEnv("NEXT_PUBLIC_DEMO_PROVIDERS","false");
  render(<FlightLookup demo token={async()=>"demo"} onTerminal={vi.fn()}/>);
  expect(screen.getByRole("link",{name:/COK arrivals/}).getAttribute("href"))
    .toBe("https://www.cial.aero/Flights/Arrivals");
  expect(screen.queryByRole("button",{name:"Check arrival"})).toBeNull();
});

it("only changes terminals on confirmation and discards outdated flight results",async()=>{
  const user = userEvent.setup();
  const apply = vi.fn();
  api.mockResolvedValueOnce({
    number:"6E123",status:"active", origin:"DEL",terminal:"COK T3",
    scheduled:"2026-12-29T00:02:00+05:30", checked_at:"2026-12-28T16:00:00Z",
  });
  render(<FlightLookup token={async()=>"session"} onTerminal={apply}/>);
  await user.type(screen.getByLabelText("Flight number"),"6e 123");
  fireEvent.change(screen.getByLabelText("Departure date"),{target:{value:"2026-12-28"}});
  await user.click(screen.getByRole("button",{name:"Check arrival"}));
  const useTerminal = await screen.findByRole("button",{name:"Use COK T3"});
  expect(api).toHaveBeenCalledWith("/airport/flight","session",expect.objectContaining({
    body:{number:"6E123",flight_date:"2026-12-28"},method:"POST",
  }));
  expect(apply).not.toHaveBeenCalled();
  await user.click(useTerminal);
  expect(apply).toHaveBeenCalledWith("COK T3");
  await user.clear(screen.getByLabelText("Flight number"));
  expect(screen.queryByRole("status")).toBeNull();
});

it("offers a retry and keeps directions when a street tile fails", async () => {
  class Observer {
    constructor(private notify: ResizeObserverCallback) {}
    observe() {
      this.notify([{contentRect:{width:360,height:285}} as ResizeObserverEntry],this as unknown as ResizeObserver);
    }
    disconnect() {}
  }
  vi.stubGlobal("ResizeObserver", Observer);
  const {container} = render(<AirportMap terminal="COK T1" destination="Thrissur Railway Station" />);
  const tile = container.querySelector("img");
  expect(tile).toBeTruthy();
  fireEvent.error(tile!);
  const retry = screen.getByRole("button",{name:/Street map unavailable/});
  expect(screen.getByRole("link",{name:/Directions/})).toBeTruthy();
  fireEvent.click(retry);
  const src = container.querySelector("img")?.src;
  fireEvent.click(screen.getByRole("button",{name:"Zoom in"}));
  expect(container.querySelector("img")?.src).not.toEqual(src);
  fireEvent.click(screen.getByRole("button",{name:"Fit both stops"}));
  expect(container.querySelector("img")?.src).toEqual(src);
});

it("only draws a road and ETA when a route response is available", async () => {
  api.mockResolvedValueOnce({distance_metres:14500, duration_seconds:1440, path:[points["COK T1"],points["Aluva Metro"]]});
  render(<AirportMap terminal="COK T1" destination="Aluva Metro" token={async()=>"signed"} />);
  expect(await screen.findByText(/14.5 km.*24 min/,{}, {timeout:4000})).toBeTruthy();
  expect(screen.getByRole("link",{name:/Geoapify/})).toBeTruthy();
});
