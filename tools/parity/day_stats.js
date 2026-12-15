// Сверка очереди дня недель 2–4: прототип собирает много дней (buildDay + campDay) и пишет доли в day_expected.json.
//   node tools/parity/day_stats.js           — пересчитать эталон
//   node tools/parity/day_stats.js --check   — сравнить с сохранённым (код выхода 1 при расхождении)
// Те же доли считает Core (Game.DayStats) — тест DayStatsTests сравнивает их с допуском.
const fs = require('fs'), path = require('path');
const { load } = require('./vmload');
const ROOT = path.join(__dirname, '..', '..');
const RUNS = 600; // дней на каждый номер дня
const ctx = load(path.join(ROOT, 'index.html')); const g = ctx.__get;
let seed = 12345; ctx.__rand = () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
g(`newGame(); S.hero = { first: 'Тест', last: 'Тестов', gender: 'm', look: HERO_LOOK };`);
const out = {};
for (const week of [2, 3, 4]) {
  const n = {}; const add = (k, v = 1) => { n[k] = (n[k] || 0) + v; };
  for (let d = week * 5 - 4; d <= week * 5; d++) for (let i = 0; i < RUNS; i++) {
    const list = g(`(() => { S.day = ${d}; S.used = new Set(); S.memo = makeMemo(false); buildDay([]); campDay(); const l = S.later.slice(); if (S.vipToday) l.push(S.vipToday);
      l.forEach(c => { normalizeClient(c); });
      return l.map(c => ({ svc: c.choices ? 'unique' : c.service, honest: !!c.honest, fraud: c.fraud || null, chr: !/^(gen|vip)/.test(String(c.id)), vip: !!c.vip })); })()`);
    add('days');
    for (const c of list) {
      add('clients'); add('svc.' + c.svc); if (!c.honest) { add('fraud'); add('fraud.' + c.svc); add('trick.' + c.fraud); }
      if (c.chr) add('chars'); if (c.vip) add('vip');
    }
  }
  const r = {}; r.perDay = n.clients / n.days; r.fraud = (n.fraud || 0) / n.clients; r.chars = (n.chars || 0) / n.clients;
  for (const k in n) if (k.startsWith('svc.')) { r['share.' + k.slice(4)] = n[k] / n.clients; r['fraudOf.' + k.slice(4)] = (n['fraud.' + k.slice(4)] || 0) / n[k]; }
  for (const k in n) if (k.startsWith('trick.')) r[k] = n[k] / (n.fraud || 1);
  for (const k in r) r[k] = Math.round(r[k] * 10000) / 10000;
  out['week' + week] = r;
}
const file = path.join(__dirname, 'day_expected.json');
if (process.argv.includes('--check')) {
  const old = JSON.parse(fs.readFileSync(file, 'utf8'));
  const bad = JSON.stringify(old) !== JSON.stringify(out); console.log(bad ? 'Эталон очереди устарел' : 'Эталон очереди актуален'); process.exit(bad ? 1 : 0);
}
fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n'); console.log(JSON.stringify(out, null, 1));
