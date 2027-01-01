/* Core rule tests: node tests/test_core.js */
const assert = require("assert");
const fs = require("fs"), path = require("path");
const core = require("../js/core.js");
const data = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/events.json"), "utf8"));
const unis = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/universities.json"), "utf8"));
const locs = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/locations.json"), "utf8"));
const endings = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/endings.json"), "utf8"));

// 47 回合、大四無暑假、最後一回合大四下 6 月
const tl = core.buildTimeline();
assert.strictEqual(tl.length, 47, "timeline must be 47 turns");
assert.deepStrictEqual([tl[46].year, tl[46].month], [4, 6]);
assert.ok(!tl.some(t => t.year === 4 && t.month === "summer"), "no senior summer");
assert.strictEqual(tl.filter(t => t.month === "winter").length, 4);
assert.strictEqual(tl.filter(t => t.month === "summer").length, 3);

// D100 門檻 clamp 與成功條件
assert.strictEqual(core.diceCheck(95, "簡單", 50).threshold, 100);
assert.strictEqual(core.diceCheck(5, "特殊挑戰", 50).threshold, 0);
assert.strictEqual(core.diceCheck(50, "普通", 60).success, true);   // 門檻 60
assert.strictEqual(core.diceCheck(50, "普通", 61).success, false);
assert.strictEqual(core.diceCheck(10, "困難", 1).result, "critical");
assert.strictEqual(core.diceCheck(99, "簡單", 100).result, "fumble");

// 稱號：可重疊、單身不影響（人際只看總分）、保底稱號
assert.ok(core.computeTitles({ 學業: 650, 人際: 650, 職場力: 0, 社團: 0 }, endings).length === 2);
assert.deepStrictEqual(core.computeTitles({ 學業: 0, 人際: 0, 職場力: 0, 社團: 0 }, endings), ["自由自在的大學生"]);
assert.ok(core.computeTitles({ 學業: 450, 人際: 450, 職場力: 450, 社團: 450 }, endings).includes("全方位發展"));

// 學分（V5.0 調難）：要多讀書才拿得到，八學期全投入可達 128
assert.ok(core.semesterCredits(45, 5) >= 18, "diligent semester earns many credits");
assert.ok(core.semesterCredits(6, 20) <= 11, "play-heavy semester earns few credits");
assert.ok(core.semesterCredits(0, 25) <= 7, "neglect earns minimal credits");
assert.ok(core.semesterCredits(18, 8) > core.semesterCredits(18, 20), "more distraction = fewer credits");
assert.ok(core.semesterCredits(45, 5) * 8 >= 128 && core.semesterCredits(6, 20) * 8 < 128, "study habits decide graduation");

// 資料完整性：事件 ID 唯一、選項合法、出生地 22、大學排除科技大學
assert.strictEqual(new Set(data.map(e => e.id)).size, data.length, "event ids unique");
assert.ok(data.length >= 190, "at least 190 events in V4");
assert.ok(data.filter(e => e.cities || e.regions).length >= 25, "regional events");
assert.ok(data.some(e => (e.cities||[]).includes("臺北市")) && data.some(e => (e.cities||[]).includes("臺南市")), "Taipei & Tainan events");
assert.ok(!data.some(e => e.choices.some(c => c.effects?.scores?.["健康"] !== undefined)), "health is HP, not a score");
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/config.json"), "utf8"));
assert.strictEqual(cfg.initialMoney, 10000); assert.strictEqual(cfg.healthInitial, 100); assert.strictEqual(cfg.healthMax, 100);
data.forEach(e => { assert.ok(e.choices.length >= 1, e.id); e.choices.forEach(c => assert.ok(c.label, e.id)); });
assert.strictEqual(locs.length, 22);
assert.ok(!unis.some(u => /科技大學|技術學院|專科/.test(u.name)), "no tech universities");
assert.ok(data.filter(e => e.type === "crisis").length >= 18, "crisis events");
assert.ok(data.every(e => e.choices.every(c => !c.check || (c.failEffects?.health ?? 0) < 0)), "failed checks are punitive");
const unis65 = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/universities.json"), "utf8"));
assert.strictEqual(unis65.length, 65, "65 universities in pool");
assert.strictEqual(unis65.filter(u => u.sector === "公立").length, 32, "32 public");
assert.strictEqual(unis65.filter(u => u.sector === "私立").length, 33, "33 private");
assert.strictEqual(new Set(unis65.map(u => u.name)).size, 65, "no duplicate universities");
assert.ok(unis65.every(u => u.profile && u.statRanges), "every university has stat profile");
const byName = n => unis65.find(u => u.name === n);
for (const n of ["國立臺灣大學","國立清華大學","國立陽明交通大學","國立成功大學"])
  assert.ok(byName(n).statRanges.INT[0] >= 68, `${n} INT high`);
assert.ok(unis65.filter(u => u.profile === "一般私立").every(u => u.statRanges.INT[1] <= 55 && u.statRanges.CHA[0] >= 56), "general private: average INT, high CHA");
assert.ok(unis65.filter(u => u.profile === "體育類").every(u => u.statRanges.VIT[0] >= 70), "sports VIT high");
assert.ok(unis65.filter(u => u.profile === "宗教人文").every(u => u.statRanges.EMO[0] >= 64), "religious EMO high");
assert.ok(unis65.filter(u => u.profile === "藝術類").every(u => u.statRanges.APP[0] >= 66), "art APP high");
const checkChoices = data.flatMap(e => e.choices).filter(c => c.check);
assert.ok(checkChoices.length >= 100, "many check choices");
assert.ok(checkChoices.every(c => (c.effects?.stats?.[c.check.stat] ?? 0) >= 1), "檢定成功鍛鍊該屬性 +1/+2");
assert.ok(checkChoices.filter(c => ["困難","非常困難","特殊挑戰"].includes(c.check.difficulty))
  .every(c => c.failEffects?.stats?.[c.check.stat] === -1), "困難以上失敗該屬性 -1");
assert.ok(core.semesterCredits(0, 25) <= 10, "荒廢學期學分<=10 觸發二一");
assert.ok(core.semesterCredits(40, 0) >= 20, "極用功學期可達20學分歐趴");
const jobs = JSON.parse(fs.readFileSync(path.join(__dirname, "../data/jobs.json"), "utf8"));
const conv = jobs.find(j => j.id === "convenience"), rest = jobs.find(j => j.id === "restaurant");
assert.ok(conv.ap > rest.ap && conv.health === 0, "convenience: more AP, no HP cost");
assert.ok(rest.health < 0, "restaurant: less AP, HP cost");
assert.ok(jobs.every(j => j.health !== undefined && j.desc), "every job shows HP cost + description");
console.log(`ALL TESTS PASSED (events=${data.length}, universities=${unis.length})`);
