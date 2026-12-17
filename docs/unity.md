# Unity: проект, интеграции, сборки

Полная игра делается на **Unity 6 LTS, 2D (URP)**; версия редактора — в `Game/ProjectSettings/ProjectVersion.txt` (сейчас 6000.7.0f1). Unity — единственная игра: плейтесты идут на сборке Unity. HTML-прототип (`index.html`) — редактор данных («Редакция», «Баланс») и эталон для сверок; его игровой код замораживается, когда закрыт перенос (шаг 2 в `PLAN.md`). Механики, мир и баланс — в `GDD.md` и `docs/`, стиль — в `docs/art.md`; движок их не меняет.

## Где что лежит

| Путь | Что |
|---|---|
| `Game/` | Проект Unity — единственный; других копий проекта на диске и на GitHub быть не должно |
| `Game/Assets/Scripts/Core/` | Правила игры на чистом C# без `UnityEngine`: стойка, сверка, деньги, дни, концовки. Своя сборка (assembly definition) без ссылок на движок, покрыта EditMode-тестами |
| `Game/Assets/Scripts/View/` | Экран: титул, анкета героя, сцены дня, стойка и мини-игры, синтезированные звуки, сохранение. Только показывает состояние из `Core` и передаёт ему действия игрока. `PixelScreen` — перевод координат из `docs/art.md` (от левого верхнего угла) в мир Unity |
| `Game/Assets/Scripts/Editor/` | Настройка проекта и сцены (`ProjectSetup`), сборки и скриншот (`Builds`), импорт пиксель-арта (`PixelArtImporter`) |
| `Game/Assets/Tests/EditMode/` | EditMode-тесты: вся кампания ботом разных стилей (`Core/Bot.cs`), сохранение, версия, совпадение стойки с прототипом |
| `Game/Assets/Scenes/Counter.unity` | Единственная сцена: камера и объект `Game`; весь интерфейс строит `GameRoot` из кода |
| `Game/Assets/Art/` | PNG в палитре `docs/art/palette.hex`; импорт — Point (no filter), без сжатия, без mip-map, 1 px = 1 юнит — задаётся автоматически |
| `Game/Builds/` | Сборки Windows, скриншоты, логи batchmode — вне git |
| `data/` | Контент (клиенты, реплики, памятки, баланс) — один источник для прототипа и Unity. `data/game.json` — правила, числа баланса (`numbers`: и прототип, и `Core` берут их только отсюда), документы на столе (`docs`: заголовки и подписи полей, `docs.proto` — таблицы прототипа), услуги, уроки, строки интерфейса; `data/story.json` — сцены дня (с их числами: шансы обеда, событий смены, проверки ЦБ, утренних последствий), обеды, вечера, концовки; `data/characters.json` — персонажи «Редакции». Прототип читает те же файлы: `python3 tools/build_seed.py` вшивает их в `index.html` (блоки `data` и `seed`). Редактор сам копирует `data/*.json` в `Game/Assets/Resources/Data/` (вне git) при открытии, при `setup` и перед сборкой |
| `Game/Assets/Art/Gen/` | Вся графика игры: рисует `python tools/art/make_art.py` (`docs/art.md`), руками не править. Суффикс `_bN` в имени — рамка 9-slice в N px |
| `Game/Assets/Art/ArtLibrary.asset` | Список спрайтов и шрифтов для `View`; пересобирается `setup` |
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
4. Галочки Unity Cloud / Version Control в Hub — **выключить**: версии храним в GitHub. Иначе Hub создаёт внутри проекта свой `.git` и отдельный репозиторий на GitHub — получаются дубли.
5. Дождаться, пока Unity откроет проект, закрыть Unity.
6. GitHub Desktop: коммит «Unity: пустой проект» → **Push origin**. Лишнее (`Library/`, `Temp/`, `Logs/`, `UserSettings/`) не попадёт — это уже в `.gitignore`.

### 4. Работа с Claude

Редактор Unity есть только на вашем компьютере, поэтому Unity-работа идёт в сессии Claude Code **на этом компьютере**: приложение Claude → Claude Code → папка `bank-or-bali` → новая сессия. Первое сообщение: «Прочитай CLAUDE.md и docs/unity.md».

Такая сессия сама запускает Unity без окна (batchmode): тесты, сборки, скриншоты. Пока проект открыт в редакторе, batchmode с ним не работает — перед просьбой «собери» закрывайте Unity.

Команды (из корня репозитория): `powershell -File tools/unity.ps1 <команда>`

| Команда | Что делает |
|---|---|
| `setup` | Настройки проекта и сцена стойки по этому файлу и `docs/art.md`; повторный запуск безопасен |
| `test` | EditMode-тесты |
| `build-win` | Сборка Windows в `Game/Builds/Windows` |
| `build-web` | Веб-сборка в `play/` |
| `screenshot` | Кадр стойки 640×360 в `Game/Builds/Screens/counter.png` |
| `selfcheck` | После `build-win`: бот проходит всю кампанию в собранной игре, ключевые экраны и проверка кликов — в `Game/Builds/Screens/auto` и `auto-wide` |

