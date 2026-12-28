using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>
    /// Недели 2–4 (дни 6–20), как в прототипе: утро (отложенные эффекты, проверка ЦБ, тётя Валя), брифинг, обед, итог дня,
    /// вечер, события смены, итоги недели, турагент, финал и концовки. Тексты — data/story.json (camp, lunch, evening).
    /// </summary>
    public sealed partial class Game
    {
        private JNode Camp => St["camp"];
        private readonly List<string> _briefExtra = new List<string>();
        private readonly List<string> _dayNotes = new List<string>();
        private int _auditLost;
        private double _auditShare;
        private bool _auditClean;
        private double _heatHalf;
        private int _shadowHalf;
        public string EventToday { get; private set; }
        /// <summary>Событие смены на ближайших клиентах: light, cb, journalist, boss.</summary>
        public string EventType { get; private set; }
        private int _eventLeft, _served, _eventAt;
        private bool _forceCb;
        public bool LightOut => EventType == "light";

        private (int need, int of) DayNorm => Quota;
        /// <summary>Сигнал звучит, когда засветка перешла порог: один раз за подъём и не чаще раза в несколько дней.</summary>
        private bool Signal(int level, bool came, int day) => HeatSignal >= level && !came && (day == 0 || Day - day >= Heat["signalGap"].Int);

        /// <summary>Изъятие ЦБ: доля от «благодарностей» с прошлой проверки (docs/economy.md). Старые накопления не трогают.</summary>
        private int Seize(double share)
        {
            int lost = (int)Math.Floor(Math.Min(S.Money, S.BribeSumSince) * share);
            S.Money -= lost;
            return lost;
        }

        /// <summary>Что сегодня действует после обеда и вечера — список на свободном терминале.</summary>
        public List<string> Boosts
        {
            get
            {
                var l = new List<string>();
                if (W1) return l;
                var T = Camp["boosts"];
                void Add(bool on, string key) { if (on) l.Add(T[key].Str); }
                Add(S.AutofillUntil >= Day, "autofill");
                Add(SwapBtns, "swap");
                Add(Fx.NoMath, "noMath"); Add(Fx.HardMath && !Fx.NoMath, "hardMath");
                double k = Fx.PatMul * (Fx.Calm ? 1 / 1.2 : 1);
                Add(k < 0.999, "patMore"); Add(k > 1.001, "patLess");
                Add(Fx.BribeX > 1, "bribeMore"); Add(Fx.BribeX < 1, "bribeLess");
                Add(Fx.RepX2, "repX2"); Add(Fx.NoFraud, "noFraud");
                Add(SalaryMul > 1, "salaryMore"); Add(SalaryCut, "salaryCut");
                return l;
            }
        }

        private int HeatSignal => Signals.Count(t => S.Heat >= t);
        private int[] Signals => (Week >= 3 ? C.N["signalsLate"] : C.N["signals"]).Items.Select(x => x.Int).ToArray();
        private JNode Heat => C.N["heat"];

        /// <summary>Сменная репутация исхода: журналист — вдвое, «удвоение» с обеда — только плюс.</summary>
        private void ResultRep(double d, bool noDouble = false)
        {
            if (EventType == "journalist" && !noDouble) d *= 2;
            if (Fx.RepX2 && d > 0) d *= 2;
            AddRep(d);
        }

        // ================= Утро =================
        private void UpdateMemo()
        {
            if (S.MemoDay == Day) return;
            if (S.MemoDay > 0) { S.MemoPrevStop = S.MemoStop; S.MemoPrevLimit = S.MemoLimit; S.MemoPrevColor = S.MemoColor; }
            S.MemoStop = Rules.Stop.ToList(); S.MemoLimit = Rules.Limit; S.MemoColor = Rules.BannedColor; S.MemoDay = Day;
        }

        private void CampaignDay()
        {
            UpdateMemo();
            EventType = null; EventToday = null; _served = 0;
            _eventAt = 1 + _r.Int(Math.Max(1, Quota.of - 2));
            if (S.BossAnswer == null || (Day - 1) % 5 == 0) S.BossAnswer = _r.Pick(new[] { "classic", "motley", "white" });
            Fx = new DayFx { NoMath = S.NoMath, HardMath = S.HardMath };
            S.NoMath = false; S.HardMath = false;
            RumorToday = null; SalaryMul = 0; SalaryCut = false; ExtraHalf.Clear(); ShadowToday = 0;
            if (SwapBtns) { ActOrder = new List<string> { "do", "refuse", "bribe", "ask" }; SwapBtns = false; }
            Invite = null; Treat = false; Invited = false; Dream = false;
            _forceCb = S.CbFrom > 0 && Day >= S.CbFrom && Day <= S.CbTo;
            _briefExtra.Clear(); _dayNotes.Clear(); _heatHalf = 0; _shadowHalf = 0;
            var special = ApplyMorning();
            double boost = S.AuditBoost > 0 ? Num(St["check"]["numbers"]["boost"]) : 0;
            if (S.AuditBoost > 0) S.AuditBoost--;
            if (MorningAudit(boost)) return;
            BuildClients();
            foreach (var k in special) { var c = F.Special(k); if (c != null) Inject(_later, c); }
            ValyaToday = Signal(1, S.ValyaCame, S.ValyaDay);
            if (HeatSignal < 1) S.ValyaCame = false;
            if (ValyaToday) { S.ValyaCame = true; S.ValyaDay = Day; }
            GreyToday = Signal(2, S.GreyCame, S.GreyDay);
            if (HeatSignal < 2) S.GreyCame = false;
            if (GreyToday) { S.GreyCame = true; S.GreyDay = Day; }
            CampBrief(); // предупреждение тёти Вали — у окошка, в начале смены (StartHalf)
            Then(() => StartHalf(0));
        }

        /// <summary>Особый клиент встаёт на место обычного случайного (injectClient).</summary>
        private void Inject(List<Client> list, Client c)
        {
            int i = list.FindIndex(x => !x.Authored && !x.Vip && x.Choices == null && x.Lesson == null);
            if (i >= 0) list[i] = c; else list.Insert(_r.Int(list.Count + 1), c);
        }

        /// <summary>Отложенные эффекты вчерашнего вечера и запланированное на сегодня (applyMorning).</summary>
        public List<string> ApplyMorning()
        {
            var n = S.Next; S.Next = new NextDay();
            var mo = Camp["morning"];
            Fx.PatMul = n.Pat > 0 ? n.Pat : 1;
            MissFirst = n.MissFirst;
            _briefExtra.AddRange(n.Brief);
            if (n.Rep != 0) AddRep(n.Rep);
            if (MissFirst) _briefExtra.Add("bad|" + mo["late"].Str);
            var todays = S.Sched.Where(x => x.Day == Day).ToList();
            S.Sched.RemoveAll(x => x.Day == Day);
            var clients = n.Clients.ToList();
            foreach (var x in todays)
            {
                switch (x.Kind)
                {
                    case "client": clients.Add(x.Type); break;
                    case "bossTax":
                    {
                        int v = JsRound(S.Money * Num(mo["numbers"]["bossTax"]));
                        S.Money -= v;
                        _briefExtra.Add("bad|" + Txt.Fill(mo["bossTax"].Str, "v", v));
                        break;
                    }
                    case "fil":
                        { var fn = mo["numbers"]["fil"]; if (_r.Next() < Num(fn["chance"])) { S.Money += x.Amount * fn["mult"].Int; _briefExtra.Add("good|" + Txt.Fill(mo["filWin"].Str, "v", x.Amount * fn["mult"].Int)); }
                        else _briefExtra.Add("bad|" + mo["filLose"].Str); }
                        break;
                    case "pyramid":
                        { var pn = mo["numbers"]["pyramid"]; if (_r.Next() < Num(pn["chance"])) { S.Money += x.Amount * pn["mult"].Int; _briefExtra.Add("good|" + Txt.Fill(mo["pyramidWin"].Str, "v", x.Amount * pn["mult"].Int)); }
                        else _briefExtra.Add("bad|" + mo["pyramidLose"].Str); }
                        break;
                }
            }
            return clients;
        }

        /// <summary>Утренняя проверка ЦБ (morningAudit): шанс выше порога засветки; изъятие — по «благодарностям» с прошлой проверки.</summary>
        public bool MorningAudit(double boost)
        {
            var h = Heat;
            double from = Num(h["from"]);
            double p = Math.Min(Num(h["cap"]), Num(h["k"]) * Math.Max(0, (S.Heat - from) / (100 - from)) + boost);
            bool forced = S.ForceCheck; S.ForceCheck = false; _auditClean = false; _auditLost = 0;
            if (!forced && !(_r.Next() < p)) { S.AuditStreak = 0; return false; }
            int n = S.BribesSinceCheck;
            var cn = St["check"]["numbers"];
            S.Heat *= Num(cn["heatKeep"]); S.BribesSinceCheck = 0;
            if (n < cn["minBribes"].Int) { S.BribeSumSince = 0; _auditClean = true; S.AuditStreak = 0; return false; }
            _auditShare = AuditShare(n);
            _auditLost = Seize(_auditShare);
            S.BribeSumSince = 0;
            AddRep(C.N["rep"]["audit"].Int);
            S.AuditStreak++; S.AuditsWeek++;
            if (S.AuditStreak >= h["fire"].Int)
            {
                var mo = Camp["morning"];
                var sc = Talk("boss", mo["fireTitle"].Str, St["titles"]["bossWho"].Str, "palych", Txt.Fill(mo["fireText"].Str, "first", S.Hero.First, "lost", Txt.Money(_auditLost)));
                sc.Choices.Add(new Choice { Label = mo["fireGo"].Str, Act = () => CampEnding("fired", "cb") });
                Show(sc);
                return true;
            }
            return false;
        }

        private string MemoBrief()
        {
            var b = Camp["brief"];
            string Names(IEnumerable<string> ids) => string.Join(", ", ids.Select(id => C.Country(id)?.Name ?? id));
            if (S.MemoPrevStop == null) return Txt.Fill(b["memoFirst"].Str, "stop", Names(S.MemoStop), "limit", Txt.Money(S.MemoLimit));
            var o = new List<string>();
            var add = S.MemoStop.Where(x => !S.MemoPrevStop.Contains(x)).ToList();
            var rem = S.MemoPrevStop.Where(x => !S.MemoStop.Contains(x)).ToList();
            if (add.Count > 0) o.Add(Txt.Fill(b["memoStop"].Str, "x", Names(add)));
            if (rem.Count > 0) o.Add(Txt.Fill(b["memoFree"].Str, "x", Names(rem)));
            if (S.MemoLimit != S.MemoPrevLimit) o.Add(Txt.Fill(b["memoLimit"].Str, "n", Txt.Money(S.MemoLimit)));
            if (S.MemoColor != null && S.MemoColor != S.MemoPrevColor) o.Add(Txt.Fill(b["memoColor"].Str, "c", S.MemoColor));
            if (S.MemoColor == null && S.MemoPrevColor != null) o.Add(Txt.Fill(b["memoColorOff"].Str, "c", S.MemoPrevColor));
            o.Add(b["memoRates"].Str);
            return Txt.Fill(b["memoFrom"].Str, "list", string.Join("; ", o));
        }

        /// <summary>Утренний брифинг недель 2–4 (showBrief).</summary>
        private void CampBrief()
        {
            var b = Camp["brief"];
            var L = new List<string>();
            if (Day == 6) L.Add(b["day6"].Str);
            else if (Day % 5 == 1) L.Add(Txt.Fill(b["weekStart"].Str, "norm", Quota.need, "n", Quota.of) + (Week == 4 ? b["lastWeek"].Str : ""));
            else L.Add(b["dayLines"][Day % b["dayLines"].Count].Str);
            if (S.UpBrief != null) { L.Add(b["upgrades"][S.UpBrief].Str); S.UpBrief = null; }
            if (Day % 5 == 1 && S.PortraitUp) L.Add(b["best"].Str);
            string svc = C.ServiceOrder.FirstOrDefault(s => C.G["services"][s]["day"].Int == Day);
            if (svc != null && b["svc"][svc].Exists) L.Add(b["svc"][svc].Str);
            if (Week == 4) L.Add(Day == C.Days ? b["vipFriday"].Str : b["vip"].Str);
            var pages = new List<string> { string.Join("\n\n", L.Select(l => "— " + l)) };
            var news = new List<string>();
            if (S.PraiseHero) { news.Add(b["praise"].Str); S.PraiseHero = false; }
            if (_auditLost > 0) news.Add(Txt.Fill(b["audit"].Str, "pct", (int)Math.Round(_auditShare * 100), "lost", Txt.Money(_auditLost)) + (S.AuditStreak > 1 ? Txt.Fill(b["auditStreak"].Str, "n", S.AuditStreak) : b["auditFirst"].Str));
            if (_auditClean) news.Add(b["auditClean"].Str);
            if (HeatSignal >= 3) news.Add("— " + Camp["morning"]["signals"][2].Str);
            foreach (var x in _briefExtra) news.Add(x.Substring(x.IndexOf('|') + 1));
            _briefExtra.Clear();
            if (news.Count > 0) pages.Add(string.Join("\n\n", news));
            var memo = MemoBrief();
            if (S.ReprimandsInRow > 0) memo += "\n\n" + Txt.Fill(b["reprimand"][S.ReprimandsInRow > 1 ? 1 : 0].Str, "n", S.ReprimandsInRow);
            string quote = b["quotes"][(Day - 1) % b["quotes"].Count].Str;
            if ((Day - 1) % 5 == 0 && S.BossAnswer != null) quote += "\n\n" + b["hints"][S.BossAnswer].Str;
            pages.Add(memo + "\n\n" + quote);
            var sc = Talk("briefing", Txt.Fill(St["titles"]["brief"].Str, "n", Day), St["titles"]["bossWho"].Str, "palych", pages.ToArray());
            sc.Choices.Add(new Choice { Label = C.Ui("toWork") });
            Show(sc);
        }

        // ================= Смена: особые клиенты и события =================
        /// <summary>Добавки к половине дня: слух, гость с улицы, опоздание (startHalf).</summary>
        private void CampHalf(int h)
        {
            if (h == 1 && RumorToday != null) { var c = F.Special(RumorToday); if (c != null) { Inject(_queue, c); _queue.Remove(c); _queue.Insert(0, c); } RumorToday = null; } // первым после обеда — пока слух свежий
            if (h == 1) { foreach (var k in ExtraHalf) { var c = F.Special(k); if (c != null) _queue.Add(c); } ExtraHalf.Clear(); }
            if (h == 0 && MissFirst && _queue.Count > 0) { var gone = Pop(); Results.Add(new Result { Name = gone.Name, Service = gone.Choices != null ? "unique" : gone.Service, Outcome = Outcome.Left, Fraud = gone.Fraud }); AddRep(C.N["rep"]["left"].Int); MissFirst = false; }
            if (h == 1 && MissOne && _queue.Count > 0) { var gone = Pop(); Results.Add(new Result { Name = gone.Name, Service = gone.Choices != null ? "unique" : gone.Service, Outcome = Outcome.Left, Fraud = gone.Fraud }); MissOne = false; }
        }

        private Client Pop() { var c = _queue[_queue.Count - 1]; _queue.RemoveAt(_queue.Count - 1); return c; }

        /// <summary>Событие посреди смены — окно поверх терминала, одной страницей.</summary>
        private Scene Popup(string title, params string[] text)
        {
            var sc = Talk("office", title, null, null, string.Join("\n\n", text.Where(t => !string.IsNullOrEmpty(t))));
            sc.Popup = true;
            return sc;
        }

        /// <summary>Особый клиент с выбором (мама, друг): разговор у окна вместо документов.</summary>
        private void UniqueTalk(Client c)
        {
            var sc = Popup(c.Name, c.Line("hello"));
            foreach (var ch in c.Choices)
            {
                var x = ch;
                sc.Choices.Add(new Choice
                {
                    Label = x.Label,
                    Act = () =>
                    {
                        ResultRep(x.Rep);
                        if (x.Money != 0) S.Money = Math.Max(0, S.Money + x.Money);
                        Results.Add(new Result { Name = c.Name, Service = "unique", Outcome = x.Rep >= 0 ? Outcome.Ok : Outcome.Error, Seconds = c.Served });
                        S.LastOp = "honest";
                        var r = Popup(c.Name, x.Reply);
                        r.Choices.Add(new Choice { Label = C.Ui("next"), Act = BackToShift });
                        Show(r);
                    },
                });
            }
            Show(sc);
        }

        /// <summary>Сцена посреди смены закрыта — обратно к стойке.</summary>
        private void BackToShift()
        {
            Scene = null;
            Phase = Phase.Shift;
            ResetDesk();
            SetSpeech("");
            if (!AfterClientEvent() && QueueEmpty && !WaitLeave) EndHalf();
        }

        /// <summary>После каждого клиента: счётчик события смены и запуск нового (afterClient). true — показана сцена события.</summary>
        private bool AfterClientEvent()
        {
            if (W1) return false;
            _served++;
            if (EventType != null && --_eventLeft <= 0) EventType = null;
            if (EventType == null && EventToday == null && _served >= _eventAt && Current == null && (_queue.Count > 0 || _later.Count > 0))
            {
                StartEvent();
                if (EventToday != null) return true;
            }
            return false;
        }

        private void StartEvent()
        {
            var sn = Camp["shift"]["numbers"]; var W = sn["weights"]; var fame = sn["journalistFame"];
            var w = new List<(string k, double v)>
            {
                ("light", Num(W["light"])), ("cb", Num(W["cb"])), ("journalist", Num(W["journalist"]) + (S.Rep > fame["rep"].Int ? Num(fame["add"]) : 0)), ("boss", Num(W["boss"])),
                ("robbery", S.RobberyDone ? 0 : Num(W["robbery"]) + (double)S.Money / Price),
            };
            w = w.Select(x => S.UsedShift.Contains(x.k) ? (x.k, 0.0) : x).ToList();
            double tot = w.Sum(x => x.v);
            if (tot <= 0 && !_forceCb) { EventToday = null; return; }
            double r = _r.Next() * tot;
            string type = "light";
            foreach (var x in w) { if (r < x.v) { type = x.k; break; } r -= x.v; }
            if (_forceCb) { type = "cb"; _forceCb = false; S.CbFrom = S.CbTo = 0; } // обещанный ревизор приходит один раз
            EventToday = type; S.UsedShift.Add(type);
            var E = Camp["shift"];
            if (type == "robbery") { S.RobberyDone = true; Robbery(); return; }
            EventType = type; _eventLeft = 2;
            if (type == "boss") { if (QueueEmpty && Current == null && !WaitLeave) EndHalf(); return; } // Палыч молча встал за спиной: сцены нет
            var sc = Popup(E[type]["title"].Str, E[type]["text"].Str, E["note"].Str);
            sc.Choices.Add(new Choice { Label = E["go"].Str, Act = type == "cb" ? (Action)CbAsk : BackToShiftQuiet });
            Show(sc);
        }

        private void BackToShiftQuiet()
        {
            Scene = null;
            Phase = Phase.Shift;
            if (QueueEmpty && Current == null && !WaitLeave) EndHalf();
        }

        private void CbAsk()
        {
            var E = Camp["shift"];
            string last = S.LastOp;
            if (last == null) { BackToShiftQuiet(); return; }
            void After(string msg) { var a = Popup(E["cb"]["title"].Str, msg); a.Choices.Add(new Choice { Label = E["go"].Str, Act = BackToShiftQuiet }); Show(a); }
            var CN = E["numbers"]["cb"];
            var sc = Popup(E["cb"]["title"].Str, E["cbAsk"].Str);
            sc.Choices.Add(new Choice
            {
                Label = E["cbHonest"].Str,
                Act = () =>
                {
                    if (last == "honest") { AddRep(CN["honestRep"].Int); After(E["cbHonestOk"].Str); }
                    else { AddRep(C.N["rep"]["audit"].Int); int lost = Seize(Num(CN["honestTake"])); After(Txt.Fill(E["cbHonestBad"].Str, "lost", lost)); }
                },
            });
            sc.Choices.Add(new Choice
            {
                Label = E["cbHush"].Str,
                Act = () =>
                {
                    if (last == "honest") { if (_r.Next() < Num(CN["hushPass"])) After(E["cbHushPass"].Str); else { AddRep(CN["hushAwkRep"].Int); After(E["cbHushAwk"].Str); } }
                    else if (_r.Next() < Num(CN["hushOk"])) After(E["cbHushOk"].Str);
                    else { AddRep(C.N["rep"]["audit"].Int * CN["hushRepMult"].Int); int lost = Seize(Num(CN["hushTake"])); After(Txt.Fill(E["cbHushBad"].Str, "lost", lost)); }
                },
            });
            Show(sc);
        }

        /// <summary>Грабитель у окошка: на столе лежит его записка.</summary>
        public bool Robbing => Current?.Id == "robber";
        public string RobberNote => Camp["shift"]["robNote"].Str;

        /// <summary>Проверяющий под видом клиента: что произошло и чем грозит. Он ещё стоит у окошка; уходит после кнопки.</summary>
        private void StingPopup(string text, int lost)
        {
            var T = Camp["sting"];
            var sc = Popup(T["title"].Str, G(Txt.Fill(T[text].Str, "n", Txt.Money(lost))));
            sc.Choices.Add(new Choice { Label = Camp["shift"]["go"].Str, Act = () => { Scene = null; Phase = Phase.Shift; } });
            Show(sc);
        }

        private void Robbery()
        {
            var E = Camp["shift"];
            void Done(string msg) { var a = Popup(E["robTitle"].Str, msg); a.Choices.Add(new Choice { Label = E["go"].Str, Act = BackToShiftQuiet }); Show(a); }
            var RN = E["numbers"]["robbery"];
            ResetDesk();
            SetSpeech("");
            Current = new Client { Id = "robber", Name = E["robWho"].Str, Face = "robber", Grey = true, Visit = true, Patience = 100, Service = "card" };
            var sc = Popup(E["robbery"]["title"].Str, E["robbery"]["text"].Str);
            sc.Choices.Add(new Choice { Label = E["robGive"].Str, Act = () => { Current = null; AddRep(RN["giveRep"].Int); Done(E["robGiveText"].Str); } });
            sc.Choices.Add(new Choice
            {
                Label = E["robAlarm"].Str,
                Act = () =>
                {
                    Current = null;
                    if (_r.Next() < Num(RN["alarmChance"])) { AddRep(RN["alarmRep"].Int); S.PraiseHero = true; Done(E["robAlarmOk"].Str); }
                    else { AddRep(RN["alarmBadRep"].Int); Done(E["robAlarmBad"].Str); }
                },
            });
            Show(sc);
        }

        /// <summary>«Благодарность» недель 2–4: засветка, счётчики, ревизор ЦБ и журналист (doShadow). Возвращает сумму, которая дойдёт до банки.</summary>
        private int CampShadow(Client c, int offer, out bool repDone)
        {
            repDone = false;
            ShadowToday++; S.ShadowTotal++;
            double h = Heat["add"][Math.Max(0, c.DealTier)].Int * (c.Vip ? 2 : 1);
            _heatHalf += h; _shadowHalf++;
            S.BribesSinceCheck++; S.WeekBribes++;
            var E = Camp["shift"];
            var rp = C.N["rep"];
            if (EventType == "cb")
            {
                ResultRep(rp["bribe"].Int + OutRep(c, Outcome.Shadow, rp["bribe"].Int) + rp["audit"].Int, true);
                Say(E["cbBribe"].Str, true);
                repDone = true;
                return 0;
            }
            if (EventType == "journalist")
            {
                repDone = true;
                var jn = E["numbers"]["journalist"]; int jm = jn["mult"].Int;
                if (_r.Next() < Num(jn["luck"])) { ResultRep(rp["bribe"].Int + OutRep(c, Outcome.Shadow, rp["bribe"].Int), true); Say(E["jLuck"].Str, false); return offer; }
                ResultRep(rp["bribe"].Int * jm + OutRep(c, Outcome.Shadow, rp["bribe"].Int), true);
                Say(Txt.Fill(E["jBad"].Str, "n", offer * jm), true);
                return offer - offer * jm;
            }
            return offer;
        }

        private void HeatHalfEnd()
        {
            S.Heat = _shadowHalf > 0 ? Math.Min(100, S.Heat + _heatHalf) : Math.Max(0, S.Heat - Heat["cool"].Int);
            _shadowHalf = 0; _heatHalf = 0;
        }

        // ================= Обед =================
        private static readonly string[] LunchPlaces = { "canteen", "smoke", "wc", "street" };
        private static readonly Dictionary<string, string> LunchBg = new Dictionary<string, string> { { "canteen", "canteen" }, { "smoke", "smoke" }, { "wc", "corridor" }, { "street", "street" } };
        private static readonly Dictionary<string, string> NpcFaces = new Dictionary<string, string>
        {
            { "lesha", "npc_lesha" }, { "valya", "valya" }, { "zina", "npc_zina" }, { "rimma", "npc_rimma" }, { "tolik", "npc_tolik" }, { "zaven", "npc_zaven" }, { "bum", "npc_bum" },
            { "fil", "npc_fil" }, { "granny", "granny" }, { "chair", "chair" }, { "kirill", "npc_kirill" }, { "masha", "npc_masha" }, { "boss", "palych" }, { "snezh", "npc_snezh" }, { "diplo", "npc_diplo" }, { "hero", "hero" },
            { "door", "npc_neigh" }, { "mom", "npc_mom" }, { "yar", "npc_yar" }, { "tv", "npc_tv" }, { "date", "npc_date_f" }, { "kassa", "npc_kassa" }, { "scarf", "npc_scarf" }, { "cyborg", "npc_cyborg" }, { "barista", "npc_barista" }, { "host", "npc_host" }, { "guest", "npc_guest" }, { "match", "npc_match_f" }, { "fortune", "npc_fortune" }, { "classmate", "npc_classmate" }, { "friend", "npc_friend" }, { "friend2", "npc_friend2" },
        };

        private JNode LunchEv(string place, string id) => St["lunch"]["events"].Items.FirstOrDefault(e => e["place"].Str == place && e["id"].Str == id);

        public List<JNode> LunchPool(string place) => St["lunch"]["events"].Items.Where(e => e["place"].Str == place && !e["forced"].Bool
            && (e["repeat"].Bool || !S.UsedLunch.Contains(e["id"].Str)) && Math.Max(St["lunch"]["numbers"]["minDay"].Int, St["lunch"]["numbers"]["dayStep"].Int * Math.Max(1, e["day"].Int)) <= Day && (!e["need"].Exists || S.Money >= e["need"].Int)).ToList();

        private string LunchTitle(string place) => Txt.Fill(St["lunch"]["title"].Str, "place", St["lunch"]["places"][place]["name"].Str.ToUpperInvariant());

        private void CampLunch()
        {
            if (Day == 6 && !S.UsedLunch.Contains("rumor")) { PlayLunch("canteen", LunchEv("canteen", "rumor")); return; }
            if (Day == 11) { LunchHint(); return; }
            while (S.Forced.Count > 0)
            {
                var f = S.Forced[0].Split('|'); S.Forced.RemoveAt(0);
                var fe = LunchEv(f[0], f[1]);
                if (fe.Exists) { PlayLunch(f[0], fe); return; }
                break;
            }
            if (S.Flags.Contains("shawarma") || S.Flags.Contains("dishFresh")) { DeskLunch(); return; } // обещанная шаурма и вчерашняя готовка — на ближайшем обеде
            var LN = St["lunch"]["numbers"]; double desk = Num(LN["desk"]);
            double r = _r.Next();
            if (r < desk) { DeskLunch(); return; }
            string key = LunchPlaces[Math.Min(3, (int)Math.Floor((r - desk) / Num(LN["place"])))];
            var pool = LunchPool(key);
            if (key == "street")
            {
                var real = pool.Where(e => !e["repeat"].Bool).ToList();
                var ev = real.Count > 0 && _r.Next() < real.Count / (real.Count + 1.0) ? _r.Pick(real) : pool.FirstOrDefault(e => e["repeat"].Bool);
                PlayLunch(key, ev);
                return;
            }
            var P = St["lunch"]["places"][key];
            if (pool.Count == 0 || _r.Next() < Num(LN["nothing"]))
            {
                foreach (var q in P["nothing"]["do"].Items) EvOp(q, new EvX());
                QuietLunch(key);
                return;
            }
            PlayLunch(key, _r.Pick(pool));
        }

        private void LunchHint() => ShowShots(LunchBg["canteen"], LunchTitle("canteen"), new[] { St["lunch"]["hintShot"] }, new EvX(), ToWork);

        private void ToWork(Scene sc) => sc.Choices.Add(new Choice { Label = C.Ui("toWork") });

        private void QuietLunch(string place)
        {
            var sc = Talk(LunchBg[place], LunchTitle(place), null, null, St["lunch"]["places"][place]["nothing"]["text"].Str);
            sc.Pic = "lunch-quiet-" + place;
            ToWork(sc);
            Show(sc);
        }

        private void DeskLunch()
        {
            var D = St["lunch"]["desk"];
            string text, pic;
            if (S.Flags.Remove("shawarma")) { text = D["shawarma"].Str; pic = "zaven"; }
            else if (S.Flags.Remove("dishFresh") && S.Vals.TryGetValue("dish", out var dish) && St["evening"]["dishes"][dish].Exists) { text = St["evening"]["dishes"][dish]["text"].Str; pic = dish; }
            else
            {
                var food = D["food"].Strings();
                text = _r.Pick(food);
                pic = D["foodPics"].Strings()[food.IndexOf(text)];
            }
            var sc = Talk("mug", Txt.Fill(St["lunch"]["title"].Str, "place", D["title"].Str.ToUpperInvariant()), null, null, text);
            sc.Pic = "lunch-desk-" + pic;
            ToWork(sc);
            Show(sc);
        }

        private string NpcWho(string npc) => npc == null || npc == "hero" ? null : npc == "boss" ? St["titles"]["bossWho"].Str : St["lunch"]["npcs"][npc].Str ?? (Eve["npcs"][npc].Exists ? G(Eve["npcs"][npc].Str) : NpcName(npc));

        /// <summary>Портрет говорящего; сосед сверху, пара на свидании и мэтч — противоположного пола.</summary>
        private string SayFace(string npc) => npc == null || !NpcFaces.TryGetValue(npc, out var fc) ? null : S.Hero.Gender != "f" ? fc : npc == "door" ? "npc_neigh_m" : npc == "date" ? "npc_date_m" : npc == "match" ? "npc_match_m" : fc;

        private void PlayLunch(string place, JNode ev)
        {
            if (!ev.Exists) { DeskLunch(); return; }
            if (!ev["repeat"].Bool) S.UsedLunch.Add(ev["id"].Str);
            PlayShots(LunchBg[place], LunchTitle(place), ev, ToWork);
        }

        // ---------- Кат-сцена: кадры shots → выбор → кадр развязки shot (docs/lunch-scenes.md, docs/evening-scenes.md) ----------
        private void PlayShots(string bg, string title, JNode ev, Action<Scene> end)
        {
            var x = new EvX();
            if (ev["rumor"].Bool) EvLine(ev, x); // выбрать примету до первого кадра
            ShowShots(bg, title, ev["shots"].Items, x, last =>
            {
                foreach (var o in EvOpts(ev))
                {
                    var opt = o;
                    last.Choices.Add(new Choice
                    {
                        Label = EvLabel(opt),
                        Act = () =>
                        {
                            var y = new EvX();
                            EvRun(opt, y);
                            if (y.Cook != null) { Cook(y.Cook); return; }
                            ShowShots(bg, title, new[] { y.Shot }, y, end);
                        },
                    });
                }
            });
        }

        /// <summary>Показывает реплики кадров по одной; кнопки последней ставит finish.</summary>
        private void ShowShots(string bg, string title, IEnumerable<JNode> shots, EvX x, Action<Scene> finish)
        {
            var beats = new List<Scene>();
            foreach (var shot in shots)
            {
                bool cont = false;
                foreach (var say in shot["say"].Items)
                {
                    string who = say["who"].Str;
                    var sc = Talk(bg, title, NpcWho(who), SayFace(who), EvText(EvPick(say["text"]), x));
                    sc.Pic = EvText(shot["pic"].Str, x);
                    sc.Cont = cont;
                    cont = true;
                    beats.Add(sc);
                }
            }
            for (int i = 0; i + 1 < beats.Count; i++)
            {
                var next = beats[i + 1];
                beats[i].Choices.Add(new Choice { Label = C.Ui("continue"), Act = () => Show(next) });
            }
            finish(beats[beats.Count - 1]);
            Show(beats[0]);
        }

        /// <summary>Все события обеда — для самопроверки сборки и тестов.</summary>
        public List<string> LunchScenes() => St["lunch"]["events"].Items.Select(e => e["id"].Str).ToList();

        /// <summary>Все кадры события, включая развязки и варианты слуха, — самопроверка сверяет, что увидела каждый.</summary>
        public HashSet<string> LunchPics(string id) => ScenePics(St["lunch"]["events"].Items.First(e => e["id"].Str == id));

        private HashSet<string> ScenePics(JNode ev)
        {
            var pics = new List<string>(ev["shots"].Items.Select(s => s["pic"].Str));
            void Walk(JNode o)
            {
                if (o["shot"].Exists) pics.Add(o["shot"]["pic"].Str);
                foreach (var k in new[] { "then", "else" }) if (o[k].Exists) Walk(o[k]);
            }
            foreach (var o in ev["opts"].Items) Walk(o);
            foreach (var o in ev["opts"].Items)
                foreach (var q in o["do"].Items.Where(q => q["cook"].Exists)) pics.AddRange(new[] { "eve-cook-game", "eve-cook-3b", "eve-cook-3a-" + q["cook"].Str });
            pics = pics.SelectMany(p => new[] { Txt.HeroGender(p, "m"), Txt.HeroGender(p, "f") }).ToList();
            pics = pics.SelectMany(p => p.Contains("{fortuneKey}") ? Eve["fortune"].Items.Select(f => p.Replace("{fortuneKey}", f["pic"].Str)) : new[] { p }).ToList();
            return new HashSet<string>(pics.SelectMany(p => p.Contains("{rumorKey}") ? St["lunch"]["rumors"].Fields.Select(r => p.Replace("{rumorKey}", r.Key)) : new[] { p }));
        }

        /// <summary>Обеды в один экран: показать нужный вне очереди — для самопроверки сборки и тестов.</summary>
        public List<Action> LunchSingles()
        {
            var all = new List<Action>();
            for (int d = 1; d <= 5; d++) { int day = d; all.Add(() => { S.Day = day; Lunch(); }); }
            foreach (var p in LunchPlaces.Where(p => St["lunch"]["places"][p]["nothing"].Exists)) { var place = p; all.Add(() => QuietLunch(place)); }
            all.Add(LunchHint);
            all.Add(() => { S.Flags.Add("shawarma"); DeskLunch(); });
            foreach (var f in St["evening"]["dishes"].Fields) { var dish = f.Key; all.Add(() => { S.Vals["dish"] = dish; S.Flags.Add("dishFresh"); DeskLunch(); S.Vals.Remove("dish"); }); }
            for (int i = 0; i < 25; i++) all.Add(DeskLunch); // еда случайная: столько раз, чтобы выпала вся
            return all;
        }

        /// <summary>Показать событие обеда вне очереди — для самопроверки сборки и тестов.</summary>
        public void PreviewLunch(string id)
        {
            var ev = St["lunch"]["events"].Items.First(e => e["id"].Str == id);
            PlayLunch(ev["place"].Str, ev);
        }

        // ================= Итог дня =================
        private static readonly Outcome[] ErrRes = { Outcome.Error, Outcome.Fooled, Outcome.Refused, Outcome.Wrong, Outcome.Left, Outcome.Angry, Outcome.Offended };

        private void CampSummary()
        {
            var sm = Camp["summary"];
            var (norm, _) = DayNorm;
            int done = DoneToday;
            bool ok = done >= norm, mercy = false;
            string up = null;
            if (ok)
            {
                S.ReprimandsInRow = 0;
                AddRep(C.N["rep"]["quota"].Int);
                if (S.UpWeek != Week)
                {
                    up = !S.Coffee ? "coffee" : !S.Scanner ? "scanner" : !S.Ficus ? "ficus" : null;
                    if (up != null) { if (up == "coffee") S.Coffee = true; else if (up == "scanner") S.Scanner = true; else S.Ficus = true; S.UpWeek = Week; }
                }
            }
            else if (EventToday != null && done == norm - 1) mercy = true;
            else { S.ReprimandsInRow++; S.ReprimandsWeek++; }
            double wage = ok ? C.N["salary"].Int : C.N["salaryLow"].Int;
            if (SalaryMul > 0) wage *= SalaryMul;
            if (SalaryCut) wage = JsRound(wage * Num(C.N["salaryCut"]));
            S.Money += (int)wage;
            S.WeekErr += Results.Count(r => ErrRes.Contains(r.Outcome));
            CountWeek();
            if (up != null) S.UpBrief = up; // об обновке говорит только Палыч, на ближайшем брифинге
            var sc = new Scene { Kind = "summary", Bg = "counter", Title = Txt.Fill(C.Ui("summaryTitle"), "n", Day), Rows = SummaryRows };
            sc.Info.Add(Txt.Fill(sm["done"].Str, "done", done, "norm", norm));
            sc.Info.Add(ok ? sm["ok"].Str : mercy ? sm["mercy"].Str : sm["fail"].Str);
            sc.Info.AddRange(_dayNotes); _dayNotes.Clear();
            sc.Info.Add(Txt.Fill(sm["wage"].Str, "n", (int)wage, "half", ok ? "" : sm["half"].Str, "money", Txt.Money(S.Money)));
            bool fired = S.ReprimandsInRow >= C.N["reprimands"].Int;
            bool friday = Day % 5 == 0;
            sc.Choices.Add(new Choice
            {
                Label = fired ? sm["toFire"].Str : friday ? sm["toWeek"].Str : sm["toEvening"].Str,
                Act = () => { if (fired) CampEnding("fired", "norm"); else if (friday) WeekResults(); else CampEvening(); },
            });
            Show(sc);
        }

        // ================= Вечер =================
        private JNode Eve => St["evening"];

        public List<JNode> EveAvail(string place) => Eve["events"].Items.Where(e => e["place"].Str == place && !S.UsedEve.Contains(e["id"].Str) && EvCond(e["cond"])
            && (!e["need"].Exists || !Treat && S.Money >= e["need"].Int) && (!Eve["places"][place]["ticket"].Exists || Treat || S.Money >= Eve["places"][place]["ticket"].Int)).ToList();

        private string PlaceTitle(string place) => Txt.Fill(Eve["placeTitle"].Str, "place", place.ToUpperInvariant());

        private void CampEvening(string note = null)
        {
            Treat = false; Invited = false;
            if (S.Flags.Contains("jealous") && S.Flags.Contains("neighbor"))
            {
                S.Flags.Remove("jealous"); S.Flags.Remove("neighbor"); Achievements.Add("goat");
                var j = Talk("home", PlaceTitle(Eve["places"]["home"]["name"].Str), null, null, Eve["jealous"].Str);
                j.Pic = "eve-flood-note";
                j.Choices.Add(new Choice { Label = C.Ui("continue"), Act = () => CampEvening() });
                Show(j);
                return;
            }
            string ban = S.LastEvening;
            var order = Eve["order"].Strings();
            bool Open(string p) => p != ban && (p == "home" || EveAvail(p).Count > 0);
            string invPlace = Invite?.Split('|')[0];
            // Кроме друзей идти некуда, а на платный вечер у них не хватает — зовут сами
            if (!order.Any(p => p != "friends" && Open(p)) && (ban == "friends" || !EveAvail("friends").Any(e => e["need"].Exists)) && !(invPlace != null && order.Contains(invPlace)))
            {
                Treat = true;
                var pool = ban != "friends" ? EveAvail("friends") : new List<JNode>();
                if (pool.Count > 0)
                {
                    var t = Talk("friends", Txt.Fill(Eve["title"].Str, "n", Day), null, null, Eve["treat"].Str);
                    t.Pic = "eve-treat-1";
                    t.Choices.Add(new Choice { Label = Eve["treatGo"].Str, Act = () => PlayEvening("friends", _r.Pick(pool)) });
                    Show(t);
                    return;
                }
                Treat = false;
                QuietHome();
                return;
            }
            var sc = Talk("home", Txt.Fill(Eve["title"].Str, "n", Day), null, null, note ?? (Day == 6 ? Eve["introDay6"].Str : Eve["intro"].Str) + "\n\n" + Eve["ask"].Str);
            foreach (var p0 in order)
            {
                string p = p0;
                var P = Eve["places"][p];
                sc.Choices.Add(new Choice
                {
                    Label = (P["short"].Str ?? P["name"].Str) + " · " + P["hint"].Str,
                    Act = () =>
                    {
                        if (invPlace == p)
                        {
                            string id = Invite.Split('|')[1];
                            var iv = Eve["events"].Items.FirstOrDefault(e => e["place"].Str == p && e["id"].Str == id && !S.UsedEve.Contains(id));
                            Invite = null;
                            if (iv.Exists) { Treat = true; Invited = true; PlayEvening(p, iv); return; }
                        }
                        if (p == ban) { CampEvening(G(Eve["ban"][p].Str)); return; }
                        var pool = EveAvail(p);
                        if (p == "home" && pool.Count == 0) { QuietHome(); return; }
                        if (pool.Count == 0) { CampEvening(p == "cinema" && S.Money < P["ticket"].Int ? Eve["noTicket"].Str : Eve["noMood"].Str); return; }
                        PlayEvening(p, _r.Pick(pool));
                    },
                });
            }
            Show(sc);
        }

        private void QuietHome()
        {
            S.LastEvening = "home";
            EvePlaque("home", Eve["places"]["home"]["name"].Str, Eve["quiet"].Str);
        }

        private void PlayEvening(string place, JNode ev)
        {
            S.UsedEve.Add(ev["id"].Str);
            var P = Eve["places"][place];
            if (P["ticket"].Exists) Pay(P["ticket"].Int);
            S.LastEvening = place;
            if (place != "home") { S.EveningsOut++; S.Life++; }
            string where = ev["quiz"].Bool ? Eve["quizPlace"].Str : P["name"].Str;
            string bg = ev["quiz"].Bool ? "cafe" : place;
            if (ev["shots"].Exists) { PlayShots(bg, PlaceTitle(where), ev, Sleep); return; }
            string npc = ev["npc"].Str;
            string who = ev["who"].Str;
            if (!string.IsNullOrEmpty(who) && Treat) who += Invited ? Eve["invited"].Str : Eve["treated"].Str;
            var sc = Talk(bg, PlaceTitle(where), string.IsNullOrEmpty(who) ? null : who, npc != null && NpcFaces.TryGetValue(npc, out var fc) ? fc : null, EvLine(ev));
            foreach (var o in EvOpts(ev))
            {
                var opt = o;
                sc.Choices.Add(new Choice
                {
                    Label = EvLabel(opt),
                    Act = () =>
                    {
                        var x = new EvX();
                        string txt = EvRun(opt, x);
                        if (x.Cook != null) { Cook(x.Cook); return; }
                        if (txt == null) return;
                        EvePlaque(bg, where, txt, Dream ? "beach" : null);
                        Dream = false;
                    },
                });
            }
            Show(sc);
        }

        private void EvePlaque(string bg, string where, string text, string pic = null)
        {
            var sc = Talk(bg, PlaceTitle(where), null, null, text);
            sc.Pic = pic;
            Sleep(sc);
            Show(sc);
        }

        private void Sleep(Scene sc)
        {
            Dream = false;
            sc.Choices.Add(new Choice { Label = Eve["sleep"].Str, Act = () => { Treat = false; NextDay(); } });
        }

        // ---------- Вечерние кат-сцены вне очереди — для самопроверки сборки и тестов ----------
        private IEnumerable<JNode> EveShots => Eve["events"].Items.Where(e => e["shots"].Exists);
        public List<string> EveScenes() => EveShots.Select(e => e["id"].Str).ToList();
        public HashSet<string> EvePics(string id) => ScenePics(EveShots.First(e => e["id"].Str == id));

        /// <summary>Звонок друзей: дома уже были вчера, на остальное нет ни денег, ни событий.</summary>
        public void PreviewTreat()
        {
            foreach (var e in Eve["events"].Items.Where(e => e["place"].Str != "friends")) S.UsedEve.Add(e["id"].Str);
            S.Money = 0; S.LastEvening = "home"; Invite = null;
            CampEvening();
        }

        public void PreviewEvening(string id, bool invited = false)
        {
            Treat = Invited = invited;
            var ev = EveShots.First(e => e["id"].Str == id);
            PlayEvening(ev["place"].Str, ev);
        }

        /// <summary>Подводит игру к одному из предсказаний гадалки (evening.fortune, pic).</summary>
        public void PreviewFate(string key)
        {
            S.Rep = key == "beach" || key == "box" ? 30 : key == "office" ? 80 : 50;
            if (key == "beach") S.Money = BaliPrice;
            if (key == "door") { S.Life = C.N["endings"]["ownLife"].Int; S.Flags.Add("dateStay"); }
        }

        /// <summary>Смена, в которой ошибок больше, чем верных решений.</summary>
        public void PreviewBadDay()
        {
            Results.Clear();
            Results.Add(new Result { Outcome = Outcome.Error });
        }

        /// <summary>Вечер, выбор места — для самопроверки (постеры на стене).</summary>
        public void PreviewPick() => CampEvening();

        /// <summary>Смена дня 16 в нужной ситуации — для самопроверки сборки: ограбление, проверяющие, тётя Валя, гости из слуха, прошивка, машинка.</summary>
        public void PreviewShift(string what)
        {
            Load(new State { Seed = 5, Day = 16, Money = 2000, Hero = S.Hero, AutofillUntil = what == "firmware" ? 99 : 0 });
            _flow.Clear();
            S.Heat = what == "valya" ? 100 : 0;
            GreyToday = false;
            StartHalf(0);
            if (what == "valya") return;
            if (what == "boosts" || what == "boosts-rubik")
            {
                S.Cat = true; S.Vals["deskItem"] = what == "boosts" ? "cactus" : "rubik"; S.Coffee = true; S.AutofillUntil = 99;
                SwapBtns = true; Fx.HardMath = true; Fx.PatMul = 1.3; Fx.BribeX = 1.5; Fx.RepX2 = true; SalaryCut = true; // длиннее список за день не бывает
                return;
            }
            if (what == "grey") { Current = F.Grey(); SetSpeech(Camp["morning"]["greyTalk"].Strings()[0]); Busy = true; AwaitClick = true; return; }
            if (what == "robbery") { EventToday = what; Robbery(); return; }
            var c = what == "sting" || what == "beard" || what == "firmware" ? F.Special("beard") : what == "deposit" ? F.Make(new Factory.Spec { Svc = "deposit" }) : F.Special(what);
            c.Patience = 100; Current = c; EventToday = "talk";
            SetSpeech(c.Line("hello"));
            if (what == "sting") { Finish(c, Outcome.Sting, C.G["lines"]["sting"].Str, Stamp.None); StingPopup("text", 460); }
            if (what == "beard") Finish(c, Outcome.Fooled, c.Line("ok"), Stamp.Done);
            if (what == "firmware") SelectOp("transfer");
            if (what == "deposit") { SelectOp("deposit"); StartMini(c); CounterFeed(0); }
        }

        /// <summary>Записка после свидания: роман с соседом сверху закончен.</summary>
        public void PreviewNote()
        {
            S.Flags.Add("neighbor"); S.Flags.Add("jealous");
            CampEvening();
        }

        /// <summary>Сцена дошла до кнопки «Спать»: дальше — уже следующий день.</summary>
        public bool AtSleep => Scene.Choices.Count == 1 && Scene.Choices[0].Label == Eve["sleep"].Str;

        /// <summary>Верный шаг рецепта, пока идёт готовка; иначе null.</summary>
        public string CookStep { get; private set; }

        /// <summary>Готовка: рецепт на первой странице, потом шаги по памяти (cookGame).</summary>
        private void Cook(string k)
        {
            var d = Eve["dishes"][k];
            var ck = Eve["cook"];
            var steps = d["steps"].Strings();
            var order = steps.Select((s, i) => (s, i)).ToList();
            _r.Shuffle(order);
            string name = d["name"].Str;
            int at = 0;
            Scene Step()
            {
                var sc = Talk("home", ck["title"].Str, null, null);
                sc.Pic = "eve-cook-game";
                sc.Cont = at > 0;
                CookStep = steps[at];
                if (at == 0) sc.Pages.Add(Txt.Fill(ck["recipe"].Str, "name", name, "steps", string.Join(" → ", steps)));
                sc.Pages.Add(at == 0 ? ck["hidden"].Str + "\n\n" + ck["again"].Str : string.Join(" → ", steps.Take(at)));
                foreach (var (s, _) in order)
                {
                    string st = s;
                    sc.Choices.Add(new Choice
                    {
                        Label = st,
                        Act = () =>
                        {
                            CookStep = null;
                            if (st != steps[at]) { S.Life++; EvePlaque("home", Eve["places"]["home"]["name"].Str, Txt.Fill(ck["fail"].Str, "name", name), "eve-cook-3b"); return; }
                            at++;
                            if (at == steps.Count) { S.Vals["dish"] = k; S.Flags.Add("dishFresh"); S.Life++; EvePlaque("home", Eve["places"]["home"]["name"].Str, Txt.Fill(ck["ok"].Str, "name", name), "eve-cook-3a-" + k); return; }
                            Show(Step());
                        },
                    });
                }
                return sc;
            }
            Show(Step());
        }

        // ================= Неделя: итоги, выходные, турагент, финал =================
        private void WeekResults()
        {
            var wk = Camp["week"];
            var L = new List<string> { Txt.Fill(wk["closed"].Str, "w", Week, "n", S.ReprimandsWeek) };
            bool best = S.WeekBribes == 0 && S.WeekErr <= wk["numbers"]["bestErrors"].Int;
            if (best && Day < C.Days) { S.BestUntil = Day + 5; L.Add(G(wk["best"].Str)); }
            else if (S.WeekBribes > 0) L.Add(wk["bribes"].Str);
            if (Day == C.Days && S.ChairRes != null) L.Add(S.ChairRes == "good" ? wk["chairGood"].Str : wk["chairBad"].Str);
            var sc = Talk("boss", Txt.Fill(wk["title"].Str, "w", Week), St["titles"]["bossWho"].Str, "palych", string.Join("\n\n", L.Select(l => "— " + l)));
            Action next = Day == C.Days ? (Action)FinalChoice : Day == 15 && TuragentOk ? (Action)Turagent : Weekend;
            sc.Choices.Add(new Choice { Label = wk["next"].Str, Act = next });
            Show(sc);
        }

        private void Weekend()
        {
            var wk = Camp["week"];
            S.WeekBribes = 0; S.WeekErr = 0; S.ReprimandsWeek = 0; S.AuditsWeek = 0; S.LastEvening = "";
            var sc = Talk("home", wk["weekendTitle"].Str, null, null, _r.Pick(wk["weekend"].Strings()));
            sc.Choices.Add(new Choice { Label = wk["monday"].Str, Act = NextDay });
            Show(sc);
        }

        private int ThaiCost => JsRound(Price * Num(C.N["endings"]["agentShare"]));
        private bool TuragentOk => !S.Flags.Contains("turagent") && S.Money >= ThaiCost && S.AuditsWeek == 0;

        private void Turagent()
        {
            S.Flags.Add("turagent");
            var t = Camp["turagent"];
            var sc = Talk("phone", t["title"].Str, t["who"].Str, null, t["text"].Str, Txt.Fill(t["price"].Str, "n", Txt.Money(ThaiCost)));
            sc.Choices.Add(new Choice { Label = t["yes"].Str, Act = () => { S.Money -= ThaiCost; CampEnding("thai", null); } });
            sc.Choices.Add(new Choice { Label = t["no"].Str, Act = Weekend });
            Show(sc);
        }

        private void FinalChoice()
        {
            var f = Camp["final"];
            var e = C.N["endings"];
            var sc = Talk("boss", f["title"].Str, St["titles"]["bossWho"].Str, "palych", f["text"].Str, Txt.Fill(f["jar"].Str, "money", Txt.Money(S.Money)));
            sc.Choices.Add(new Choice { Label = f["sign"].Str, Act = () => CampEnding(S.Rep >= e["boss"].Int ? "boss" : S.Rep >= e["employee"].Int ? "month" : "fired", "results") });
            if (S.Money >= Price) sc.Choices.Add(new Choice { Label = Txt.Fill(f["bali"].Str, "price", Txt.Money(Price)), Act = () => { S.Money -= Price; CampEnding("bali", null); } });
            if (S.EveningsOut >= e["ownLife"].Int) sc.Choices.Add(new Choice { Label = f["free"].Str, Act = EndFree });
            Show(sc);
        }

        // ================= Концовки =================
        public bool Warm => S.EveningsOut >= C.N["endings"]["warm"].Int;
        private static readonly Dictionary<string, string> EndingIds = new Dictionary<string, string> { { "thai", "thailand" }, { "month", "employee" }, { "free", "ownlife" } };
        private string _fireCause;

        private string EndText(string t) => G(Txt.Fill(t, "first", S.Hero.First, "last", S.Hero.Last, "cause", Camp["ends"]["fired"]["cause"][_fireCause ?? "results"].Str));

        /// <summary>Показать концовку с первого кадра — для проверки снимками и тестов. cause — причина увольнения (cb, norm, results).</summary>
        public void PreviewEnding(string key, bool warm, string cause = "results")
        {
            S.EveningsOut = warm ? C.N["endings"]["warm"].Int : 0;
            if (key == "free") EndFree(); else CampEnding(key, cause);
        }

        private void CampEnding(string key, string cause)
        {
            _flow.Clear();
            _fireCause = cause;
            EndingId = EndingIds.TryGetValue(key, out var id) ? id : key;
            var E = Camp["ends"][key];
            var frames = E["frames"].Strings().Select(EndText).ToList();
            var pics = EndPics(key, frames.Count);
            if (E["warm"].Exists)
            {
                frames.Add(EndText(Warm ? E["warm"].Str : E["sad"].Str));
                pics.Add("end-" + key + (Warm ? "-warm" : "-sad"));
            }
            ShowFrames(E["title"].Str, frames, pics, null);
        }

        /// <summary>Кадры концовки: end-<концовка>-1, -2… Поле pics в story.json — фоны HTML-прототипа.</summary>
        private static List<string> EndPics(string key, int n) => Enumerable.Range(1, n).Select(i => "end-" + key + "-" + i).ToList();

        private void ShowFrames(string title, List<string> frames, List<string> pics, Action choiceAt2, int i = 0)
        {
            var ends = Camp["ends"];
            var sc = Talk("ending", title, null, null, frames[i]);
            sc.Kind = "ending";
            sc.Pic = pics[Math.Min(i, pics.Count - 1)];
            bool last = i == frames.Count - 1 && !(choiceAt2 != null && i == 2);
            if (last) { sc.Choices.Add(new Choice { Label = ends["again"].Str, Act = () => { GameOver = true; Phase = Phase.Ended; } }); GameOver = true; }
            else sc.Choices.Add(new Choice { Label = ends["next"].Str, Act = () => { if (choiceAt2 != null && i == 2) choiceAt2(); else ShowFrames(title, frames, pics, choiceAt2, i + 1); } });
            Show(sc);
        }

        /// <summary>«Своя жизнь»: три кадра, выбор, что сделать с банкой, кадр с ответом и последний — новый клерк (endFree).</summary>
        private void EndFree()
        {
            _flow.Clear();
            EndingId = "ownlife";
            var F2 = Camp["ends"]["free"];
            var frames = F2["frames"].Strings().Select(EndText).ToList();
            void After(string key) => ShowFrames(F2["title"].Str, new List<string> { F2[key + "Text"].Str, F2["last"].Str }, new List<string> { "end-free-" + key, "end-free-last" }, null);
            void Choose()
            {
                var sc = Talk("ending", F2["jarTitle"].Str, null, null);
                sc.Kind = "ending"; sc.Pic = S.Money > 0 ? "end-free-jar" : "end-free-empty";
                if (S.Money <= 0)
                {
                    sc.Pages.Add(G(F2["empty"].Str));
                    sc.Choices.Add(new Choice { Label = F2["coin"].Str, Act = () => After("coin") });
                }
                else
                {
                    sc.Pages.Add(Txt.Fill(F2["ask"].Str, "money", Txt.Money(S.Money)));
                    if (S.Flags.Contains("bum")) sc.Choices.Add(new Choice { Label = F2["bum"].Str, Act = () => After("bum") });
                    sc.Choices.Add(new Choice { Label = F2["mom"].Str, Act = () => After("mom") });
                    sc.Choices.Add(new Choice { Label = F2["window"].Str, Act = () => After("window") });
                }
                Show(sc);
            }
            ShowFrames(F2["title"].Str, frames, EndPics("free", frames.Count), Choose);
        }
    }
}
