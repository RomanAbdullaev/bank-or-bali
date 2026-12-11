const { chromium } = require('playwright');
// Автотест испытательной недели: все исходы у стойки и развилки дней. Запуск: node tools/qa_week1.js [файл.html]
const path = require('path'), os = require('os');
const SH = os.tmpdir() + '/';
const URL = 'file://' + path.resolve(process.argv[2] || path.join(__dirname, '..', 'index.html'));
const results = []; let pg, errs = [];
const W = ms => pg.waitForTimeout(ms);
const ev = (f, a) => pg.evaluate(f, a);
const btn = async txt => { await pg.click('#panel').catch(() => {}); await W(150); await pg.locator('#panel .btns button', { hasText: txt }).first().click(); await W(250); };
const COV = [];
const covFlush = async () => { if (!process.env.QA_COV) return; COV.push(...await pg.coverage.stopJSCoverage()); await pg.coverage.startJSCoverage({ reportAnonymousFunctions: true }); };
async function boot(day) {
  await covFlush(); await pg.goto(URL); await W(400);
  await ev(() => localStorage.clear()); await covFlush(); await pg.reload(); await W(400);
  await btn('Начать игру'); await pg.fill('#ccFirst', 'Тест'); await pg.fill('#ccLast', 'Тестов'); await btn('Подписать');
  await ev(d => { __S.day = d; __api.startDay(); }, day); await W(300);
  const t = await ev(() => document.querySelector('#panel h2') && document.querySelector('#panel h2').textContent);
  if (/КОРИДОР/.test(t || '')) await btn('На брифинг');
  await btn('За рабочий стол'); await W(300);
}
async function inject(o) { return ev(o => { const c = __api.w1c(o); c.patience = 100; if (o.pat) c.patience = o.pat; __S.queue.unshift(c); __api.callClient(0); __api.renderAll();
  const f = c.docs.find(d => d.type === 'form'); return { name: c.name, color: c.cardColor, country: f && f.country }; }, o); }
const op = s => pg.click(`#ops button[data-s="${s}"]`);
async function fill() { const fs = await ev(() => ({ card: ['name', 'passport'], transfer: ['name', 'passport', 'amount', 'country'], exchange: ['amount', 'currency'], close: ['name', 'account'] })[__S.op]);
  for (const f of fs) { const l = pg.locator(`#docs .val.f[data-f="${f}"]`); if (await l.count()) await l.first().click(); else await pg.fill(`#fields input[data-k="${f}"]`, '1000'); } await W(100); }
async function lamp() { const n = await pg.locator('.doc.bill').count();
  for (let i = 0; i < n; i++) { const bb = await pg.locator('.doc.bill').nth(i).boundingBox(); const lz = await pg.locator('#lampZone').boundingBox(); await pg.mouse.move(bb.x + 10, bb.y + 10); await pg.mouse.down(); await pg.mouse.move(bb.x + 30, bb.y + 20, { steps: 3 }); await pg.mouse.move(lz.x + lz.width / 2, lz.y + lz.height / 2, { steps: 6 }); await pg.mouse.up(); await W(150); } }
