// Сверка событий обеда и вечера: прототип (index.html) по tools/parity/events.json пишет эталон events_expected.json.
//   node tools/parity/events_trace.js           — пересчитать эталон
//   node tools/parity/events_trace.js --check   — сравнить с сохранённым (код выхода 1 при расхождении)
// Тот же файл гоняет тест Unity (EventParityTests): реплика, подписи, текст исхода и состояние после — должны совпасть.
const fs = require('fs'), path = require('path');
const { load } = require('./vmload');
const ROOT = path.join(__dirname, '..', '..');
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, 'events.json'), 'utf8'));
const canon = v => Array.isArray(v) ? '[' + v.map(canon).join(',') + ']' : v && typeof v === 'object' ? '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}' : JSON.stringify(v === undefined ? null : v);
const ctx = load(path.join(ROOT, 'index.html')); const g = ctx.__get;
g(`setActOrder = () => {}; renderTop = () => {}; renderWall = () => {}; renderAll = () => {}`);
const NORM = `(() => { const fx = S.fx, unhtml = h => { const m = /<span class="([^"]*)">([\\s\\S]*)<\\/span>/.exec(h); return m ? m[1] + '|' + m[2].replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&') : h; };
  return { money: S.bali, rep: Math.round(S.rep * 1000) / 1000, life: S.life, flags: Object.keys(S.flags).filter(k => S.flags[k] === true).sort(),
    vals: Object.fromEntries(Object.entries(S.flags).filter(([k, v]) => typeof v === 'string')), posters: S.flags.posters || [],
    next: { clients: S.next.clients, pat: S.next.pat || 0, missFirst: !!S.next.missFirst, rep: S.next.rep || 0, brief: S.next.brief.map(unhtml) },
    sched: S.sched.map(x => [x.day, x.kind, x.type || '', x.amount || 0]), invite: S.invite ? S.invite.place + '|' + S.invite.id : null, forced: S.forced.map(f => f.loc + '|' + f.id),
    extraHalf: S.extraHalf, cat: !!S.cat, missOne: !!S.missOne, rumorToday: S.rumorToday || null, salaryMul: S.salaryMul || 0, salaryCut: !!S.salaryCut, autofill: S.autofillUntil || 0,
    cb: [S.cbFrom || 0, S.cbTo || 0], auditBoost: S.auditBoost || 0, shadow: S.shadowToday, dream: !!S.dream, bossCalled: !!S.bossCalled, swap: !!S.swapBtns,
    fx: { calm: !!fx.calm, repX2: !!fx.repX2, bribeX: fx.bribeX, noFraud: !!fx.noFraud }, carry: { noMath: !!S.carry.noMath, hardMath: !!S.carry.hardMath },
    frauds: S.later.filter(c => !c.honest).length, ach: (store.get('bc_ach') || []).slice().sort() }; })()`;
const out = {};
for (const [kind, src] of [['lunch', 'DS.lunch.events'], ['evening', 'DS.evening.events']]) {
  const evs = g(src);
  evs.forEach((e, ei) => cfg.states.forEach((st, si) => cfg.rands.forEach(r => {
    ctx.__rand = () => r;
    const reset = () => g(`S.hero = { first: 'Тест', last: 'Тестов', gender: '${st.gender}', look: HERO_LOOK }; Object.assign(S, { day: ${cfg.day}, bali: ${st.money}, rep: ${st.rep}, life: 0, outs: 0,
      flags: Object.fromEntries(${JSON.stringify(st.flags)}.map(k => [k, true])), fx: { calm: false, repX2: false, bribeX: 1, noFraud: false, noMath: false, hardMath: false }, carry: {}, next: { clients: [], brief: [] },
      sched: [], invite: null, forced: [], extraHalf: [], cat: false, missOne: false, rumorToday: null, rumorPick: null, salaryMul: 0, salaryCut: false, autofillUntil: 0, swapBtns: false, cbFrom: 0, cbTo: 0,
      auditBoost: 0, shadowToday: 0, shadowTotal: 0, dream: false, bossCalled: false, bossAnswer: 'motley', treat: false,
      results: ${st.good ? "[{res:'ok'},{res:'caught'},{res:'error'}]" : "[{res:'error'},{res:'ok'},{res:'left'}]"},
      later: [genericClient('card', true), Object.assign(genericClient('card', true), { honest: false, fraud: 'photo' })] }); store.set('bc_ach', []);`);
    const ev = `${src}[${ei}]`;
    reset();
    const line = g(`evLine(${ev})`);
    const opts = g(`${ev}.opts.length`);
    const res = [];
    for (let i = 0; i < opts; i++) {
      reset();
      const o = `${ev}.opts[${i}]`;
      const shown = g(`!${o}.show || evCond(${o}.show)`), label = g(`evLabel(${o})`);
      let text = null, cook = null;
      if (shown) { const x = g(`(() => { const x = {}; const t = evRun(${o}, x); return { t, c: x.cook || null }; })()`); text = x.t; cook = x.c; }
      res.push({ label, shown, text, cook, state: shown ? JSON.parse(JSON.stringify(g(NORM))) : null });
    }
    out[`${kind}/${e.place}/${e.id}/${si}/${r}`] = canon({ line, opts: res });
  })));
}
const file = path.join(__dirname, 'events_expected.json');
if (process.argv.includes('--check')) {
  const old = JSON.parse(fs.readFileSync(file, 'utf8')); const bad = Object.keys(out).filter(k => old[k] !== out[k]);
  if (bad.length || Object.keys(old).length !== Object.keys(out).length) { console.log('Эталон событий устарел:', bad.slice(0, 5)); process.exit(1); }
  console.log(`Эталон событий актуален: ${Object.keys(out).length} случаев`);
} else { fs.writeFileSync(file, JSON.stringify(out, null, 1) + '\n'); console.log(`Записано ${Object.keys(out).length} случаев → ${path.relative(ROOT, file)}`); }
