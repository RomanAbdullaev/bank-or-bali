#!/usr/bin/env python3
"""Вшивает data/ в index.html: персонажей (блок <script id="seed">) и тексты с числами игры (блок <script id="data">).

Источник правды — data/characters.json (docs/editor.md), data/game.json и data/story.json (docs/unity.md).
Игра открывается двойным кликом и не умеет подгружать соседние файлы,
поэтому перед коммитом данные копируются внутрь index.html (блоки — в конце файла).
Прототип читает тексты только из блока data; Unity — из тех же файлов.

  python3 tools/build_seed.py           — вшить JSON в index.html
  python3 tools/build_seed.py --check   — только проверить, что они совпадают (код 1, если нет)
  python3 tools/build_seed.py --extract — один раз: вынуть персонажей из index.html в JSON

Баланс и стоп-лист остаются в seed как есть.
Формат 3: тексты — строки; постоянные NPC — в том же списке с kind «Постоянный».
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / 'index.html'
DATA = ROOT / 'data' / 'characters.json'
FORMAT_VERSION = 3
SEED_RE = re.compile(r'(<script id="seed" type="application/json">)(.*?)(</script>)', re.S)
DATA_RE = re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)', re.S)


def game_data():
    d = {k: json.loads((ROOT / 'data' / (k + '.json')).read_text(encoding='utf-8')) for k in ('game', 'story')}
    return json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def with_data(html):
    """Блок data — перед блоком seed; нет блока — вставляется."""
    text = game_data()
    m = DATA_RE.search(html)
    if m:
        return html[:m.start(2)] + text + html[m.end(2):]
    k = html.index('<script id="seed" type="application/json">')
    return html[:k] + '<script id="data" type="application/json">' + text + '</script>\n' + html[k:]


def read_seed(html):
    m = SEED_RE.search(html)
    if not m:
        sys.exit('В index.html нет блока <script id="seed">')
    return m, json.loads(m.group(2))


def validate(chars):
    errors, seen = [], set()
    for i, c in enumerate(chars):
        cid = c.get('id')
        if not cid:
            errors.append(f'#{i}: нет id')
        elif cid in seen:
            errors.append(f'#{i}: id «{cid}» повторяется')
        seen.add(cid)
        name = c.get('name')
        if not str(name or '').strip():
            errors.append(f'#{i} ({cid}): пустое имя')
    if errors:
        sys.exit('Ошибки в data/characters.json:\n  ' + '\n  '.join(errors))


def seed_text(seed):
    # «<» экранируем, чтобы текст реплик не закрыл тег <script>
    return json.dumps(seed, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    html = HTML.read_text(encoding='utf-8')
    m, seed = read_seed(html)

    if mode == '--extract':
        DATA.parent.mkdir(exist_ok=True)
        DATA.write_text(json.dumps({'version': FORMAT_VERSION, 'chars': seed['chars']}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'Вынуто персонажей: {len(seed["chars"])} → {DATA.relative_to(ROOT)}')
        return

    data = json.loads(DATA.read_text(encoding='utf-8'))
    if data.get('version') != FORMAT_VERSION:
        sys.exit(f'Неизвестная версия формата: {data.get("version")} (ожидается {FORMAT_VERSION})')
    chars = data['chars']
    validate(chars)

    if mode == '--check':
        if seed['chars'] != chars:
            sys.exit('index.html и data/characters.json разошлись: запустите python3 tools/build_seed.py')
        dm = DATA_RE.search(html)
        if not dm or dm.group(2) != game_data():
            sys.exit('index.html и data/game.json, data/story.json разошлись: запустите python3 tools/build_seed.py')
        print(f'OK: персонажей {len(chars)}, тексты игры — как в data/')
        return

    seed['chars'] = chars
    new_html = with_data(html[:m.start(2)] + seed_text(seed) + html[m.end(2):])
    if new_html == html:
        print(f'Без изменений: персонажей {len(chars)}')
        return
    HTML.write_text(new_html, encoding='utf-8')
    print(f'Вшито: персонажей {len(chars)}, game.json и story.json → index.html')


if __name__ == '__main__':
    main()