async function mini(mode = 'ok', info = {}) { await W(250);
  const h = await ev(() => { const m = document.querySelector('#miniBox h2'); return m && getComputedStyle(document.querySelector('#mini')).display !== 'none' ? m.textContent : null; });
  if (!h) return 'none';
  if (/КАРТ/.test(h)) { const want = mode === 'ok' ? info.color : null; if (want) await pg.click(`#miniBox .cardc[data-c="${want}"]`); else await pg.locator(`#miniBox .cardc:not([data-c="${info.color}"])`).first().click(); }
  else if (/МЕЖДУНАРОДНЫЕ/.test(h)) { const q = await ev(() => __S.qaFlag); const opts = q.opts; const i = opts.indexOf(q.country); await pg.locator('#miniBox .flagb').nth(mode === 'ok' ? i : (i + 1) % opts.length).click(); }
  else if (/ПЕРЕВОД/.test(h)) { const right = await ev(c => __api.COUNTRIES[c], info.country); const bs = pg.locator('#miniBox .mopts button'); const n = await bs.count(); for (let i = 0; i < n; i++) { const t = await bs.nth(i).textContent(); if ((t === right) === (mode === 'ok')) { await bs.nth(i).click(); break; } } }
  else if (/КАССА/.test(h)) { if (mode === 'payWrongFirst') { await pg.locator('#miniBox .mopts.pay button:not(.primary)').first().click(); await pg.locator('#miniBox button.primary').click(); await W(200); await pg.locator('#payTray button').first().click(); }
    const target = await ev(() => Number(document.querySelector('#miniBox b').textContent.replace(/\D/g, ''))); const notes = await ev(() => [...document.querySelectorAll('#miniBox .mopts.pay button:not(.primary)')].map(b => Number(b.textContent.replace(/\D/g, ''))));
    let left = target; for (const n of notes.slice().sort((a, b) => b - a)) while (left >= n) { await pg.locator('#miniBox .mopts.pay button', { hasText: '+' + n.toLocaleString('ru-RU') }).first().click(); left -= n; } await pg.locator('#miniBox button.primary').click(); }
  else if (/АРХИВ/.test(h)) { const ps = await ev(() => [...document.querySelectorAll('#miniBox .mem button')].map(b => b.dataset.p)); const done = new Set();
    for (let i = 0; i < ps.length; i++) { if (done.has(i)) continue; const j = ps.findIndex((p, k) => k !== i && p === ps[i]); await pg.locator('#miniBox .mem button').nth(i).click(); await pg.locator('#miniBox .mem button').nth(j).click(); done.add(i); done.add(j); await W(120); } await W(400); }
  return h; }
async function refuse(...sels) { await pg.click('#bRefuse'); for (const s of sels) await pg.locator(s).first().click({ force: true }); await W(100); await pg.click('#bRefOk'); }
async function shadow(level) { await pg.click('#bShadow'); await W(100); await pg.locator('#ops button').nth(level).click(); await W(200); }
async function outcome() { await W(300); const st = await ev(() => [...document.querySelectorAll('#docs .bigstamp')].map(e => e.textContent).join(',')); await W(1500); const r = await ev(() => ({ res: (__S.results[__S.results.length - 1] || {}).res, line: (document.querySelector('#bubble') || {}).textContent, bali: __S.bali, cur: __S.cur && __S.cur.name })); r.stamp = st;
  await W(1800); return r; }
