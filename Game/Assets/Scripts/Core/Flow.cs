using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>Экран между сменами: брифинг, обед, итог, вечер, катсцена, концовка. View показывает текст по страницам, кнопки — на последней.</summary>
    public sealed class Scene
    {
        public string Kind = "text"; // text, create, summary, ending
        public string Bg = "office";
        public string Title = "", Who, Face;
        public readonly List<string> Pages = new List<string>();
        public List<Game.Row> Rows;
        public readonly List<string> Info = new List<string>();
        public readonly List<Choice> Choices = new List<Choice>();
        public string Pic;
        /// <summary>Событие смены: окно поверх терминала, рабочее место остаётся на экране.</summary>
        public bool Popup;
        /// <summary>Следующая реплика в том же кадре кат-сцены: без затемнения и выезда окна.</summary>
        public bool Cont;
        public int Seq;
    }

    public sealed class Choice
    {
        public string Label, Note;
        public bool Enabled = true;
        public Action Act;
    }

    /// <summary>Сюжет дня: механика сцен и учебная неделя. Недели 2–4 — Campaign.cs, события обеда и вечера — Events.cs.</summary>
    public sealed partial class Game
    {
        public Scene Scene { get; private set; }
        private int _sceneSeq;
        private readonly LinkedList<Action> _flow = new LinkedList<Action>();
        /// <summary>Растёт, когда пора сохраниться (начало рабочего дня). View пишет S.ToJson().</summary>
        public int SaveSeq { get; private set; }
        /// <summary>Что записать в файл: состояние на начало дня.</summary>
        public string SaveJson { get; private set; }
        public string EndingId { get; private set; }

        private string G(string text) => Txt.HeroGender(Txt.Genderize(text ?? "", S.Hero.Gender), S.Hero.Gender);
        private string FillHero(string t) => G(Txt.Fill(t, "name", S.Hero.Full, "last", S.Hero.Last, "first", S.Hero.First));
        /// <summary>Тон кожи героя 1–4 — для рук в кат-сценах (цифра на каждое лицо анкеты, game.json hero.skins).</summary>
        public string HeroSkin
        {
            get
            {
                string all = C.G["hero"]["skins"][S.Hero.Gender].Str ?? "";
                return S.Hero.Face != null && S.Hero.Face.Length == 3 && int.TryParse(S.Hero.Face.Substring(1), out int i) && i < all.Length ? all[i].ToString() : "1";
            }
        }
        /// <summary>Какой вариант кадра показать этому герою: &lt;кадр&gt;-lady — героиня, -s1 … -s4 — тон кожи; нет варианта — общий кадр.</summary>
        public string HeroPic(string pic, Func<string, bool> has)
        {
            string skin = "-s" + HeroSkin;
            if (S.Hero.Gender == "f")
                foreach (var p in new[] { pic + "-lady", pic + "-lady" + skin })
                    if (has(p + "_0")) return p;
            return has(pic + "_0") ? pic : pic + skin;
        }
        /// <summary>Чем сегодняшняя дорога на работу отличается от вчерашней: цвет автобуса, пассажиры, люди у банка.
        /// Числа наборов взаимно простые: соседние дни не совпадают ни в чём, а вся тройка повторится через 210 дней.</summary>
        public const int WayBuses = 5, WayRiders = 6, WayCrowds = 7;
        public (int Bus, int Riders, int Crowd) WayToday
        {
            get
            {
                int s = (int)((uint)S.Seed % 210);
                return ((S.Day + s) % WayBuses, (S.Day + s / 5) % WayRiders, (S.Day + s / 30) % WayCrowds);
            }
        }
        private JNode St => C.S;
        private int Price => C.N["baliPrice"].Int;

        // ================= Начало игры =================
        public void NewGame(int seed)
        {
            S = new State { Seed = seed, Rep = C.N["rep"]["start"].Int };
            GameOver = false; EndingId = null; _flow.Clear();
            _r = new Rng(seed);
            Phase = Phase.Scene;
            var sc = new Scene { Kind = "create", Bg = "office", Title = C.Ui("createTitle") };
            Show(sc);
        }

        /// <summary>Анкета героя (docs/world.md «Герой»).</summary>
        public bool CreateHero(string gender, string first, string last, string face)
        {
            if (Phase != Phase.Scene || Scene?.Kind != "create") return false;
            first = (first ?? "").Trim(); last = (last ?? "").Trim();
            if (first.Length == 0 || last.Length == 0) return false;
            S.Hero = new Hero { Gender = gender == "f" ? "f" : "m", First = first, Last = last, Face = face ?? (gender == "f" ? "f00" : "m00") };
            StartDay();
            return true;
        }

        public void Load(State s)
        {
            S = s;
            S.Localize(C.Localize);
            GameOver = false; EndingId = null;
            StartDay();
        }

        public void ToTitle()
        {
            Phase = Phase.Title;
            Scene = null;
            _flow.Clear();
            ResetDesk();
            _queue.Clear();
        }

        // ================= Механика сцен =================
        private void Show(Scene sc)
        {
            sc.Seq = ++_sceneSeq;
            if (sc.Choices.Count == 0 && sc.Kind != "create") sc.Choices.Add(new Choice { Label = C.Ui("continue") });
            Scene = sc;
            Phase = Phase.Scene;
        }

        public void Choose(int i)
        {
            if (Phase != Phase.Scene || Scene == null || i < 0 || i >= Scene.Choices.Count || !Scene.Choices[i].Enabled) return;
            var sc = Scene;
            var ch = sc.Choices[i];
            ch.Act?.Invoke();
            if (Scene == sc && Phase == Phase.Scene) Flow();
        }

        /// <summary>Следующий шаг сюжета дня.</summary>
        private void Flow()
        {
            if (_flow.Count == 0) return;
            var a = _flow.First.Value;
            _flow.RemoveFirst();
            a();
        }

        private void Then(Action a) => _flow.AddLast(a);
        /// <summary>Шаг сразу следующим — раньше уже запланированных.</summary>
        private void Now(Action a) => _flow.AddFirst(a);

        private Scene Talk(string bg, string title, string who, string face, params string[] pages)
        {
            var sc = new Scene { Bg = bg, Title = title, Who = who, Face = face };
            foreach (var p in pages) if (!string.IsNullOrEmpty(p)) sc.Pages.Add(FillHero(p));
            return sc;
        }

        private string NpcName(string id)
        {
            if (id == null) return null;
            var h = C.G["hero"];
            if (id == "palych") return h["bossName"].Str;
            if (id == "ilya") return h["ilyaName"].Str;
            if (id == "valya") return h["valyaName"].Str;
            if (C.C.Exists)
                foreach (var x in C.C["chars"].Items)
                    if (x["id"].Str == "npc_" + id) return x["name"].Str;
            return null;
        }

        private static string NpcFace(string id) => id == null ? null : id == "palych" || id == "ilya" || id == "valya" || id == "chair" ? id : "npc_" + id;

        // ================= День =================
        private void StartDay()
        {
            _flow.Clear();
            _r = new Rng(unchecked(S.Seed * 7919 + S.Day * 104729));
            F = new Factory(C, _r, S);
            Rules = F.MakeRules(Day);
            Results.Clear();
            _later.Clear();
            _vipPending = null;
            SaveJson = S.ToJson(); // до утренних событий: «Продолжить» проиграет это же утро заново, а не поверх уже случившегося
            SaveSeq++;
            if (!W1) { CampaignDay(); return; }
            BuildClients();
            if (Day == 5) UpdateMemo(); // понедельничный брифинг говорит только о том, что изменилось с пятницы
            Then(Briefing);
            Then(() => StartHalf(0));
            Flow();
        }

        private void BuildClients()
        {
            GreyToday = false; ValyaToday = false;
            if (W1)
            {
                var d = C.G["week1"][Day.ToString()];
                var am = d["am"].Items.Select(F.Scripted).ToList();
                if (d["amGen"].Exists) am.AddRange(Gen(d["amGen"], false));
                var pm = d["pm"].Items.Select(F.Scripted).ToList();
                if (d["pmGen"].Exists) pm.AddRange(Gen(d["pmGen"], false));
                _later.AddRange(am); _later.AddRange(pm);
                _split = am.Count;
                return;
            }
            // Недели 2–4 (buildDay + campDay): вид клиента — обычный, пасхалка или уникальный; персонаж из data/characters.json или случайный
            var services = Unlocked.ToList();
            var w = C.N["kind"];
            double wo = D(w["ordinary"]), wp = D(w["parody"]), tot = wo + wp + D(w["unique"]);
            if (tot <= 0) tot = 1;
            var list = new List<Client>();
            var generic = new HashSet<Client>();
            for (int i = 0; i < Quota.of; i++)
            {
                double r = _r.Next() * tot;
                string kind = r < wo ? "Обычный" : r < wo + wp ? "Пасхалка" : "Уникальный";
                var pool = F.Avail(kind, services, Day);
                if (kind == "Обычный" && _r.Next() < 0.5) pool.Clear();
                if (pool.Count == 0 && kind != "Обычный") pool = F.Avail("Обычный", services, Day);
                if (pool.Count > 0) list.Add(F.CharClient(_r.Pick(pool), services));
                else { var g = F.Generic(_r.Pick(services)); generic.Add(g); list.Add(g); }
            }
            // Каждая открытая услуга — хотя бы раз
            foreach (var svc in services)
            {
                if (list.Any(c => c.Service == svc && c.Choices == null)) continue;
                int at = list.FindIndex(c => generic.Contains(c));
                if (at >= 0) { generic.Remove(list[at]); list[at] = F.Generic(svc); generic.Add(list[at]); }
            }
            _r.Shuffle(list);
            // Новая услуга дня: первый клиент с ней — чистый, второй — с подвохом
            string fresh = services.FirstOrDefault(sv => C.G["services"][sv]["day"].Int == Day);
            if (fresh != null && list.Count >= 2)
            {
                list[0] = F.Make(new Factory.Spec { Svc = fresh });
                list[1] = F.Make(new Factory.Spec { Svc = fresh, Fraud = F.C2TrickPick(fresh) });
            }
            _later.AddRange(list);
            _split = (_later.Count + 1) / 2;
            if (Week == 4) _vipPending = F.Vip(C.G["vip"][S.WeekDay - 1]);
        }

        private List<string> Shuffled(List<string> s)
        {
            var l = s.ToList();
            _r.Shuffle(l);
            return l;
        }

        private IEnumerable<Client> Gen(JNode g, bool chars) => F.GenList(g[0].Int, g[1].Int, g[2].Strings(), chars);

        // ================= Неделя 1: брифинг, обед, итог, вечер =================
        private void Briefing()
        {
            var b = C.G["briefing"];
            var pages = new List<string>();
            var own = b[Day.ToString()];
            if (own.Exists) pages.AddRange(own.Strings());
            var sc = Talk("briefing", Txt.Fill(St["titles"]["brief"].Str, "n", Day), St["titles"]["bossWho"].Str, "palych", pages.ToArray());
            sc.Choices.Add(new Choice { Label = C.Ui("toWork") });
            Show(sc);
        }

        private void AfterMorning()
        {
            var sc = Talk("walk", St["titles"]["walkLunch"].Str, null, null, St["walkLunch"].Str);
            sc.Choices.Add(new Choice { Label = C.Ui("toLunch") });
            Show(sc);
            Then(Lunch);
            Then(() => StartHalf(1));
        }

        private void Lunch()
        {
            var l = St["w1Lunch"][Day.ToString()];
            string who = l["who"].Str;
            var sc = Talk(who == "valya" ? "canteen" : "canteen2", St["titles"]["lunch"].Str, who == "ilya" ? St["titles"]["ilyaWho"].Str : NpcName(who), NpcFace(who), l["line"].Str);
            sc.Pic = "lunch-week1-" + Day;
            sc.Choices.Add(new Choice { Label = C.Ui("afterLunch") });
            Show(sc);
        }

        /// <summary>Счётчики недели: итог недели 1 и «ошибки недели» (лучший сотрудник).</summary>
        private void CountWeek()
        {
            S.WeekClients += Results.Count;
            S.WeekGood += Results.Count(r => r.Good);
            S.WeekTimed += Results.Count(r => r.Outcome != Outcome.Left);
            S.TotalClients += Results.Count;
            S.WeekErrors += Results.Count(r => r.IsError);
            S.WeekSeconds += Results.Where(r => r.Outcome != Outcome.Left).Sum(r => r.Seconds);
        }

        private void AfterShift()
        {
            if (!W1) { CampSummary(); return; }
            int done = DoneToday;
            var sc = new Scene { Kind = "summary", Bg = "counter", Title = Txt.Fill(C.Ui("summaryTitle"), "n", Day), Rows = SummaryRows };
            sc.Info.Add(Txt.Fill(C.Ui("w1Done"), "done", done, "total", Results.Count));
            CountWeek();
            sc.Info.Add(Txt.Fill(C.Ui("w1NoPay"), "money", Txt.Money(S.Money)));
            sc.Choices.Add(new Choice { Label = C.Ui("toEvening") });
            Show(sc);
            if (S.WeekDay == 5) Then(W1Check);
            Then(() =>
            {
                var home = Talk("walkhome", St["titles"]["walkHome"].Str, null, null, St["walkHome"].Str);
                home.Choices.Add(new Choice { Label = C.Ui("home") });
                Show(home);
            });
            Then(Evening);
        }

        /// <summary>Пятница недели 1: проверка ЦБ по «благодарностям» недели (docs/week1.md).</summary>
        private void W1Check()
        {
            var pages = new List<string>();
            var weekBribes = S.Bribes.Where(b => b.Day <= 5).ToList();
            int n = weekBribes.Count;
            var ck = St["check"];
            string title;
            if (n >= 2)
            {
                double share = AuditShare(n);
                int pct = (int)Math.Round(share * 100);
                int lost = Seize(share);
                S.BribesSinceCheck = 0; S.BribeSumSince = 0;
                pages.Add(Txt.Fill(ck["w1Found"].Str, "n", n) + " " + Txt.Fill(ck["w1Lost"].Str, "money", Txt.Money(lost), "share", ck["w1Share"][pct.ToString()].Str));
                pages.Add(ck["w1"].Str + (pct >= 50 ? " " + ck["w1Hard"].Str : ""));
                _w1Seized = lost;
                title = ck["w1Title"].Str;
            }
            else { pages.Add(ck["w1Clean"].Str); pages.Add(ck["w1Closed"].Str); title = ck["w1CleanTitle"].Str; }
            bool best = n == 0 && S.WeekErrors <= St["camp"]["week"]["numbers"]["bestErrors"].Int;
            if (best) { pages.Add(ck["w1Best"].Str); S.BestUntil = Day + 5; } // портрет висит всю неделю 2, как в прототипе
            Show(Talk("boss", title, C.G["hero"]["bossName"].Str, "palych", pages.ToArray()));
            _w1Best = best;
        }

        /// <summary>Доля изъятия по числу «благодарностей» (story.json → check.numbers.share: [от, доля], по убыванию).</summary>
        private double AuditShare(int n)
        {
            foreach (var s in St["check"]["numbers"]["share"].Items) if (n >= s[0].Int) return s[1].Raw is double d ? d : 0;
            return 0;
        }

        private int _w1Seized;
        private bool _w1Best;

        private void ResetWeek()
        {
            S.WeekClients = 0; S.WeekGood = 0; S.WeekTimed = 0; S.WeekErrors = 0; S.WeekSeconds = 0; S.ReprimandsWeek = 0;
        }

        private void Evening()
        {
            if (!W1) { CampEvening(); return; }
            if (S.WeekDay == 5) { W1Friday(); return; }
            bool bribed = S.Bribes.Any(b => b.Day == Day);
            string line = bribed && St["w1EveningBribe"][Day.ToString()].Exists ? St["w1EveningBribe"][Day.ToString()].Str : St["w1Evening"][Day.ToString()].Str;
            var sc = Talk("home", St["titles"]["evening"].Str, St["titles"]["window"].Str, "hero", G(line));
            sc.Choices.Add(new Choice { Label = C.Ui("sleep"), Act = NextDay });
            Show(sc);
        }

        private void NextDay()
        {
            if (S.WeekDay == 5) { ResetWeek(); S.UsedShift.Clear(); } // события смены — заново каждую неделю
            S.Day++;
            StartDay();
        }

        // ================= Пятница недели 1 =================
        private void W1Friday()
        {
            var e = St["w1End"];
            var ad = e["ad"].Strings();
            var sc = Talk("home", St["titles"]["friday"].Str, null, null, ad[0], Txt.Fill(ad[1], "price", Txt.Money(Price)));
            sc.Pic = "ad";
            sc.Choices.Add(new Choice { Label = e["openWallet"].Str });
            Show(sc);
            Then(() =>
            {
                int lack = Math.Max(0, Price - S.Money);
                string l = lack > 0 ? Txt.Fill(e["lack"].Str, "n", Txt.Money(lack)) : e["enough"].Str;
                Show(Talk("home", St["titles"]["friday"].Str, null, null, Txt.Fill(e["wallet"].Str, "money", Txt.Money(S.Money), "lack", l), e["think"].Str));
            });
            Then(() => { var j = Talk("home", St["titles"]["friday"].Str, null, null, e["jar"].Str); j.Pic = "jar"; j.Choices.Add(new Choice { Label = e["endWeek"].Str }); Show(j); });
            Then(() =>
            {
                var w = new Scene { Kind = "summary", Bg = "home", Title = e["title"].Str };
                w.Info.Add(Txt.Fill(e["clients"].Str, "n", S.WeekClients, "ok", S.WeekGood, "err", S.WeekErrors));
                if (S.WeekTimed > 0) w.Info.Add(Txt.Fill(e["avg"].Str, "n", (int)Math.Round(S.WeekSeconds / S.WeekTimed)));
                if (_w1Best) w.Info.Add(e["portrait"].Str);
                var br = S.Bribes.Where(b => b.Day <= 5).ToList();
                w.Rows = br.Select(b => new Row { Name = b.Name, Service = C.Weekday(b.Day) + " · " + C.Svc(b.Service), Text = (b.Fraud ? e["fraud"].Str : e["honest"].Str) + " · +" + b.Sum, Good = !b.Fraud }).ToList();
                w.Info.Add(br.Count == 0 ? e["none"].Str : Txt.Fill(e["bribes"].Str, "n", br.Count, "sum", Txt.Money(br.Sum(b => b.Sum))));
                if (_w1Seized > 0) w.Info.Add(Txt.Fill(e["seized"].Str, "n", Txt.Money(_w1Seized)));
                w.Info.Add(Txt.Fill(e["wallet2"].Str, "money", Txt.Money(S.Money)));
                w.Info.Add(e["passed"].Str);
                Show(w);
            });
            Then(() =>
            {
                if (TrialOnly)
                {
                    var end = Talk("boss", e["title"].Str, C.G["hero"]["bossName"].Str, "palych", e["teaser"].Str, e["next"].Str, e["noThanks"].Str);
                    end.Choices.Add(new Choice { Label = e["toMenu"].Str, Act = () => { EndingId = "trial"; GameOver = true; Phase = Phase.Ended; } });
                    GameOver = true;
                    Show(end);
                    return;
                }
                NextDay(); // о переходе Палыч говорит один раз — на понедельничном брифинге
            });
        }

        /// <summary>Игра закончена: View удаляет сохранение и по кнопке уходит на титул.</summary>
        public bool GameOver { get; private set; }

        // ================= Для экрана =================
        /// <summary>Погода по репутации (docs/economy.md): 0 — солнце … 4 — ливень. В неделе 1 — дождь.</summary>
        public int Weather => W1 ? 3 : S.Rep >= 80 ? 0 : S.Rep >= 60 ? 1 : S.Rep >= 40 ? 2 : S.Rep >= 20 ? 3 : 4;
    }
}
