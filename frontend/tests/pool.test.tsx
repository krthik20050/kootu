import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { Pool } from "@/app/(user_app)/pool";

const mocks = vi.hoisted(() => ({ api: vi.fn(), token: vi.fn(async () => "token") }));
vi.mock("@/components/home-account", () => ({ HomeAccount: () => null }));
vi.mock("@/components/airport-map", () => ({
  destinations: ["Aluva Metro", "Vyttila Hub"], AirportMap: () => null, FlightLookup: () => null,
}));
vi.mock("next/navigation", () => ({ useRouter: () => ({ push: vi.fn() }) }));
vi.mock("@clerk/nextjs", () => ({
  useAuth: () => ({ isLoaded: true, userId: "passenger", getToken: mocks.token }),
}));
vi.mock("@/lib/api/client", () => ({ apiRequest: mocks.api, ApiError: class extends Error {} }));

it("sends the selected party and route and only displays a code after agreement", async () => {
  const user = userEvent.setup();
  const search = { terminal: "COK T3", destination: "Vyttila Hub", seats: 2, bags: 1 };
  const proposal = {
    search, status: "proposed", ticket: "test", proposal_id: "rev1", other_seats: 1, other_bags: 0, expires: 2000000000,
  };
  mocks.api.mockResolvedValueOnce({ status: "idle" }).mockResolvedValue(proposal);
  render(<Pool auth demo={false} />);
  const find = await screen.findByRole("button", { name: "Find a travel partner" });
  await waitFor(() => expect(find.hasAttribute("disabled")).toBe(false));
  await user.selectOptions(screen.getByLabelText("From"), "COK T3");
  await user.selectOptions(screen.getByLabelText("Shared drop"), "Vyttila Hub");
  await user.click(screen.getByRole("button", { name: "Increase People" }));
  await user.click(find);
  const accept = await screen.findByText("Agree to meet");
  expect(mocks.api).toHaveBeenCalledWith("/pools", "token", { method: "POST", body: {...search, request_id: expect.any(String)} });
  expect(screen.queryByText("At the meeting point")).toBeNull();
  mocks.api.mockResolvedValue({ ...proposal, status: "connected", meeting_code: "ABCDEF" });
  await user.click(accept);
  expect(await screen.findByText("ABCDEF")).toBeTruthy();
  expect(mocks.api).toHaveBeenCalledWith("/pools", "token", {
    method: "PATCH", body: { ticket: "test", action: "accept", proposal_id: "rev1" },
  });
});

it("keeps simulated matching in a separate guest queue", async () => {
  mocks.api.mockReset().mockResolvedValue({ status: "idle" });
  render(<Pool auth={false} demo practice />);
  expect(screen.getByText(/random simulated partner/)).toBeTruthy();
  await waitFor(() => expect(mocks.api).toHaveBeenCalledWith("/practice/pools", expect.any(String)));
  expect(mocks.api).not.toHaveBeenCalledWith("/pools", expect.any(String));
});
