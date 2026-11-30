import { test } from "node:test";
import assert from "node:assert/strict";
import { statusLabel, formatKm, etaMinutes } from "../src/format.js";

test("labels known statuses", () => {
  assert.equal(statusLabel("in_transit"), "In transit");
  assert.equal(statusLabel("bogus"), "Unknown");
});

test("formats short and long distances", () => {
  assert.equal(formatKm(6.84), "6.8 km");
  assert.equal(formatKm(22.5), "23 km");
  assert.throws(() => formatKm(-1), RangeError);
});

test("rounds ETA up to the next minute", () => {
  assert.equal(etaMinutes(14, 28), 30);
  assert.equal(etaMinutes(14.1, 28), 31);
});
