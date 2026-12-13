const { chromium } = require('playwright');
// Сквозной прогон кампании недель 2–4 (дни 6–20) ботом разных стилей — до концовки. Запуск: node tools/play_campaign.js [файл.html]
// Бот играет через __api (вызов клиента, операция, отказ, «благодарность»), мини-игры решает кликами в DOM.
// Проверяет: нет ошибок консоли, в текстах нет undefined/NaN, каждый стиль доходит до концовки.
const path = require('path');
const URL = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html'));
const STYLES = {
  'честный': { acc: 0.92, bribe: 0, out: 0.5 },
  'жадный': { acc: 0.9, bribe: 0.6, level: 1, smart: true, out: 0.3, buys: true },
  'спам «по-крупному»': { acc: 0.8, bribe: 1, level: 2, out: 0.2, buys: true },
  'гуляет': { acc: 0.85, bribe: 0, out: 0.95, quits: true },
  'Таиланд': { acc: 0.9, bribe: 0.7, level: 1, smart: true, out: 0.1, thai: true, buys: true },
};
const only = process.env.QA_STYLE;
(async () => {
  const b = await chromium.launch(); let fail = 0; const report = [];
  for (const [name, st] of Object.entries(STYLES)) {
    if (only && only !== name) continue;
    const pg = await b.newPage({ viewport: { width: 1280, height: 800 } });
    await pg.addInitScript({ path: path.join(__dirname, 'campaign_bot.js') });
    const seed = Number(process.env.QA_SEED || 7) + Object.keys(STYLES).indexOf(name) * 101;
    await pg.addInitScript(sd => { let a = sd; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }, seed);
    await pg.addInitScript(() => { const st0 = window.setTimeout; window.setTimeout = (f, d, ...a) => st0(f, Math.min(d || 0, 40), ...a); }); // ускорение пауз
    const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await pg.goto(URL); await pg.waitForTimeout(300); await pg.evaluate(() => localStorage.clear()); await pg.reload(); await pg.waitForTimeout(300);
    await pg.evaluate(() => { [...document.querySelectorAll('#panel .btns button')].find(x => /Начать игру/.test(x.textContent)).click(); });
    await pg.waitForTimeout(200); await pg.fill('#ccFirst', 'Тест'); await pg.fill('#ccLast', 'Тестов');
    await pg.evaluate(() => { [...document.querySelectorAll('#panel .btns button')].find(x => /Подписать/.test(x.textContent)).click(); });
    await pg.waitForTimeout(200);
    await pg.evaluate(() => { __api.hideOverlay(); __S.day = 5; __api.w1End(); }); // конец недели 1 → «Неделя 2»
    const seen = new Set(); let end = null, steps = 0, bad = [], idle = 0;
    while (!end && steps < Number(process.env.QA_STEPS || 40000)) {
      steps++;
      const r = await pg.evaluate(st => window.__botStep(st), st).catch(e => 'EXC ' + e.message);
      if (typeof r === 'string' && r.startsWith('END:')) end = r.slice(4);
      if (typeof r === 'string' && r.startsWith('BAD:')) bad.push(r);
      if (typeof r === 'string' && r.startsWith('EXC')) { bad.push(r); break; }
      if (typeof r === 'string' && r.startsWith('ov:')) seen.add(r.slice(3).replace(/\d+/g, 'N'));
      if (r === 'wait' || r === 'mini-wait') { await pg.waitForTimeout(60); if (++idle > 250) { bad.push('ЗАВИС: ' + JSON.stringify(await pg.evaluate(() => ({ d: __S.day, ph: __S.phase, half: __S.half, q: __S.queue.length, later: __S.later.length, cur: __S.cur && __S.cur.name, svc: __S.cur && __S.cur.service, busy: __S.busy, mini: __S.mini, mh: (document.querySelector('#miniBox h2') || {}).textContent, ev: __S.event, evT: __S.eventToday })))); break; } } else idle = 0;
      if (process.env.QA_DEBUG && steps % 200 === 0) console.log(steps, r, JSON.stringify(await pg.evaluate(() => ({ d: __S.day, ph: __S.phase, h: __S.half, q: __S.queue.length, l: __S.later.length, cur: __S.cur && __S.cur.name, busy: __S.busy, mini: __S.mini, ev: __S.event, evT: __S.eventToday, sv: __S.served, at: __S.eventAt, ov: !document.querySelector('#overlay').classList.contains('hidden'), h2: (document.querySelector('#panel h2, #panel h1') || {}).textContent }))));
    }
    const S = await pg.evaluate(() => ({ day: __S.day, bali: __S.bali, rep: Math.round(__S.rep), heat: Math.round(__S.heat || 0), outs: __S.outs, up: __S.upgrades.join(',') }));
    const ok = end && !errs.length && !bad.length; if (!ok) fail++;
    report.push(`${ok ? 'PASS' : 'FAIL'} ${name}: ${end || 'нет концовки'} · день ${S.day} · банка ${S.bali} · реп ${S.rep} · засветка ${S.heat} · проверок подряд ${S.auditStreak || 0} · выговоров подряд ${S.reprInRow || 0} · причина ${S.fireCause || "—"} · вечеров вне дома ${S.outs} · апгрейды ${S.up} · шагов ${steps}`);
    if (errs.length) report.push('  ошибки: ' + errs.slice(0, 5).join(' | ')); if (bad.length) report.push('  ' + bad.slice(0, 5).join(' | '));
    if (process.env.QA_SCREENS) report.push('  экраны: ' + [...seen].join(' / '));
    await pg.close();
  }
  console.log(report.join('\n')); console.log(`ИТОГ: ${report.filter(x => x.startsWith('PASS')).length} PASS / ${report.filter(x => /^(PASS|FAIL)/.test(x)).length}`);
  await b.close(); process.exit(fail ? 1 : 0);
})();
