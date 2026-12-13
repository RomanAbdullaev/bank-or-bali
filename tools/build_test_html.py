#!/usr/bin/env python3
"""Собирает скачиваемую тестовую версию игры из index.html.

Что меняется (index.html в репозитории не трогается):
- в панели остаётся только «Играть» и номер версии: «Редакция», «Баланс»,
  «Скачать HTML» и счётчик персонажей скрыты, перейти в них нельзя;
- подзаголовок титула — «тестовая версия»;
- FULL_GAME = false: после пятницы недели 1 — «Спасибо, что играли!», кампании недель 2–4 нет;
- своё сохранение (не смешивается с сохранением сайта);
- заголовок вкладки «[Тест] …»;
- в файле нет ничего сверх испытательной недели: спящий код недели 2+, Редакция, тексты будущих событий,
  лишние персонажи и комментарии вырезаются (tools/strip_test_build.js, по карте покрытия автотестов).

Порядок: автотесты на index.html (они же дают карту покрытия) → вырезание → те же автотесты на готовом файле.
Если тесты падают — файл не собирается. Нужны node, playwright и typescript.

Запуск:  python3 tools/build_test_html.py            → dist/bank-or-bali-test-<версия>.html
         python3 tools/build_test_html.py -o путь.html

Если в index.html поменялась разметка и замена не нашлась — скрипт падает с понятной ошибкой,
а не собирает полуготовый файл.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

EDITS = [
    ('скрыть вкладки и экспорт',
     '</style>\n</head>',
     '#nav [data-v="edit"],#nav [data-v="bal"],#bExport,#dbStatus,#editView,#balView{display:none!important}\n</style>\n</head>'),
    ('подзаголовок титула',
     '<p class="dim">прототип ${VERSION} · испытательная неделя',
     '<p class="dim">тестовая версия ${VERSION} · испытательная неделя'),
    ('только учебная неделя (без недель 2–4)',
     'const FULL_GAME = true;',
     'const FULL_GAME = false;'),
    ('отдельное сохранение',
     "const SAVE_KEY = 'bc_save';",
     "const SAVE_KEY = 'bc_save_testbuild';"),
    ('запрет перехода в Редакцию и Баланс',
     "b.onclick = () => showView(b.dataset.v));",
     "b.onclick = () => showView('play'));"),
]


def build(src: str) -> str:
    for name, old, new in EDITS:
        n = src.count(old)
        if n != 1:
            sys.exit(f'Ошибка: «{name}» — ожидалось одно вхождение, найдено {n}. Обновите tools/build_test_html.py под новый index.html.')
        src = src.replace(old, new)
    return src.replace('<title>', '<title>[Тест] ', 1)


TESTS = ['qa_week1.js', 'play_week1.js']


def run_tests(html: pathlib.Path, cov_dir=None):
    """Оба автотеста параллельно; с cov_dir — пишут карту покрытия. Падение теста — выход с ошибкой."""
    procs = []
    for t in TESTS:
        env = dict(os.environ)
        if cov_dir:
            env['QA_COV'] = str(cov_dir / f'.cov_{t}.json')
        procs.append((t, subprocess.Popen(['node', str(ROOT / 'tools' / t), str(html)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    for t, p in procs:
        log = p.communicate()[0]
        if p.returncode:
            sys.exit(f'Ошибка: автотест {t} на {html.name} не прошёл:\n' + '\n'.join(log.strip().splitlines()[-15:]))
        print(f'  {t}: ок ({log.strip().splitlines()[-1][:80]})')
    return [cov_dir / f'.cov_{t}.json' for t in TESTS] if cov_dir else None


def node(args, data: str) -> str:
    p = subprocess.run(['node', str(ROOT / 'tools' / 'strip_test_build.js')] + args, input=data, capture_output=True, text=True)
    sys.stderr.write(p.stderr)
    if p.returncode:
        sys.exit('Ошибка: вырезание не удалось — файл не собран.')
    return p.stdout


def main():
    src = (ROOT / 'index.html').read_text(encoding='utf-8')
    ver = re.search(r"const VERSION = '([\d.]+)'", src).group(1)
    out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1]) if '-o' in sys.argv else ROOT / 'dist' / f'bank-or-bali-test-{ver}.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    cov_dir = ROOT / 'dist'
    cov_dir.mkdir(exist_ok=True)
    print('1/3 Автотесты на index.html (карта покрытия)…')
    cov = run_tests(ROOT / 'index.html', cov_dir)
    print('2/3 Вырезание всего, чего нет в испытательной неделе…')
    html = node(['clean'], build(node(['strip'] + [str(c) for c in cov], src)))
    out.write_text(html, encoding='utf-8')
    print('3/3 Автотесты на собранном файле…')
    try:
        run_tests(out)
    except SystemExit:
        out.unlink(missing_ok=True)
        raise
    print(f'Готово: {out} (версия {ver}, {len(html.encode()) // 1024} КБ вместо {len(src.encode()) // 1024} КБ)')


if __name__ == '__main__':
    main()
