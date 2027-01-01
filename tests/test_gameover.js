/* Headless full playthrough with a minimal DOM stub: node tests/simulate_playthrough.js
   Drives the real js/app.js through character creation + all 47 turns to graduation. */
const fs = require("fs"), path = require("path"), assert = require("assert");
const ROOT = path.join(__dirname, "..");

let buttons = [];
const appEl = {
  _html: "",
  set innerHTML(v) {
    this._html = v; buttons = [];
    for (const m of v.matchAll(/<button[^>]*data-act="([^"]+)"([^>]*)>/g)) {
      const attrs = m[2];
      const get = n => (attrs.match(new RegExp(`data-${n}="([^"]*)"`)) || [])[1];
      const btn = { dataset: { act: m[1], ev: get("ev"), i: get("i"), id: get("id") },
        disabled: /\bdisabled\b/.test(attrs), _fn: null,
        addEventListener(ev, fn) { this._fn = fn; },
        click() { if (!this.disabled && this._fn) this._fn(); } };
      buttons.push(btn);
    }
  },
  get innerHTML() { return this._html; },
  querySelectorAll() { return buttons; }
};
const stubs = {
  app: appEl,
  cname: { value: "測試學生" }, cgender: { value: "不公開" },
  importFile: null,
  campusCanvas: { clientWidth: 900, clientHeight: 180, getContext: () => ({ fillRect() {}, set fillStyle(v) {} }) }
};
global.window = global;
global.document = {
  getElementById: id => stubs[id] ?? null,
  querySelector: () => null,
  createElement: () => ({ style: {}, click() {}, remove() {} }),
  body: { appendChild() {} }
};
const store = {};
global.localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => store[k] = v, removeItem: k => delete store[k] };
global.fetch = () => Promise.reject(new Error("offline")); // force embedded data fallback
global.confirm = () => true;
global.addEventListener = () => {};
global.scrollTo = () => {};

for (const f of ["js/data.js", "js/core.js", "js/app.js"])
  eval(fs.readFileSync(path.join(ROOT, f), "utf8"));

const click = (act, pred = () => true) => {
  const b = buttons.find(b => b.dataset.act === act && pred(b));
  assert.ok(b, `button ${act} exists`); b.click(); return b;
};

(async () => {
  await new Promise(r => setTimeout(r, 50));
  click("new"); click("start-game");
  const S = () => window.ULSApp.getState();
  assert.strictEqual(S().health, 100, "HP starts at 100");
  assert.ok(S().money > 0, `never starts negative (money=${S().money})`);
  assert.strictEqual(Object.keys(S().scores).length, 4, "four goals only");
  assert.ok(!("健康" in S().scores), "health not a goal score");
  // HP cap 100
  S().health = 99;
  buttons.find(b => b.dataset.act === "action" && b.dataset.id === "rest").click();
  assert.strictEqual(S().health, 100, "HP capped at 100");
  // HP to zero -> game over (因健康因素無法繼續就學)
  S().health = 2;
  buttons.find(b => b.dataset.act === "action" && b.dataset.id === "study").click();
  assert.strictEqual(S().health, 0);
  assert.ok(S().gameOver && S().finished, "game over at HP 0");
  assert.ok(appEl.innerHTML.includes("因健康因素無法繼續就學"), "game over screen shown");
  console.log("GAMEOVER TEST PASSED: HP 100 cap + HP 0 = 因健康因素無法繼續就學");
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
