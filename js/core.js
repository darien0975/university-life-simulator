/* Core pure logic: timeline, D100, clamping, titles. Works in browser + Node (tests). */
(function (global) {
  "use strict";
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const DIFFICULTY = { "簡單": 20, "普通": 10, "困難": 0, "非常困難": -10, "特殊挑戰": -20 };

  function buildTimeline() {
    const turns = [];
    for (let year = 1; year <= 4; year++) {
      [9, 10, 11, 12, 1].forEach(m => turns.push({ year, semester: "上學期", month: m, label: `大${"一二三四"[year-1]}上・${m}月`, kind: "month" }));
      turns.push({ year, semester: "寒假", month: "winter", label: `大${"一二三四"[year-1]}・寒假`, kind: "winter" });
      [2, 3, 4, 5, 6].forEach(m => turns.push({ year, semester: "下學期", month: m, label: `大${"一二三四"[year-1]}下・${m}月`, kind: "month" }));
      if (year < 4) turns.push({ year, semester: "暑假", month: "summer", label: `大${"一二三四"[year-1]}・暑假`, kind: "summer" });
    }
    return turns; // 47
  }

  function diceCheck(statValue, difficulty, roll) {
    const mod = DIFFICULTY[difficulty] ?? 10;
    const threshold = clamp(statValue + mod, 0, 100);
    const r = roll ?? (1 + Math.floor(Math.random() * 100));
    return { roll: r, threshold, modifier: mod,
      result: r === 1 ? "critical" : r === 100 ? "fumble" : (r <= threshold ? "success" : "fail"),
      success: r === 1 || (r !== 100 && r <= threshold) };
  }

  function computeTitles(scores, endings) {
    const titles = [];
    for (const e of endings) {
      if (e.score && (scores[e.score] ?? 0) >= e.threshold) titles.push(e.title);
      else if (e.allThreshold && Object.values(scores).every(v => v >= e.allThreshold)) titles.push(e.title);
    }
    if (!titles.length) {
      const fb = endings.find(e => e.fallback);
      if (fb) titles.push(fb.title);
    }
    return titles;
  }

  /* Semester credits tied to how the semester was actually spent:
     studyPoints (study actions + academic event gains) raise credits;
     distractionPoints (club/play/work) lower them. 6..20 per semester.
     Diligent ~18-20, balanced ~14-16, play-heavy ~8-11, neglect ~6. */
  function semesterCredits(studyPoints, distractionPoints) {
    const effort = (studyPoints || 0) - (distractionPoints || 0) * 0.7;
    return clamp(Math.round(11 + effort * 0.24), 4, 20); // V5.0: 要多讀點書才拿得到學分
  }

  /* Earned credits for a self-chosen semester load (15-25, senior year 9-25).
     Heavier load = more study needed for the same pass ratio; lighter = easier to all-pass. */
  function earnedCredits(studyPoints, distractionPoints, planned) {
    const loadAdj = (planned - 20) * 1.2;
    const base20 = semesterCredits(studyPoints - loadAdj, distractionPoints);
    return clamp(Math.round(planned * base20 / 20), 0, planned);
  }
  const api = { clamp, DIFFICULTY, buildTimeline, diceCheck, computeTitles, semesterCredits, earnedCredits };
  global.ULSCore = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