Те же действия — в редакторе, меню **Bank or Bali**.

Облачная сессия с Remote Control к этому компьютеру пока не подключается (папки видны как «не предлагаются облачным сессиям»). Облачные сессии продолжают работать с GDD, `docs/`, данными и HTML-прототипом.

### 5. Сборка для тестировщиков

`powershell -File tools/unity.ps1 build-trial` — Windows-сборка только с учебной неделей (символ `BOB_TRIAL`, `Game.TrialOnly`) в `Game/Builds/Trial` и архив `Game/Builds/BankOrBali-test-<версия>.zip` — его и отправлять тестировщикам. После пятницы недели 1 — итог недели со средним временем на клиента и «Спасибо, что играли!», затем титул. Своё сохранение (`save-trial.json`), на титуле — «тестовая версия». Тестировщик распаковывает архив и запускает `BankOrBali.exe`.

Игра (обе сборки) запускается во весь экран без рамки — так масштаб пикселя крупный и целый на любом мониторе; Alt+Enter переключает в окно. Проверка перед отправкой: бот `-bob-shots <папка>` на `Game/Builds/Trial/BankOrBali.exe` проходит неделю и снимает ключевые экраны (как `selfcheck`).

### 6. Веб-сборка для плейтестов

Unity собирает платформу **Web** в `play/`; GitHub Pages публикует её вместе с сайтом: `…/bank-or-bali/play/`. Pages не отдаёт заголовки сжатия, поэтому в Player Settings → Publishing Settings: сжатие Gzip + **Decompression Fallback**.

### 7. Steam — перед релизом

Steamworks.NET (достижения, облачные сохранения), сборки Windows и Linux через SteamPipe. Не раньше этапа 8 из `PLAN.md`.

## Настройки проекта

- Экран: Pixel Perfect Camera, разрешение 640×360 (16:9), Pixels Per Unit = 1, целочисленный масштаб (Crop Frame — Windowbox), рамка `#080707`. Окно по умолчанию 1280×720, размер меняется; на 1080p — ×3.
- Git: атрибуты для файлов Unity — в корневом `.gitattributes` (LF, сцены и префабы сливаются через UnityYAMLMerge). Git LFS не используем: GitHub Pages не отдаёт LFS-файлы.
- Спрайты: Filter Mode — Point, Compression — None, без mip-map.
- Текст: Ark Pixel 10 и 12 px из `docs/art.md`, без сглаживания.
- Сохранения: JSON в `Application.persistentDataPath`, позже — Steam Cloud.
- Ввод: только клики мышью (кликер); с клавиатуры — имя героя, Esc (меню), пробел/Enter (листать текст).
- Version Control: Visible Meta Files, Asset Serialization — Force Text (по умолчанию в Unity 6). `.meta` коммитим всегда вместе с файлом.

## Правила для сессий Claude

- Логика — только в `Core`, без `UnityEngine`; новое правило игры — сначала тест в `Core`, потом экран.
- Тексты и числа — из `data/`, не в коде. После правки `data/*.json` — `python3 tools/build_seed.py`, иначе прототип покажет старые тексты.
- Стойка Unity и стойка прототипа совпадают: `tools/parity/scenarios.json` — сценарии (клиент, действия игрока, исход мини-игры), `expected.json` — реплики, сообщения и числа прототипа. `node tools/parity/proto_trace.js` переписывает эталон по `index.html`, `--check` сверяет; EditMode-тест `ParityTests` сверяет `Core`. Правило стойки меняется в обоих местах, затем эталон пересобирается.
- События обеда и вечера тоже сверяются: `tools/parity/events.json` — состояния героя и случайности, `node tools/parity/events_trace.js` пишет по прототипу `events_expected.json` (реплика, подписи, текст исхода, состояние после выбора для каждого события), EditMode-тест `EventParityTests` сверяет `Core`.
- Сценарии стойки охватывают и недели 2–4: вклад, крипта, ячейка, VIP, «благодарность» по неделям, темперамент и ожидание (`wait:N`). Очередь дня недель 2–4 сверяется по долям: `node tools/parity/day_stats.js` собирает в прототипе по 600 дней на каждый номер дня и пишет `day_expected.json` (клиентов в день, доли услуг, хулиганов, подвохов, персонажей); EditMode-тест `DayStatsTests` считает те же доли в `Core` и сравнивает с допуском 3 п.п.
- Перенос закрыт: Unity повторяет прототип в стойке, событиях, очереди, уроках и исходах персонажей. Единственное, чего нет в Unity, — портрет «Лучший сотрудник недели» на стене стойки (в брифинге он упомянут); его рисуем в арт-тесте U1. Достижения пока только запоминаются за партию, на экран не выводятся — как и в прототипе.
- Игровой код прототипа заморожен: новых механик в нём нет. Если плейтест меняет правило стойки, правка идёт в `Core` и в прототип одной сессией, чтобы сверки оставались эталоном.
- Графика — PNG в палитре, не рисуется кодом.
- Номер версии Unity-сборки — константа `GameVersion.Value` в `Core`, видна на титуле и в меню; запись в `CHANGELOG.md` с пометкой «Unity».
