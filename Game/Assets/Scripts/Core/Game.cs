using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    public enum Phase { Title, Briefing, Shift, Lunch, Summary, Evening, ExtraIntro }

    /// <summary>Режим стойки: обычный, отказ (курсор-лупа), мини-игра «цвет карты».</summary>
    public enum Mode { Normal, Refuse, CardColor }

    /// <summary>Выбранная лупой причина отказа.</summary>
    public sealed class RefusalPick
    {
        public string Reason;
        public Doc Doc;
        public string Key;
        public string Label;
    }

    /// <summary>
    /// Учебная неделя у стойки: дни, очередь, терминал, сверка лупой, отказ, итог дня, уроки наставника.
    /// Перенос ядра index.html (decide, fieldClick, refuseWith, finish, startHalf, уроки) — без UnityEngine.
    /// Экран (View) только читает состояние и вызывает действия.
    /// </summary>
    public sealed class Game
    {
        public readonly GameData Data;
        private readonly Rng _rng;
        public readonly ClientFactory Factory;

        public Game(GameData data, int seed)
        {
            Data = data;
            _rng = new Rng(seed);
            Factory = new ClientFactory(data, _rng);
        }

        // ---------- Состояние ----------
        public Phase Phase { get; private set; } = Phase.Title;
        public int Day { get; private set; }
        public bool Extra { get; private set; }
        public int Half { get; private set; }
        public DateTime Today { get; private set; }

        public readonly List<Client> Queue = new List<Client>();
        private readonly List<Client> _later = new List<Client>();
        private int _split;
        public Client Current { get; private set; }
        public string Op { get; private set; }
        public readonly Dictionary<string, string> Inputs = new Dictionary<string, string>();
        public string NeedField { get; private set; }
        public string TerminalHint { get; private set; } = "";
        public Mode Mode { get; private set; }
        public RefusalPick Refusal { get; private set; }
        private (Doc doc, string key, string grp)? _pick;
        public readonly List<Result> Results = new List<Result>();

        /// <summary>Реплика в облачке и чья она.</summary>
        public string Speech { get; private set; } = "";
        public string Toast { get; private set; } = "";
        public bool ToastBad { get; private set; }
        /// <summary>Растёт при каждом новом уведомлении: View по нему перезапускает таймер 3 с.</summary>
        public int ToastSeq { get; private set; }
        /// <summary>Растёт, когда урок не пускает действие: View «подталкивает» облачко.</summary>
        public int NudgeSeq { get; private set; }
        public Stamp Stamp { get; private set; }
        /// <summary>Клиент обслужен, ждём 3 с (или клика «Дальше» после урока), затем Continue().</summary>
        public bool Busy { get; private set; }
        public bool AwaitClick { get; private set; }
        public Outcome? LastOutcome { get; private set; }

        /// <summary>Уроки наставника включены (выключают тесты и, позже, повторное прохождение).</summary>
        public bool Lessons = true;

        public List<string> Unlocked => Data.Unlocked(Extra ? 1 : Day);
        public int DoneToday => Results.Count(r => r.Outcome == Outcome.Ok || r.Outcome == Outcome.Caught);

        // ---------- Урок наставника ----------
        private List<JNode> _steps;
        private int _stepIndex = -1;
        public bool InLesson => _steps != null;
        private JNode Step => _steps != null && _stepIndex >= 0 && _stepIndex < _steps.Count ? _steps[_stepIndex] : default;
        /// <summary>Показывать кнопку «Дальше»: шаг урока без действия или конец урока.</summary>
        public bool CanNext => AwaitClick || (InLesson && Step["next"].Bool);
        public IReadOnlyList<string> Highlights => InLesson && !AwaitClick ? (IReadOnlyList<string>)Step["hl"].Strings() : Array.Empty<string>();

        // ---------- Дни ----------
        public void Begin()
        {
            Day = 1;
            Extra = false;
            StartDay();
        }

        private void StartDay()
        {
            Today = Data.DateOfDay(Day);
            Factory.Today = Today;
            Results.Clear();
            _later.Clear();
            var script = Data["days"][Day.ToString()];
            if (!Extra && script.Exists)
            {
                var am = script["am"].Items.Select(Factory.Scripted).ToList();
                var pm = script["pm"].Items.Select(Factory.Scripted).ToList();
                _later.AddRange(am);
                _later.AddRange(pm);
                _split = am.Count;
            }
            else
            {
                var x = Data["extraShift"];
                var list = Factory.GenList(x["clients"].Int, x["tricks"].Int, new[] { "card" }, x["trickDay"].Int);
                _later.AddRange(list);
                _split = (list.Count + 1) / 2;
            }
            Phase = Extra ? Phase.ExtraIntro : Phase.Briefing;
        }

        /// <summary>Пустая смена в нужный день — для тестов: клиентов кладут в Queue и вызывают CallNext.</summary>
        public void StartTestShift(int day)
        {
            Day = day;
            Today = Data.DateOfDay(day);
            Factory.Today = Today;
            Results.Clear();
            _later.Clear();
            Half = 1;
            ResetDesk();
            Queue.Clear();
            Phase = Phase.Shift;
        }

        public IReadOnlyList<string> BriefingLines => Data["briefing"][Day.ToString()].Strings();

        /// <summary>Строки памятки дня: только то, что уже нужно (docs/week1.md).</summary>
        public IReadOnlyList<string> MemoLines => new[] { "Сегодня: " + Txt.Date(Today), Data["memo"]["check"].Str };

        public void BriefingDone()
        {
            if (Phase != Phase.Briefing && Phase != Phase.ExtraIntro) return;
            StartHalf(0);
        }

        private void StartHalf(int h)
        {
            Half = h;
            ResetDesk();
            int n = h == 0 ? Math.Min(_split, _later.Count) : _later.Count;
            Queue.Clear();
            Queue.AddRange(_later.Take(n));
            _later.RemoveRange(0, n);
            Phase = Phase.Shift;
            AutoLesson();
        }

        public void LunchDone()
        {
            if (Phase == Phase.Lunch) StartHalf(1);
        }

        public void SummaryDone()
        {
            if (Phase != Phase.Summary) return;
            Phase = Phase.Evening;
            if (EveningLine == null) EveningDone();
        }

        public string EveningLine => Extra ? null : Data["evening"][Day.ToString()].Str;

        public void EveningDone()
        {
            if (Phase != Phase.Evening) return;
            Day++;
            if (!Data["days"][Day.ToString()].Exists) Extra = true;
            StartDay();
        }

        private void EndHalf()
        {
            ResetDesk();
            Phase = Half == 0 ? Phase.Lunch : Phase.Summary;
        }

        // ---------- Очередь ----------
        public void CallNext(int index = 0)
        {
            if (Phase != Phase.Shift || Current != null || Busy || index < 0 || index >= Queue.Count) return;
            Current = Queue[index];
            Queue.RemoveAt(index);
            ResetDesk(keepClient: true);
            Speech = Current.Line("hello");
            if (Current.Lesson != null && Lessons) StartLesson(Current.Lesson);
        }

        private void AutoLesson()
        {
            if (Lessons && Phase == Phase.Shift && Current == null && Queue.Count > 0 && Queue[0].Lesson != null) CallNext(0);
        }

        private void ResetDesk(bool keepClient = false)
        {
            if (!keepClient) Current = null;
            Op = null;
            Inputs.Clear();
            NeedField = null;
            TerminalHint = "";
            Mode = Mode.Normal;
            Refusal = null;
            _pick = null;
            Stamp = Stamp.None;
            Busy = false;
            AwaitClick = false;
        }

        // ---------- Терминал ----------
        public void SelectOp(string service)
        {
            if (Current == null || Busy || Mode != Mode.Normal || !Unlocked.Contains(service)) return;
            if (!Gate("op")) return;
            Op = service;
            NeedField = null;
            TerminalHint = "";
            CheckLesson();
        }

        public void ClearInput(string field)
        {
            if (Current == null || Busy || Mode != Mode.Normal || !Gate("field")) return;
            Inputs.Remove(field);
        }

        /// <summary>Ключ поля документа → поле терминала (клик по значению переносит его в терминал).</summary>
        public static string TerminalFieldOf(Doc d, string key)
        {
            if (key == "name") return "name";
            if (key == "number" && d.Kind == DocKind.Passport) return "passport";
            return null;
        }

        /// <summary>Клик по полю документа: в обычном режиме — перенос в терминал, в режиме отказа — лупа.</summary>
        public void ClickField(Doc d, string key)
        {
            if (Current == null || Busy || d == null || !Current.Docs.Contains(d)) return;
            if (Mode == Mode.Refuse) { Loupe(d, key); return; }
            if (Mode != Mode.Normal) return;
            string f = TerminalFieldOf(d, key);
            if (f == null || d[key] == null) return;
            if (!Gate("field")) return;
            if (Op == null) { Say(Data.Msg("pickOp"), true); return; }
            if (!Data.ServiceFields(Op).Contains(f)) return;
            Inputs[f] = d[key];
            if (NeedField == f) { NeedField = null; TerminalHint = ""; }
            CheckLesson();
        }

        /// <summary>«Выполнить».</summary>
        public void Execute()
        {
            if (Current == null) { Say(Data.Msg("callNext"), true); return; }
            if (Busy || Mode == Mode.CardColor || !Gate("do")) return;
            SetMode(Mode.Normal);
            if (Op == null) { Say(Data.Msg("pickOp"), true); return; }
            var empty = Data.ServiceFields(Op).FirstOrDefault(f => string.IsNullOrWhiteSpace(Inputs.TryGetValue(f, out var v) ? v : null));
            NeedField = empty;
            if (empty != null)
            {
                TerminalHint = Data.Msg("fillAllHint");
                Say(Data.Msg("fillAll"), true);
                return;
            }
            TerminalHint = "";
            var c = Current;
            if (c.Honest)
            {
                string e = CheckTerminal(c);
                if (e != null) { Finish(c, Outcome.Error, c.Line("err"), Stamp.None); return; }
            }
            if (c.Service == "card" && Op == "card") { Mode = Mode.CardColor; return; }
            AfterMini(c, false);
        }

        public IReadOnlyList<string> CardColors => Data["cardColors"].Strings();

        /// <summary>Мини-игра после «Выполнить» для карты: выбор цвета из 4. Ошибка — не провал.</summary>
        public void ChooseCardColor(string color)
        {
            if (Current == null || Busy || Mode != Mode.CardColor || !Gate("mini")) return;
            var c = Current;
            Mode = Mode.Normal;
            AfterMini(c, !c.AnyColor && color != c.CardColor);
        }

        private void AfterMini(Client c, bool colorWrong)
        {
            if (!c.Honest) { Finish(c, Outcome.Fooled, c.Line("ok"), Stamp.Done); return; }
            if (colorWrong)
            {
                Finish(c, Outcome.Ok, Txt.Genderize(Txt.Fill(Data["lines"]["colorWrong"].Str, "color", c.CardColor), c.Gender), Stamp.Done);
                return;
            }
            Finish(c, Outcome.Ok, c.Line("ok"), Stamp.Done);
        }

        /// <summary>Первое неверное: "op" — не та операция, иначе ключ поля; null — всё верно.</summary>
        public string CheckTerminal(Client c)
        {
            if (Op != c.Service) return "op";
            foreach (var f in Data.ServiceFields(c.Service))
            {
                Inputs.TryGetValue(f, out var got);
                c.Expected.TryGetValue(f, out var want);
                if (want == null || Txt.Norm(got) == "" || Txt.Norm(got) != Txt.Norm(want)) return f;
            }
            return null;
        }

        // ---------- Отказ с лупой ----------
        public void ToggleRefuse()
        {
            if (Current == null || Busy || Mode == Mode.CardColor) return;
            if (Mode == Mode.Refuse) { BackFromRefuse(); return; }
            if (!Gate("refuse")) return;
            SetMode(Mode.Refuse);
            CheckLesson();
        }

        public void BackFromRefuse()
        {
            if (Mode != Mode.Refuse || Busy || !Gate("refuseBack")) return;
            SetMode(Mode.Normal);
        }

        private void SetMode(Mode m)
        {
            Mode = m;
            Refusal = null;
            _pick = null;
        }

        private static readonly Dictionary<string, string> KeyReason = new Dictionary<string, string>
        {
            { "photo", "photo" }, { "sig", "signature" }, { "expires", "expired" }, { "name", "mismatch" }, { "number", "mismatch" },
        };

        private void Loupe(Doc d, string key)
        {
            if (!Gate("loupe:" + key) && !Gate("loupe")) return;
            KeyReason.TryGetValue(key, out var reason);
            var c = Current;
            bool? bad = null;
            if (key == "photo") bad = d.Face != c.Face;
            else if (key == "expires") bad = Txt.TryDate(d["expires"], out var exp) && exp < Today;

            if (bad.HasValue)
            {
                if (d.MarkOf(key) == Mark.None)
                {
                    d.Marks[key] = bad.Value ? Mark.Bad : Mark.Ok;
                    Say(bad.Value ? Txt.Fill(Data.Msg("mismatch"), "reason", Data.ReasonText(reason)) : Data.Msg("norm"), bad.Value);
                }
                Select(reason, d, key);
                return;
            }

            string grp = key == "name" ? "name" : key == "number" ? "number" : key == "sig" ? "sig" : null;
            if (grp == null) { Say(Data.Msg("notReason"), false); return; }
            if (_pick == null || _pick.Value.doc == d || _pick.Value.grp != grp)
            {
                _pick = (d, key, grp);
                d.Marks[key] = Mark.Pick;
                Say(Data.Msg("pairPick"), false);
                Select(reason, d, key);
                return;
            }
            var a = _pick.Value;
            _pick = null;
            bool same = grp == "sig" ? a.doc.Sig == d.Sig : Txt.Norm(a.doc[a.key]) == Txt.Norm(d[key]);
            a.doc.Marks[a.key] = same ? Mark.Ok : Mark.Bad;
            d.Marks[key] = same ? Mark.Ok : Mark.Bad;
            Say(same ? Data.Msg("match") : Txt.Fill(Data.Msg("mismatch"), "reason", Data.ReasonText(grp == "sig" ? "signature" : "mismatch")), !same);
            Select(reason, d, key);
            CheckLesson();
        }

        /// <summary>Клик лупой по портрету клиента — причина «подозрительный клиент».</summary>
        public void ClickClient()
        {
            if (Current == null || Busy || Mode != Mode.Refuse || !Gate("loupe:client")) return;
            Select("other", null, "client");
        }

        private void Select(string reason, Doc d, string key)
        {
            Refusal = new RefusalPick { Reason = reason, Doc = d, Key = key, Label = key == "client" ? Data.ReasonText("client") : Data.ReasonText(reason) };
        }

        /// <summary>«Подтвердить отказ»: активна только с выбранной причиной.</summary>
        public void ConfirmRefuse()
        {
            if (Current == null || Busy || Mode != Mode.Refuse) return;
            if (Refusal == null) { Say(Data.Msg("pickReason"), true); return; }
            if (!Gate("refuseOk")) return;
            RefuseWith(Refusal.Reason);
        }

        private void RefuseWith(string reason)
        {
            var c = Current;
            SetMode(Mode.Normal);
            if (c.Honest) { Finish(c, Outcome.Refused, c.Line("no"), Stamp.Refused); return; }
            bool ok = reason == c.Fraud || (c.Fraud == "mismatch" && (reason == "photo" || reason == "mismatch"));
            if (ok) Finish(c, Outcome.Caught, c.Line("no"), Stamp.Refused);
            else Finish(c, Outcome.Wrong, Data["lines"]["wrongRefusal"].Str, Stamp.Refused);
        }

        // ---------- Итог клиента ----------
        private void Finish(Client c, Outcome outcome, string line, Stamp stamp)
        {
            Mode = Mode.Normal;
            Refusal = null;
            _pick = null;
            LastOutcome = outcome;
            bool lesson = c.Lesson != null && Lessons;
            if (!lesson) Results.Add(new Result { Name = c.Name, Service = c.Service, Outcome = outcome, Fraud = c.Fraud });
            Speech = Txt.Genderize(line, c.Gender);
            Stamp = stamp;
            Busy = true;
            if (lesson)
            {
                _steps = null;
                AwaitClick = true;
            }
        }

        /// <summary>Клиент уходит от стойки: View вызывает через 3 с после штампа (или по «Дальше» после урока).</summary>
        public void Continue()
        {
            if (!Busy) return;
            ResetDesk();
            Speech = "";
            if (Queue.Count == 0) EndHalf();
            else AutoLesson();
        }

        /// <summary>Кнопка «Дальше» у облачка: следующий шаг урока или уход клиента после урока.</summary>
        public void Next()
        {
            if (AwaitClick) { Continue(); return; }
            if (InLesson && Step["next"].Bool) GoStep(_stepIndex + 1);
        }

        // ---------- Уроки ----------
        private void StartLesson(string lesson)
        {
            _steps = Data["lessons"][lesson]["steps"].Items.ToList();
            GoStep(0);
        }

        private void GoStep(int i)
        {
            _stepIndex = i;
            if (_stepIndex >= _steps.Count) { _steps = null; return; }
            var line = Step["line"].Str;
            if (line != null) Speech = line;
        }

        /// <summary>Пускает ли урок действие. Нельзя — наставник повторяет реплику, облачко вздрагивает.</summary>
        private bool Gate(string action)
        {
            if (!InLesson || AwaitClick) return true;
            var allow = Step["allow"].Strings();
            if (allow.Contains(action)) return true;
            if (action == "loupe" && allow.Any(a => a.StartsWith("loupe:"))) return false;
            NudgeSeq++;
            var line = Step["line"].Str;
            if (line != null) Speech = line;
            return false;
        }

        private void CheckLesson()
        {
            if (!InLesson || Busy) return;
            var until = Step["until"].Str;
            if (until == null) return;
            bool done;
            if (until.StartsWith("op:")) done = Op == until.Substring(3);
            else if (until.StartsWith("inputs:")) done = until.Substring(7).Split(',').All(f => Inputs.TryGetValue(f, out var v) && !string.IsNullOrEmpty(v));
            else if (until == "refuseMode") done = Mode == Mode.Refuse;
            else if (until.StartsWith("marks:"))
            {
                var p = until.Split(':');
                var want = p[2] == "bad" ? Mark.Bad : Mark.Ok;
                done = Current.Docs.All(d => d.MarkOf(p[1]) == want);
            }
            else done = false;
            if (done) GoStep(_stepIndex + 1);
        }

        private void Say(string text, bool bad)
        {
            Toast = text;
            ToastBad = bad;
            ToastSeq++;
        }

        // ---------- Итог дня ----------
        public sealed class SummaryRow
        {
            public string Name;
            public string Service;
            public string Text;
            public bool Good;
        }

        public IReadOnlyList<SummaryRow> SummaryRows => Results.Select(r =>
        {
            bool good = r.Outcome == Outcome.Ok || r.Outcome == Outcome.Caught;
            string t = Data.ResultText(r.Outcome) + (r.Fraud != null && !good ? " — " + Data.FraudText(r.Fraud) : "");
            return new SummaryRow { Name = r.Name, Service = Data.ServiceName(r.Service), Text = t, Good = good };
        }).ToList();
    }
}
