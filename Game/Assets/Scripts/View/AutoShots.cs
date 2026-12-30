using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.EventSystems;

namespace BankOrBali.View
{
    /// <summary>
    /// Самопроверка собранной игры: с аргументом -bob-shots &lt;папка&gt; бот проходит кампанию через Core,
    /// игра снимает ключевые экраны в PNG и проверяет лучами, что клики попадают в элементы. Без аргумента ничего не делает.
    /// </summary>
    public sealed class AutoShots : MonoBehaviour
    {
        /// <summary>Папка снимков бота; null — обычная игра. Бот хранит в ней и своё сохранение, чтобы не стереть сохранение игрока.</summary>
        public static string Dir
        {
            get
            {
                var args = Environment.GetCommandLineArgs();
                int i = Array.IndexOf(args, "-bob-shots");
                return i < 0 || i + 1 >= args.Length ? null : args[i + 1];
            }
        }

        /// <summary>Язык самопроверки: «-lang en» в командной строке; без него — русский. null — обычная игра, язык из настроек.</summary>
        public static string Lang
        {
            get
            {
                var args = Environment.GetCommandLineArgs();
                int i = Array.IndexOf(args, "-lang");
                return i >= 0 && i + 1 < args.Length ? args[i + 1] : Dir != null ? "ru" : null;
            }
        }

        private string _dir;
        private readonly HashSet<string> _taken = new HashSet<string>();
        private readonly List<string> _report = new List<string>();
        private int _n;

        private void Start()
        {
            _dir = Dir;
            if (_dir == null) { enabled = false; return; }
            Directory.CreateDirectory(_dir);
            Application.runInBackground = true; // бот не должен замирать, когда окно теряет фокус
            StartCoroutine(Run());
        }