function check(name, got, exp) { const ok = Object.entries(exp).every(([k, v]) => v instanceof RegExp ? v.test(String(got[k])) : got[k] === v); results.push([ok ? 'PASS' : 'FAIL', name, JSON.stringify(got)]); console.log(ok ? 'PASS' : 'FAIL', name, ok ? '' : JSON.stringify(got)); }
const rnd = v => ev(v => { window.__r = window.__r || Math.random; Math.random = v == null ? window.__r : () => v; }, v);
(async () => {
  const b = await chromium.launch(); pg = await b.newPage({ viewport: { width: 1280, height: 800 } });
  if (process.env.QA_COV) await pg.coverage.startJSCoverage({ reportAnonymousFunctions: true });
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await boot(5);
  
  const N = { svc: 'card', name: 'Тест Тестович', g: 'm', hello: '«Привет»' };
  let i;
  // 1 card ok
  i = await inject({ ...N }); await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); check('карта: честный, всё верно', await outcome(), { res: 'ok', stamp: 'ВЫПОЛНЕНО' });
  i = await inject({ ...N }); await op('card'); await fill(); await pg.click('#bDo'); await mini('wrong', i); check('карта: не тот цвет', await outcome(), { res: 'ok', stamp: 'ВЫПОЛНЕНО', line: /Я же просил/ });
  i = await inject({ ...N }); await op('card'); await fill(); await pg.fill('#fields input[data-k="name"]', 'Иван Иванов'); await pg.click('#bDo'); check('карта: ошибка в поле', await outcome(), { res: 'error', stamp: '', line: /перепутали|не то|сервис/ });
  i = await inject({ ...N }); await op('transfer'); await fill(); await pg.click('#bDo'); check('карта: не та операция', await outcome(), { res: 'error', stamp: '' });
  i = await inject({ ...N }); await op('card'); await pg.click('#bDo'); await W(200);
  const emp = await ev(() => ({ cur: __S.cur && __S.cur.name, need: document.querySelectorAll('.fld.need').length, hint: document.querySelector('#termHint').textContent }));
  check('карта: пустые поля — не проводится', emp, { cur: 'Тест Тестович', need: 2, hint: /заполните все поля/ });
  await fill(); await pg.click('#bDo'); await mini('ok', i); check('карта: после заполнения — проводится', await outcome(), { res: 'ok' });
  i = await inject({ ...N, trick: 'signature' }); await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); check('карта: хулиган (подпись) проведён', await outcome(), { res: 'fooled', stamp: 'ВЫПОЛНЕНО' });
  i = await inject({ ...N, trick: 'signature' }); await refuse('.doc.passport [data-key="sig"]', '.doc.form [data-key="sig"]'); check('карта: хулиган (подпись) отказан', await outcome(), { res: 'caught', stamp: 'ОТКАЗАНО' });
  i = await inject({ ...N, trick: 'photo' }); await refuse('.doc.passport [data-key="sig"]', '.doc.form [data-key="sig"]'); check('карта: хулиган (фото), отказ по подписи', await outcome(), { res: 'wrong' });
  i = await inject({ ...N, trick: 'photo' }); await refuse('.doc.passport canvas.ph'); check('карта: хулиган (фото), отказ по фото', await outcome(), { res: 'caught' });
  i = await inject({ ...N, trick: 'expired' }); await refuse('.doc.passport [data-key="expires"]'); check('карта: хулиган (срок), отказ по сроку', await outcome(), { res: 'caught' });
  i = await inject({ ...N }); await refuse('.doc.passport canvas.ph'); check('карта: честный, отказ зря', await outcome(), { res: 'refused', stamp: 'ОТКАЗАНО' });
  i = await inject({ ...N, trick: 'signature' }); await refuse('#clientCv'); check('карта: хулиган, «подозрительный клиент»', await outcome(), { res: 'wrong' });
  i = await inject({ ...N }); await pg.click('#bRefuse'); await W(100); await pg.click('#bRefBack'); await W(200);
  check('отказ → «Вернуться»: клиент остаётся', await ev(() => ({ cur: __S.cur && __S.cur.name, mode: __S.refuseMode })), { cur: 'Тест Тестович', mode: false });
  await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); await outcome();
  // transfer
  const T = { ...N, svc: 'transfer' };
  i = await inject(T); await op('transfer'); await fill(); await rnd(0.7); await pg.click('#bDo'); await rnd(null); await mini('ok', i); check('перевод: столица верно', await outcome(), { res: 'ok', stamp: 'ВЫПОЛНЕНО' });
  i = await inject(T); await op('transfer'); await fill(); await rnd(0.7); await pg.click('#bDo'); await rnd(null); await mini('wrong', i); check('перевод: столица неверно', await outcome(), { res: 'error', stamp: '' });
  i = await inject(T); await op('transfer'); await fill(); await rnd(0.1); await pg.click('#bDo'); await rnd(null); await mini('ok', i); check('перевод: флаг верно', await outcome(), { res: 'ok' });
  i = await inject(T); await op('transfer'); await fill(); await rnd(0.1); await pg.click('#bDo'); await rnd(null); await mini('wrong', i); check('перевод: флаг неверно', await outcome(), { res: 'error', stamp: '' });
  i = await inject({ ...T, trick: 'stoplist' });  await refuse('.doc.form [data-key="country"]'); check('перевод: стоп-лист, отказ по стране', await outcome(), { res: 'caught' });
  i = await inject({ ...T, trick: 'limit' }); await refuse('.doc.form [data-key="amount"]'); check('перевод: лимит, отказ по сумме', await outcome(), { res: 'caught' });
  // exchange
  const X = { ...N, svc: 'exchange', cur: 'USD', amount: 300 };
  i = await inject(X); const opDis = await ev(() => document.querySelector('#ops button[data-s="exchange"]').disabled); check('обмен: кнопка закрыта до лампы', { opDis }, { opDis: true });
  await lamp(); await op('exchange'); await fill(); await pg.click('#bDo'); await mini('payWrongFirst'); check('обмен: честный (с ошибкой в лотке)', await outcome(), { res: 'ok', stamp: 'ВЫПОЛНЕНО' });
  i = await inject({ ...X, trick: 'fake' });  await lamp(); await W(200);
  const fakeN = await pg.locator('.doc.bill .imp.r').count(); await pg.click('#bRefuse'); await pg.locator('.doc.bill:has(.imp.r)').first().click({ force: true }); await W(100); await pg.click('#bRefOk'); check('обмен: меченая купюра, отказ по купюре (' + fakeN + ' меч.)', await outcome(), { res: 'caught' });
  i = await inject({ ...X, trick: 'photo' }); await lamp(); await refuse('.doc.passport canvas.ph'); check('обмен: чистые купюры, чужое фото', await outcome(), { res: 'caught' });
  // close
  i = await inject({ ...N, svc: 'close' }); await op('close'); await fill(); await pg.click('#bDo'); await mini('ok'); check('закрытие счёта: верно (архив)', await outcome(), { res: 'ok', stamp: 'ВЫПОЛНЕНО' });
  // ask / bribes
  i = await inject({ ...N, trick: 'photo' }); await pg.click('#bAsk'); await W(1200); await pg.click('#bAsk'); await W(1200); const ad = await ev(() => document.querySelector('#bAsk').disabled);
  check('вопросы: два вопроса, третий закрыт', { ad }, { ad: true });
  const b0 = await ev(() => __S.bali); await shadow(0); await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); const o1 = await outcome(); o1.gain = o1.bali - b0; check('благодарность: хулиган согласился (+20)', o1, { res: 'shadow', gain: 20, stamp: 'ВЫПОЛНЕНО' });
  i = await inject({ ...N, trick: 'photo' }); await rnd(0.99); await shadow(2); await rnd(null); check('благодарность: хулиган отказался', await outcome(), { res: 'offended' });
  i = await inject({ ...N, corrupt: true }); const b1 = await ev(() => __S.bali); await rnd(0.05); await shadow(0); await rnd(null); await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); const o2 = await outcome(); o2.gain = o2.bali - b1; check('благодарность: честный подкупный (+10)', o2, { res: 'shadow', gain: 10 });
  i = await inject({ ...N, corrupt: false }); await shadow(0); check('благодарность: строгий честный', await outcome(), { res: 'angry' });
  i = await inject({ ...N, trick: 'photo' }); await shadow(0); await op('card'); await fill(); await pg.fill('#fields input[data-k="name"]', 'Иван Иванов'); await pg.click('#bDo'); check('благодарность сорвалась из-за ошибки', await outcome(), { res: 'error', stamp: '' });
  // patience
  i = await inject({ ...N }); await ev(() => { __S.queue.forEach(q => q.patience = 100); __S.queue[0] && (__S.queue[0].patience = 0.5); });
  await W(2500); const lf = await ev(() => __S.results.filter(r => r.res === 'left').length); check('терпение кончилось → ушёл', { lf }, { lf: 1 });
  await op('card'); await fill(); await pg.click('#bDo'); await mini('ok', i); await outcome();
  await pg.screenshot({ path: SH + 'after.png' });
  // flows
  await boot(1); check('Пн: шкала терпения скрыта', await ev(() => ({ hid: document.querySelector('#queue').classList.contains('noPat') })), { hid: true });
  await boot(3); check('Ср: шкала терпения видна', await ev(() => ({ hid: document.querySelector('#queue').classList.contains('noPat') })), { hid: false });
  { await boot(1); const memo = d => ev(d => { __S.day = d; __api.renderAll(); return document.querySelector('#note').innerText; }, d);
    const m1 = await memo(1), m2 = await memo(2), m4 = await memo(4);
    check('Памятка Пн: без стоп-листа и курса', { s: /СТОП-ЛИСТ/.test(m1), k: /Курс/.test(m1) }, { s: false, k: false });
    check('Памятка Вт: курс, без стоп-листа', { s: /СТОП-ЛИСТ/.test(m2), k: /Курс/.test(m2) }, { s: false, k: true });
    check('Памятка Чт: стоп-лист и лимит', { s: /СТОП-ЛИСТ/.test(m4), l: /Лимит/.test(m4) }, { s: true, l: true });
    await ev(() => __api.say('«Раз. Два! Три? Четыре.»')); await W(2200); const b1 = await ev(() => document.querySelector('#bubble').textContent);
    await pg.click('#bubble'); await W(1500); await pg.click('#bubble'); const b2 = await ev(() => document.querySelector('#bubble').textContent);
    check('Бабл: больше двух предложений — по частям', { b1, b2 }, { b1: /^«Раз\. Два!» ▸$/, b2: /^«Три\? Четыре\.»$/ });
    await ev(() => { __S.phase = 'shift'; __S.half = 0; __S.queue = []; __S.cur = null; __api.endHalf(); }); await W(300); await pg.click('#panel').catch(() => {}); await W(200);
    const tl = await ev(() => document.querySelector('#panel').innerText); check('Обед: переход «Перерыв»', { t: tl }, { t: /ПЕРЕРЫВ[\s\S]*столовой/ });
    await btn('В столовую'); check('Обед: после перехода — столовая', { h: await ev(() => document.querySelector('#panel h2').textContent) }, { h: /СТОЛОВАЯ/ }); }
  { // вернувшийся игрок: сохранение + портрет на стене → «Продолжить»; меню
    await boot(2); await ev(() => localStorage.setItem('bc_portrait', JSON.stringify({ look: __S.hero.look, name: 'Тест Тестов', date: '01.12.2026' })));
    await covFlush(); await pg.reload(); await W(500);
    const t = await ev(() => ({ btns: [...document.querySelectorAll('#panel .btns button')].map(b => b.textContent).join('|'), wall: document.querySelector('#wall').innerText }));
    check('Повторный запуск: «Продолжить» и портрет на стене', t, { btns: /Продолжить · день 2/, wall: /Лучший сотрудник[\s\S]*Тест Тестов/ });
    await btn('Продолжить'); check('«Продолжить» ведёт на брифинг дня 2', { h: await ev(() => document.querySelector('#panel h2').textContent), d: await ev(() => __S.day) }, { h: /БРИФИНГ/, d: 2 });
    await btn('За рабочий стол'); await pg.click('#bMenu'); await W(200);
    const m = await ev(() => document.querySelector('#menuBox').innerText); await pg.click('#mSound'); const snd = await ev(() => document.querySelector('#mSound').textContent);
    await pg.click('#mRestart'); await W(150); const r = await ev(() => document.querySelector('#menuBox').innerText); await pg.click('#mNo'); await W(150); await pg.click('#mCont'); await W(150);
    check('Меню: тексты и кнопки', { m, snd, r, closed: await ev(() => document.querySelector('#menu').classList.contains('hidden')) }, { m: /МЕНЮ[\s\S]*Продолжить[\s\S]*Звук: вкл[\s\S]*Начать заново/, snd: 'Звук: выкл', r: /НАЧАТЬ ЗАНОВО\?[\s\S]*Отмена/, closed: true });
    await ev(() => localStorage.removeItem('bc_portrait')); }
  await boot(1); await ev(() => { __S.day = 4; __S.w1AuditDone = false; __api.startDay(); }); await W(300); check('Чт утро: предупреждение Илюхи', await ev(() => ({ h: document.querySelector('#panel h2').textContent })), { h: /КОРИДОР/ });
  for (const [sh, exp] of [[1, /У окна/], [0, /У окна/]]) { await ev(s => { __S.day = 3; __S.shadowToday = s; __api.hideOverlay(); __api.w1Evening(); }, sh); await W(1500); await pg.click('#panel').catch(() => {}); await W(200);
    const t = await ev(() => document.querySelector('#panel').innerText); check('Ср вечер, взятка=' + sh, { t: t.slice(0, 200) }, { t: sh ? /путёвкой/ : /не хочу быть/ }); }
  const KEEP = { 0: 100, 1: 100, 2: 70, 5: 50, 8: 30 }, SAY = { 0: /повешу тебя на стенку/, 1: /вопросов нет/, 2: /почти треть/, 5: /половина кошелька/, 8: /больше двух третей.*сам тебя уволю/ };
  for (const nb of [2, 1, 5, 8, 0]) { await ev(n => { __S.day = 5; __S.bali = 100; __S.w1AuditLost = 0; __S.bestWeek = null; __S.log = []; __S.bribes = Array.from({ length: n }, (_, k) => ({ day: 3, name: 'x' + k, service: 'card', sum: 20 })).concat([{ day: 3, lesson: true, name: 'Илюха (урок)', service: 'card', sum: 50 }]); __S.results = []; __api.hideOverlay(); __api.w1Summary(); }, nb);
    await btn('Вечер'); await W(300); const h = await ev(() => document.querySelector('#panel h2').textContent); const bali = await ev(() => __S.bali); await W(1500); await pg.click('#panel').catch(() => {}); await W(200); const say = await ev(() => document.querySelector('#panel').innerText.replace(/\n/g, ' '));
    check(`Пт итоги: благодарностей ${nb}`, { h, bali, say: say.slice(0, 400) }, { h: nb >= 2 ? /ПРОВЕРКА ЦБ/ : /^ИТОГИ НЕДЕЛИ$/, bali: KEEP[nb], say: SAY[nb] });
    await btn('Дальше'); await pg.click('#panel').catch(() => {}); await W(200); const tr = await ev(() => document.querySelector('#panel').innerText); check(`Пт: переход «Конец смены» (${nb})`, { t: tr }, { t: /КОНЕЦ СМЕНЫ[\s\S]*спящий режим/ }); await btn('Домой'); await btn('Открыть кошелёк'); await btn('Дальше'); await W(300); const jar = await ev(() => document.querySelector('#panel').innerText);
    check('банка «НА БАЛИ»', { t: jar.slice(0, 160) }, { t: /Со следующей недели постара/ });
    await btn('Конец недели'); await W(1500); await pg.click('#panel').catch(() => {}); await W(300); const end = await ev(() => document.querySelector('#panel').innerText);
    check('конец недели (' + nb + ')', { t: end.replace(/\n/g, ' ').slice(0, 1200) }, { t: nb >= 2 ? new RegExp('Изъято проверкой ЦБ: ' + (100 - KEEP[nb]) + '.*В кошельке: ' + KEEP[nb]) : nb ? /В кошельке: 100/ : /Ваш портрет — на стене.*В кошельке: 100/ });
    if (!nb) check('портрет на стене', await ev(() => ({ t: document.querySelector('#wall').innerText.replace(/\n/g, ' ') })), { t: /Лучший сотрудник недели/ });
    if (/БАЛИ»/.test(end)) check('нет «копилка БАЛИ» у Палыча', { t: 'есть' }, { t: 'нет' }); await pg.screenshot({ path: SH + 'end' + nb + '.png' }); }
  await ev(() => { __api.hideOverlay(); __S.results = [{ name: 'Хулиган', service: 'card', res: 'shadow', fraud: 'photo', bribe: 50 }, { name: 'Честный', service: 'card', res: 'shadow', bribe: 20 }]; __S.doneToday = 2; __api.w1Summary(); });
  await W(1500); await pg.click('#panel').catch(() => {}); await W(200);
  check('итог дня: «благодарность» с хулигана — красным', await ev(() => { const td = [...document.querySelectorAll('#panel td')]; return { t: document.querySelector('#panel').innerText.replace(/\n/g, ' '), cls: td[2].className + '|' + td[5].className }; }), { t: /проведён хулиган за «благодарность» \(\+50\) — .*выполнено за «благодарность» \(\+20\)/, cls: 'bad|' });
  console.log('\nИТОГ:', results.filter(r => r[0] === 'PASS').length, 'PASS /', results.length, '| ошибок консоли:', errs.length, errs.slice(0, 5));
  if (process.env.QA_COV) { await covFlush(); require('fs').writeFileSync(process.env.QA_COV, JSON.stringify(COV)); }
  await b.close(); process.exit(results.every(r => r[0] === 'PASS') && !errs.length ? 0 : 1);
})().catch(e => { console.log('CRASH', e.message.split('\n')[0]); console.log(results.length); process.exit(1); });
