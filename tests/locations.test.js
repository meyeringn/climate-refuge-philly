// Data rules from data-guide.md. Run: node --test tests/locations.test.js
const test = require("node:test");
const assert = require("node:assert");
global.window = {};
require("../locations.js");
const L = window.CRF_LOCATIONS;
const FEATURES = ["stepFree", "restroom", "seating", "quiet", "airConditioning", "cleanAir", "water", "power"];
const STATUSES = ["confirmed", "reported", "unknown"];

test("there are real locations, and no demonstration records", () => {
  assert.ok(L.length >= 40, `only ${L.length} locations`);
  for (const l of L) assert.doesNotMatch(l.notes || "", /demonstration/i, l.name);
});

test("every record has the fields the app needs, inside Philadelphia", () => {
  for (const l of L) {
    for (const k of ["id", "name", "type", "address", "verified", "source"]) assert.ok(l[k], `${l.name}: missing ${k}`);
    assert.ok(l.lat > 39.86 && l.lat < 40.14 && l.lng > -75.29 && l.lng < -74.95, `${l.name}: outside Philadelphia`);
    assert.ok(!("distance" in l), `${l.name}: has a made-up distance`);
  }
  assert.equal(new Set(L.map(l => l.id)).size, L.length, "ids must be unique");
});

test("every feature uses one of the three honest statuses, never 'no'", () => {
  for (const l of L) {
    assert.deepEqual(Object.keys(l.features).sort(), [...FEATURES].sort(), l.name);
    for (const [k, v] of Object.entries(l.features)) assert.ok(STATUSES.includes(v), `${l.name}.${k} = ${v}`);
  }
});

test("nothing is 'confirmed' without an official per-site source", () => {
  for (const l of L) {
    for (const [k, v] of Object.entries(l.features)) {
      if (v !== "confirmed") continue;
      assert.equal(k, "airConditioning", `${l.name}: ${k} confirmed without a source`);
      assert.match(l.source, /Warming & Cooling Sites/, `${l.name}: AC confirmed but not on the City cooling list`);
    }
  }
});

test("every record tells people to confirm before they go", () => {
  for (const l of L) assert.match(l.notes, /311|call|hours/i, l.name);
});
