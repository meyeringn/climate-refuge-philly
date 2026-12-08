// English/Spanish parity. Run: node --test tests/i18n.test.js
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
global.window = {};
require("../config.js");
const { en, es } = window.CRF_CONFIG.i18n;

test("every English string has a Spanish version of the same type", () => {
  for (const k of Object.keys(en)) {
    assert.ok(k in es, `missing Spanish for ${k}`);
    assert.strictEqual(typeof es[k], typeof en[k], `${k}: type differs`);
  }
});

test("every data-i18n key used in index.html exists in config", () => {
  const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
  const keys = [...html.matchAll(/data-i18n(?:-placeholder)?="([A-Za-z0-9]+)"/g)].map((m) => m[1]);
  assert.ok(keys.length > 40, "expected many translated strings");
  for (const k of keys) assert.ok(k in en && k in es, `index.html uses unknown key ${k}`);
});

test("the language toggle is wired up in app.js", () => {
  const js = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");
  assert.match(js, /getElementById\("langToggle"\)\.addEventListener/);
  assert.match(js, /function applyLang\(/);
});
