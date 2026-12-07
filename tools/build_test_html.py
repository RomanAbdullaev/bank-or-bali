#!/usr/bin/env python3
"""Собирает скачиваемую тестовую версию игры из index.html.

Что меняется (index.html в репозитории не трогается):
- в панели остаётся только «Играть» и номер версии: «Редакция», «Баланс»,
  «Скачать HTML» и счётчик персонажей скрыты, перейти в них нельзя;
- на титульном экране одна кнопка «Начать игру» — тестовая версия (3 дня);
- своё сохранение (не смешивается с основной игрой), «Продолжить» — всегда тестовая;
- заголовок вкладки «[Тест] …».

Запуск:  python3 tools/build_test_html.py            → dist/bank-or-bali-test-<версия>.html
         python3 tools/build_test_html.py -o путь.html

Если в index.html поменялась разметка и замена не нашлась — скрипт падает с понятной ошибкой,
а не собирает полуготовый файл.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

EDITS = [
    ('скрыть вкладки и экспорт',
     '</style>\n</head>',
     '#nav [data-v="edit"],#nav [data-v="bal"],#bExport,#dbStatus,#editView,#balView{display:none!important}\n</style>\n</head>'),
    ('подзаголовок титула',
     '<p class="dim">прототип ${VERSION} · 10 рабочих дней до сокращения</p>',
     '<p class="dim">тестовая версия ${VERSION} · ${B.test.days} рабочих дня до сокращения</p>'),
    ('описание версий на титуле',
     '<p class="dim">Полная версия — ${B.full.days} дней, события по календарю, путёвка ${B.full.baliCost}. '
     'Тестовая — ${B.test.days} дня, все события сразу, путёвка ${B.test.baliCost}.</p>',
     '<p class="dim">Тестовая версия: ${B.test.days} дня, все события сразу, путёвка ${B.test.baliCost}.</p>'),
    ('кнопка «Продолжить»',
     "label: `Продолжить · день ${sv.day}, ${MODE_NAME[sv.mode || 'test'].toLowerCase()}`",
     'label: `Продолжить · день ${sv.day}`'),
    ('кнопки выбора версии',
     "{ label: 'Полная версия', cls: sv ? '' : 'primary', primary: !sv, fn: () => { useMode('full'); showCreate(); } }, "
     "{ label: 'Тестовая версия', fn: () => { useMode('test'); showCreate(); } }",
     "{ label: 'Начать игру', cls: sv ? '' : 'primary', primary: !sv, fn: () => { useMode('test'); showCreate(); } }"),
    ('отдельное сохранение',
     "const SAVE_KEY = 'bc_save';",
     "const SAVE_KEY = 'bc_save_testbuild';"),
    ('загрузка — всегда тестовая',
     "useMode(o.mode || 'test');",
     "useMode('test');"),
    ('запрет перехода в Редакцию и Баланс',
     '</script>\n</body>',
     "</script>\n<script>/* Скачиваемая тестовая сборка: только игра */ { const _sv = showView; showView = () => _sv('play'); }</script>\n</body>"),
]


def build(src: str) -> str:
    for name, old, new in EDITS:
        n = src.count(old)
        if n != 1:
            sys.exit(f'Ошибка: «{name}» — ожидалось одно вхождение, найдено {n}. Обновите tools/build_test_html.py под новый index.html.')
        src = src.replace(old, new)
    return src.replace('<title>', '<title>[Тест] ', 1)


def main():
    src = (ROOT / 'index.html').read_text(encoding='utf-8')
    ver = re.search(r"const VERSION = '([\d.]+)'", src).group(1)
    out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1]) if '-o' in sys.argv else ROOT / 'dist' / f'bank-or-bali-test-{ver}.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(src), encoding='utf-8')
    print(f'Готово: {out} (версия {ver})')


if __name__ == '__main__':
    main()
