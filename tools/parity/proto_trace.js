// Сверка Core с прототипом: прогоняет scenarios.json на index.html и пишет эталон expected.json.
//   node tools/parity/proto_trace.js           — пересчитать эталон
//   node tools/parity/proto_trace.js --check   — сравнить с сохранённым эталоном (код выхода 1 при расхождении)
// Тот же файл сценариев гоняет тест Unity (ParityTests): реплики, сообщения и числа должны совпасть.
const fs = require('fs'), path = require('path');
const { load } = require('./vmload');
const ROOT = path.join(__dirname, '..', '..');
const scen = JSON.parse(fs.readFileSync(path.join(__dirname, 'scenarios.json'), 'utf8')).scenarios;

function run(sc) {
  const ctx = load(path.join(ROOT, 'index.html'));
  const g = ctx.__get;
  ctx.__rand = () => sc.rand ?? 0;
  const lines = [], toasts = [];
  ctx.__line = l => { if (l) lines.push(String(l)); };
  ctx.__toast = (m, cls) => toasts.push(String(m));
  ctx.__mini = sc.mini || {};
  g(`{ const s0 = say; say = l => { __line(l); return s0(l); }; }`);
  g(`toast = (m, c) => __toast(m, c)`);
  g(`runMini = (c, done) => done(Object.assign({}, __mini))`);
  // lookAlike ищет «другой» знак циклом — при постоянной случайности он не кончится; адрес в сверку не входит
  g(`lookAlike = a => { const p = a.split(' '); p[1] = p[1].split('').map(ch => HEXD[(HEXD.indexOf(ch) + 3) % HEXD.length]).join(''); return p.join(' '); }`);
  // Новая игра с героем, затем нужный день: памятка и правила дня — как у игрока
  g(`newGame(); S.hero = { first: 'Тест', last: 'Тестов', gender: '${sc.gender || 'm'}', look: HERO_LOOK };`);
  g(`S.day = ${sc.day}; S.rep = ${sc.rep ?? 50}; S.bali = ${sc.money ?? 0}; startDay(); S.bribeSum = ${sc.bribeSum ?? 0};`);
  g(`if (TUT) tutStop(); S.phase = 'shift'; S.half = 0; S.queue = []; S.later = []; S.cur = null;`);
  ctx.__spec = sc.client;
  // Неделя 1 и обычные услуги — w1c; вклад, крипта, ячейка — c2Client; VIP — vipClient. Темперамент — из сценария.
  g(`{ const o = __spec; let c;
    if (o.vip != null) c = vipClient(o.vip);
    else if (C2_TRICKS[o.svc]) {
      c = c2Client(o.svc, o.trick || null); c.gender = o.g || 'm';
      if (o.svc === 'deposit' && o.amount) { const f = c.docs.find(d => d.type === 'form'); f.amount = String(o.amount); c.expected.amount = String(o.amount); }
      const amt = c.expected.amount ? money(c.expected.amount) : '';
      c.lines = { hello: (o.hello || pick(CAMP.hello[o.svc])).replace('{amount}', amt), ask: o.ask || pick(GEN.ask), ok: pick(GEN.ok), no: pick(GEN.no), err: pick(GEN.err) };
      if (o.q2) c.lines.q2 = o.q2;
      Object.keys(c.lines).forEach(k => c.lines[k] = genderize(c.lines[k], c.gender));
    } else c = w1c(o);
    if (o.corrupt != null) c.corrupt = o.corrupt;
    if (o.out) c.out = o.out;
    if (o.temper) c.temper = o.temper;
    c.patience = 100; S.queue.unshift(c); callClient(0); }`);
  const c0 = g('S.cur');
  const rep0 = g('S.rep'), bali0 = g('S.bali');
  lines.length = 0; toasts.length = 0;
  lines.push(c0.lines.hello);
  for (const a of sc.actions) {
    const [k, v] = a.split(':');
    if (k === 'ask') g('ask()');
    else if (k === 'bribe') g(`decide('shadow'); shadowWith(${Number(v)})`);
    else if (k === 'refuse') g(`refuseWith('${v}')`);
    else if (k === 'fill') g(`S.op = S.cur.service; S.inputs = Object.assign({}, S.cur.expected)`);
    else if (k === 'op') g(`S.op = '${v}'`);
    else if (k === 'input') { const [f, val] = v.split('='); g(`S.inputs['${f}'] = ${JSON.stringify(val)}`); }
    else if (k === 'do') g(`decide('do')`);
    else if (k === 'wait') g(`tick(${Number(v)})`);
    else if (k === 'uv') g(`S.cur.docs.forEach(d => { if (d.type === 'bill') d.revealed = true; })`);
    else throw new Error('действие? ' + a);
  }
  const res = g('S.results'), c = c0;
  const sp = x => x.replace(/\u00a0/g, ' ');
  return {
    lines: lines.map(sp), toasts: toasts.map(sp),
    result: res.length ? res[res.length - 1].res : null,
    rep: Math.round((g('S.rep') - rep0) * 1000) / 1000, money: g('S.bali') - bali0,
    patience: Math.round(c.patience * 1000) / 1000, done: g('S.doneToday'), audit: !!g('S.auditForce'),
  };
}

const out = {};
for (const sc of scen) out[sc.id] = run(sc);
const file = path.join(__dirname, 'expected.json');
if (process.argv.includes('--check')) {
  const old = JSON.parse(fs.readFileSync(file, 'utf8')); let bad = 0;
  for (const id in out) if (JSON.stringify(out[id]) !== JSON.stringify(old[id])) { bad++; console.log('РАСХОЖДЕНИЕ', id, '\n  было ', JSON.stringify(old[id]), '\n  стало', JSON.stringify(out[id])); }
  console.log(bad ? `Эталон устарел: ${bad}` : `Эталон актуален: ${Object.keys(out).length} сценариев`); process.exit(bad ? 1 : 0);
}
fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n');
console.log(`expected.json: ${Object.keys(out).length} сценариев`);
for (const id in out) console.log(id, JSON.stringify(out[id]));
