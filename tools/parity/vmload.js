// Прототип (index.html) без браузера: скрипты в node:vm с заглушкой DOM. Нужен сверке Core с прототипом (tools/parity).
// ctx.__get('выражение') — вычислить в области видимости прототипа; Math.random задаётся снаружи (ctx.__rand).
const fs = require('fs'), vm = require('vm');
function stub(name) {
  const f = function () { return stub(name + '()'); };
  return new Proxy(f, {
    get(t, p) {
      if (p === Symbol.toPrimitive) return () => '';
      if (p === Symbol.iterator) return function* () {};
      if (p === 'length') return 0;
      if (p === 'textContent' || p === 'innerHTML' || p === 'value' || p === 'className') return '';
      if (p === 'style' || p === 'dataset' || p === 'classList') return stub(name + '.' + String(p));
      if (p === 'then') return undefined;
      return stub(name + '.' + String(p));
    },
    set() { return true; }, apply() { return stub(name + '()'); }, construct() { return stub('new ' + name); },
  });
}
function load(file) {
  const html = fs.readFileSync(file, 'utf8');
  const seed = (html.match(/<script id="seed" type="application\/json">([\s\S]*?)<\/script>/) || [])[1] || '{"chars":[]}';
  const data = (html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/) || [])[1] || '{}';
  const scripts = [...html.matchAll(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  const store = {};
  const document = stub('document');
  const ctx = {
    console, Math: Object.assign(Object.create(Math), { random: () => ctx.__rand() }), JSON, Date, Object, Array, String, Number, Boolean, RegExp, Set, Map, Promise, Error, Symbol, parseInt, parseFloat, isNaN, Intl,
    setTimeout: (fn) => { ctx.__timers.push(fn); return ctx.__timers.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {}, requestAnimationFrame: () => 0, performance: { now: () => 0 },
    localStorage: { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; }, clear() {} },
    document: new Proxy({}, { get(t, p) {
      if (p === 'getElementById') return id => id === 'seed' ? { textContent: seed } : id === 'data' ? { textContent: data } : stub('#' + id);
      if (p === 'addEventListener') return (ev, fn) => { if (ev === 'DOMContentLoaded') ctx.__boot = fn; };
      return document[p];
    } }),
    navigator: stub('navigator'), location: { href: 'file:///index.html', search: '', hash: '' }, AudioContext: undefined, webkitAudioContext: undefined,
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => stub('cs'), matchMedia: () => ({ matches: false, addEventListener() {} }),
    Image: function () { return stub('img'); }, Blob: function () {}, URL: { createObjectURL: () => '' }, fetch: () => new Promise(() => {}),
  };
  ctx.__rand = Math.random; ctx.__timers = [];
  ctx.window = ctx; ctx.globalThis = ctx; ctx.self = ctx;
  vm.createContext(ctx);
  // const на верхнем уровне скрипта не попадает в ctx — склеиваем все скрипты в один и добавляем «экспорт»
  let src = scripts.join('\n;\n').replace('const say = line =>', 'let say = line =>');
  const k = src.lastIndexOf('});');
  src = src.slice(0, k) + '\nglobalThis.__get = n => eval(n);\n' + src.slice(k);
  vm.runInContext(src, ctx, { filename: 'index.html' });
  ctx.__boot();
  return ctx;
}
module.exports = { load };

