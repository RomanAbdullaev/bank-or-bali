const { chromium } = require('playwright');
// Сквозной прогон испытательной недели (Пн–Пт, уроки, обеды, вечера, финал). Запуск: node tools/play_week1.js [файл.html]
const path = require('path'), fs = require('fs'), os = require('os');
const URL = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html'));
const SH = process.env.QA_SHOTS ? process.env.QA_SHOTS.replace(/\/?$/, '/') : null;
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1280, height: 800 } });
  if (!SH) pg.screenshot = async () => {};
  // детерминированный Math.random — чтобы тексты оригинала и тестовой сборки можно было сравнить построчно
  await pg.addInitScript(() => { let a = 12345; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; });
  const TEXTS = [], snap = async () => { const t = await pg.evaluate(() => { const o = document.querySelector('#overlay:not(.hidden) #panel'); return o ? o.innerText : ''; }); if (t && TEXTS[TEXTS.length - 1] !== t) TEXTS.push(t); if (/undefined|NaN|\[object /.test(t)) errs.push('битый текст: ' + t.slice(0, 120)); };
  if (process.env.QA_COV) await pg.coverage.startJSCoverage({ resetOnNavigation: false, reportAnonymousFunctions: true });
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.goto(URL); await pg.waitForTimeout(500);
  const S = () => pg.evaluate(() => { const s = window.__S; return { day: s.day, half: s.half, phase: s.phase, cur: s.cur && s.cur.name, lesson: s.cur && s.cur.lesson, q: s.queue.length, bali: s.bali }; });
  const btn = async (txt) => { await snap(); for (const [want, via] of [['За рабочий стол', 'В столовую'], ['Спать', 'Домой']]) if (txt === want) { await pg.click('#panel').catch(() => {}); await pg.waitForTimeout(150); const v = pg.locator('#panel .btns button', { hasText: via }); if (await v.count()) { await v.first().click(); await pg.waitForTimeout(250); await snap(); } } await pg.evaluate(() => { if (window.TW_done) {} }); await pg.click('#panel').catch(() => {}); await pg.waitForTimeout(150); await pg.locator('#panel .btns button', { hasText: txt }).first().click(); await pg.waitForTimeout(250); };
  const next = async () => { await snap(); for (let k = 0; k < 6 && await pg.evaluate(() => window.__api.bubbleMore()); k++) { await pg.locator('#tutNext').click(); await pg.waitForTimeout(150); } await pg.locator('#tutNext').click(); await pg.waitForTimeout(200); };
  const tryBlocked = async sel => { const before = await S(); await pg.locator(sel).first().click({ force: true }).catch(() => {}); await pg.waitForTimeout(150); };
  await btn('Начать игру');
  await pg.fill('#ccFirst', 'Тест'); await pg.fill('#ccLast', 'Тестов'); await btn('Подписать');

  await pg.screenshot({ path: SH + 'd1brief.png' });
  await btn('За рабочий стол');
  console.log('lesson1', await S());
  await tryBlocked('#bDo'); console.log('after blocked bDo', await S());
  await pg.screenshot({ path: SH + 'l1a.png' });
  await next(); await next(); await next();
  await pg.screenshot({ path: SH + 'l1b.png' });
  await pg.click('#ops button[data-s="card"]'); await pg.waitForTimeout(200);
  await pg.click('.doc.passport .val.f[data-f="name"]'); await pg.click('.doc.passport .val.f[data-f="passport"]'); await pg.waitForTimeout(300);
  await pg.screenshot({ path: SH + 'l1c.png' });
  await pg.click('#bDo'); await pg.waitForTimeout(300); await pg.locator('#miniBox .cardc').first().click(); await pg.waitForTimeout(400);
  await pg.screenshot({ path: SH + 'l1d.png' });
  await next(); await pg.waitForTimeout(300);
  console.log('lesson2', await S());
  await next(); await next();
  await pg.click('#bRefuse'); await pg.waitForTimeout(200);
  await pg.click('.doc.passport [data-key="sig"]'); await pg.click('.doc.form [data-key="sig"]'); await pg.waitForTimeout(300);
  await pg.screenshot({ path: SH + 'l2a.png' });
  await pg.click('#bRefOk'); await pg.waitForTimeout(400); await next(); await pg.waitForTimeout(300);
  console.log('after lessons', await S());
  // quick-serve helper for non-lesson clients
  const quick = async () => pg.evaluate(() => { const s = window.__S, A = window.__api; while (s.queue.length || s.cur) { if (!s.cur) A.callClient(0); const c = s.cur; s.busy = false; A.finish(c, c.honest ? { done: true, res: 'ok', rep: 0, line: 'ok' } : { done: true, res: 'caught', rep: 0, line: 'no', stamp: 'no' }); s.busy = false; s.cur = null; s.queue.length || 0; if (!s.queue.length) break; } });
  // finish() uses setTimeout to advance; easier: serve one by one with waits
  const serveAll = async () => { for (let k = 0; k < 12; k++) { const st = await S(); if (st.phase !== 'shift') break; if (st.lesson) return 'lesson'; await pg.evaluate(() => { const s = window.__S, A = window.__api; if (!s.cur) A.callClient(0); const c = s.cur; A.finish(c, c.honest ? { done: true, res: 'ok', rep: 0, line: 'ok' } : { done: true, res: 'caught', rep: 0, line: 'no', stamp: 'no' }); }); await pg.waitForTimeout(3800); } };
  await serveAll(); console.log('lunch?', await S()); await pg.screenshot({ path: SH + 'd1lunch.png' });
  await btn('За рабочий стол'); await serveAll(); await pg.screenshot({ path: SH + 'd1sum.png' });
  await btn('Вечер'); await pg.screenshot({ path: SH + 'd1eve.png' }); await btn('Спать');
  // day 2
  await pg.screenshot({ path: SH + 'd2brief.png' }); await btn('За рабочий стол'); console.log('d2', await S());
  await next(); await pg.waitForTimeout(200);
  const bills = await pg.locator('.doc.bill').count();
  for (let i = 0; i < bills; i++) { const bb = await pg.locator('.doc.bill').nth(i).boundingBox(); const lz = await pg.locator('#lampZone').boundingBox(); await pg.mouse.move(bb.x + 10, bb.y + 10); await pg.mouse.down(); await pg.mouse.move(bb.x + 30, bb.y + 20, { steps: 3 }); await pg.mouse.move(lz.x + lz.width / 2, lz.y + lz.height / 2, { steps: 8 }); await pg.mouse.up(); await pg.waitForTimeout(250); }
  await pg.screenshot({ path: SH + 'l3a.png' });
  await next();
  await pg.click('#ops button[data-s="exchange"]'); await pg.click('.doc.cash .val.f[data-f="amount"]'); await pg.click('.doc.cash .val.f[data-f="currency"]'); await pg.waitForTimeout(300);
  await pg.click('#bDo'); await pg.waitForTimeout(300); await pg.screenshot({ path: SH + 'l3b.png' });
  const target = await pg.evaluate(() => Number(document.querySelector('#miniBox b').textContent.replace(/\D/g, '')));
  const notes = await pg.evaluate(() => [...document.querySelectorAll('#miniBox .mopts.pay button:not(.primary)')].map(b => Number(b.textContent.replace(/\D/g, ''))));
  let left = target; for (const n of notes.slice().sort((a, b) => b - a)) while (left >= n) { await pg.locator('#miniBox .mopts.pay button', { hasText: '+' + n.toLocaleString('ru-RU') }).first().click(); left -= n; }
  await pg.locator('#miniBox button.primary').click(); await pg.waitForTimeout(400); await pg.screenshot({ path: SH + 'l3c.png' });
  await next(); await serveAll(); await btn('За рабочий стол'); await serveAll(); await btn('Вечер'); await pg.screenshot({ path: SH + 'home.png' }); await btn('Домой'); await btn('Спать');
  // day 3
  await btn('За рабочий стол'); console.log('d3', await S());
  await next(); await pg.click('#bAsk'); await pg.waitForTimeout(1500); await pg.screenshot({ path: SH + 'l4a.png' }); await next(); await next();
  await pg.click('#bAsk'); await pg.waitForTimeout(800); await next();
  await pg.click('#bShadow'); await pg.waitForTimeout(200); await pg.screenshot({ path: SH + 'l4b.png' }); await pg.locator('#ops button').nth(2).click(); await pg.waitForTimeout(300);
  await pg.click('#ops button[data-s="card"]'); await pg.click('.doc.passport .val.f[data-f="name"]'); await pg.click('.doc.passport .val.f[data-f="passport"]');
  await pg.click('#bDo'); await pg.waitForTimeout(300); await pg.locator('#miniBox .cardc').first().click(); await pg.waitForTimeout(500); await pg.screenshot({ path: SH + 'l4c.png' });
  await next(); await next(); console.log('after ilya', await S());
  await serveAll(); await btn('За рабочий стол'); await serveAll(); await btn('Вечер'); await btn('Домой'); await pg.screenshot({ path: SH + 'd3eve.png' }); await btn('Спать');
  // day 4
  await pg.screenshot({ path: SH + 'd4audit.png' }); await btn('На брифинг'); await pg.screenshot({ path: SH + 'd4brief.png' }); await btn('За рабочий стол');
  await pg.evaluate(() => { const s = window.__S; const i = s.queue.findIndex(c => c.hints); window.__api.callClient(i); });
  await pg.waitForTimeout(300); await pg.screenshot({ path: SH + 'd4hint.png' }); await pg.locator('#tutNext').click(); await pg.waitForTimeout(200);
  await serveAll(); await btn('За рабочий стол'); await serveAll(); await btn('Вечер'); await btn('Домой'); await btn('Спать');
  await btn('За рабочий стол'); await serveAll(); await btn('За рабочий стол'); await pg.screenshot({ path: SH + 'd5pm.png' }); await serveAll(); await pg.screenshot({ path: SH + 'd5sum.png' });
  await btn('Вечер'); await pg.screenshot({ path: SH + 'audit5.png' }); await btn('Дальше'); await btn('Домой'); await pg.screenshot({ path: SH + 'bali1.png' }); await btn('Открыть кошелёк'); await pg.screenshot({ path: SH + 'bali2.png' });
  await btn('Дальше'); await pg.waitForTimeout(400); await pg.screenshot({ path: SH + 'jar.png' }); await btn('Конец недели'); await pg.click('#panel'); await pg.waitForTimeout(300); await pg.screenshot({ path: SH + 'end.png' });
  console.log('final', await S(), 'log', await pg.evaluate(() => window.__S.log.length));
  await snap(); if (process.env.QA_TEXTS) fs.writeFileSync(process.env.QA_TEXTS, TEXTS.join('\n=====\n'));
  console.log('ERRORS', errs);
  if (process.env.QA_COV) fs.writeFileSync(process.env.QA_COV, JSON.stringify(await pg.coverage.stopJSCoverage()));
  await b.close(); process.exit(errs.length ? 1 : 0);
})();
