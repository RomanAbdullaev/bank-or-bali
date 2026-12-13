// Бот для tools/play_campaign.js: один шаг игры за вызов. Подключается в страницу через addInitScript.
window.__botStep = function (st) {
  const S = window.__S, A = window.__api, $ = id => document.getElementById(id);
  const R = () => Math.random();
  const panel = $('panel');
  if (!$('overlay').classList.contains('hidden')) {
    const box = panel.querySelector('.btns'); const txt = panel.innerText;
    if (/undefined|NaN|\[object /.test(txt)) return 'BAD: ' + txt.slice(0, 160).replace(/\n/g, ' ');
    if (!box || box.style.visibility === 'hidden') { panel.click(); return 'type'; }
    const btns = [...box.querySelectorAll('button')]; const h = (panel.querySelector('h1, h2') || {}).textContent || '';
    const by = re => btns.find(x => re.test(x.textContent));
    if (by(/Сыграть снова/)) return 'END:' + (panel.querySelector('h1') || {}).textContent;
    let b = null;
    if (/^ВЕЧЕР · ДЕНЬ/.test(h) && btns.length >= 3) {
      S.botTry = (S.botTry || 0) + 1;
      const go = R() < st.out ? ['Кино', 'Кафе', 'Друзья'].sort(() => R() - 0.5) : ['Квартира'];
      b = S.botTry > 6 ? btns[Math.floor(R() * btns.length)] : by(new RegExp('^' + go[0]));
    } else S.botTry = 0;
    if (!b && /КАБИНЕТ ПАЛЫЧА/.test(h)) b = (st.buys && by(/Купить путёвку/)) || (st.quits && by(/Уволиться/)) || by(/Подписать/);
    if (!b && /ЗВОНОК/.test(h)) b = st.thai ? by(/Таиланд/) : by(/Отказаться/);
    if (!b) b = btns.find(x => x.classList.contains('primary')) || btns[Math.floor(R() * btns.length)];
    b.click(); return 'ov:' + h;
  }
  if (S.mini) return solveMini(st);
  if (S.phase !== 'shift' || S.busy) return 'wait';
  if (!S.cur) { if (S.queue.length) { A.callClient(0); return 'call'; } return 'wait'; }
  const c = S.cur;
  c.docs.forEach(d => { if (d.type === 'bill') d.revealed = true; });
  if (c.choices) { A.chooseUnique(0); return 'uniq'; }
  if (c.botRoll == null) c.botRoll = R();
  const cool = st.smart && A.heatSignal() >= (st.thai && S.day >= 11 && S.day <= 15 ? 1 : 2); // умный жадный читает сигналы
  if (st.bribe && !cool && c.deal == null && !c.botBribe && (c.vip ? !c.honest : R() < st.bribe)) { c.botBribe = 1; A.shadowWith(st.level); return 'bribe'; }
  if (c.deal == null && !c.honest && c.botRoll < st.acc) { A.refuseWith(c.fraud); return 'refuse'; }
  S.op = c.service; S.inputs = Object.assign({}, c.expected);
  if (c.honest && c.botRoll > st.acc && !c.vip) { const k = Object.keys(S.inputs)[0]; if (k) S.inputs[k] = 'ошибка'; }
  A.decide('do'); return 'do:' + c.service;
};
function solveMini(st) {
  const S = window.__S, A = window.__api, c = S.cur, m = document.getElementById('miniBox'); const h = (m.querySelector('h2') || {}).textContent || '';
  const click = el => { if (el) { el.click(); return true; } return false; };
  if (/КАРТ/.test(h)) { const ban = S.memo && S.memo.color; click((c.cardColor !== ban && m.querySelector(`.cardc[data-c="${c.cardColor}"]`)) || [...m.querySelectorAll('.cardc')].find(b => b.dataset.c !== ban)); return 'mini'; } // запрещённый цвет — выдаём другой
  if (/МЕЖДУНАРОДНЫЕ/.test(h)) { const q = S.qaFlag; const i = q ? q.opts.indexOf(q.country) : 0; click(m.querySelectorAll('.flagb')[Math.max(0, i)]); return 'mini'; }
  if (/ПЕРЕВОД/.test(h)) { const right = A.COUNTRIES[c.country]; const bs = [...m.querySelectorAll('.mopts button')]; click(bs.find(x => x.textContent === right) || bs[0]); return 'mini'; }
  if (/КАССА/.test(h)) { const target = Number(m.querySelector('b').textContent.replace(/\D/g, '')); const notes = [...m.querySelectorAll('.mopts.pay button:not(.primary)')];
    const tray = [...m.querySelectorAll('#payTray button')]; tray.forEach(x => x.click());
    let left = target; notes.map(x => [x, Number(x.textContent.replace(/\D/g, ''))]).sort((a, b) => b[1] - a[1]).forEach(([x, n]) => { while (left >= n) { x.click(); left -= n; } });
    click(m.querySelector('button.primary')); return 'mini'; }
  if (/АРХИВ/.test(h)) { const bs = [...m.querySelectorAll('.mem button')]; const open = bs.filter(x => !x.classList.contains('done'));
    if (!open.length) return 'mini-wait'; const a = open[0]; const z = open.slice(1).find(x => x.dataset.p === a.dataset.p); a.click(); if (z) z.click(); return 'mini-wait'; }
  if (/СЧЁТНАЯ/.test(h)) { const bs = [...m.querySelectorAll('#cmB button')]; if (!bs.length) return 'mini-wait';
    const ref = bs.find(x => /Отказать/.test(x.textContent)); if (ref) { click(c.botRoll < st.acc ? ref : bs.find(x => /Провести/.test(x.textContent))); return 'mini'; }
    click(bs[0]); return 'mini-wait'; }
  if (/ОПИСЬ/.test(h)) { const want = c.items.map(i => window.__api.CAMP().items[i][0]); const filled = m.querySelectorAll('.slot.on').length; if (filled >= want.length) return 'mini-wait';
    click([...m.querySelectorAll('.invbox button')].find(x => Number(x.dataset.ix) === c.items[filled] && !x.disabled)); return 'mini-wait'; } // кнопки — картинки, ищем по номеру вещи
  click(m.querySelector('.mopts button')); return 'mini-wait';
}
