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
        public int Seq;
    }

    public sealed class Choice
    {
        public string Label, Note;
        public bool Enabled = true;
        public Action Act;
    }

    public sealed partial class Game
    {
        public Scene Scene { get; private set; }
        private int _sceneSeq;
        private readonly LinkedList<Action> _flow = new LinkedList<Action>();
        /// <summary>Растёт, когда пора сохраниться (начало рабочего дня). View пишет S.ToJson().</summary>
        public int SaveSeq { get; private set; }
        public string EndingId { get; private set; }

        private string Name => S.Hero.First;
        private string G(string text) => Txt.Genderize(text ?? "", S.Hero.Gender);
        private string FillHero(string t) => G(Txt.Fill(t, "name", S.Hero.Full, "last", S.Hero.Last, "first", S.Hero.First));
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
                    if (x["id"].Str == "npc_" + id || x["id"].Str == "npc_" + (id == "classmate" ? "classmate" : id)) return x["name"].Str;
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
            SaveSeq++;

            BuildClients();

            if (W1)
            {
                if (Day == 4) Then(() => Show(Talk("corridor", St["titles"]["warn"].Str, St["titles"]["ilyaWho"].Str, "ilya", St["ilyaWarn"].Strings().ToArray())));
                Then(Briefing);
            }
            else
            {
                Then(Morning);
            }
            Then(() => StartHalf(0));
            Flow();
        }

        private void BuildClients()
        {
            GreyToday = false;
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
            var q = Quota;
            int total = q.of, half = total / 2;
            var svcs = Unlocked.ToList();
            // Новая услуга дня: первый клиент с ней — чистый, второй — с подвохом.
            string fresh = svcs.FirstOrDefault(s => C.G["services"][s]["day"].Int == Day);
            var list = new List<Client>();
            int vip = Week == 4 ? 1 : 0;
            int n = total - vip * 2;
            int frauds = (int)Math.Round(n * D(C.N["fraudShare"]));
            var mix = F.GenList(n, frauds, Shuffled(svcs), true);
            if (fresh != null)
            {
                list.Add(F.Make(new Factory.Spec { Svc = fresh }));
                var pool = F.TrickPool(Day, fresh);
                list.Add(F.Make(new Factory.Spec { Svc = fresh, Fraud = pool.Count > 0 ? _r.Pick(pool) : null }));
                mix.RemoveRange(0, Math.Min(2, mix.Count));
            }
            list.AddRange(mix);
            // Первая неделя 2: клиент из слуха тёти Вали — после обеда, перевод в стоп-лист.
            if (Day == 6)
            {
                var rumor = F.Make(new Factory.Spec { Svc = "card", Fraud = "photo", Gender = "m" });
                rumor.Lines["hello"] = "«Карточку мне. А потом, может, и перевод — на острова»";
                S.Flags.Add("rumor:" + rumor.Name);
                list.Insert(half, rumor);
                list.RemoveAt(list.Count - 1);
            }
            int amCount = Week == 4 ? total - vip * 2 - (total - vip * 2) / 2 : half;
            _later.AddRange(list.Take(list.Count));
            _split = Math.Min(amCount, _later.Count);
            if (Week == 4)
            {
                var vips = C.G["vip"];
                _vipPending = F.Vip(vips[S.WeekDay - 1]);
            }
        }

        private List<string> Shuffled(List<string> s)
        {
            var l = s.ToList();
            _r.Shuffle(l);
            return l;
        }

        private IEnumerable<Client> Gen(JNode g, bool chars) => F.GenList(g[0].Int, g[1].Int, g[2].Strings(), chars);

        // ================= Утро =================
        private int[] Signals => (Week >= 3 ? C.N["signalsLate"] : C.N["signals"]).Items.Select(x => x.Int).ToArray();

        private void Morning()
        {
            // Проверка ЦБ: пока засветка ниже второго сигнала — проверок нет (docs/economy.md).
            double ex = S.Exposure;
            int min = Week >= 3 ? Signals[1] : C.N["checkMinExposure"].Int;
            bool check = S.ForceCheck || (ex >= min && _r.Chance(D(C.N["checkMaxChance"]) * (ex - min) / Math.Max(1, 100 - min)));
            S.ForceCheck = false;
            if (check)
            {
                int pct = SeizurePct(S.BribesSinceCheck);
                int lost = S.Money * pct / 100;
                S.Money -= lost; S.Seized += lost;
                S.Checks++; S.ChecksInRow++; S.CleanMornings = 0; S.CheckedThisWeek = true;
                S.Exposure /= 2; S.BribesSinceCheck = 0;
                AddRep(C.N["rep"]["check"].Int);
                var ck = St["check"];
                var sc = Talk("office", ck["title"].Str, null, "grey", Txt.Fill(ck["text"].Str, "pct", pct), Txt.Fill(ck["lost"].Str, "n", Txt.Money(lost)));
                Show(sc);
                if (S.ChecksInRow >= 3) { _flow.Clear(); Then(() => Ending("fired", "checks")); return; }
                Now(Signals2);
                return;
            }
            S.CleanMornings++;
            if (S.CleanMornings >= 5) S.ChecksInRow = 0;
            Signals2();
        }

        private void Signals2()
        {
            var s = Signals;
            GreyToday = S.Exposure >= s[1];
            if (S.Exposure >= s[0])
            {
                Show(Talk("corridor", "УТРО · ОКНО №3", C.G["hero"]["valyaName"].Str, "valya", St["valyaSignal"].Str));
                Now(Briefing);
                return;
            }
            Briefing();
        }

        private static int SeizurePct(int bribes)
        {
            if (bribes >= 7) return 70;
            if (bribes >= 4) return 50;
            return 30;
        }

        private void Briefing()
        {
            var b = C.G["briefing"];
            var pages = new List<string>();
            if (!W1 && S.ReprimandsInRow > 0 && S.WeekDay > 1) pages.Add(b["reprimand"].Str);
            if (!W1 && S.Exposure >= Signals[2]) pages.Add(b["exposure"].Str);
            var own = b[Day.ToString()];
            if (own.Exists) pages.AddRange(own.Strings());
            else if (!W1) pages.Add(b["generic"][(Day * 7) % b["generic"].Count].Str);
            if (Week == 4) pages.AddRange((Day == 20 ? b["vipFriday"] : b["vip"]).Strings());
            if (!W1 && S.WeekDay == 1 && S.PortraitUp) pages.Add(b["portrait"].Str);
            if (!W1 && !own.Exists) { var q = Quota; pages.Add(Txt.Fill(b["quota"].Str, "n", q.need, "m", q.of)); }
            var sc = Talk("briefing", Txt.Fill(St["titles"]["brief"].Str, "n", Day), St["titles"]["bossWho"].Str, "palych", pages.ToArray());
            sc.Choices.Add(new Choice { Label = C.Ui("toWork") });
            Show(sc);
        }

        // ================= Обед =================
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
            if (W1)
            {
                var l = St["w1Lunch"][Day.ToString()];
                string who = l["who"].Str;
                var sc = Talk("canteen", St["titles"]["lunch"].Str, who == "ilya" ? St["titles"]["ilyaWho"].Str : NpcName(who), NpcFace(who), l["line"].Str);
                sc.Choices.Add(new Choice { Label = C.Ui("afterLunch") });
                Show(sc);
                return;
            }
            if (Day == 6 || Day == 11)
            {
                var j = St[Day == 6 ? "lunchW2First" : "lunchW3First"];
                string rumorName = S.Flags.FirstOrDefault(f => f.StartsWith("rumor:"))?.Substring(6) ?? "";
                var sc = Talk("canteen", "СТОЛОВАЯ", C.G["hero"]["valyaName"].Str, "valya", j["lines"].Strings().Select(x => Txt.Fill(x, "name", rumorName)).ToArray());
                sc.Choices.Add(new Choice { Label = C.Ui("afterLunch") });
                Show(sc);
                return;
            }
            var places = new[] { "canteen", "smoke", "street", "archive" };
            string place = places[_r.Int(places.Length)];
            var ev = PickEvent(St["lunchEvents"], place);
            string title = "ОБЕД · " + St["lunchPlaces"][place]["name"].Str.ToUpperInvariant();
            if (ev.Exists) ShowEvent(ev, place, title, C.Ui("afterLunch"));
            else
            {
                var sc = Talk(place, title, null, null, St["lunchPlaces"][place]["quiet"].Str);
                sc.Choices.Add(new Choice { Label = C.Ui("afterLunch") });
                Show(sc);
            }
        }

        private JNode PickEvent(JNode events, string place)
        {
            var c = events.Items.Where(e => e["place"].Str == place && !S.Seen.Contains(e["id"].Str) && e["minDay"].Int <= Day
                                            && (!e["needFlag"].Exists || S.Flags.Contains(e["needFlag"].Str))).ToList();
            // Цепочки (событие ждёт флаг) — в первую очередь.
            var chained = c.Where(e => e["needFlag"].Exists).ToList();
            if (chained.Count > 0) return chained[0];
            if (c.Count == 0 || !_r.Chance(D(C.N["eventChance"]))) return default;
            return c[_r.Int(c.Count)];
        }

        private void ShowEvent(JNode ev, string bg, string title, string after)
        {
            S.Seen.Add(ev["id"].Str);
            if (ev["flag"].Exists && !ev["choices"].Items.Any(x => x["flag"].Exists)) S.Flags.Add(ev["flag"].Str);
            string who = ev["who"].Str;
            var sc = Talk(bg, title, NpcName(who), NpcFace(who), ev["text"].Str);
            foreach (var ch in ev["choices"].Items)
            {
                var choice = ch;
                int need = ch["needMoney"].Int;
                var opt = new Choice { Label = G(ch["label"].Str), Enabled = S.Money >= need, Note = S.Money >= need ? null : C.Ui("noMoney") };
                opt.Act = () =>
                {
                    S.Money = Math.Max(0, S.Money + choice["money"].Int);
                    S.Life += choice["life"].Int;
                    if (choice["rep"].Int != 0) AddRep(choice["rep"].Int);
                    if (choice["exposure"].Int != 0) S.Exposure = Math.Min(100, S.Exposure + choice["exposure"].Int);
                    if (choice["flag"].Exists) S.Flags.Add(choice["flag"].Str);
                    if (choice["clearFlag"].Exists) S.Flags.Remove(choice["clearFlag"].Str);
                    if (ev["flag"].Exists) S.Flags.Add(ev["flag"].Str);
                    var res = Talk(bg, title, NpcName(who), NpcFace(who), choice["res"].Str);
                    res.Choices.Add(new Choice { Label = after });
                    Show(res);
                };
                sc.Choices.Add(opt);
            }
            Show(sc);
        }

        // ================= Конец смены =================
        private void AfterShift()
        {
            int done = DoneToday;
            var sc = new Scene { Kind = "summary", Bg = "office", Title = Txt.Fill(C.Ui("summaryTitle"), "n", Day), Rows = SummaryRows };
            sc.Info.Add(W1 ? Txt.Fill(C.Ui("w1Done"), "done", done, "total", Results.Count) : Txt.Fill(C.Ui("summaryDone"), "done", done, "total", TotalToday));
            int bribes = Results.Sum(r => r.Bribe);
            S.WeekClients += Results.Count;
            S.WeekGood += Results.Count(r => r.Good);
            S.WeekTimed += Results.Count(r => r.Outcome != Outcome.Left);
            S.TotalClients += Results.Count;
            S.WeekErrors += Results.Count(r => r.IsError);
            S.WeekSeconds += Results.Where(r => r.Outcome != Outcome.Left).Sum(r => r.Seconds);
            bool fired = false;
            if (W1) sc.Info.Add(Txt.Fill(C.Ui("w1NoPay"), "money", Txt.Money(S.Money)));
            else
            {
                var q = Quota;
                if (done >= q.need)
                {
                    int pay = C.N["salary"].Int;
                    S.Money += pay; S.ReprimandsInRow = 0; S.WeekQuotaDays++;
                    AddRep(C.N["rep"]["quota"].Int);
                    sc.Info.Add(Txt.Fill(C.Ui("salaryOk"), "n", pay));
                }
                else
                {
                    int pay = C.N["salaryLow"].Int;
                    S.Money += pay; S.ReprimandsInRow++; S.ReprimandsWeek++;
                    sc.Info.Add(Txt.Fill(C.Ui("salaryLow"), "n", pay));
                    fired = S.ReprimandsInRow >= 3;
                }
            }
            if (bribes > 0 && !W1) sc.Info.Add(Txt.Fill(C.Ui("bribeRow"), "n", bribes));
            sc.Choices.Add(new Choice { Label = W1 ? C.Ui("toEvening") : C.Ui("continue") });
            Show(sc);
            if (fired) { Then(() => Ending("fired", "reprimands")); return; }
            if (S.WeekDay == 5) Then(WeekSummary);
            Then(() =>
            {
                var home = Talk("walkhome", St["titles"]["walkHome"].Str, null, null, St["walkHome"].Str);
                home.Choices.Add(new Choice { Label = C.Ui("home") });
                Show(home);
            });
            Then(Evening);
        }

        private void WeekSummary()
        {
            var w = St["week"];
            var pages = new List<string>();
            var weekBribes = S.Bribes.Where(b => (b.Day - 1) / 5 + 1 == Week).ToList();
            string w1Title = null;
            if (W1)
            {
                int n = weekBribes.Count;
                var ck = St["check"];
                if (n >= 2)
                {
                    int pct = SeizurePct(n);
                    int lost = S.Money * pct / 100;
                    S.Money -= lost; S.Seized += lost;
                    S.BribesSinceCheck = 0;
                    pages.Add(Txt.Fill(ck["w1Found"].Str, "n", n) + " " + Txt.Fill(ck["w1Lost"].Str, "money", Txt.Money(lost), "share", ck["w1Share"][pct.ToString()].Str));
                    pages.Add(ck["w1"].Str + (pct >= 70 ? " " + ck["w1Hard"].Str : ""));
                    _w1Seized = lost;
                    w1Title = ck["w1Title"].Str;
                }
                else { pages.Add(ck["w1Clean"].Str); pages.Add(ck["w1Closed"].Str); w1Title = ck["w1CleanTitle"].Str; }
            }
            else
            {
                pages.Add(Txt.Fill(w["reprimands"].Str, "n", S.ReprimandsWeek));
                if (S.WeekQuotaDays >= 3)
                {
                    if (Week == 2 && !S.Coffee) { S.Coffee = true; S.Ficus = true; pages.Add(w["coffee"].Str + " " + w["ficus"].Str); }
                    else if (Week == 3 && !S.Scanner) { S.Scanner = true; pages.Add(w["scanner"].Str); }
                }
                if (Day == 20 && S.Flags.Contains("chairOk")) pages.Add(w["chair"].Str);
            }
            bool best = weekBribes.Count == 0 && S.WeekErrors <= 2;
            S.PortraitUp = best && Day < 20;
            if (best) pages.Add(W1 ? St["check"]["w1Best"].Str : w["best"].Str);
            var sc = Talk("boss", w1Title ?? w["title"].Str, C.G["hero"]["bossName"].Str, "palych", pages.ToArray());
            Show(sc);
            _w1Best = best;
        }

        private int _w1Seized;
        private bool _w1Best;

        private void ResetWeek()
        {
            S.WeekClients = 0; S.WeekGood = 0; S.WeekTimed = 0; S.WeekErrors = 0; S.WeekSeconds = 0; S.WeekQuotaDays = 0; S.ReprimandsWeek = 0; S.CheckedThisWeek = false;
        }

        // ================= Вечер =================
        private void Evening()
        {
            if (W1)
            {
                if (S.WeekDay == 5) { W1Friday(); return; }
                bool bribed = S.Bribes.Any(b => b.Day == Day);
                string line = bribed && St["w1EveningBribe"][Day.ToString()].Exists ? St["w1EveningBribe"][Day.ToString()].Str : St["w1Evening"][Day.ToString()].Str;
                var sc = Talk("home", St["titles"]["evening"].Str, St["titles"]["window"].Str, "hero", Txt.HeroGender(Txt.Genderize(line, S.Hero.Gender), S.Hero.Gender));
                sc.Choices.Add(new Choice { Label = C.Ui("sleep"), Act = NextDay });
                Show(sc);
                return;
            }
            if (S.WeekDay == 5)
            {
                if (Day == 20) { Final(); return; }
                if (Week == 3 && !S.AgentDone && !S.CheckedThisWeek && S.Money >= Price * D(C.N["endings"]["agentShare"])) { Agent(); return; }
                Weekend();
                return;
            }
            var pick = new Scene { Bg = "home", Title = "ВЕЧЕР · " + C.Weekday(Day).ToUpperInvariant(), Who = S.Hero.Full, Face = "hero" };
            pick.Pages.Add(Day == 6 ? St["w2FirstEvening"].Str : C.Ui("evening"));
            foreach (var kv in St["eveningPlaces"].Fields)
            {
                string place = kv.Key;
                int price = kv.Value["price"].Int;
                bool same = place != "home" && place == S.LastEvening;
                bool money = S.Money >= price;
                pick.Choices.Add(new Choice
                {
                    Label = kv.Value["name"].Str, Enabled = !same && money,
                    Note = same ? "надоело" : !money ? C.Ui("noMoney") : price == 0 ? C.Ui("free2") : Txt.Money(price),
                    Act = () => GoEvening(place, price),
                });
            }
            Show(pick);
        }

        private void GoEvening(string place, int price)
        {
            S.Money -= price;
            S.Evenings++;
            if (place != "home") S.EveningsOut++;
            S.LastEvening = place;
            var ev = PickEvent(St["eveningEvents"], place);
            string title = "ВЕЧЕР · " + St["eveningPlaces"][place]["name"].Str.ToUpperInvariant();
            if (ev.Exists) { ShowEvent(ev, place, title, C.Ui("sleep")); Then(NextDay); return; }
            var sc = Talk(place, title, null, null, St["eveningPlaces"][place]["quiet"].Str);
            sc.Choices.Add(new Choice { Label = C.Ui("sleep"), Act = NextDay });
            Show(sc);
        }

        private void Weekend()
        {
            var lines = St["week"]["weekend"].Strings();
            var sc = Talk("home", "ВЫХОДНЫЕ", null, null, lines[(Week - 2) % lines.Count]);
            sc.Choices.Add(new Choice { Label = C.Ui("continue"), Act = NextDay });
            Show(sc);
        }

        private void Agent()
        {
            var a = St["agent"];
            S.AgentDone = true;
            var sc = Talk("home", a["title"].Str, "Турагентство «Мечта+»", null, a["text"].Strings().ToArray());
            sc.Choices.Add(new Choice { Label = a["yes"].Str, Act = () => { _flow.Clear(); Ending("thailand", null); } });
            sc.Choices.Add(new Choice { Label = a["no"].Str, Act = Weekend });
            Show(sc);
        }

        private void NextDay()
        {
            if (S.WeekDay == 5) ResetWeek();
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
                var wsc = Talk("home", St["titles"]["friday"].Str, null, null, Txt.Fill(e["wallet"].Str, "money", Txt.Money(S.Money), "lack", l), e["think"].Str);

                Show(wsc);
            });
            Then(() => { var j = Talk("home", St["titles"]["friday"].Str, null, null, e["jar"].Str); j.Pic = "jar"; j.Choices.Add(new Choice { Label = e["endWeek"].Str }); Show(j); });
            Then(() =>
            {
                var w = new Scene { Kind = "summary", Bg = "office", Title = e["title"].Str };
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
                var t = Talk("boss", e["title"].Str, C.G["hero"]["bossName"].Str, "palych", e["teaser"].Str, e["next"].Str);
                t.Choices.Add(new Choice { Label = e["week2"].Str, Act = NextDay });
                Show(t);
            });
        }

        // ================= Финал и концовки =================
        private void Final()
        {
            if (S.Money >= Price) { Ending("bali", null); return; }
            var k = St["contract"];
            var sc = Talk("boss", k["title"].Str, C.G["hero"]["bossName"].Str, "palych", k["text"].Str);
            sc.Choices.Add(new Choice { Label = k["sign"].Str, Act = () => Ending(S.Rep >= C.N["endings"]["boss"].Int ? "boss" : S.Rep >= C.N["endings"]["employee"].Int ? "employee" : "fired", "results") });
            if (S.EveningsOut >= C.N["endings"]["ownLife"].Int) sc.Choices.Add(new Choice { Label = k["quit"].Str, Act = () => Ending("ownlife", null) });
            Show(sc);
        }

        public bool Warm => S.EveningsOut >= C.N["endings"]["warm"].Int;

        private void Ending(string id, string reason)
        {
            _flow.Clear();
            EndingId = id;
            var e = St["endings"][id];
            var frames = e["frames"].Strings();
            var pics = e["pics"].Strings();
            for (int i = 0; i < frames.Count; i++)
            {
                int k = i;
                Then(() =>
                {
                    string text = frames[k], pic = k < pics.Count ? pics[k] : null;
                    if (text.Contains("|")) text = text.Split('|')[Warm ? 0 : 1];
                    if (pic != null && pic.Contains("|")) pic = pic.Split('|')[Warm ? 0 : 1];
                    if (text == "{reason}") text = e["reasons"][reason ?? "results"].Str;
                    var sc = Talk("ending", e["title"].Str, null, null, text);
                    sc.Kind = "ending";
                    sc.Pic = pic;
                    if (id == "ownlife" && k == 3) OwnLifeChoices(sc, e["options"]);
                    Show(sc);
                });
            }
            Then(EndScreen);
            Flow();
        }

        private void OwnLifeChoices(Scene sc, JNode o)
        {
            if (S.Money <= 0)
            {
                sc.Pages.Add(G(o["empty"].Str));
                return;
            }
            void Add(string key)
            {
                var opt = o[key];
                sc.Choices.Add(new Choice { Label = opt[0].Str, Act = () => { S.Money = 0; var r = Talk("ending", sc.Title, null, null, opt[1].Str); r.Kind = "ending"; r.Pic = key == "window" ? "pigeons" : key == "mom" ? "mom" : "bum"; Show(r); } });
            }
            if (S.Flags.Contains("metBum")) Add("bum");
            Add("mom");
            Add("window");
        }

        private void EndScreen()
        {
            var es = St["endScreen"];
            var sc = new Scene { Kind = "ending", Bg = "ending", Title = St["endings"][EndingId]["title"].Str, Pic = "title" };
            sc.Pages.Add(Txt.Fill(es["stats"].Str, "days", Day, "money", Txt.Money(S.Money)));
            sc.Choices.Add(new Choice { Label = es["again"].Str, Act = () => { Phase = Phase.Ended; } });
            Show(sc);
            Phase = Phase.Scene;
            GameOver = true;
        }

        /// <summary>Игра закончена: View удаляет сохранение и по кнопке уходит на титул.</summary>
        public bool GameOver { get; private set; }

        // ================= Для экрана =================
        /// <summary>Погода по репутации (docs/economy.md): 0 — солнце … 4 — ливень. В неделе 1 — дождь.</summary>
        public int Weather => W1 ? 3 : S.Rep >= 80 ? 0 : S.Rep >= 60 ? 1 : S.Rep >= 40 ? 2 : S.Rep >= 20 ? 3 : 4;
    }
}
