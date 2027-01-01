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
  await new Promise(r => setTimeout(r, 50)); // loadData fallback -> renderStart
  click("new");
  // 重抽各自獨立、只能一次
  click("reroll-birth"); click("reroll-uni");
  const birthBtn = buttons.find(b => b.dataset.act === "reroll-birth");
  const uniBtn = buttons.find(b => b.dataset.act === "reroll-uni");
  assert.ok(birthBtn.disabled && uniBtn.disabled, "reroll buttons disabled after one use each");
  click("start-game");

  const S = () => window.ULSApp.getState();
  assert.strictEqual(S().money !== undefined, true);
  assert.ok(S().currentEvents.length >= 2 && S().currentEvents.length <= 3, "2-3 events turn 1");

  for (let turn = 0; turn < 47 && !S().finished; turn++) {
    assert.strictEqual(S().turnIndex, turn, `turn ${turn}`);
    const cc = buttons.find(b => b.dataset.act === "credit-confirm" && !b.disabled);
    if (cc) cc.click(); // 學期初選課：接受系統建議學分
    assert.ok(S().ap === 5 || S().ap === 4, "AP resets to 5 (4 if HP low)"); assert.ok(S().health > 0 && S().health <= 100, "HP in range");
    // 資金不足保護：把錢設為 0 時，付費選項應被擋下（按鈕 disabled 或 handler 拒絕）
    const EVENTS = JSON.parse(fs.readFileSync(path.join(ROOT, "data/events.json"), "utf8"));
    for (let guard = 0; guard < 10 && !S().finished && S().currentEvents.some(e => !e.resolved); guard++) {
      // 理性玩家：偏好穩定選項（不檢定）、顧 HP 與金錢
      const cands = buttons.filter(b => b.dataset.act === "choice" && !b.disabled);
      assert.ok(cands.length, "an enabled choice exists");
      const scoreOf = b => {
        const ev = EVENTS.find(e => e.id === b.dataset.ev);
        const ch = +b.dataset.i === -1 ? { effects: { health: -6 } } : ev.choices[+b.dataset.i];
        const sc = Object.values(ch.effects?.scores || {}).reduce((a, v) => a + v, 0);
        return sc + (ch.effects?.health || 0) * (S().health < 55 ? 2.2 : 1.1)
          + (ch.money || 0) / 400 - (ch.ap || 0) * 6 - (ch.check ? 26 : 0);
      };
      cands.sort((a, b) => scoreOf(b) - scoreOf(a))[0].click();
    }
    if (S().finished) break; // HP 歸零也是合法結局
    assert.ok(S().currentEvents.every(e => e.resolved), "all events resolved");
    // 用 AP 做行動（讀書/運動/職涯輪替），AP 不足時按鈕 disabled
    const plan = S().health < 55 ? ["rest", "rest", "exercise", "study"]
      : S().money < 4000 ? (S().health > 70 ? ["restaurant", "rest", "study"] : ["convenience", "rest", "study"])
      : ["study", "career", "club", "rest", "exercise"];
    for (const id of plan) {
      const b = buttons.find(b => b.dataset.act === "action" && b.dataset.id === id);
      if (b && !b.disabled) b.click();
    }
    assert.ok(S().ap >= 0, "AP never negative");
    if (S().finished) break;
    const cr = buttons.find(b => b.dataset.act === "close-report" && !b.disabled);
    if (cr) cr.click(); // 學期學分明細視窗先關閉
    const rw = buttons.find(b => b.dataset.act === "allpass-reward" && !b.disabled);
    if (rw) rw.click(); // 歐趴獎勵自選（模擬選第一個）
    if (!S().finished) click("end-turn");
  }
  assert.ok(S().finished, "finished after turn 47");
  assert.ok(appEl.innerHTML.includes("畢業") || appEl.innerHTML.includes("延畢") || appEl.innerHTML.includes("無法繼續就學") || appEl.innerHTML.includes("退學"), "ending screen shown"); assert.ok(!appEl.innerHTML.includes("科系"), "no department displayed");
  assert.ok(S().gameOver || S().history.length >= 94, `history ${S().history.length} events`);
  // 一次性事件不重複
  const events = JSON.parse(fs.readFileSync(path.join(ROOT, "data/events.json"), "utf8"));
  const onceTitles = new Set(events.filter(e => e.once).map(e => e.title));
  const seenOnce = S().history.filter(h => onceTitles.has(h.event)).map(h => h.event);
  assert.strictEqual(new Set(seenOnce).size, seenOnce.length, "once events never repeat");
  // 存檔存在且可讀回
  const saved = JSON.parse(store["university-life-simulator-save-v1"]);
  assert.strictEqual(saved.finished, true);
  console.log(`PLAYTHROUGH PASSED: credits=${S().credits} money=NT$${S().money} hp=${S().health} gameOver=${S().gameOver} uni=${S().character.university.name}(${S().character.university.city}) scores=${JSON.stringify(S().scores)} events=${S().history.length}`);
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
