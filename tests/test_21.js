/* 二一退學與歐趴獎勵流程測試 */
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
const click = (act, pred = () => true) => { const b = buttons.find(b => b.dataset.act === act && pred(b)); assert.ok(b, `button ${act}`); b.click(); };
(async () => {
  await new Promise(r => setTimeout(r, 50));
  click("new"); click("start-game");
  const S = () => window.ULSApp.getState();
  const settle = (turnIdx, study, dist, planned = 20) => {
    S().pendingSemesterReport = null; // 先關掉上一學期明細視窗
    S().plannedCredits = planned; S().pendingCreditChoice = false;
    S().turnIndex = turnIdx; S().currentEvents.forEach(e => e.resolved = true);
    S().semester = { academicGain: 0, studyActions: 0, study, distraction: dist };
    S().health = 100; S().ap = 5; click("action", b => b.dataset.id === "rest"); click("end-turn");
  };
  settle(4, -20, 30, 12); // 大四修9-14學分被當一半以上照樣二一（無例外）
  assert.ok(appEl.innerHTML.includes("學期學分明細") && S().pendingSemesterReport, "semester report modal shows");
  click("close-report"); assert.ok(!S().pendingSemesterReport, "report modal closes");
  assert.strictEqual(S().failSemesters, 1, "planned<15 still 21");
  settle(10, 40, 0); const moneyBefore = S().money; // 大一上 1月：20學分全取得 -> 歐趴
  assert.strictEqual(S().allPassSemesters, 1, "all pass");
  assert.ok(S().pendingAllPassReward, "reward pending");
  click("allpass-reward", b => b.dataset.id === "scholarship");
  assert.ok(!S().pendingAllPassReward && S().money >= moneyBefore + 15000, "scholarship claimed");
  settle(16, -20, 30); // 大二上 1月：再二一 -> 退學
  assert.strictEqual(S().failSemesters, 2, "second 21");
  assert.ok(S().gameOver && S().finished && S().gameOverReason.includes("二一退學"), "expelled by 21");
  assert.ok(appEl.innerHTML.includes("退學"), "ending shows expulsion");
  // 殘酷細節：116學分+一次二一，大四下修24被當12 -> 累計128達門檻，但雙二一退學優先
  click("new"); click("start-game");
  S().credits = 116; S().failSemesters = 1; S().gameOver = false; S().finished = false; S().gameOverReason = "";
  S().failDetails = [{ turn: "大三下・6月", got: 8, planned: 20 }];
  settle(46, 1, 0, 24); // 大四下6月：修24取得12被當12（V5.0 學分公式）
  assert.strictEqual(S().credits, 128, "credits reach 128");
  assert.strictEqual(S().gameOver, true, "expulsion beats graduation");
  assert.ok(S().gameOverReason.includes("退學處分優先"), "reason mentions priority");
  assert.ok(appEl.innerHTML.includes("退學通知書") && appEl.innerHTML.includes("不予畢業"), "notice shows cruel detail");
  assert.ok(!appEl.innerHTML.includes("畢業快樂"), "not graduated");
  console.log("21 EXPULSION + ALL PASS TEST PASSED");
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
