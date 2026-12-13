// Вырезает из тестовой сборки всё, чего нет в испытательной неделе: спящий код недели 2+, Редакцию,
// тексты будущих событий, лишних персонажей из seed и комментарии. index.html не меняется.
//
//   node tools/strip_test_build.js strip <cov.json>... < in.html > out.html   — по карте покрытия
//   node tools/strip_test_build.js clean < in.html > out.html                 — комментарии + проверка
//
// Карта покрытия — от автотестов (QA_COV=… node tools/qa_week1.js / play_week1.js). Функция вырезается,
// только если автотесты её ни разу не вызвали и она лежит в «спящем» разделе (или в списке EXTRA_FNS).
// Вызывает tools/build_test_html.py; руками запускать не нужно.
const fs = require('fs');
let ts;
try { ts = require('typescript'); } catch (e) {
  try { ts = require('/opt/node-tools/node_modules/typescript'); } catch (e2) { die('нужен пакет typescript (npm i -g typescript)'); }
}
function die(msg) { process.stderr.write('strip_test_build: ' + msg + '\n'); process.exit(2); }

/* Разделы кода (по заголовкам-комментариям), где всё невызванное — спящий код недели 2+. */
const SLEEP_FROM = 'Редакция', SLEEP_TO = 'Учебная неделя';           // Редакция, Баланс, Экспорт, Мир, 0.7, 0.9
const SLEEP_ALSO = ['События смены', 'Персонажи из данных'];
/* Невызванные функции вне спящих разделов, в которых тексты недели 2+. */
const EXTRA_FNS = ['morningAudit', 'memoBrief', 'robbery', 'cbAsk', 'callDept', 'chooseUnique', 'scandal', 'heatSignal', 'endHeatDay', 'makeBills'];
/* Функции вне спящих разделов, где невыполненные ветки — недели 2+ (их тексты вычищаются).
   Остальной код вне спящих разделов не трогается: интерфейс (меню, «Продолжить», портрет на стене) должен работать,
   даже если автотесты в эту ветку не заходили. */
const DEAD_TEXT_FNS = ['buildDay', 'startHalf', 'showSummary', 'showBrief', 'newGame', 'startDay'];
/* Не трогать, даже если автотесты их не вызвали (клавиатура мини-игр). */
const KEEP_FNS = ['miniKeys'];
/* Функции, которые вызываются при загрузке, но готовят только мир недели 2+: тело — пустое. */
const STUB_FNS = ['setupLunch070', 'setupLunch090'];
/* Данные недели 2+: initializer → [] / {}. */
const EMPTY_DATA = ['KIND_KEYS', 'KIND_I', 'EVE', 'LOC', 'SPECIAL', 'END', 'BRIEF', 'HINTS', 'QUOTES', 'HEAT_LINES', 'RUMOR', 'HOME_NO', 'PLACES', 'DISHES', 'FOOD', 'EV', 'CAMP', 'ENDS', 'NEW_SVC', 'C2_TRICKS'];
/* Данные, где нужна структура, но не подписи: все строки, кроме первой в каждой строке таблицы, → ''. */
const LABEL_DATA = ['BAL_META'];
/* Постоянные NPC, которые есть в неделе 1 (внешность из seed). Остальной seed — вон. */
const KEEP_NPC = ['npc_boss', 'npc_lesha', 'npc_valya', 'npc_rimma', 'npc_tolik', 'npc_granny', 'npc_courier'];
/* Слова, которых не должно быть в тестовом файле. */
const FORBIDDEN = ['Сычов', 'Арчибальд', 'Кирилл', 'Снежан', 'Завен', 'Стартапов', 'Гоша', 'Философ', 'Председател', 'концовк', 'Концовк', 'засветк', 'Засветк', 'Пасхалка', 'Уникальный'];

const html = fs.readFileSync(0, 'utf8');
const mode = process.argv[2];
const SCRIPT_RE = /<script>([\s\S]*?)<\/script>/;
const m = html.match(SCRIPT_RE); if (!m) die('не найден основной <script>');
const src = m[1];
const put = s => html.replace(SCRIPT_RE, () => '<script>' + s + '</script>');

