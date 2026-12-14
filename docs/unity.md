# Unity: проект, интеграции, сборки

Полная игра делается на **Unity 6 LTS, 2D (URP)**. HTML-прототип (`index.html`) остаётся рабочим инструментом плейтестов, пока Unity-версия его не догонит. Механики, мир и баланс — в `GDD.md` и `docs/`, стиль — в `docs/art.md`; движок их не меняет.

## Где что лежит

| Путь | Что |
|---|---|
| `Game/` | Проект Unity (создаётся в Unity Hub, шаг 3) |
| `Game/Assets/Scripts/Core/` | Правила игры на чистом C# без `UnityEngine`: стойка, сверка, деньги, дни, концовки. Своя сборка (assembly definition) без ссылок на движок, покрыта EditMode-тестами |
| `Game/Assets/Scripts/View/` | Экран: спрайты, перетаскивание, анимации, звук. Только показывает состояние из `Core` и передаёт ему действия игрока |
| `Game/Assets/Art/` | PNG в палитре `docs/art/palette.hex`; импорт — Point (no filter), без сжатия |
| `data/` | Контент (клиенты, реплики, памятки, баланс) — один источник для прототипа и Unity |
| `play/` | Веб-сборка Unity для плейтестов по ссылке |

## Шаги подключения (Windows)

### 1. Установить

1. **Unity Hub** — unity.com/download; войти (Unity ID), лицензия **Unity Personal** (бесплатно).
2. Hub → **Installs → Install Editor** → последняя **Unity 6 LTS**. Модули:
   - Microsoft Visual Studio Community — редактор кода (можно пропустить);
   - Windows Build Support (IL2CPP) — сборка для Steam;
   - Web Build Support — игра по ссылке;
   - Linux Build Support (Mono) — родная сборка для Steam Deck (по желанию).
   Mac, Android, iOS не нужны. Около 10–15 ГБ.
3. **Git for Windows** — git-scm.com (нужен Claude Code на Windows и сборкам). **GitHub Desktop** — для pull/push мышью.

### 2. Репозиторий на компьютере

GitHub Desktop → File → Clone repository → `romanabdullaev/bank-or-bali`, например в `Документы\Projects\bank-or-bali`.

### 3. Создать проект

1. GitHub Desktop → **Fetch / Pull**, чтобы взять свежий `main`.
2. Unity Hub → **Projects → New project** → шаблон **Universal 2D**.
3. **Project name:** `Game`. **Location:** папка `bank-or-bali`. Итог — `bank-or-bali\Game`.
4. Галочки Unity Cloud / Version Control в Hub — **выключить**: версии храним в GitHub.
5. Дождаться, пока Unity откроет проект, закрыть Unity.
6. GitHub Desktop: коммит «Unity: пустой проект» → **Push origin**. Лишнее (`Library/`, `Temp/`, `Logs/`, `UserSettings/`) не попадёт — это уже в `.gitignore`.

### 4. Работа с Claude

Редактор Unity есть только на вашем компьютере, поэтому Unity-работа идёт в сессии Claude Code **на этом компьютере**: приложение Claude → Claude Code → папка `bank-or-bali` → новая сессия. Первое сообщение: «Прочитай CLAUDE.md и docs/unity.md».

Такая сессия сама запускает Unity без окна (batchmode): тесты, сборки, скриншоты. Пока проект открыт в редакторе, batchmode с ним не работает — перед просьбой «собери» закрывайте Unity.

Облачная сессия с Remote Control к этому компьютеру пока не подключается (папки видны как «не предлагаются облачным сессиям»). Облачные сессии продолжают работать с GDD, `docs/`, данными и HTML-прототипом.

### 5. Веб-сборка для плейтестов

Unity собирает платформу **Web** в `play/`; GitHub Pages публикует её вместе с сайтом: `…/bank-or-bali/play/`. Pages не отдаёт заголовки сжатия, поэтому в Player Settings → Publishing Settings: сжатие Gzip + **Decompression Fallback**.

### 6. Steam — перед релизом

Steamworks.NET (достижения, облачные сохранения), сборки Windows и Linux через SteamPipe. Не раньше этапа 8 из `PLAN.md`.

## Настройки проекта

- Экран: Pixel Perfect Camera, эталонное разрешение 640×480, Pixels Per Unit = 1, целочисленный масштаб, рамка по бокам. Окно по умолчанию 1280×960.
- Спрайты: Filter Mode — Point, Compression — None, без mip-map.
- Текст: свой растровый шрифт из `docs/art.md`, без сглаживания.
- Сохранения: JSON в `Application.persistentDataPath`, позже — Steam Cloud.
- Ввод: мышь (клик и перетаскивание).
- Version Control: Visible Meta Files, Asset Serialization — Force Text (по умолчанию в Unity 6). `.meta` коммитим всегда вместе с файлом.

## Правила для сессий Claude

- Логика — только в `Core`, без `UnityEngine`; новое правило игры — сначала тест в `Core`, потом экран.
- Тексты и числа — из `data/`, не в коде.
- Графика — PNG в палитре, не рисуется кодом.
- Номер версии Unity-сборки — константа `GameVersion.Value` в `Core`, видна на титуле и в меню; запись в `CHANGELOG.md` с пометкой «Unity».