        private IEnumerator Shot(GameRoot root, string name, bool finish = true)
        {
            if (!_taken.Add(name)) yield break;
            yield return null;
            // Дважды: после рассвета сцена строится кадром позже и только тогда начинает выезжать
            for (int k = 0; finish && k < 2; k++) { root.FinishTyping(); yield return null; }
            yield return null;
            yield return new WaitForEndOfFrame();
            foreach (var bad in LayoutCheck.Run(root.ScreenRect, root.Camera)) _report.Add($"FAIL layout {name}: {bad}");
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, $"{++_n:00}-{name}.png"));
            yield return null;
        }

        /// <summary>Луч в центр элемента там, где его видит игрок: попадает ли клик в этот элемент.</summary>
        private string Hit(GameRoot root, string id)
        {
            var rt = root.Target(id);
            if (rt == null) return $"FAIL {id}: нет элемента";
            var world = rt.TransformPoint(rt.rect.center);
            Vector2 screen = root.Camera.WorldToScreenPoint(world);
            var hits = new List<RaycastResult>();
            EventSystem.current.RaycastAll(new PointerEventData(EventSystem.current) { position = screen }, hits);
            if (hits.Count == 0) return $"FAIL {id}: луч в {screen} ни во что не попал";
            var top = hits[0].gameObject.transform;
            bool ok = top == rt || top.IsChildOf(rt);
            return $"{(ok ? "OK" : "FAIL")} {id}: экран {screen}, попал в {top.name}";
        }

        /// <summary>Доходит ли звук до слушателя: без AudioListener игра молчит, а ошибок нет.</summary>
        private IEnumerator SoundCheck(GameRoot root)
        {
            var buf = new float[4096]; // ≈85 мс: иначе на долгом кадре короткий щелчок проскочит между замерами
            foreach (var name in new[] { "stamp", "exec", "key", "pick", "count", "cash", "drawer", "envelope", "голос palych", "голос valya" })
            {
                if (name.StartsWith("голос ")) root.SoundVoice(name.Substring(6), null, 'а'); else root.Sound(name);
                float peak = 0, until = Time.unscaledTime + 0.4f;
                while (Time.unscaledTime < until)
                {
                    AudioListener.GetOutputData(buf, 0);
                    foreach (var v in buf) peak = Mathf.Max(peak, Mathf.Abs(v));
                    yield return null;
                }
                _report.Add($"{(peak > 0.02f ? "OK" : "FAIL")} sound {name}: пик {peak:0.000}");
            }
        }

        private IEnumerator Check(GameRoot root, params string[] ids)
        {
            yield return null;
            root.FinishTyping();
            yield return null;
            foreach (var id in ids) _report.Add(Hit(root, id));
        }

        /// <summary>Какой кадр снять в этом состоянии (null — не снимать или уже снят).</summary>
        private string Want(Game g)
        {
            var sc = g.Scene;
            var c = g.Current;
            string shot = null;
            if (g.Phase == Phase.Scene && sc != null)
            {
                if (g.S.UpBrief == null && g.S.Coffee && Content.IsTitle(sc.Title, g.C.S["titles"]["brief"]) && !_taken.Contains("briefing-upgrade")) shot = "briefing-upgrade";
                else if (sc.Popup) shot = "popup-" + (sc.Choices.Count > 1 ? "choice-" : "") + (g.EventToday ?? "talk");
                else if (sc.Kind == "summary") shot = g.Day == 1 ? "summary" : g.Day == 5 ? "week-summary-1" : null;
                else if (Content.IsTitle(sc.Title, g.C.S["camp"]["week"]["title"])) shot = "week-summary-" + g.Week;
                else if (sc.Kind == "ending") shot = "ending";
                else if (Content.IsTitle(sc.Title, g.C.S["lunch"]["title"])) shot = g.Day <= 5 ? "lunch-" + g.Day : sc.Choices.Count > 1 ? "lunch-event" : null;
                else if (Content.IsTitle(sc.Title, g.C.S["evening"]["title"])) shot = sc.Choices.Count == 4 ? "evening-pick" : g.Day == 5 ? "friday" : null;
                else if (g.Day == 1) shot = "briefing";
                else if (Content.IsTitle(sc.Title, g.C.S["titles"]["brief"]) && (g.Day == 2 || g.Day == 6 || g.Day == 7)) shot = "briefing-" + g.Day;
                else if (g.Day == 20 && sc.Title == g.C.S["camp"]["final"]["title"].Str) shot = "final";
                else if (Content.IsTitle(sc.Title, g.C.S["titles"]["warn"])) shot = "morning";
            }
            else if (g.Phase == Phase.Shift && c != null && c.Visit) shot = "visit";
            else if (g.Phase == Phase.Shift && c != null && !g.Busy)
            {
                if (g.LightOut && !_taken.Contains("dark")) return "dark";
                if (g.Hint != null && !g.InLesson && !_taken.Contains("hint-" + g.Day)) return "hint-" + g.Day;
                if (g.Day == 16 && g.Mode == Mode.Normal && !c.Vip && !_taken.Contains("term-all")) return "term-all";
                if (g.Mode == Mode.Mini) shot = "mini-" + g.Mini.ToString().ToLowerInvariant();
                else if (g.Mode == Mode.Refuse) shot = g.Refusal != null ? "refuse-picked" : null;
                else if (g.Mode == Mode.Bribe) shot = "bribe";
                else if (c.Vip) shot = "vip";
                else if (g.Op == "transfer" && g.Mode == Mode.Normal) shot = "term-transfer";
                else if (g.Op == "close" && g.Mode == Mode.Normal) shot = "term-close";
                else if (g.Day == 1) shot = "counter-lesson";
                else if (g.Day == 3) shot = "counter-day3";
                else if (g.Day == 8 && c.Bills.Count > 0) shot = "counter-uv";
                else if (g.Day == 11) shot = "counter-deposit";
            }
            else if (g.Phase == Phase.Shift && c == null && g.CanCallNext && g.Day == 2) shot = "counter-empty";
            else if (g.Phase == Phase.Shift && c == null && g.LeavePending && g.Day == 1) shot = g.Half == 0 ? "leave-break" : "leave-home";
            return shot != null && !_taken.Contains(shot) ? shot : null;
        }

        /// <summary>Кат-сцены обеда: каждый экран и каждая развязка, герой с разным тоном кожи.</summary>
        private IEnumerator LunchShots(GameRoot root)
        {
            var g = root.Game;
            var seen = new HashSet<string>();
            var answers = new[] { "classic", "white", "motley" };
            foreach (var id in g.LunchScenes())
            {
                var left = g.LunchPics(id);
                // Проходы: герой и героиня, разные репутация, деньги, пиджак; дальше — другие случайности, пока не увидим все кадры
                for (int pass = 0; pass < 2 || (left.Count > 0 && pass < 30); pass++)
                {
                    for (int pick = 0, picks = 1; pick < picks; pick++)
                    {
                        g.NewGame(1 + pass * 10 + pick);
                        bool f = (pick + pass) % 2 == 1;
                        g.CreateHero(f ? "f" : "m", g.C.English ? f ? "Alexandra" : "Alexander" : f ? "Александра" : "Александр", g.C.English ? "Botman" : "Тестов", f ? "f01" : "m00");
                        g.S.Money = pass % 4 == 2 ? 0 : 1000;
                        g.S.Rep = new[] { 90, 20, 50 }[pass % 3];
                        g.S.BossAnswer = answers[pass % 3];
                        g.PreviewLunch(id);
                        for (int k = 1; ; k++)
                        {
                            left.Remove(g.Scene.Pic);
                            if (seen.Add(g.HeroPic(g.Scene.Pic, root.HasArt) + "|" + g.Scene.Pages[0])) yield return LunchShot(root, $"lunch-{id}-{pass}{pick}-{k}");
                            if (g.Scene.Choices.Count > 1) { picks = g.Scene.Choices.Count; g.Choose(pick); }
                            else if (g.Scene.Choices[0].Act != null) g.Choose(0);
                            else break;
                        }
                    }
                }
                foreach (var p in left) _report.Add($"FAIL lunch {id}: кадр {p} не показан");
            }
            int singles = g.LunchSingles().Count;
            for (int i = 0; i < singles; i++)
            {
                g.NewGame(1 + i);
                g.CreateHero("f", g.C.English ? "Alexandra" : "Александра", g.C.English ? "Botman" : "Тестова", "f01");
                g.LunchSingles()[i]();
                if (seen.Add(g.Scene.Pic)) yield return LunchShot(root, g.Scene.Pic);
            }
            _report.Add($"OK lunch: экранов {seen.Count}");
        }

        /// <summary>Вечерние кат-сцены: герой и героиня, каждый выбор и развязка; готовка — удачная и нет.</summary>
        private IEnumerator EveShots(GameRoot root)
        {
            var g = root.Game;
            var seen = new HashSet<string>();
            foreach (var id in g.EveScenes())
            {
                var left = g.EvePics(id);
                // Проходы: герой и героиня; дальше — другие случайности, пока не увидим все кадры
                for (int pass = 0; pass < 2 || (left.Count > 0 && pass < 30); pass++)
                {
                    for (int pick = 0, picks = 1; pick < picks; pick++)
                    {
                        Hero(g, 1 + pass * 10 + pick, pass % 2 == 1);
                        g.S.Money = 1000;
                        if (id == "cFortune") g.PreviewFate(new[] { "door", "beach", "office", "box", "mug" }[pass % 5]);
                        if (id == "cRecog" && pass % 2 == 1) g.PreviewBadDay();
                        g.PreviewEvening(id);
                        for (int k = 1; ; k++)
                        {
                            left.Remove(g.Scene.Pic);
                            if (seen.Add(g.HeroPic(g.Scene.Pic, root.HasArt) + "|" + g.Scene.Pages[0])) yield return LunchShot(root, $"eve-{id}-{pass}{pick}-{k:00}");
                            if (g.AtSleep) break;
                            if (g.CookStep != null) g.Choose(g.Scene.Choices.FindIndex(c => (c.Label == g.CookStep) == (pass == 0)));
                            else if (g.Scene.Choices.Count > 1) { picks = g.Scene.Choices.Count; g.Choose(pick); }
                            else g.Choose(0);
                        }
                    }
                }
                foreach (var p in left) _report.Add($"FAIL evening {id}: кадр {p} не показан");
            }
            for (int i = 0; i < 2; i++)
            {
                Hero(g, 1 + i, i == 1);
                g.PreviewNote();
                yield return LunchShot(root, "eve-note-" + i);
            }
            Hero(g, 1, false);
            g.PreviewEvening("kBlock", true);
            yield return LunchShot(root, "eve-kBlock-invited");
            Hero(g, 1, false);
            g.PreviewEvening("cFortune", true);
            g.Choose(0);
            yield return LunchShot(root, "eve-cFortune-invited");
            Hero(g, 1, false);
            g.PreviewTreat();
            if (g.Scene.Pic != "eve-treat-1") _report.Add("FAIL evening: звонок друзей не показан");
            yield return LunchShot(root, "eve-treat");
            _report.Add($"OK evening: экранов {seen.Count + 5}");
        }

        /// <summary>Все концовки: тёплый и грустный финал, причины увольнения, каждый выбор с банкой.</summary>
        private IEnumerator EndShots(GameRoot root)
        {
            var g = root.Game;
            var seen = new HashSet<string>();
            var causes = new[] { "cb", "norm", "results" };
            foreach (var key in new[] { "fired", "thai", "bali", "boss", "month", "free" })
                for (int pass = 0; pass < 3; pass++)
                    for (int pick = 0, picks = 1; pick < picks; pick++)
                    {
                        Hero(g, 1 + pass, pass % 2 == 1);
                        g.S.Money = pass == 2 ? 0 : 1000;
                        g.S.Flags.Add("bum");
                        g.PreviewEnding(key, pass % 2 == 0, causes[pass]);
                        for (int k = 1; ; k++)
                        {
                            if (seen.Add(g.HeroPic(g.Scene.Pic, root.HasArt) + "|" + g.Scene.Pages[0])) yield return LunchShot(root, $"end-{key}-{pass}{pick}-{k}");
                            if (g.Scene.Choices.Count > 1) { picks = g.Scene.Choices.Count; g.Choose(pick); }
                            else if (g.GameOver) break;
                            else g.Choose(0);
                        }
                    }
            _report.Add($"OK endings: экранов {seen.Count}");
        }

        /// <summary>Редкие события стойки и памятка: каждое — принудительно, без везения бота (отдельно — ключ -bob-events).</summary>
        private IEnumerator EventShots(GameRoot root)
        {
            var g = root.Game;
            foreach (var what in new[] { "valya", "robbery", "sting", "beard", "yhat", "bcap", "firmware", "deposit", "grey", "boosts", "boosts-rubik" })
            {
                Hero(g, 1, false);
                g.PreviewShift(what);
                root.FinishFade();
                yield return new WaitForSeconds(0.9f);
                yield return Shot(root, "event-" + what);
            }
            foreach (var s in new[] { "cactus", "cactus-bare", "rubik-0", "rubik-1", "rubik-2", "cat-0", "cat-1", "robber", "rumor_beard", "rumor_yhat", "rumor_bcap", "poster-bali", "poster-cyborg", "poster-elephant" })
                if (!root.HasArt(s)) _report.Add("FAIL art: нет картинки " + s);
            Hero(g, 1, false);
            g.S.Posters.AddRange(new[] { "bali", "cyborg", "elephant" });
            g.S.Day = 7;
            g.PreviewPick();
            yield return LunchShot(root, "event-posters");
            int bad = 0; string worst = null;
            for (int day = 1; day <= 20; day++)
                for (int seed = 1; seed <= 60; seed++)
                {
                    g.Load(new State { Seed = seed, Day = day, Hero = g.S.Hero });
                    root.LayoutMemoNow();
                    if (!root.MemoFits) { bad++; worst = day + "/" + seed + ": " + root.MemoText.Replace("\n", " | "); }
                }
            _report.Add(bad == 0 ? "OK memo: 1200 памяток помещаются на листок" : $"FAIL memo: не помещаются {bad}, например {worst}");
            g.PreviewShift("yhat"); // памятка самого длинного вида — на снимок
            root.LayoutMemoNow();
        }

        private static void Hero(Game g, int seed, bool f)
        {
            g.NewGame(seed);
            g.CreateHero(f ? "f" : "m", g.C.English ? f ? "Alexandra" : "Alexander" : f ? "Александра" : "Александр", g.C.English ? "Botman" : "Тестов", f ? "f01" : "m00");
        }

        private IEnumerator LunchShot(GameRoot root, string name)
        {
            yield return null;
            root.FinishFade();
            yield return Shot(root, name);
            string miss = root.MissingArt();
            if (miss != null) _report.Add($"FAIL art {name}: нет спрайта {miss}");
        }

        private IEnumerator Run()
        {
            var root = FindAnyObjectByType<GameRoot>();
            yield return new WaitForSeconds(0.5f);
            var g = root.Game;
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-bob-events") >= 0 || Array.IndexOf(Environment.GetCommandLineArgs(), "-bob-lunch") >= 0 || Array.IndexOf(Environment.GetCommandLineArgs(), "-bob-evening") >= 0) // быстро: только кат-сцены, без кампании
            {
                if (Array.IndexOf(Environment.GetCommandLineArgs(), "-bob-events") >= 0) yield return EventShots(root);
                else if (Array.IndexOf(Environment.GetCommandLineArgs(), "-bob-lunch") >= 0) yield return LunchShots(root);
                else yield return EveShots(root);
                File.WriteAllLines(Path.Combine(_dir, "raycast.txt"), _report);
                Application.Quit();
                yield break;
            }
            yield return Shot(root, "title");
            yield return Check(root, "new", "settings", "lang", "quit");
            root.OpenSettings(true);
            yield return Shot(root, "settings");
            yield return Check(root, "set-sound", "set-screen", "set-back");
            root.OpenSettings(false);
            g.NewGame(20261207);
            // Вступление: каждый слайд — в начале и в конце движения (город — и на стыке плитки), дальше — кнопкой
            root.StartIntro();
            yield return null;
            var at = new[] { new[] { 1f, 14f, 46f }, new[] { 2f, 6.2f }, new[] { 1.6f, 8f }, new[] { 0.5f, 2.6f }, new[] { 0f, 4f } };
            for (int k = 0; k < root.IntroCount; k++)
            {
                foreach (var t in at[k]) { root.FinishTyping(); root.HoldIntro(t); yield return Shot(root, $"intro-{k + 1}-{(int)(t * 10)}", false); }
                if (k == 0) yield return Check(root, "intro");
                root.FinishTyping();
                root.IntroNext();
            }
            _report.Add((root.IntroOn ? "FAIL" : "OK") + " intro: после последнего слайда — анкета");
            yield return Shot(root, "create");
            yield return Check(root, "first", "last", "sign");
            g.CreateHero("f", g.C.English ? "Helen" : "Алёна", g.C.English ? "Cloudy" : "Тучина", "f03");
            var bot = new Bot(g, Bot.Style.Greedy, 7) { Slow = true };
            bool counterChecked = false, sceneChecked = false, wayChecked = false;
            int frames = 0;
            while (g.Phase != Phase.Ended && g.Phase != Phase.Title && frames++ < 20000)
            {
                // Бот делает до 30 шагов за кадр, но останавливается на каждом новом интересном экране
                string shot = null;
                for (int k = 0; k < 30 && g.Phase != Phase.Ended && g.Phase != Phase.Title; k++)
                {
                    shot = Want(g);
                    if (shot != null) break;
                    if (!counterChecked && g.Phase == Phase.Shift && g.Day == 1 && g.Current != null && !g.Busy && g.Mode == Mode.Normal && g.Current.Docs.Count >= 2 && g.Current.Lesson != null) break;
                    bot.Step();
                }
                if (!counterChecked && g.Phase == Phase.Shift && g.Day == 1 && g.Current != null && !g.Busy && g.Mode == Mode.Normal && g.Current.Docs.Count >= 2 && g.Current.Lesson != null)
                {
                    counterChecked = true;
                    yield return new WaitForSeconds(0.8f);
                    foreach (var (stage, leaving, name) in new[] { (1, false, "enter-far"), (2, false, "enter-near"), (2, true, "leave-near"), (1, true, "leave-far") })
                    {
                        root.HoldApproach(stage, leaving);
                        yield return Shot(root, name, false);
                    }
                    root.HoldApproach(3, false);
                    yield return SoundCheck(root);
                    yield return Check(root, "op:card", "passport:name", "passport:number", "passport:sig", "form:sig", "client", "memo", "menu");
                }
                if (!wayChecked && g.Phase == Phase.Scene && g.Scene != null && g.Scene.Kind != "create" && g.Day == 1)
                {
                    wayChecked = true;
                    // Первое утро: дорога на работу начинается сама и сама заканчивается
                    yield return null;
                    bool began = root.WayOn;
                    float from = Time.unscaledTime;
                    while (root.WayOn && Time.unscaledTime - from < 20) yield return null;
                    _report.Add($"{(began && !root.WayOn ? "OK" : "FAIL")} way: первое утро, {Time.unscaledTime - from:0.0} с");
                }
                if (shot != null)
                {
                    if (shot == "briefing-2") yield return null;
                    if (shot == "briefing-2")
                        foreach (var part in new[] { 0.1f, 0.5f, 0.95f }) { root.HoldDawn(part); yield return Shot(root, "dawn-" + (int)(part * 100), false); }
                    if (shot == "briefing-2")
                    {
                        for (int k = 0; k < 24; k++)
                        {
                            string miss = root.HoldWay(k / 8, k % 8);
                            if (miss != null) _report.Add("FAIL way: нет картинки " + miss);
                            if (k % 8 == 0 || k % 8 == 5 || k % 8 == 7) yield return Shot(root, "way-" + (k / 8 + 1) + "-" + k % 8, false);
                        }
                        _report.Add(Hit(root, "skip"));
                        // Следующие дни: другой автобус, другие пассажиры, другие люди у банка
                        int today = g.S.Day;
                        for (int d = 1; d <= 20; d++)
                        {
                            g.S.Day = d;
                            for (int k = 0; k < 24; k++)
                            {
                                string miss = root.HoldWay(k / 8, k % 8);
                                if (miss != null) _report.Add("FAIL way: нет картинки " + miss);
                                if (d >= 3 && d <= 6 && (k == 4 || k == 11 || k == 20)) yield return Shot(root, "way-day" + d + "-" + (k / 8 + 1), false);
                            }
                        }
                        g.S.Day = today;
                        root.FinishFade();
                    }
                    yield return Shot(root, shot);
                    // Все советы клиента и поля всех операций: самые длинные тексты стойки
                    if (shot.StartsWith("hint-"))
                        for (int k = 2; g.Hint != null; k++) { g.NextHint(); if (g.Hint != null) yield return Shot(root, shot + "-" + k); }
                    if (shot == "hint-4" || shot == "term-all")
                        foreach (var svc in g.Unlocked.ToArray()) { g.SelectOp(svc); yield return Shot(root, "term-" + svc + "-" + g.Day); }
                    if (shot == "counter-empty") yield return Check(root, "call");
                    if (!sceneChecked && g.Phase == Phase.Scene && g.Scene.Kind != "summary") { sceneChecked = true; yield return Check(root, "choice0"); }
                    bot.Step();
                }
                yield return null;
            }
            _report.Add($"{(g.EndingId != null ? "OK" : "FAIL")} campaign: концовка {g.EndingId ?? "нет"}, день {g.Day}, кадров {frames}");
            yield return EventShots(root);
            yield return LunchShots(root);
            yield return EveShots(root);
            yield return EndShots(root);
            _report.Add($"{(root.Art.MaxPacks <= ArtLibrary.KeepPacks ? "OK" : "FAIL")} art: загрузок кадров {root.Art.Loads}, в памяти не больше {root.Art.MaxPacks} пакетов, самая долгая загрузка {root.Art.SlowestLoadMs:0.0} мс");
            File.WriteAllLines(Path.Combine(_dir, "raycast.txt"), _report);
            foreach (var line in _report) Debug.Log("[BankOrBali] " + line);
            yield return new WaitForSeconds(0.3f);
            Application.Quit();
        }
    }
}