if (mode === 'strip') process.stdout.write(stripSeed(stripMarkup(put(strip(src, process.argv.slice(3))))));
else if (mode === 'clean') process.stdout.write(check(clean(html)));
else die('режим: strip | clean');

function strip(src, covFiles) {
  if (!covFiles.length) die('нет карты покрытия');
  const cov = new Map(), runs = [];
  let found = 0;
  for (const f of covFiles) for (const s of JSON.parse(fs.readFileSync(f, 'utf8'))) {
    if (s.source !== src) continue; found++;
    for (const fn of s.functions) { const r = fn.ranges[0], k = r.startOffset + ':' + r.endOffset; cov.set(k, (cov.get(k) || 0) + r.count); }
    runs.push(s.functions.flatMap(fn => fn.ranges).sort((a, b) => a.startOffset - b.startOffset || b.endOffset - a.endOffset));
  }
  // выполнялось ли место p хоть в одном прогоне (по самому узкому диапазону блочного покрытия)
  const ran = p => runs.some(rs => { let best = null; for (const r of rs) { if (r.startOffset > p) break; if (r.endOffset > p && (!best || r.endOffset - r.startOffset <= best.endOffset - best.startOffset)) best = r; } return !best || best.count > 0; });
  if (!found) die('карта покрытия устарела: код index.html поменялся после автотестов');

  const sf = ts.createSourceFile('game.js', src, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  let root = null; (function find(n) { if (!root && ts.isArrowFunction(n) && ts.isBlock(n.body)) root = n.body; else ts.forEachChild(n, find); })(sf); // тело DOMContentLoaded
  // спящие отрезки — по заголовкам разделов
  const marks = [...src.matchAll(/\/\* =+ ([^\n]*?)(?: =+ \*\/|\n)/g)].map(x => ({ at: x.index, title: x[1] }));
  const spans = []; let from = null;
  marks.forEach((mk, i) => {
    const end = i + 1 < marks.length ? marks[i + 1].at : src.length;
    if (mk.title.startsWith(SLEEP_FROM) && from == null) from = mk.at;
    if (mk.title.startsWith(SLEEP_TO) && from != null) { spans.push([from, mk.at]); from = null; }
    if (SLEEP_ALSO.some(t => mk.title.startsWith(t))) spans.push([mk.at, end]);
  });
  if (spans.length < 3) die('не найдены разделы кода — обновите SLEEP_* в tools/strip_test_build.js');
  const inSleep = p => spans.some(([a, b]) => p >= a && p < b);

  const edits = [];
  const fnName = n => n.name ? n.name.getText(sf) : n.parent && (ts.isVariableDeclaration(n.parent) || ts.isPropertyAssignment(n.parent)) ? n.parent.name.getText(sf) : '';
  const stubBody = n => { const b = n.body; edits.push([b.getStart(sf), b.end, ts.isBlock(b) ? '{}' : '(void 0)']); };
  let stripped = 0, dead = 0;
  const CYR = /[А-Яа-яЁё][А-Яа-яЁё\w \t.,!?—–«»:;()\-…№%/]*/g; // текст без разметки: теги, кавычки, ${…} остаются
  const wipe = t => t.replace(CYR, '');
  (function walk(n, fn) {
    if (ts.isFunctionDeclaration(n) && n.name && n.parent === root) fn = n.name.text;
    if ((ts.isFunctionDeclaration(n) || ts.isFunctionExpression(n) || ts.isArrowFunction(n) || ts.isMethodDeclaration(n)) && n.body) {
      const name = fnName(n), start = n.getStart(sf);
      const covered = [...cov].some(([k, c]) => c > 0 && +k.split(':')[1] === n.end && +k.split(':')[0] <= start + 1 && +k.split(':')[0] >= n.pos);
      const known = [...cov.keys()].some(k => +k.split(':')[1] === n.end);
      if (STUB_FNS.includes(name)) { stubBody(n); stripped++; return; }
      if (known && !covered && !KEEP_FNS.includes(name) && (inSleep(start) || EXTRA_FNS.includes(name))) { stubBody(n); stripped++; return; }
    }
    if (ts.isVariableDeclaration(n) && n.initializer && ts.isIdentifier(n.name)) {
      const name = n.name.text, init = n.initializer;
      if (EMPTY_DATA.includes(name)) { edits.push([init.getStart(sf), init.end, ts.isArrayLiteralExpression(init) ? '[]' : '{}']); return; }
      if (LABEL_DATA.includes(name) && ts.isArrayLiteralExpression(init)) {
        init.elements.forEach(row => { if (ts.isArrayLiteralExpression(row)) row.elements.slice(1).forEach(e => { if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) edits.push([e.getStart(sf), e.end, "''"]); }); });
        return;
      }
    }
    // в ветках, которые ни разу не выполнялись, — текст вычищается, разметка и код остаются
    const lit = ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n) || ts.isTemplateHead(n) || ts.isTemplateMiddle(n) || ts.isTemplateTail(n);
    if (lit && /[А-Яа-яЁё]/.test(n.text) && (inSleep(n.getStart(sf)) || DEAD_TEXT_FNS.includes(fn)) && !ran(n.getStart(sf)) && !(n.parent && ts.isPropertyAssignment(n.parent) && n.parent.name === n)) {
      edits.push([n.getStart(sf), n.end, wipe(n.getText(sf))]); dead++;
    }
    ts.forEachChild(n, c => walk(c, fn));
  })(sf, '');
  const missing = EMPTY_DATA.concat(STUB_FNS).filter(n => !new RegExp('(const|let|function)\\s+' + n + '\\b').test(src));
  if (missing.length) die('не найдены в коде: ' + missing.join(', ') + ' — обновите списки в tools/strip_test_build.js');
  edits.sort((a, b) => b[0] - a[0]);
  let out = src, last = Infinity;
  for (const [a, b, t] of edits) { if (b > last) continue; out = out.slice(0, a) + t + out.slice(b); last = a; }
  process.stderr.write(`strip_test_build: вырезано функций ${stripped}, строк в мёртвых ветках ${dead}, данных ${EMPTY_DATA.length + LABEL_DATA.length}; код ${src.length} → ${out.length} симв.\n`);
  return out;
}

