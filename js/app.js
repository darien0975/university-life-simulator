/* University Life Simulator — UI + game flow (data-driven; see data/*.json) */
(function () {
  "use strict";
  const { clamp, buildTimeline, diceCheck, computeTitles, semesterCredits, earnedCredits } = window.ULSCore;
  const TIMELINE = buildTimeline();
  const STAT_LABEL = { INT: "🧠 INT 智力", CHA: "💬 CHA 社交", VIT: "💪 VIT 體能", WIL: "🔥 WIL 意志", APP: "✨ APP 魅力", LUK: "🍀 LUK 幸運", EMO: "🌈 EMO 情緒" };
  const SCORE_KEYS = ["學業", "人際", "職場力", "社團"]; // 健康改為 HP，不再是目標分
  const REGION = { "臺北市":"北部","新北市":"北部","桃園市":"北部","新竹市":"北部","新竹縣":"北部","基隆市":"北部","宜蘭縣":"東部","花蓮縣":"東部","臺東縣":"東部","臺中市":"中部","苗栗縣":"中部","彰化縣":"中部","南投縣":"中部","雲林縣":"南部","嘉義縣":"南部","嘉義市":"南部","臺南市":"南部","高雄市":"南部","屏東縣":"南部","金門縣":"離島","澎湖縣":"離島","連江縣":"離島" };
  const regionOf = city => REGION[city] || "北部";
  const SAVE_KEY = "university-life-simulator-save-v1";
  let DATA = window.ULS_DATA;
  let state = null;      // active game
  let draft = null;      // character creation draft
  let showHelp = false;
  const $app = () => document.getElementById("app");
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pick = arr => arr[Math.floor(Math.random() * arr.length)];
  const randInt = (lo, hi) => lo + Math.floor(Math.random() * (hi - lo + 1));
  const fmt$ = n => (n < 0 ? "-NT$" : "NT$") + Math.abs(Math.round(n)).toLocaleString("zh-TW");

  async function loadData() {
    // Prefer data/*.json when served over http(s); fall back to embedded copy (file://).
    try {
      const names = ["config", "locations", "universities", "personalities", "families", "jobs", "events", "endings"];
      const out = { names: DATA.names };
      for (const n of names) {
        const r = await fetch(`data/${n}.json`);
        if (!r.ok) throw new Error(n);
        out[n] = await r.json();
      }
      if (Array.isArray(out.events) && out.events.length) DATA = out;
    } catch (e) { /* embedded fallback */ }
  }

  /* ---------- character generation ---------- */
  function rollStatsFor(uni) { // 初始能力依學校類型抽取：台清交成智力高、一般私立社交高、體育體能高、宗教情緒高
    const base = {};
    Object.keys(STAT_LABEL).forEach(k => {
      const r = uni.statRanges?.[k] || DATA.config.initialStatRange;
      base[k] = randInt(r[0], r[1]);
    });
    return base;
  }
  function rollCharacter() {
    const university = pick(DATA.universities);
    return {
      name: pick(DATA.names), gender: pick(["女", "男", "不公開"]),
      birthplace: pick(DATA.locations), university,
      personality: pick(DATA.personalities),
      family: pick(DATA.families), baseStats: rollStatsFor(university),
      rerolled: { birthplace: false, university: false }
    };
  }
  function finalStats(c) {
    const s = { ...c.baseStats };
    Object.entries(c.personality.bonus || {}).forEach(([k, v]) => s[k] = clamp((s[k] ?? 50) + v, 0, 100));
    return s;
  }

  /* ---------- game state ---------- */
  function newGame(c) {
    state = {
      version: DATA.config.version, character: c, stats: finalStats(c),
      scores: Object.fromEntries(SCORE_KEYS.map(k => [k, 0])),
      rel: { "友情": 0, "愛情": 0, "家人": 0 },
      money: DATA.config.initialMoney, ap: DATA.config.apPerTurn,
      health: DATA.config.healthInitial ?? 100, gameOver: false, gameOverReason: "",
      turnIndex: 0, credits: 0, flags: {}, seen: {}, history: [], log: [],
      currentEvents: [], semester: { academicGain: 0, studyActions: 0, study: 0, distraction: 0 },
      actionCounts: {}, finished: false, failSemesters: 0, failDetails: [], allPassSemesters: 0, pendingAllPassReward: false, debt: 0, debtPenaltyApplied: false, plannedCredits: 20, draftPlannedCredits: 20, pendingCreditChoice: false
    };
    addLog(`🎓 ${c.name} 來自${c.birthplace}，進入${c.university.name}（${c.university.city}），大學生活開始！初始資金 ${fmt$(state.money)}，健康 HP ${state.health}／100。`);
    beginTurn();
  }
  function addLog(text) { state.log.unshift({ turn: TIMELINE[state.turnIndex]?.label || "", text }); state.log = state.log.slice(0, 200); }
  function save() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(state)); } catch (e) {} }
  function loadSave() { try { const s = JSON.parse(localStorage.getItem(SAVE_KEY)); if (s) { // 舊存檔遷移
      if (s.health === undefined) s.health = 100;
      if (s.scores) delete s.scores["健康"]; s.failSemesters ??= 0; s.failDetails ??= []; s.allPassSemesters ??= 0; s.pendingAllPassReward ??= false; s.plannedCredits ??= 20; s.draftPlannedCredits ??= s.plannedCredits; s.pendingCreditChoice ??= false; s.pendingSemesterReport ??= null; s.debt ??= 0; s.debtPenaltyApplied ??= false; if (s.money < 0) { s.debt += -s.money; s.money = 0; }
    } return s; } catch (e) { return null; } }

  function eligibleEvents(turn) {
    return DATA.events.filter(ev => {
      if (ev.months && !ev.months.includes(turn.month)) return false;
      if (ev.years && !ev.years.includes(turn.year)) return false;
      if (ev.requiresFlag && !state.flags[ev.requiresFlag]) return false;
      if (ev.cities && !ev.cities.includes(state.character.university.city)) return false;
      if (ev.regions && !ev.regions.includes(regionOf(state.character.university.city))) return false;
      if (ev.profiles && !ev.profiles.includes(state.character.university.profile)) return false;
      if (ev.once && state.seen[ev.id]) return false;
      const lastSeen = state.eventLastSeen?.[ev.id];
      if (lastSeen !== undefined && state.turnIndex - lastSeen < 8 && ev.type !== "fixed") return false; // 防重複：8 回合內不重演
      if (ev.minScore && Object.entries(ev.minScore).some(([k, v]) => (state.scores[k] ?? 0) < v)) return false;
      return true;
    });
  }

  /* 年級節奏：事件依年級調整出現權重（打工/玩樂/聚會四年都有） */
  const YEAR_WEIGHT = {
    adapt:      [2.4, 0.7, 0.35, 0.25],  // 生活適應：大一最多
    club_join:  [2.4, 1.8, 0.7, 0.35],   // 社團參與迎新：大一大二
    club_run:   [0.4, 1.8, 2.0, 0.4],    // 社團經營幹部辦活動：大二大三
    exam:       [1.6, 1.6, 1.4, 0.6],    // 考試：大一到大三
    project:    [0.5, 1.0, 2.0, 2.0],    // 專題分組報告：大三大四
    social:     [1.9, 1.7, 1.1, 0.9],    // 交友玩樂聚會迎新：大一大二多
    work:       [1, 1, 1, 1],            // 打工：四年都有
    career:     [0.25, 0.6, 2.0, 2.4],   // 生涯規劃：大三大四
    grad:       [0.05, 0.05, 0.4, 2.6],  // 畢業相關：大四
    family:     [1.2, 1, 1, 1.1],
    love:       [1, 1.1, 1.1, 1],
    travel:     [1.1, 1.2, 1.1, 1.2],
  };
  function eventCat(ev) {
    if (ev.cat) return ev.cat;
    const t = ev.title + ev.desc;
    if (/畢業|謝師宴|畢業照|畢業舞會/.test(t)) return "grad";
    if (/研究所|實習|求職|兵役|出國深造|生涯|履歷|面試|國考|公職/.test(t)) return "career";
    if (/專題|分組報告|畢業論文|論文/.test(t)) return "project";
    if (/期中考|期末考|考試|考卷|小考/.test(t)) return "exam";
    if (/社長|幹部|社團.*活動|成果發表|傳承|經營/.test(t)) return "club_run";
    if (/社團|迎新/.test(t)) return "club_join";
    if (/爸媽|家人|媽媽|爸爸|家裡|回家/.test(t)) return "family";
    if (/分手|伴侶|告白|暗戀|交往|情人|約會/.test(t)) return "love";
    if (/旅行|出遊|班遊|畢旅|一日遊|環島/.test(t)) return "travel";
    if (/打工|工讀|家教/.test(t)) return "work";
    if (/聚會|夜唱|派對|慶生|KTV|聚餐/.test(t)) return "social";
    if (/宿舍|室友|想家|適應|洗衣/.test(t)) return "adapt";
    return null;
  }
  function eventWeight(ev) {
    let w = ev.weight || 10;
    const year = TIMELINE[state.turnIndex].year;
    const cat = eventCat(ev);
    if (cat && YEAR_WEIGHT[cat]) w *= YEAR_WEIGHT[cat][year - 1];
    // 家人事件：大學所在地與居住地相同，家人互動更多
    if (cat === "family") w *= sameCity() ? 2.2 : 0.55; // 同城家庭問題多，異地較少
    return w;
  }
  function weightedPick(pool, exclude) {
    const cands = pool.filter(e => !exclude.has(e.id));
    if (!cands.length) return null;
    let total = cands.reduce((s, e) => s + eventWeight(e), 0), r = Math.random() * total;
    for (const e of cands) { r -= eventWeight(e); if (r <= 0) return e; }
    return cands[cands.length - 1];
  }
  function pickTurnEvents(turn) {
    const pool = eligibleEvents(turn), chosen = [], ids = new Set();
    const take = ev => { if (ev) { chosen.push(ev); ids.add(ev.id); } };
    take(weightedPick(pool.filter(e => e.type === "fixed" || e.type === "seasonal"), ids)); // 主要事件
    // 學校性質事件（依大學類型：頂大學術/體育競賽/藝術展演/一般私立社交…）與地區事件輪替
    if (Math.random() < 0.45) take(weightedPick(pool.filter(e => e.type === "profile"), ids));
    if (chosen.length < 2) take(weightedPick(pool.filter(e => e.type === "regional"), ids)
      || weightedPick(pool.filter(e => e.type === "profile"), ids)
      || weightedPick(pool.filter(e => e.type === "random"), ids));
    // 第三個事件：20% 危機事件（大一下起），否則劇情連續/特殊事件——資源永遠不夠用
    if (state.turnIndex >= 5 && Math.random() < 0.20) take(weightedPick(pool.filter(e => e.type === "crisis"), ids)); // 大一上先適應，之後危機才來
    if (chosen.length < 3) take(weightedPick(pool.filter(e => e.type === "conditional"), ids)
      || weightedPick(pool.filter(e => e.type === "crisis" || e.type === "random"), ids));
    while (chosen.length < 2) { const ev = weightedPick(pool, ids); if (!ev) break; take(ev); }
    return chosen.slice(0, 3).map(ev => ({ id: ev.id, resolved: false, result: "" }));
  }


  function sameCity() { return state.character.birthplace === state.character.university.city; }
  function monthlyAllowance() {
    const base = state.character.family.allowance;
    const cityFactor = sameCity() ? 1.35 : 0.8; // 同城：家人支援多、生活費高；異地：較少、要省或打工
    const rel = state.rel["家人"] ?? 0;
    const relFactor = clamp(0.85 + Math.min(rel, 200) / 200 * 0.45, 0.7, 1.3); // 家人關係越好，生活費越多
    return Math.round(base * cityFactor * relFactor / 100) * 100;
  }

  /* 固定自動扣款：金錢最低 0，扣不夠的部分累積成負債（收入不抵銷負債） */
  function autoPay(amount, label) {
    const pay = Math.min(state.money, amount), short = amount - pay;
    state.money -= pay;
    if (short > 0) { state.debt = (state.debt ?? 0) + short;
      addLog(`💸 ${label} ${fmt$(amount)}：餘額不足，扣到 NT$0，不足的 ${fmt$(short)} 記為負債（累計負債 ${fmt$(state.debt)}）。負債不會被之後的收入抵銷，畢業結算時依負債扣人際分。`); }
    return short;
  }
  function beginTurn() {
    const turn = TIMELINE[state.turnIndex], cfg = DATA.config;
    state.ap = cfg.apPerTurn - (state.health <= (cfg.lowHealthThreshold ?? 30) ? 1 : 0); // HP 過低 AP -1
    if (turn.month === 9 || turn.month === 2) { state.semester = { academicGain: 0, studyActions: 0, study: 0, distraction: 0 };
      state.pendingCreditChoice = true; state.draftPlannedCredits = suggestedCredits(); }
    const factor = turn.kind === "winter" ? cfg.holidayFactor.winter : turn.kind === "summer" ? cfg.holidayFactor.summer : 1;
    if ((turn.month === 9 || turn.month === 2) && state.turnIndex > 0) { // 每學期學雜費與住宿
      addLog(`🏫 新學期學雜費與住宿 -${fmt$(cfg.semesterFee ?? 15000)}。`);
      autoPay(cfg.semesterFee ?? 15000, "學雜費與住宿");
    } else if (state.turnIndex === 0) {
      addLog(`🏫 第一學期學雜費與住宿已由家人繳清，初始資金固定 ${fmt$(cfg.initialMoney)}，從這裡開始自己管理。`);
    }
    const income = Math.round(monthlyAllowance() * factor);
    const expense = Math.round(cfg.livingExpense * factor);
    state.money += income; autoPay(expense, "基本生活支出");
    if (state.flags.partner) { state.rel["愛情"] = (state.rel["愛情"] ?? 0) + 3;
      addLog(`💗 交往中：本月約會花費 -NT$800，愛情紀錄 +3。`); autoPay(800, "約會花費"); }
    addLog(`📅 ${turn.label}：家庭生活費 +${fmt$(income)}（${sameCity() ? "與家人同城，支援較多" : "異地就學，生活費較少"}・家人關係 ${state.rel["家人"]}），基本生活支出 -${fmt$(expense)}，餘額 ${fmt$(state.money)}。AP ${state.ap}，健康 HP ${state.health}／100${state.health <= (DATA.config.lowHealthThreshold ?? 40) ? "（⚠️ HP 過低，AP -1、檢定 -10）" : ""}。`);
    if ((state.debt ?? 0) > 0) addLog(`💸 目前累計負債 ${fmt$(state.debt)}（不斷借錢，畢業結算會扣人際分）。`);
    if (checkGameOver()) return;
    state.currentEvents = pickTurnEvents(turn);
    save(); renderGame();
  }

  function applyEffects(effects, scaleNote) {
    const changes = [];
    if (!effects) return changes;
    Object.entries(effects.scores || {}).forEach(([k, v]) => {
      const cur = state.scores[k] ?? 0;
      const applied = v > 0 ? Math.max(1, Math.round(v * (1 - cur / 800))) : v; // 遞減，避免單項刷滿
      state.scores[k] = clamp(cur + applied, 0, DATA.config.scoreMax);
      state.semester.study ??= 0; state.semester.distraction ??= 0;
      if (k === "學業") { if (applied > 0) { state.semester.academicGain += applied; state.semester.study += applied / 4; }
        else state.semester.study += applied / 6; } // 學業扣分（翹課/被當）重傷本學期學分
      else if (applied > 0) state.semester.distraction += applied / 60; // 社團/人際/職場投入會排擠讀書時間
      changes.push(`${k} ${applied >= 0 ? "+" : ""}${applied}`);
    });
    Object.entries(effects.rel || {}).forEach(([k, v]) => { state.rel[k] = (state.rel[k] ?? 0) + v; changes.push(`${k}紀錄 +${v}`); });
    Object.entries(effects.stats || {}).forEach(([k, v]) => {
      state.stats[k] = clamp((state.stats[k] ?? 50) + v, 0, 100); changes.push(`${STAT_LABEL[k] || k} ${v >= 0 ? "+" : ""}${v}`);
    });
    if (effects.health) { const before = state.health;
      state.health = clamp(state.health + effects.health, 0, DATA.config.healthMax ?? 100);
      changes.push(`❤️ HP ${state.health - before >= 0 ? "+" : ""}${state.health - before}（剩 ${state.health}）`); }
    if (effects.money) { state.money = Math.max(0, state.money + effects.money); changes.push(fmt$(effects.money)); }
    return changes;
  }

  function checkGameOver() {
    if (state.health > 0 || state.gameOver) return false;
    state.health = 0; state.gameOver = true; state.finished = true;
    state.gameOverReason = `健康 HP 歸零，在${TIMELINE[state.turnIndex].label}因健康因素無法繼續就學`;
    addLog(`💀 ${state.gameOverReason}，遊戲結束。`);
    save(); renderEnding(); return true;
  }

  const CHECK_STORY = {
    INT: { win: ["你思路清晰、抓到關鍵，順利把事情處理好，連自己都覺得腦袋變靈光了。",
                  "你冷靜分析、找到正確做法，事情迎刃而解，這次經驗讓你更會思考。",
                  "你靠理解力一步步拆解問題，最後漂亮收尾，知識真的變成了自己的。"],
           lose: ["你一時想不通、越想越卡，最後只能硬著頭皮收尾，挫折感讓你信心受損。",
                  "關鍵觀念沒搞懂，事情做到一半就卡住，只能付出代價補救。",
                  "你高估了自己的理解，結果出錯連連，這次教訓很痛。"] },
    CHA: { win: ["你應對得體、話說得漂亮，大家對你的印象大加分，社交手腕又進步了。",
                  "你主動開口、氣氛帶得剛剛好，事情在笑聲中順利解決。",
                  "你察言觀色、拿捏分寸，成功把場面穩住，還交到新朋友。"],
           lose: ["你一時詞窮、氣氛變得尷尬，事情沒談成，還留下了不太好的印象。",
                  "話說得太直或太含糊，對方誤會了你的意思，場面一度僵住。",
                  "你沒抓到對方的點，越聊越冷，最後只能草草收場。"] },
    VIT: { win: ["你體力充沛、咬牙撐完全程，身體也因此變得更強健。",
                  "你靠著好體能把事情扛下來，雖然累，但成就感滿滿。",
                  "你節奏掌握得好，沒有硬拚到受傷，順利完成挑戰。"],
           lose: ["你體力不支、做到一半就快撐不住，只能付出健康代價收尾。",
                  "你高估了自己的體能，結果累到頭暈，事情也沒做好。",
                  "身體先投降了，你只能停下來休息，進度被迫落後。"] },
    WIL: { win: ["你咬緊牙關、沒有半途而廢，靠意志力把事情完成，內心也更堅定了。",
                  "你頂住壓力與誘惑，照計畫一步步走完，這份堅持連自己都佩服。",
                  "就算過程很煎熬，你還是撐到最後，意志力明顯變強。"],
           lose: ["你中途想放棄、專注力潰散，事情只做了一半，信心也受了傷。",
                  "壓力太大，你選擇逃避，結果問題越拖越大。",
                  "你沒能堅持下去，半途而廢的感覺讓你很懊惱。"] },
    APP: { win: ["你魅力全開、表現亮眼，成為全場焦點，自信心也跟著提升。",
                  "你打扮與談吐都恰到好處，給人留下深刻的好印象。",
                  "你自然散發的吸引力幫了大忙，事情順利得超乎預期。"],
           lose: ["你今天狀態不佳、表現失常，沒能給人留下好印象。",
                  "你太緊張，魅力完全沒發揮出來，場面有點冷。",
                  "造型或表現出了小狀況，你只能尷尬地收尾。"] },
    LUK: { win: ["運氣站在你這邊，事情出乎意料地順利，簡直是天助我也。",
                  "你賭對了！關鍵時刻好運降臨，省下不少力氣。",
                  "冥冥之中自有安排，你剛好碰上最好的時機。"],
           lose: ["運氣不站在你這邊，偏偏在關鍵時刻出狀況，只能認賠。",
                  "你賭錯了，事情往最壞的方向發展，代價比預期還大。",
                  "就差那麼一點，好運擦身而過，你只能苦笑。"] },
    EMO: { win: ["你穩住情緒、冷靜應對，把危機化為轉機，心也變得更安定。",
                  "你先照顧好自己的感受，再一步步處理事情，結果比預期好。",
                  "你沒有被情緒牽著走，沉著的態度讓事情順利落幕。"],
           lose: ["情緒一時失控，你說了或做了讓自己後悔的事，事後更難受。",
                  "你被焦慮淹沒，沒辦法好好處理事情，只能付出代價。",
                  "心情低落影響了判斷，事情越處理越糟。"] },
  };
  function checkStory(ev, ch, success) {
    const pool = CHECK_STORY[ch.check.stat]?.[success ? "win" : "lose"] || [];
    if (!pool.length) return "";
    let h = 0; for (const c of ev.id + ch.label) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    return pool[h % pool.length];
  }
  function resolveChoice(evId, choiceIdx) {
    const slot = state.currentEvents.find(e => e.id === evId);
    const ev = DATA.events.find(e => e.id === evId);
    if (!slot || slot.resolved || !ev) return;
    const ch = choiceIdx === -1
      ? { label: "硬撐過去（資金/AP 不足的保底選項）", money: 0, ap: 0, effects: { health: -6 } }
      : ev.choices[choiceIdx];
    if ((ch.money || 0) < 0 && state.money < -ch.money) return toast("資金不足，無法選擇這個選項。");
    if ((ch.ap || 0) > state.ap) return toast("行動點 AP 不足，無法選擇這個選項。");
    state.money += ch.money || 0; state.ap -= ch.ap || 0;
    let result = "", effects = ch.effects, checkSuccess = null;
    if (ch.check) {
      const hpPenalty = state.health <= (DATA.config.lowHealthThreshold ?? 30) ? (DATA.config.lowHealthCheckPenalty ?? -10) : 0;
      const d = diceCheck((state.stats[ch.check.stat] ?? 50) + hpPenalty, ch.check.difficulty);
      checkSuccess = d.success;
      const label = { critical: "🌟 大成功", success: "✅ 檢定成功", fail: "❌ 檢定失敗", fumble: "💥 大失敗" }[d.result];
      const statName = STAT_LABEL[ch.check.stat] || ch.check.stat;
      const cmp = d.roll === 1 ? "擲出 1，必定大成功" : d.roll === 100 ? "擲出 100，必定大失敗"
        : `${d.roll} ${d.success ? "≤" : ">"} 門檻 ${d.threshold}，所以${d.success ? "成功" : "失敗"}`;
      result = `🎲 檢定：擲出 ${d.roll}（門檻 ${d.threshold}＝${statName} ${state.stats[ch.check.stat]}${hpPenalty ? `，HP 過低 ${hpPenalty}` : ""}，難度「${ch.check.difficulty}」${d.modifier >= 0 ? "+" : ""}${d.modifier}）→ ${cmp} → ${label}。${checkStory(ev, ch, d.success)}`;
      if (!d.success) effects = ch.failEffects ?? {};
      if (d.result === "critical") {
        effects = JSON.parse(JSON.stringify(effects || {}));
        if (effects.scores) Object.keys(effects.scores).forEach(k => effects.scores[k] += 10);
        effects.stats = effects.stats || {}; effects.stats[ch.check.stat] = (effects.stats[ch.check.stat] || 0) + 1;
        result += "大成功額外獎勵：目標分再加、該屬性再 +1。";
      }
      if (d.result === "fumble") {
        effects = JSON.parse(JSON.stringify(effects || {}));
        effects.health = (effects.health || 0) - 12;
        effects.stats = effects.stats || {}; effects.stats[ch.check.stat] = (effects.stats[ch.check.stat] || 0) - 2;
        result += "大失敗額外代價：HP -12、該屬性 -2。";
      }
    }
    const changes = applyEffects(effects);
    if (ch.money) changes.unshift(fmt$(ch.money));
    if (ch.flag) state.flags[ch.flag] = true;
    // 交往狀態：告白成功/約會/紀念日等進入交往；分手結束交往
    if (ev.id === "cat_love_confess" && checkSuccess) { state.flags.partner = true; addLog("💗 告白成功，你們開始交往了！之後會有情侶事件與每月約會花費。"); }
    if (["cat_love_date","cat_love_anniversary","cat_love_longdistance","cat_love_fight"].includes(ev.id)) state.flags.partner = true;
    if (ev.id === "cat_love_breakup" || ev.id === "crisis_breakup") { if (state.flags.partner) addLog("💔 分手了，情侶事件與每月約會花費結束。"); state.flags.partner = false; }
    slot.resolved = true;
    slot.result = [result, changes.length ? "變化：" + changes.join("、") : ""].filter(Boolean).join(" ");
    state.seen[ev.id] = (state.seen[ev.id] || 0) + 1;
    (state.eventLastSeen ??= {})[ev.id] = state.turnIndex;
    state.history.push({ turn: TIMELINE[state.turnIndex].label, event: ev.title, choice: ch.label });
    addLog(`${ev.icon}【${ev.title}】選擇「${ch.label}」。${slot.result}`);
    if (checkGameOver()) return;
    save(); renderGame();
  }

  const ACTIONS = [
    { id: "study", icon: "📚", name: "自主讀書", ap: 1, desc: "學業↑ HP-3", effects: { scores: { "學業": 11 }, health: -3 }, stat: "INT" },
    { id: "club", icon: "🎸", name: "社團活動", ap: 1, desc: "社團↑ HP-4", effects: { scores: { "社團": 11, "人際": 4 }, rel: { "友情": 4 }, health: -4 }, stat: "CHA" },
    { id: "friends", icon: "🍻", name: "朋友聚會", ap: 1, money: -700, desc: "人際↑・-NT$700・HP-4", effects: { scores: { "人際": 11 }, rel: { "友情": 11 }, health: -4 }, stat: "CHA" },
    { id: "exercise", icon: "🏃", name: "運動", ap: 1, desc: "❤️ HP+7・人際+5・練體能（每2次 VIT+1）", effects: { health: 7, scores: { "人際": 5 }, rel: { "友情": 5 } }, stat: "VIT", statEvery: 2 },
    { id: "rest", icon: "😴", name: "休息放鬆", ap: 1, desc: "❤️ HP+11・純回復（回 HP 最多）", effects: { health: 11 }, stat: "EMO" },
    { id: "family", icon: "📞", name: "聯絡家人", ap: 1, desc: "人際↑ 家人紀錄↑ HP+1", effects: { scores: { "人際": 8 }, rel: { "家人": 13 }, health: 1 }, stat: "EMO" },
    { id: "career", icon: "💼", name: "職涯準備", ap: 1, desc: "職場力↑ HP-3", effects: { scores: { "職場力": 11 }, health: -3 }, stat: "WIL" },
  ];
  function doAction(id) {
    const job = DATA.jobs.find(j => j.id === id);
    const act = ACTIONS.find(a => a.id === id);
    const item = job || act; if (!item) return;
    if (item.ap > state.ap) return toast("行動點 AP 不足。");
    if (job?.require && Object.entries(job.require).some(([k, v]) => state.stats[k] < v))
      return toast(`條件不足：需要 ${Object.entries(job.require).map(([k, v]) => `${k} ≥ ${v}`).join("、")}。`);
    if (act?.money && state.money < -act.money) return toast("資金不足。");
    state.ap -= item.ap;
    let changes = [];
    if (job) {
      state.semester.distraction = (state.semester.distraction ?? 0) + job.ap * 1.0; // 打工占用讀書時間
      state.money += job.income;
      changes = applyEffects({ scores: { "職場力": job.score }, stats: job.stat || {}, health: job.health ?? -(job.ap * 3) }); // 每種打工的健康消耗不同（超商 0、餐飲 -12）
      changes.unshift("收入 +" + fmt$(job.income));
      addLog(`🧾 打工「${job.name}」（-${job.ap} AP）：${changes.join("、")}。`);
    } else {
      if (act.money) state.money += act.money;
      changes = applyEffects(act.effects);
      state.actionCounts[act.id] = (state.actionCounts[act.id] || 0) + 1;
      if (act.id === "study") { state.semester.studyActions++; state.semester.study = (state.semester.study ?? 0) + 5; }
      else if (act.id === "club" || act.id === "friends") state.semester.distraction = (state.semester.distraction ?? 0) + 1.2;
      else if (act.id === "career") state.semester.distraction = (state.semester.distraction ?? 0) + 1.0;
      // 休息/運動/聯絡家人不算分心，不扣學分
      if (state.actionCounts[act.id] % (act.statEvery || 4) === 0) { // 同類行動累積次數，相關能力 +1（運動每2次）
        state.stats[act.stat] = clamp(state.stats[act.stat] + 1, 0, 100);
        changes.push(`${STAT_LABEL[act.stat]} +1`);
      }
      addLog(`${act.icon} 行動「${act.name}」（-${act.ap} AP）：${changes.join("、")}。`);
    }
    if (checkGameOver()) return;
    save(); renderGame();
  }

  function endTurn() {
    if (state.pendingSemesterReport) return toast("先看完學期學分明細，關閉視窗再繼續！");
    if (state.pendingCreditChoice) return toast("先決定這學期要修幾學分！");
    if (state.pendingAllPassReward) return toast("先選擇你的歐趴獎勵，再繼續！");
    if (state.currentEvents.some(e => !e.resolved)) return toast("請先完成本回合所有事件選擇。");
    const turn = TIMELINE[state.turnIndex];
    const hpDelta = turn.kind === "month" ? -(DATA.config.healthDecayPerTurn ?? 6) : 4;
    state.health = clamp(state.health + hpDelta, 0, DATA.config.healthMax ?? 100);
    addLog(hpDelta < 0 ? `🩺 本月生活耗損 HP ${hpDelta}，剩 ${state.health}／100。` : `🌿 假期休養 HP +${hpDelta}，剩 ${state.health}／100。`);
    if (checkGameOver()) return;
    if (turn.month === 1 || turn.month === 6) {
      const study = Math.round(state.semester.study ?? 0), dist = Math.round(state.semester.distraction ?? 0);
      const planned = state.plannedCredits ?? 20;
      const got = earnedCredits(state.semester.study ?? 0, state.semester.distraction ?? 0, planned);
      state.credits += got;
      const ratio = planned ? got / planned : 0;
      const verdict = ratio >= 0.9 ? "用功讀書的回報！" : ratio >= 0.75 ? "穩扎穩打。" : ratio >= 0.6 ? "有些科目被當了，要小心。" : "玩太兇了，多科被當，學分嚴重不足！";
      addLog(`🎓 學期結算：本學期修習 ${planned} 學分，讀書投入 ${study}、分心指數 ${dist}（社團/打工/玩樂），取得 ${got} 學分（被當 ${planned - got} 學分），累計 ${state.credits}／${DATA.config.graduationCredits}。${verdict}`);
      state.pendingSemesterReport = { label: turn.label, planned, got, failed: planned - got, study, dist,
        total: state.credits, need: DATA.config.graduationCredits, verdict,
        status: got >= planned ? "allpass" : got * 2 <= planned ? "fail21" : "normal",
        failSemesters: state.failSemesters ?? 0, allPassSemesters: state.allPassSemesters ?? 0 };
      if (got >= planned) { // 歐趴：學分全取得
        state.allPassSemesters = (state.allPassSemesters ?? 0) + 1;
        state.pendingAllPassReward = true;
        addLog(`🏆 歐趴（All Pass）！本學期 ${planned} 學分全取得（第 ${state.allPassSemesters} 次），可以自選一份優厚獎勵！`);
        if (state.pendingSemesterReport) state.pendingSemesterReport.allPassSemesters = state.allPassSemesters;
        toast("🏆 歐趴！學分全取得，請自選獎勵！");
      } else if (got * 2 <= planned) { // 二一：被當達二分之一（大四修9-14學分同樣適用，無例外）
        state.failSemesters = (state.failSemesters ?? 0) + 1;
        (state.failDetails ??= []).push({ turn: turn.label, got, planned });
        if (state.pendingSemesterReport) state.pendingSemesterReport.failSemesters = state.failSemesters;
        if (state.failSemesters >= 2) {
          // 殘酷細節：退學優先於畢業。即使本學期取得學分後累計已達128畢業門檻，
          // 只要同時觸發雙二一，仍依學則退學、不予畢業。
          state.gameOver = true; state.finished = true;
          state.gameOverReason = `二一退學：累積 ${state.failSemesters} 學期被當學分達二分之一（本學期只取得 ${got}／${planned} 學分），依學則應令退學${state.credits >= DATA.config.graduationCredits ? `。雖然累計 ${state.credits} 學分已達畢業門檻，但退學處分優先，不予畢業` : ""}`;
          addLog(`💀 ${state.gameOverReason}，遊戲結束。`);
          save(); renderEnding(); return;
        }
        addLog(`⚠️ 二一警告！本學期被當 ${planned - got} 學分、達修習學分二分之一（累積第 ${state.failSemesters} 學期）。再有一學期二一，將依學則退學！`);
        toast(`⚠️ 二一警告（累積 ${state.failSemesters}/2 學期）！再一次就退學！`);
      } else {
        toast(`學期結算：+${got} 學分（累計 ${state.credits}/${DATA.config.graduationCredits}）${got / planned <= 0.6 ? " ⚠️ 學分不足！" : ""}`);
      }
    }
    if (state.turnIndex >= TIMELINE.length - 1) { state.finished = true; save(); renderEnding(); return; }
    state.turnIndex++; beginTurn();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  /* ---------- rendering ---------- */
  function toast(msg) {
    document.querySelector(".toast")?.remove();
    const t = document.createElement("div"); t.className = "toast"; t.textContent = msg;
    document.body.appendChild(t); setTimeout(() => t.remove(), 3200);
  }
  function bars(obj, max, labels) {
    return Object.entries(obj).map(([k, v]) => `
      <div class="statrow" data-k="${esc(k)}"><span>${esc(labels?.[k] || k)}</span>
      <span class="bar"><i style="width:${clamp(v / max * 100, 0, 100)}%"></i></span><b>${v}</b></div>`).join("");
  }

  function rulesHtml() {
    return `<div style="text-align:left" class="small">
      <h3>📖 遊戲規則（先看懂再玩，檢定其實很簡單）</h3>
      <p><b>🎯 目標</b>：走完大學四年共 47 回合（大一上 9 月到大四下 6 月），累計 <b>128 學分</b>畢業，並把四大目標分（學業／社團／職場力／人際，各 0～1000）盡量養高，結局依表現給稱號。沒有標準答案，怎麼分配時間由你決定。</p>
      <p><b>🗓️ 每回合流程</b>：① 結算家庭生活費與基本支出（每月 NT$5,500，每學期學雜費住宿 NT$15,000）→ ② 處理 2～3 個事件（固定／地區／劇情／危機／季節）→ ③ 用 <b>5 AP（行動點）</b>安排自主行動或打工 → ④ 按「結束本月」。每月自然耗損 HP 2，寒暑假回復 HP 4。</p>
      <p><b>❤️ 健康 HP</b>：初始與上限 100。事件、打工、熬夜會扣，休息／運動會回。<b>HP 歸零即因健康因素無法繼續就學，遊戲結束</b>。HP ≤ 30 時 AP -1、所有檢定門檻 -10（身體差，什麼都做不好）。</p>
      <p><b>🏠 同城 vs 異地</b>：大學與居住地相同，生活費較高（基礎 ×1.35），但家人事件（家庭問題、吵架、探望）也比較多；異地就學生活費較低（×0.8），家庭問題較少，但可能要比較省或打工。<b>家人關係（家人紀錄）會影響生活費</b>：關係越好，爸媽給得越多（最高約 +30%）；關係差則會縮水。聯絡家人、回家、好好溝通都能維持關係。</p>
      <p><b>💗 交往</b>：告白成功或進入交往後，會出現情侶專屬事件（生日驚喜、情侶旅行、見爸媽…），有額外花費，但能累積愛情紀錄；交往中每月另有約會花費 NT$800。分手後情侶事件與花費結束。戀愛非必修，單身不扣分。</p>
      <p><b>💸 負債（借錢的代價）</b>：金錢最低是 0，不會變負數；錢不夠時，要花錢的事件選項和行動不能點。但學雜費、生活費等<b>固定自動扣款</b>如果餘額不足，會先扣到 0，不夠的部分記成<b>負債</b>並顯示標籤。之後賺到的錢直接進餘額、<b>不抵銷負債</b>，負債只會不斷累積。遊戲結束時依負債扣<b>人際分</b>（每欠 NT$1,000 扣 3 分，上限扣 300）——不斷向家人、朋友、同學借錢，關係自然會不好。</p>
      <p><b>💰 金錢</b>：初始固定 NT$10,000，開局不負債；但生活費、學費、事件開銷會一直吃錢，負債每月再扣 HP，所以要打工或省著花。</p>
      <p><b>🧠 七項能力（個人屬性）</b>：INT 智力、CHA 社交、VIT 體能、WIL 意志、APP 魅力、LUK 幸運、EMO 情緒，各 0～100。初始值依學校類型抽取（台清交成智力高、一般私立社交高、體育類體能高、宗教人文情緒高、藝術類魅力高）。能力不是固定不變：<b>檢定成功會鍛鍊該屬性</b>（一般 +1、困難以上 +2），困難以上檢定失敗挫折使該屬性 -1；自主行動累積次數也會讓相關能力 +1。</p>
      <h3>🎲 檢定怎麼進行（最重要，看這裡）</h3>
      <p>有些事件選項標示「🎲 某能力檢定」，代表這個選擇<b>有風險、要靠你的能力賭一把</b>；沒標檢定的選項是穩定選項，結果固定、不會失敗，但收益通常較小。</p>
      <p><b>檢定公式</b>：系統擲一顆 1～100 的骰子（D100），並算出你的<b>門檻</b>：<br>
      <b>門檻 ＝ 該能力值 ＋ 難度修正</b>（HP ≤ 40 時再 -10）<br>
      <b>擲出的數字 ≤ 門檻 → 成功；&gt; 門檻 → 失敗。</b>門檻就是你的成功率（門檻 82 ＝ 約 82% 成功）。選項按鈕上會直接顯示你的門檻與成功率，不用自己算。</p>
      <p><b>難度修正表</b>：簡單 +20／普通 +10／困難 +0／非常困難 -10／特殊挑戰 -20。難度越高，門檻越低、越難成功，但成功獎勵通常越好。</p>
      <p><b>舉例</b>：你的 INT 智力是 72，選了「普通」難度的智力檢定 → 門檻 ＝ 72 ＋ 10 ＝ <b>82</b>。系統擲出 37，37 ≤ 82 → <b>成功</b>，拿到獎勵（目標分／金錢／HP，並鍛鍊智力 +1）。若擲出 95，95 &gt; 82 → <b>失敗</b>，改吃懲罰（扣目標分、扣 HP，困難以上還會讓該屬性 -1）。</p>
      <p><b>🌟 大成功／💥 大失敗</b>：擲出 <b>1</b> 必定大成功（額外加目標分、該屬性再 +1）；擲出 <b>100</b> 必定大失敗（額外 HP -18、該屬性 -2）。不管能力多高都可能發生，這就是人生。</p>
      <p><b>⚖️ 穩定 vs 賭博</b>：檢定失敗是懲罰性的（扣分＋扣 HP），不是「少拿一點」而已。所以能力低、成功率不到一半時，選穩定選項往往比較划算；能力高、成功率八成以上時，檢定選項的獎勵才值得賭。每次檢定結果都會寫清楚擲出多少、門檻多少、為什麼成功或失敗、發生了什麼事、獎懲是什麼。</p>
      <p><b>📖 學分連動</b>：每學期學分看你這學期怎麼過——讀書、準備考試、選學業選項提高「讀書投入」；社團、打工、玩樂、翹課被當累積「分心指數」扣學分。用功一學期 18～20 學分，整學期玩樂可能只剩 6～11 學分。休息、運動、聯絡家人不算分心。主畫面即時顯示預估學分，學分不足 128 會延畢（遊戲直接結束、不跑第五年，但學業分大扣）。</p>
      <p><b>📝 每學期自選修習學分</b>：學期初由你決定這學期修幾學分，範圍 <b>15～25 學分</b>（大四放寬 <b>9～25</b>），比照大部分大學規則。前面被當太多，後面就得修更多補回來；前面修得順，後面就能輕鬆修少一點。修越多課業負擔越重、越難全過；修越少越輕鬆好過、容易歐趴。系統會依你還差多少學分、剩幾學期給建議值；<b>大四下若選的學分即使全過也達不到畢業門檻 128，會跳警示提醒你這樣確定延畢</b>（例如累計 110 學分，至少要修 18 學分；修 25 全過變 135 一樣畢業，只是要小心二一）。</p>
      <p><b>⚠️ 二一退學（第二個失敗條件）</b>：若一學期被當學分達修習學分的二分之一（取得 ≤ 修習的一半），記一次「二一」；<b>累積兩學期二一，依學則應令退學，遊戲直接失敗</b>（跟 HP 歸零一樣），還會收到學校寄來的退學通知書。<b>注意：大四放寬下限修 9～14 學分也一樣適用</b>——比照大部分大學學則，修習學分未滿 15，被當達一半仍記二一，沒有例外。修得少不代表安全，被當一半就是一半。第一次二一會跳警告，主畫面也會顯示二一紀錄。<b>殘酷細節：退學優先於畢業</b>——例如大四下已累計 116 學分、已有一次二一，這學期修 24 學分被當 12 學分，取得的 12 學分加上去剛好 128 達畢業門檻，但同時觸發雙二一，仍依學則退學、不予畢業。就是這麼殘酷。</p>
      <p><b>🏆 歐趴獎勵（All Pass）</b>：一學期修習學分<b>全取得</b>，可自選一份優厚獎勵：書卷獎獎學金（NT$15,000＋學業+30）、學術突破（學業+70、智力+3、意志+2）、好好慶祝休息（HP 回滿、情緒+3、人際+40）。選了才能繼續下一回合。</p>
      <p><b>🏁 結局</b>：大四下 6 月直接結算，依學分、四大目標與經歷給稱號與畢業報告。戀愛不是必修，單身不扣人際分。進度自動存在瀏覽器，也可匯出／匯入存檔。</p>
    </div>`;
  }
  function renderStart() {
    const saved = loadSave();
    $app().innerHTML = `
    <section class="card" style="text-align:center">
      <h2>你的大學四年，由你決定</h2>
      <p class="muted">隨機出生地與大學（依所在地出現地區特色事件）、七項能力、四大目標、47 回合事件與 D100 檢定。<br>學業、人際、職場力、社團——同時顧好你的 ❤️ 健康 HP，歸零就因健康因素無法繼續就學！</p>
      <button class="btn big" data-act="new">🎓 新遊戲</button>
      ${saved && !saved.finished ? `<button class="btn big secondary" data-act="continue">▶ 繼續遊戲（${esc(TIMELINE[saved.turnIndex]?.label || "")}）</button>` : ""}
      ${saved?.finished ? `<button class="btn big secondary" data-act="continue">🎓 查看畢業報告</button>` : ""}
      <br><button class="btn secondary" data-act="help">${showHelp ? "收起說明" : "遊戲說明"}</button>
      <label class="btn secondary" style="display:inline-block">匯入存檔<input type="file" id="importFile" accept=".json" hidden></label>
      ${showHelp ? rulesHtml() : ""}
    </section>`;
    bind();
  }
  function renderCreate() {
    const c = draft, s = finalStats(c);
    $app().innerHTML = `
    <section class="card"><h2>🎲 角色生成</h2>
      <div class="grid grid2">
        <div><label>姓名（可修改）</label><input type="text" id="cname" value="${esc(c.name)}" maxlength="12">
          <label>性別</label><select id="cgender">${["女", "男", "不公開"].map(g => `<option ${g === c.gender ? "selected" : ""}>${g}</option>`).join("")}</select>
          <div class="kv" style="margin-top:12px">
            <span class="muted">出生地</span><span><b>${esc(c.birthplace)}</b>
              <button class="btn secondary" data-act="reroll-birth" ${c.rerolled.birthplace ? "disabled" : ""}>重抽${c.rerolled.birthplace ? "（已用）" : "（1 次）"}</button></span>
            <span class="muted">就讀大學</span><span><b>${esc(c.university.name)}</b>（${esc(c.university.city)}・${esc(c.university.profile || c.university.style)}）
              <button class="btn secondary" data-act="reroll-uni" ${c.rerolled.university ? "disabled" : ""}>重抽${c.rerolled.university ? "（已用）" : "（1 次）"}</button></span>
            <span class="muted">個性</span><span><b>${esc(c.personality.name)}</b>：${esc(c.personality.desc)}</span>
            <span class="muted">家庭背景</span><span><b>${esc(c.family.name)}</b>：基礎生活費 ${fmt$(c.family.allowance)}／月。${c.birthplace === c.university.city ? "🏠 與家人同城：生活費較高（×1.35），但家庭問題也比較多。" : "🧳 異地就學：生活費較低（×0.8），家庭問題較少，但可能要比較省或打工。"}家人關係越好，生活費還會再增加。${esc(c.family.desc)}</span>
            <span class="muted">初始資金</span><span>${fmt$(DATA.config.initialMoney)}（難度提高，省著花！）</span>
            <span class="muted">健康 HP</span><span>❤️ 100／100（歸零因健康因素無法繼續就學）</span>
          </div>
          <p class="small muted">學校屬性傾向為遊戲設定：頂尖研究型智力高、一般私立社交高、體育類體能高、宗教人文情緒高、藝術類魅力高。出生地與大學重抽互相獨立，各一次。大學所在地（${esc(c.university.city)}・${regionOf(c.university.city)}）將決定地區特色事件。</p>
        </div>
        <div><h3>七項初始能力</h3>${bars(s, 100, STAT_LABEL)}
          <p class="small muted">基礎值依學校類型抽取（例如成大智力 68～84、一般私立智力 38～55 但社交 56～74），另加個性少量加成。</p></div>
      </div>
      <div style="text-align:center;margin-top:10px">
        <button class="btn big" data-act="start-game">🚀 開始大學生活</button>
        <button class="btn secondary" data-act="back">返回</button>
      </div>
    </section>`;
    bind();
  }
  function choiceCost(ch) {
    const parts = [];
    if (ch.money) parts.push(fmt$(ch.money));
    if (ch.ap) parts.push(`${ch.ap} AP`);
    if (ch.check) {
      const hpPen = state && state.health <= (DATA.config.lowHealthThreshold ?? 40) ? (DATA.config.lowHealthCheckPenalty ?? -10) : 0;
      const d = diceCheck((state?.stats[ch.check.stat] ?? 50) + hpPen, ch.check.difficulty, 50);
      parts.push(`🎲 ${STAT_LABEL[ch.check.stat]}檢定（${ch.check.difficulty}）：擲 1～100，≤${d.threshold} 成功（成功率約 ${d.threshold}%），失敗扣分扣 HP`);
    }
    if (ch.effects?.health) parts.push(`❤️ HP ${ch.effects.health > 0 ? "+" : ""}${ch.effects.health}`);
    return parts.length ? `<span class="cost">｜${parts.join("・")}</span>` : "";
  }

  const ALLPASS_REWARDS = [
    { id: "scholarship", icon: "💰", name: "書卷獎獎學金", desc: "NT$15,000 ＋ 學業 +30（錢包與成績一起補）" },
    { id: "scholar", icon: "🎓", name: "學術突破", desc: "學業 +70、INT 智力 +3、WIL 意志 +2（把歐趴變成實力）" },
    { id: "recharge", icon: "🌿", name: "好好慶祝休息", desc: "HP 回滿 100、EMO 情緒 +3、人際 +40（跟朋友慶祝、睡到自然醒）" },
  ];
  function allPassRewardHtml() {
    if (!state.pendingAllPassReward) return "";
    return `<section class="card" style="border:2px solid #f5b301"><h2>🏆 歐趴獎勵（All Pass）</h2>
      <p>本學期 ${state.plannedCredits ?? 20} 學分全取得！學校與家人都為你驕傲，請自選一份獎勵（選了才能繼續）：</p>
      ${ALLPASS_REWARDS.map(r => `<button class="choice" data-act="allpass-reward" data-id="${r.id}">${r.icon} <b>${r.name}</b><span class="cost">｜${r.desc}</span></button>`).join("")}
    </section>`;
  }
  function claimAllPassReward(id) {
    if (!state.pendingAllPassReward) return;
    state.pendingAllPassReward = false;
    let changes = [];
    if (id === "scholarship") { state.money += 15000; changes = ["收入 +" + fmt$(15000), ...applyEffects({ scores: { "學業": 30 } })]; }
    else if (id === "scholar") changes = applyEffects({ scores: { "學業": 70 }, stats: { INT: 3, WIL: 2 } });
    else { state.health = 100; changes = ["❤️ HP 回滿 100", ...applyEffects({ scores: { "人際": 40 }, stats: { EMO: 3 } })]; }
    const r = ALLPASS_REWARDS.find(x => x.id === id);
    addLog(`🏆 歐趴獎勵選擇「${r.icon} ${r.name}」：${changes.join("、")}。`);
    toast(`🏆 已領取歐趴獎勵：${r.name}`);
    save(); state.finished ? renderEnding() : renderGame();
  }

  const SEMESTER_STARTS = [0, 6, 12, 18, 24, 30, 36, 42];
  function creditRange() { return { min: TIMELINE[state.turnIndex].year === 4 ? 9 : 15, max: 25 }; }
  function semestersRemaining() { return SEMESTER_STARTS.filter(i => i >= state.turnIndex).length; }
  function suggestedCredits() {
    const { min, max } = creditRange();
    const need = Math.max(0, DATA.config.graduationCredits - state.credits);
    return clamp(Math.ceil(need / Math.max(1, semestersRemaining())) + 3, min, max); // +3 緩衝（V5.0 學分調難）：預留被當空間
  }
  function creditChoiceHtml() {
    if (!state.pendingCreditChoice) return "";
    const { min, max } = creditRange();
    const p = clamp(state.draftPlannedCredits ?? suggestedCredits(), min, max);
    const need = Math.max(0, DATA.config.graduationCredits - state.credits);
    const remain = semestersRemaining();
    const lastSemester = remain === 1;
    const nums = [];
    for (let n = min; n <= max; n++) nums.push(n);
    const warn = lastSemester && state.credits + p < DATA.config.graduationCredits
      ? `<div class="warning">🚨 警示：這是最後一學期！你目前 ${state.credits} 學分，至少要修 <b>${need} 學分</b>且全過才達畢業門檻 ${DATA.config.graduationCredits}。選 ${p} 學分即使全過也只有 ${state.credits + p} 學分，<b>確定會延畢</b>！</div>`
      : state.credits + p + 25 * (remain - 1) < DATA.config.graduationCredits
      ? `<div class="warning">🚨 警示：選 ${p} 學分的話，之後每學期就算修滿 25 也補不回來，將無法在四年內達到 ${DATA.config.graduationCredits} 學分，確定延畢！</div>` : "";
    return `<section class="card" style="border:2px solid var(--accent)"><h2>📝 學期初選課：這學期要修幾學分？</h2>
      <p class="small">規定範圍 <b>${min}～${max} 學分</b>${TIMELINE[state.turnIndex].year === 4 ? "（大四下限放寬到 9）" : ""}。目前累計 <b>${state.credits}／${DATA.config.graduationCredits}</b> 學分，還差 ${need} 學分，剩 ${remain} 學期，系統建議修 <b>${suggestedCredits()} 學分</b>。</p>
      <p class="small muted">修越多：補學分越快，但課業負擔越重、越難全過，被當一半以上還會二一。修越少：輕鬆好過、容易歐趴，但後面學期要修更多補回來。${min < 15 ? "<b>注意：大四修 9～14 學分被當一半以上，照樣記二一，沒有例外。</b>" : ""}</p>
      <div class="chips">${nums.map(n => `<button class="btn ${n === p ? "" : "secondary"}" data-act="credit-pick" data-id="${n}" style="padding:8px 14px">${n}</button>`).join("")}</div>
      <p>選擇：<b style="font-size:20px">${p} 學分</b>　全過累計 ${state.credits + p} 學分・被當 ${Math.ceil(p / 2)} 學分以上（取得 ≤ ${Math.floor(p / 2)}）將記二一${p < 15 ? "（修未滿15照樣二一）" : ""}${p > 20 ? "・🔥 超修！課業負擔加重" : p < 18 ? "・🌿 輕鬆學期，歐趴機會高" : ""}</p>
      ${warn}
      <button class="btn big" data-act="credit-confirm">✅ 確定修 ${p} 學分</button>
    </section>`;
  }

  function semesterReportHtml() {
    const r = state.pendingSemesterReport; if (!r) return "";
    const pct = Math.min(100, Math.round(r.total / r.need * 100));
    const statusHtml = r.status === "allpass"
      ? `<div class="report-status allpass">🏆 歐趴（All Pass）！學分全取得（第 ${r.allPassSemesters} 次）<br><span>關閉視窗後可自選一份優厚獎勵</span></div>`
      : r.status === "fail21"
      ? `<div class="report-status fail21">⚠️ 二一警告（累積 ${r.failSemesters}／2 學期）<br><span>${r.failSemesters >= 2 ? "累積兩學期二一，依學則退學。" : "再有一學期被當達二分之一，將依學則退學！"}</span></div>`
      : `<div class="report-status normal">✅ 本學期順利通過</div>`;
    return `<div class="modal-overlay"><div class="modal-card report-card">
      <div class="report-head">🎓 學期學分明細</div>
      <div class="report-semester">${esc(r.label)}・學期結束</div>
      <div class="report-big"><b>${r.got}</b><span>／ ${r.planned} 學分取得</span></div>
      <div class="credit-dots report-dots">${Array.from({ length: r.planned }, (_, i) => `<i class="${i < r.got ? (r.status === "fail21" ? "warn" : "on") : ""}"></i>`).join("")}</div>
      <div class="report-rows">
        <div><span>📚 本學期修習</span><b>${r.planned} 學分</b></div>
        <div><span>✅ 取得學分</span><b class="good">${r.got} 學分</b></div>
        <div><span>❌ 被當學分</span><b class="${r.failed ? "bad" : ""}">${r.failed} 學分</b></div>
        <div><span>📖 讀書投入</span><b>${r.study}</b></div>
        <div><span>🎸 分心指數</span><b>${r.dist}</b></div>
        <div><span>🎓 累計學分</span><b>${r.total}／${r.need}</b></div>
        <div><span>🏁 距畢業門檻</span><b>${r.total >= r.need ? "已達門檻 🎉" : `還差 ${r.need - r.total} 學分`}</b></div>
      </div>
      <div class="report-progress"><i style="width:${pct}%"></i></div>
      <div class="report-verdict">「${esc(r.verdict)}」</div>
      ${statusHtml}
      <button class="primary report-close" data-act="close-report">知道了，繼續</button>
    </div></div>`;
  }
  function renderGame() {
    const turn = TIMELINE[state.turnIndex], c = state.character;
    const unresolved = state.currentEvents.filter(e => !e.resolved).length;
    $app().innerHTML = semesterReportHtml() + `
    <section class="card">
      <div class="topbar">
        <div><span class="turnlabel">${esc(turn.label)}</span>
          <span class="muted">第 ${state.turnIndex + 1}／47 回合</span></div>
        <div class="chips" style="margin:0">
          <span class="chip">🎓 ${esc(c.university.name)}</span>
          <span class="chip">📍 ${esc(c.university.city)}</span>
          <span class="chip">🧑 ${esc(c.name)}・${esc(c.birthplace)}人</span>
          <span class="chip">${esc(c.personality.name)}</span>
          ${(state.failSemesters ?? 0) > 0 ? `<span class="chip" style="background:#ffe1e1;border-color:#ffb3c0">⚠️ 二一 ${state.failSemesters}／2（再一次退學）</span>` : ""}
          ${(state.allPassSemesters ?? 0) > 0 ? `<span class="chip" style="background:#fff3cd;border-color:#f5d67a">🏆 歐趴 ${state.allPassSemesters} 次</span>` : ""}
        </div>
      </div>
      <div class="progress"><i style="width:${(state.turnIndex + 1) / 47 * 100}%"></i></div>
      <div class="res-grid">
        <div class="res money"><div class="res-label">💰 金錢</div><div class="res-value">${fmt$(state.money)}</div><div class="res-sub">月生活費約 ${fmt$(monthlyAllowance())}${sameCity() ? "（同城）" : "（異地）"}${state.flags.partner ? "・💗交往中" : ""}${(state.debt ?? 0) > 0 ? `<br><span class="debt-tag">💸 負債 ${fmt$(state.debt)}</span>` : ""}</div></div>
        <div class="res ap"><div class="res-label">⚡ 行動點 AP</div><div class="res-value">${state.ap} <span class="ap-dots">${"●".repeat(state.ap)}${"○".repeat(Math.max(0, DATA.config.apPerTurn - state.ap))}</span></div><div class="res-sub">安排行動與打工</div></div>
        <div class="res credits"><div class="res-label">🎓 累計學分</div><div class="res-value">${state.credits} <span style="font-size:14px">/ ${DATA.config.graduationCredits}</span></div><div class="res-sub">${state.credits >= DATA.config.graduationCredits ? "已達畢業門檻 ✅" : `還差 ${DATA.config.graduationCredits - state.credits} 學分`}</div></div>
        <div class="res hp ${state.health <= (DATA.config.lowHealthThreshold ?? 40) ? "danger" : ""}"><div class="res-label">❤️ 健康 HP</div><div class="res-value">${state.health} <span style="font-size:14px">/ 100</span></div><div class="res-sub">${state.health <= (DATA.config.lowHealthThreshold ?? 40) ? "⚠️ 危急！AP-1、檢定-10" : "歸零就因健康因素無法繼續就學"}</div></div>
      </div>
      <div class="hpbar ${state.health <= (DATA.config.lowHealthThreshold ?? 40) ? "danger" : ""}"><span>❤️ 健康 HP</span><span class="bar hp"><i style="width:${state.health}%"></i></span><b>${state.health}／100</b></div>
      ${state.health <= (DATA.config.lowHealthThreshold ?? 40) ? `<div class="warning">⚠️ 健康危急！請優先休息或運動回復，HP 歸零將因健康因素無法繼續就學。</div>` : ""}
      <div class="semester-panel">
        <span>📖 <b>本學期修習 ${state.plannedCredits ?? 20} 學分・預估取得</b></span>
        <span class="credit-dots">${Array.from({ length: state.plannedCredits ?? 20 }, (_, i) => { const est = earnedCredits(state.semester.study ?? 0, state.semester.distraction ?? 0, state.plannedCredits ?? 20); return `<i class="${i < est ? (est * 2 <= (state.plannedCredits ?? 20) ? "warn" : "on") : ""}"></i>`; }).join("")}</span>
        <b>${earnedCredits(state.semester.study ?? 0, state.semester.distraction ?? 0, state.plannedCredits ?? 20)}／${state.plannedCredits ?? 20}</b>
        <span class="small muted">讀書投入 ${Math.round(state.semester.study ?? 0)}・分心 ${Math.round(state.semester.distraction ?? 0)}${earnedCredits(state.semester.study ?? 0, state.semester.distraction ?? 0, state.plannedCredits ?? 20) * 2 <= (state.plannedCredits ?? 20) ? "・⚠️ 這樣下去會二一！" : earnedCredits(state.semester.study ?? 0, state.semester.distraction ?? 0, state.plannedCredits ?? 20) >= (state.plannedCredits ?? 20) ? "・🏆 歐趴在望！" : ""}</span>
      </div>
      <div class="grid grid2" style="margin-top:10px">
        <div><h3>七項能力</h3>${bars(state.stats, 100, STAT_LABEL)}</div>
        <div><h3>四大目標（/1000）</h3>${bars(state.scores, 1000, { "學業": "📚 學業", "人際": "👥 人際", "職場力": "💼 職場力", "社團": "🎸 社團" })}
          <div class="chips"><span class="chip">🤝 友情 ${state.rel["友情"]}</span><span class="chip">💗 愛情 ${state.rel["愛情"]}</span><span class="chip">🏠 家人 ${state.rel["家人"]}</span><span class="chip">戀愛非必修，不扣分</span></div></div>
      </div>
    </section>
    ${creditChoiceHtml()}${allPassRewardHtml()}<div style="text-align:right"><button class="btn secondary" data-act="help">${showHelp ? "收起規則" : "📖 遊戲規則"}</button></div>${showHelp ? `<section class="card">${rulesHtml()}</section>` : ""}<section><h2 style="margin:16px 4px 4px">📌 本回合事件（剩 ${unresolved} 個未處理）</h2>
    ${state.currentEvents.map(slot => {
      const ev = DATA.events.find(e => e.id === slot.id); if (!ev) return "";
      const badge = ev.type === "regional" ? `<span class="badge region">📍 ${esc(state.character.university.city)}地區事件</span>`
        : ev.type === "conditional" ? `<span class="badge story">🔗 劇情連續</span>`
        : ev.type === "crisis" ? `<span class="badge crisis">⚠️ 危機事件</span>`
        : ev.cat === "family" ? `<span class="badge region">🏠 家人事件</span>`
        : ev.cat === "love" ? `<span class="badge story">💗 感情事件</span>`
        : ev.cat === "travel" ? `<span class="badge region">🧳 旅遊事件</span>`
        : ev.cat === "grad" ? `<span class="badge fixed">🎓 畢業季事件</span>`
        : ev.cat === "career" ? `<span class="badge story">🧭 生涯規劃</span>`
        : ev.type === "profile" ? `<span class="badge story">🏫 ${esc(state.character.university.profile || "")}特色事件</span>`
        : ev.type === "fixed" ? `<span class="badge fixed">📌 固定事件</span>` : "";
      return `<article class="card event ev-${ev.type}"><div class="event-banner"><span class="icon">${ev.icon}</span></div><h2>${esc(ev.title)} ${badge}</h2>
        <p>${esc(ev.desc)}</p>
        ${slot.resolved ? `<div class="dice">✔ 已選擇。${esc(slot.result)}</div>` :
          ev.choices.map((ch, i) => {
            const noMoney = (ch.money || 0) < 0 && state.money < -ch.money;
            const noAp = (ch.ap || 0) > state.ap;
            return `<button class="choice" data-act="choice" data-ev="${ev.id}" data-i="${i}" ${noMoney || noAp ? "disabled" : ""}>
              ${esc(ch.label)}${choiceCost(ch)}${noMoney ? "（資金不足）" : ""}${noAp ? "（AP 不足）" : ""}</button>`;
          }).join("") + (ev.choices.every(ch => ((ch.money || 0) < 0 && state.money < -ch.money) || (ch.ap || 0) > state.ap)
            ? `<button class="choice" data-act="choice" data-ev="${ev.id}" data-i="-1">😖 硬撐過去<span class="cost">｜❤️ HP -6（保底選項，避免卡關）</span></button>` : "")}
      </article>`;
    }).join("")}
    </section>
    <section class="card"><h2>🗓️ 自主行動（AP ${state.ap}）</h2><p class="small muted">想回 HP 選「休息放鬆」（回最多）；想練體能、交朋友選「運動」（HP 回較少，但人際與 VIT 會成長）。</p>
      <div class="action-grid">
        ${ACTIONS.map(a => `<button class="action" data-act="action" data-id="${a.id}" ${a.ap > state.ap || (a.money && state.money < -a.money) ? "disabled" : ""}>
          <b>${a.icon} ${a.name}</b><span class="small muted">${a.ap} AP・${a.desc}</span></button>`).join("")}
      </div>
      <h3>🧾 打工（看清楚 AP 與健康消耗再選）</h3><p class="small muted">便利商店：AP 花得多、不扣健康。餐飲服務：AP 花得少、但很耗體力扣健康。</p>
      <div class="action-grid">
        ${DATA.jobs.map(j => {
          const reqFail = j.require && Object.entries(j.require).some(([k, v]) => state.stats[k] < v);
          return `<button class="action" data-act="action" data-id="${j.id}" ${j.ap > state.ap || reqFail ? "disabled" : ""}>
            <b>${esc(j.name)}</b><span class="small muted">${j.ap} AP・收入 ${fmt$(j.income)}・職場力 +${j.score}・❤️ HP ${j.health > 0 ? "+" : ""}${j.health ?? 0}${j.health === 0 ? "（不扣健康）" : ""}<br>${esc(j.desc)}${reqFail ? "（條件不足）" : ""}</span></button>`;
        }).join("")}
      </div>
      <div style="text-align:center;margin-top:16px">
        <button class="btn big warn" data-act="end-turn" ${unresolved ? "disabled" : ""}>
          ${state.turnIndex === 46 ? "🎓 進入畢業結算" : "⏭️ 結束本回合"}${unresolved ? `（先處理 ${unresolved} 個事件）` : ""}</button>
        <br><button class="btn secondary" data-act="export">匯出存檔</button>
        <button class="btn secondary" data-act="restart">重新開始</button>
      </div>
    </section>
    <section class="card"><details class="logbox"><summary>📜 生活紀錄（點開看 ${state.log.length} 筆）</summary><div class="log">
      ${state.log.map(l => `<div><span class="muted">${esc(l.turn)}</span> ${esc(l.text)}</div>`).join("")}
    </div></details></section>`;
    bind();
  }

  function expulsionNoticeHtml() {
    if (!state.gameOver || !(state.gameOverReason || "").includes("二一退學")) return "";
    const c = state.character;
    const details = (state.failDetails && state.failDetails.length)
      ? state.failDetails.map((d, i) => `<div>第 ${i + 1} 次二一：${esc(d.turn)}，修習 ${d.planned ?? 20} 學分、取得 ${d.got} 學分（被當 ${(d.planned ?? 20) - d.got} 學分，達二分之一）</div>`).join("")
      : `<div>累積二一學期：${state.failSemesters ?? 2} 學期</div>`;
    return `<div class="notice-wrap"><div class="notice">
      <div class="letterhead">
        <div class="school">${esc(c.university.name)}</div>
        <div class="docno">教務處函・字第 ${1000 + state.history.length} 號・${esc(TIMELINE[state.turnIndex].label)}</div>
      </div>
      <h2>退學通知書</h2>
      <p class="no-indent">受文者：${esc(c.name)} 同學（${esc(c.birthplace)}人）</p>
      <p>查台端就讀本校期間，學業成績未達學則標準。依本校學則規定：「<b>學生一學期修習學分二分之一不及格，且累積達兩學期者，應令退學。</b>」</p>
      <div class="facts">${details}
        <div>累計取得學分：${state.credits}／${DATA.config.graduationCredits} 學分${state.credits >= DATA.config.graduationCredits ? "（已達畢業門檻，惟退學處分優先，不予畢業）" : ""}</div>
      </div>
      <p>台端已累積兩學期二一，符合上述退學要件。經教務會議決議，<b>自即日起予以退學處分</b>，學籍註銷，宿舍床位請於一週內清空，學生證請繳回教務處。</p>
      <p>如對本處分有疑義，得於收到通知後十日內向教務處提出申訴；惟學分事實明確，申訴成功機率……不高。</p>
      <div class="sign">${esc(c.university.name)} 教務處<br>教務長（簽章）</div>
      <div class="stamp">教務處<br>退學核定</div>
      <p class="warm">💌 系統小聲說：退學不是人生失敗，只是這條路先告一段落。重考、轉學、先工作再回來——人生還有很多版本。按下方「再玩一次」，換個人生重新開始吧。</p>
    </div></div>`;
  }
  function renderEnding() {
    if ((state.debt ?? 0) > 0 && !state.debtPenaltyApplied) {
      state.debtPenaltyApplied = true;
      const pen = Math.min(300, Math.round(state.debt / 1000 * 3));
      state.debtPenalty = { debt: state.debt, penalty: pen, before: state.scores["人際"] };
      state.scores["人際"] = clamp(state.scores["人際"] - pen, 0, DATA.config.scoreMax);
      state.debtPenalty.after = state.scores["人際"];
      addLog(`💸 負債結算：累計負債 ${fmt$(state.debt)}，不斷向家人朋友同學借錢，人際分 -${pen}（${state.debtPenalty.before}→${state.debtPenalty.after}）。`);
      save();
    }
    const graduated = !state.gameOver && state.credits >= DATA.config.graduationCredits;
    // 延畢：遊戲直接結束、不跑第五年，但學業分大扣（缺越多學分扣越多）
    if (!state.gameOver && !graduated && !state.delayPenalty) {
      const missing = DATA.config.graduationCredits - state.credits;
      const penalty = Math.min(400, 150 + missing * 15);
      const before = state.scores["學業"];
      state.scores["學業"] = Math.max(0, before - penalty);
      state.delayPenalty = { missing, penalty, before, after: state.scores["學業"] };
      save();
    }
    const c = state.character, titles = computeTitles(state.scores, DATA.endings);
    const top = SCORE_KEYS.reduce((a, b) => state.scores[a] >= state.scores[b] ? a : b);
    const comment = {
      "學業": "你把大學讀成了真正的學問，圖書館見證了你的四年。",
      "人際": "你收穫了比學分更珍貴的東西——一群陪你走過四年的人。",
      "職場力": "還沒畢業，你已經準備好面對社會了。",
      "社團": "社團辦公室的燈，是你大學四年最亮的回憶。",
    }[top];
    $app().innerHTML = semesterReportHtml() + `
    ${allPassRewardHtml()}
    ${expulsionNoticeHtml()}
    <section class="card" style="text-align:center">
      <h2>${state.gameOver ? (state.gameOverReason.includes("二一") ? "🚫 二一退學" : "🏥 因健康因素無法繼續就學") : graduated ? "🎓 畢業快樂！" : "📚 延畢通知"}</h2>
      <p>${esc(c.name)}・${esc(c.university.name)}（${esc(c.university.city)}）<br>
      <span class="muted">${state.gameOver ? esc(state.gameOverReason) + "。先把身體養好，人生還很長。" : graduated ? `累計 ${state.credits} 學分，符合畢業資格，健康 HP 剩 ${state.health}。` : `累計 ${state.credits}／${DATA.config.graduationCredits} 學分，差 ${state.delayPenalty.missing} 學分未達畢業門檻。遊戲到此結束、不跑第五年，但學業分大扣 ${state.delayPenalty.penalty} 分（${state.delayPenalty.before} → ${state.delayPenalty.after}）。延畢不是世界末日，但代價是真實的——這也是人生的一部分。`}</span></p>
      <div>${titles.map(t => `<span class="title-badge">🏅 ${esc(t)}</span>`).join("")}</div>
      <p style="font-size:17px">「${comment}」</p>
      <p class="muted">沒有標準答案的大學四年，你走出了屬於自己的版本。</p>
    </section>
    <section class="card"><div class="grid grid2">
      <div><h3>四大目標（/1000）</h3>${bars(state.scores, 1000, { "學業": "📚 學業", "人際": "👥 人際", "職場力": "💼 職場力", "社團": "🎸 社團" })}
        <p class="small muted">人際子紀錄：友情 ${state.rel["友情"]}・愛情 ${state.rel["愛情"]}・家人 ${state.rel["家人"]}</p></div>
      <div><h3>七項能力</h3>${bars(state.stats, 100, STAT_LABEL)}
        ${state.debtPenalty ? `<p class="small" style="color:#b03024">💸 負債結算：累計負債 <b>${fmt$(state.debtPenalty.debt)}</b>，人際分 <b>-${state.debtPenalty.penalty}</b>（${state.debtPenalty.before}→${state.debtPenalty.after}）——不斷借錢，家人朋友同學的關係都受影響。</p>` : ""}
        <p class="small">💰 餘額：<b>${fmt$(state.money)}</b>${(state.debt ?? 0) > 0 ? `｜💸 負債：<b>${fmt$(state.debt)}</b>` : ""}｜❤️ 健康 HP：<b>${state.health}／100</b>｜經歷事件：${state.history.length} 個｜⚠️ 二一 ${state.failSemesters ?? 0} 學期｜🏆 歐趴 ${state.allPassSemesters ?? 0} 次</p></div>
    </div></section>
    <section class="card"><h2>🌟 四年重要經歷</h2><div class="log">
      ${state.history.map(h => `<div><span class="muted">${esc(h.turn)}</span>【${esc(h.event)}】${esc(h.choice)}</div>`).join("")}
    </div>
    <div style="text-align:center;margin-top:14px">
      <button class="btn big" data-act="new">🔄 再玩一次（新的人生）</button>
      <button class="btn secondary" data-act="report">下載畢業報告</button>
      <button class="btn secondary" data-act="back">回開始畫面</button>
    </div></section>`;
    bind();
  }

  function download(name, text, type = "application/json") {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  function bind() {
    $app().querySelectorAll("[data-act]").forEach(el => el.addEventListener("click", () => {
      const act = el.dataset.act;
      if (act === "new") { draft = rollCharacter(); renderCreate(); }
      else if (act === "continue") { state = loadSave(); if (!state) return renderStart(); state.finished ? renderEnding() : renderGame(); }
      else if (act === "help") { showHelp = !showHelp; if (state && !state.finished) renderGame(); else renderStart(); }
      else if (act === "back") renderStart();
      else if (act === "reroll-birth" && !draft.rerolled.birthplace) { draft.birthplace = pick(DATA.locations); draft.rerolled.birthplace = true; renderCreate(); }
      else if (act === "reroll-uni" && !draft.rerolled.university) { draft.university = pick(DATA.universities); draft.baseStats = rollStatsFor(draft.university); draft.rerolled.university = true; renderCreate(); }
      else if (act === "start-game") {
        draft.name = document.getElementById("cname").value.trim() || draft.name;
        draft.gender = document.getElementById("cgender").value;
        newGame(draft);
      }
      else if (act === "choice") resolveChoice(el.dataset.ev, +el.dataset.i);
      else if (act === "action") doAction(el.dataset.id);
      else if (act === "close-report") { state.pendingSemesterReport = null; save(); state.finished ? renderEnding() : renderGame(); }
      else if (act === "end-turn") endTurn();
      else if (act === "allpass-reward") claimAllPassReward(el.dataset.id);
      else if (act === "credit-pick") { state.draftPlannedCredits = +el.dataset.id; save(); renderGame(); }
      else if (act === "credit-confirm") { const { min, max } = creditRange();
        state.plannedCredits = clamp(state.draftPlannedCredits ?? suggestedCredits(), min, max);
        state.pendingCreditChoice = false;
        addLog(`📝 選課完成：本學期修習 ${state.plannedCredits} 學分（累計 ${state.credits}／${DATA.config.graduationCredits}，還差 ${Math.max(0, DATA.config.graduationCredits - state.credits)} 學分，剩 ${semestersRemaining()} 學期）。${state.plannedCredits < 15 ? "注意：修未滿 15 學分被當一半以上，照樣記二一。" : ""}`);
        save(); renderGame(); }
      else if (act === "export") download("university-life-save.json", JSON.stringify(state, null, 2));
      else if (act === "restart") { if (confirm("確定要放棄目前進度、重新開始嗎？")) { localStorage.removeItem(SAVE_KEY); draft = rollCharacter(); renderCreate(); } }
      else if (act === "report") {
        const titles = computeTitles(state.scores, DATA.endings);
        download("畢業報告.txt",
          `大學生模擬器・畢業報告\n${state.character.name}｜${state.character.university.name}（${state.character.university.city}）${state.gameOver ? "｜" + state.gameOverReason : ""}\n` +
          `學分 ${state.credits}/${DATA.config.graduationCredits}${state.delayPenalty ? `｜延畢學業分 -${state.delayPenalty.penalty}（${state.delayPenalty.before}→${state.delayPenalty.after}）` : ""}｜餘額 ${fmt$(state.money)}\n稱號：${titles.join("、")}\n` +
          `四大目標：${SCORE_KEYS.map(k => `${k} ${state.scores[k]}`).join("、")}｜健康 HP ${state.health}/100\n` +
          `七項能力：${Object.entries(state.stats).map(([k, v]) => `${k} ${v}`).join("、")}\n\n四年經歷：\n` +
          state.history.map(h => `${h.turn}【${h.event}】${h.choice}`).join("\n"), "text/plain");
      }
    }));
    const imp = document.getElementById("importFile");
    if (imp) imp.addEventListener("change", () => {
      const f = imp.files[0]; if (!f) return;
      f.text().then(t => {
        try { const s = JSON.parse(t); if (!s.character || !s.scores) throw 0;
          localStorage.setItem(SAVE_KEY, JSON.stringify(s)); state = s;
          toast("存檔匯入成功！"); s.finished ? renderEnding() : renderGame();
        } catch (e) { toast("存檔格式不正確，匯入失敗。"); }
      });
    });
  }

  /* ---------- hero campus visual: Three.js if available, else 2D fallback ---------- */
  function drawCampus() {
    const canvas = document.getElementById("campusCanvas"); if (!canvas) return;
    if (window.THREE) {
      try {
        const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(45, 5, 0.1, 100); camera.position.set(0, 4, 16); camera.lookAt(0, 1, 0);
        scene.add(new THREE.AmbientLight(0xffffff, 0.9));
        const sun = new THREE.DirectionalLight(0xffe0b3, 0.8); sun.position.set(5, 10, 5); scene.add(sun);
        const group = new THREE.Group();
        const colors = [0xffffff, 0xffd9a0, 0xbcd0ff, 0xffc4b2, 0xc9f2dd];
        for (let i = 0; i < 14; i++) {
          const h = 1.5 + Math.random() * 3.5;
          const b = new THREE.Mesh(new THREE.BoxGeometry(1.4, h, 1.4),
            new THREE.MeshLambertMaterial({ color: colors[i % colors.length] }));
          b.position.set(-10 + i * 1.55, h / 2 - 1.2, (i % 3) * 1.2 - 1); group.add(b);
          const roof = new THREE.Mesh(new THREE.ConeGeometry(1.15, 0.8, 4),
            new THREE.MeshLambertMaterial({ color: 0x8a4b3a }));
          roof.position.set(b.position.x, h - 0.8, b.position.z); roof.rotation.y = Math.PI / 4; group.add(roof);
        }
        scene.add(group);
        const resize = () => renderer.setSize(canvas.clientWidth || 900, canvas.clientHeight || 180, false);
        resize(); addEventListener("resize", resize);
        (function animate(t) { requestAnimationFrame(animate); group.rotation.y = Math.sin(t / 4000) * 0.12; renderer.render(scene, camera); })(0);
        return;
      } catch (e) { /* fall through to 2D */ }
    }
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "rgba(255,255,255,.85)";
    for (let i = 0; i < 12; i++) { const h = 40 + (i * 37) % 90; ctx.fillRect(30 + i * 72, 180 - h, 52, h); }
  }

  window.ULSApp = { getState: () => state, TIMELINE };
  loadData().then(() => { renderStart(); drawCampus(); });
})();
