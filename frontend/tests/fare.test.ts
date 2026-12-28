import { expect, it } from "vitest";
import { divideFare } from "@/app/(user_app)/fare";

it("preserves the exact total including leftover paise", () => {
  expect(divideFare("1000", 3)).toEqual([33334,33333,33333]);
  expect(divideFare("899.99", 4)?.reduce((sum,n)=>sum+n)).toBe(89999);
});
it("rejects invalid totals and unsupported group sizes", () => {
  for (const value of ["-1", "0", "0.01", "NaN", "1e6", "4.555"]) expect(divideFare(value, 3)).toBeNull();
  expect(divideFare("123", 5)).toBeNull();
});