function stripMarkup(h) {
  // Редакция в тестовой сборке скрыта: оставляем элементы с id (на них вешается код), убираем все тексты
  return h.replace(/(<section id="editView"[^>]*>)([\s\S]*?)(<\/section>)/, (_, a, body, c) => a +
    body.replace(/<option[^>]*>[^<]*<\/option>/g, '').replace(/>[^<]+</g, '><').replace(/\s(placeholder|aria-label|title)="[^"]*"/g, '') + c);
}

function stripSeed(h) {
  return h.replace(/(<script id="seed" type="application\/json">)([\s\S]*?)(<\/script>)/, (_, a, json, c) => {
    const d = JSON.parse(json);
    d.chars = d.chars.filter(ch => KEEP_NPC.includes(ch.id)).map(ch => ({ id: ch.id, kind: ch.kind, name: ch.name, gender: ch.gender, look: ch.look, enabled: ch.enabled }));
    return a + JSON.stringify(d).replace(/</g, '\\u003c') + c;
  });
}

function clean(h) {
  // комментарии: JS — через компилятор (код переписывается без комментариев), CSS и HTML — регэкспами
  const js = h.match(SCRIPT_RE)[1];
  const out = ts.transpileModule(js, { compilerOptions: { removeComments: true, target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.None }, fileName: 'game.js', reportDiagnostics: false }).outputText;
  h = h.replace(SCRIPT_RE, () => '<script>' + out + '</script>');
  h = h.replace(/(<style>)([\s\S]*?)(<\/style>)/, (_, a, css, c) => a + css.replace(/\/\*[\s\S]*?\*\//g, '') + c);
  return h.replace(/<!--[\s\S]*?-->/g, '');
}

function check(h) {
  const hits = FORBIDDEN.filter(w => h.includes(w));
  if (hits.length) die('в тестовом файле остались слова: ' + hits.join(', '));
  return h;
}
