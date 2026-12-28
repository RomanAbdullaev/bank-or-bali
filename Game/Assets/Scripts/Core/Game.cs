using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    public enum Phase { Title, Scene, Shift, Ended }

    /// <summary>Режим стойки: обычный, отказ (лупа), выбор суммы «благодарности», мини-игра после «Выполнить».</summary>
    public enum Mode { Normal, Refuse, Bribe, Mini }

    public enum Mini { None, CardColor, Cash, Quiz, Memory, Counter, Inventory }

    public sealed class RefusalPick
    {
        public string Reason, Label;
        public Doc Doc;
        public string Key;
        public Bill Bill;
    }

    /// <summary>
    /// Игра целиком: смена у стойки (этот файл) и сюжет дня (Flow.cs). Без UnityEngine — View только читает состояние и вызывает действия.
    /// </summary>
    public sealed partial class Game
    {
        public readonly Content C;
        public State S { get; private set; }
        private Rng _r;
        public Factory F { get; private set; }
        public DayRules Rules { get; private set; }

        public Game(Content content) { C = content; }

        /// <summary>Сборка для тестировщиков: только учебная неделя — после пятницы «Спасибо, что играли!» и конец игры.</summary>
        public bool TrialOnly;
        /// <summary>Половина дня не кончается сама: игрок жмёт «Отправиться на перерыв» / «Отправиться домой» (включает View; сверки и тесты — без него).</summary>
        public bool WaitLeave;
        /// <summary>Очередь половины дня пуста — кнопка вызова ведёт на перерыв или домой.</summary>
        public bool LeavePending => WaitLeave && Phase == Phase.Shift && !Paused && Current == null && !Busy && QueueEmpty;

        public Phase Phase { get; private set; } = Phase.Title;
        public int Day => S?.Day ?? 1;
        public int Week => S?.Week ?? 1;
        public bool W1 => Day <= 5;
        public DateTime Today => Rules?.Today ?? C.DateOfDay(1);
        public bool Paused;

        // ---------- Смена ----------
        public int Half { get; private set; }
        /// <summary>Кто ещё придёт в эту половину дня (игрок не видит очередь — только кнопку «Следующий клиент»).</summary>
        private readonly List<Client> _queue = new List<Client>();
        public int Waiting => _queue.Count(q => !q.Grey);
        public bool CanCallNext => Phase == Phase.Shift && !Paused && Current == null && !Busy && (_queue.Count > 0 || LeavePending);
        private readonly List<Client> _later = new List<Client>();
        private int _split;
        private Client _vipPending;
        public Client Current { get; private set; }
        public string Op { get; private set; }
        public readonly Dictionary<string, string> Inputs = new Dictionary<string, string>();
        public string NeedField { get; private set; }
        public Mode Mode { get; private set; }
        public Mini Mini { get; private set; }
        public RefusalPick Refusal { get; private set; }
        private (Doc doc, string key, string grp)? _pick;
        public readonly List<Result> Results = new List<Result>();
        public string Speech { get; private set; } = "";
        public int SpeechSeq { get; private set; }
        public string Toast { get; private set; } = "";
        public bool ToastBad { get; private set; }
        public int ToastSeq { get; private set; }
        public int NudgeSeq { get; private set; }
        public int StampSeq { get; private set; }
        public Stamp Stamp { get; private set; }
        public bool Busy { get; private set; }
        public bool AwaitClick { get; private set; }
        private double _busyT;
        private List<string> _endLines;
        private bool _greyNow;
        public bool GreyToday { get; private set; }
        public bool ValyaToday { get; private set; }
        public bool PatienceOn => Day >= C.N["patience"]["fromDay"].Int && !InLesson;

        public List<string> Unlocked => C.Unlocked(Day);
        public int DoneToday => Results.Sum(r => r.Done ? (r.Vip ? 2 : 1) : 0);
        public int TotalToday => Results.Sum(r => r.Vip ? 2 : 1);
        public (int need, int of) Quota
        {
            get
            {
                var q = C.N["quota"][Week.ToString()];
                return q.Exists ? (q[0].Int, q[1].Int) : (0, 0);
            }
        }

        public bool AskOn => Day >= 3;
        public bool BribeOn => Day >= 3;

        // ---------- Урок наставника и подсказки ----------
        private List<JNode> _steps;
        private int _stepIndex = -1;
        private Client _lessonClient;
        public bool InLesson => _steps != null;
        private JNode Step => _steps != null && _stepIndex >= 0 && _stepIndex < _steps.Count ? _steps[_stepIndex] : default;
        public bool CanNext => AwaitClick || (InLesson && Step["next"].Bool);
        public IReadOnlyList<string> Highlights => InLesson && !AwaitClick ? (IReadOnlyList<string>)Step["hl"].Strings() : Array.Empty<string>();
        public List<string> Hints { get; private set; }
        public int HintIndex { get; private set; }
        public string Hint => Hints != null && HintIndex < Hints.Count ? Hints[HintIndex] : null;
        public void NextHint() { if (Hints != null) HintIndex++; }

        // ---------- Мини-игры ----------
        public List<string> CardColors => C.G["cardColors"].Strings();
        public readonly List<int> CashTray = new List<int>();
        public List<int> Denoms => C.N["denoms"].Items.Select(x => x.Int).Skip(Fx.HardMath ? 1 : 0).ToList(); // Римма обиделась — самых крупных купюр в кассе нет
        public int TrayMax => Fx.HardMath ? 30 : 20;
        public bool QuizCity { get; private set; }
        public readonly List<string> QuizOptions = new List<string>();
        /// <summary>Подписи вариантов викторины: столицы (город) или названия стран (флаг).</summary>
        public readonly List<string> QuizLabels = new List<string>();
        public readonly List<int> MemoryCards = new List<int>();
        public readonly HashSet<int> MemoryOpen = new HashSet<int>(), MemoryDone = new HashSet<int>();
        private double _memoryT;
        public int CounterSum { get; private set; }
        public bool CounterWaiting { get; private set; }
        /// <summary>Машинка считает пачку: следующую не вложить, итог — после счёта.</summary>
        public bool CounterBusy => _countT > 0;
        /// <summary>Доля счёта текущей пачки 0–1 — для анимации.</summary>
        public double CounterPart => _countT > 0 ? 1 - _countT / D(C.N["counterSeconds"]) : 1;
        /// <summary>Сумма на табло машинки: бежит, пока считается пачка.</summary>
        public int CounterShown => CounterSum + (_counting != null ? (int)(_counting.Denom * CounterPart / 50) * 50 : 0);
        private double _countT;
        private Bill _counting;
        public readonly List<int> SafeTray = new List<int>();
        public string SafeLine { get; private set; }

        // ================= Смена: начало и конец половины дня =================
        private void StartHalf(int h)
        {
            Half = h;
            ResetDesk();
            int n = h == 0 ? Math.Min(_split, _later.Count) : _later.Count;
            _queue.Clear();
            _queue.AddRange(_later.Take(n));
            _later.RemoveRange(0, n);
            if (GreyToday && h == 0 && _queue.Count > 0) _queue.Insert(_queue.Count / 2 + 1 > _queue.Count ? _queue.Count : _queue.Count / 2 + 1, F.Grey());
            Phase = Phase.Shift;
            if (!W1) CampHalf(h);
            var p0 = C.N["patience"]["start"];
            foreach (var q in _queue) q.Patience = q.Patience0 > 0 ? q.Patience0 : p0[0].Int + _r.Int(p0[1].Int - p0[0].Int + 1);
            if (h == 1 && _vipPending != null)
            {
                foreach (var q in _queue) q.Patience -= C.N["patience"]["vipQueue"].Int; // VIP — первым после обеда, без очереди
                _vipPending.Patience = _vipPending.Patience0;
                _queue.Insert(0, _vipPending);
                _vipPending = null;
            }
            foreach (var q in _queue)
                if (q.Temper == null)
                {
                    double t = W1 ? -1 : _r.Next();
                    var ts = C.N["patience"]["temperShare"];
                    q.Temper = W1 ? "normal" : q.ShortPatience ? "nervous" : t < D(ts["calm"]) ? "calm" : t < D(ts["calm"]) + D(ts["normal"]) ? "normal" : "nervous";
                }
            if (!W1 && h == 0 && ValyaToday) { Visit("valya", NpcName("valya"), Camp["morning"]["valyaWarn"].Strings().ToList()); return; }
            if (W1 && Day == 4 && h == 0) { Visit("ilya", St["titles"]["ilyaWho"].Str, St["ilyaWarn"].Strings().ToList()); return; }
            AutoLesson();
        }

        /// <summary>Коллега подходит к окну сам и говорит репликами («Дальше»); потом смена идёт как обычно.</summary>
        private void Visit(string face, string name, List<string> lines)
        {
            ResetDesk();
            Current = new Client { Id = "visit-" + face, Name = name, Face = face, Grey = true, Visit = true, Patience = 100, Service = "card" };
            SetSpeech(lines[0]);
            _endLines = lines.Skip(1).ToList();
            _greyNow = true;
            Busy = true;
            AwaitClick = true;
        }

        private bool QueueEmpty => _queue.All(q => q.Grey);

        private void EndHalf()
        {
            ResetDesk();
            _queue.Clear();
            if (W1) { if (Half == 0) AfterMorning(); else AfterShift(); return; }
            HeatHalfEnd();
            if (Half == 1) { AfterShift(); return; }
            _flow.Clear();
            Then(() => StartHalf(1));
            CampLunch();
        }

        // ================= Очередь =================
        /// <summary>Кнопка «Следующий клиент»: к окошку подходит следующий по списку дня (ученики урока — первыми).</summary>
        public void NextClient()
        {
            if (!CanCallNext) return;
            if (LeavePending) { EndHalf(); return; }
            int index = Math.Max(0, _queue.FindIndex(q => q.Lesson != null));
            var c = _queue[index];
            _queue.RemoveAt(index);
            if (LightOut && c.Bills.Count > 0 && !c.Vip)
            {
                // Без лампы купюры не проверить: вперёд проходит тот, кому она не нужна; таких нет — свет вернулся
                int other = _queue.FindIndex(q => !q.Grey && (q.Vip || q.Bills.Count == 0));
                if (other >= 0) { var o = _queue[other]; _queue[other] = c; c = o; }
                else EventType = null;
            }
            Current = c;
            if (c.Grey)
            {
                // Человек в сером: постоял, посмотрел, ушёл. Ни услуги, ни результата.
                ResetDesk(keepClient: true);
                var talk = C.S["camp"]["morning"]["greyTalk"].Strings();
                SetSpeech(talk[0]);
                _endLines = talk.Skip(1).ToList();
                _greyNow = true;
                Busy = true;
                AwaitClick = true;
                return;
            }
            ResetDesk(keepClient: true);
            if (c.Choices != null) { UniqueTalk(c); return; }
            SetSpeech(c.Line("hello"));
            Hints = c.Hints;
            HintIndex = 0;
            if (c.Lesson != null) StartLesson(c);
        }

        private void AutoLesson()
        {
            if (Phase == Phase.Shift && Current == null && _queue.Count > 0 && _queue[0].Lesson != null) NextClient();
        }

        private void ResetDesk(bool keepClient = false)
        {
            if (!keepClient) { Current = null; Hints = null; }
            Op = null;
            Inputs.Clear();
            NeedField = null;
            Mode = Mode.Normal;
            Mini = Mini.None;
            Refusal = null;
            _pick = null;
            Stamp = Stamp.None;
            Busy = false;
            AwaitClick = false;
            CashTray.Clear();
            QuizOptions.Clear(); QuizLabels.Clear();
            MemoryCards.Clear(); MemoryOpen.Clear(); MemoryDone.Clear();
            CounterSum = 0; CounterWaiting = false; _countT = 0; _counting = null;
            SafeTray.Clear(); SafeLine = null;
        }

        // ================= Время =================
        public void Tick(double dt)
        {
            if (Phase != Phase.Shift || Paused || dt <= 0) return;
            if (Busy && !AwaitClick)
            {
                _busyT -= dt;
                if (_busyT <= 0) Continue();
                return;
            }
            if (_memoryT > 0)
            {
                _memoryT -= dt;
                if (_memoryT <= 0) MemoryOpen.RemoveWhere(i => !MemoryDone.Contains(i));
            }
            if (Current != null) Current.Served += dt;
            if (_countT > 0)
            {
                _countT -= dt;
                if (_countT <= 0) { CounterCounted(); return; }
            }
            if (Current == null && QueueEmpty) { if (!WaitLeave) EndHalf(); return; }
            if (!PatienceOn) return;
            if (Mini == Mini.Inventory) return; // опись — очередь на паузе
            var pn = C.N["patience"];
            double k = (S.Coffee ? D(pn["coffee"]) : 1) * (W1 ? 1 : Fx.PatMul * (EventType == "boss" ? 1.5 : 1) * (Fx.Calm ? 1 / 1.2 : 1));
            double wait = 100.0 / pn["waitSeconds"].Int * k, serve = 100.0 / pn["serveSeconds"].Int * k;
            for (int i = _queue.Count - 1; i >= 0; i--)
            {
                var q = _queue[i];
                if (q.Grey) continue;
                q.Patience -= wait * dt * TemperK(q);
                if (q.Patience <= 0)
                {
                    _queue.RemoveAt(i);
                    bool sc = q.Temper == "nervous";
                    if (sc) Scandal(q);
                    AddResult(q, Outcome.Left);
                    if (!sc) Say(C.Msg("left"), true);
                    AfterClientEvent();
                    return;
                }
            }
            if (Current != null && !Busy && !Current.Grey)
            {
                Current.Patience -= serve * dt * TemperK(Current);
                if (Current.Patience <= 0)
                {
                    bool sc = Current.Temper == "nervous";
                    if (sc) Scandal(Current); else Say(C.Msg("left"), true);
                    Finish(Current, Outcome.Left, Reply(Current, "left"), Stamp.None);
                    return;
                }
            }

        }

        private static double D(JNode n) => n.Raw is double d ? d : 0;

        /// <summary>Множитель терпения по темпераменту (TEMPER): спокойный 0.6, обычный 1, нервный 1.6.</summary>
        private double TemperK(Client c) => c?.Temper != null && C.N["patience"]["temper"][c.Temper].Raw is double t ? t : 1;

        /// <summary>Нервный клиент уходит со скандалом: −3 к репутации, остальным в очереди −10 терпения.</summary>
        private void Scandal(Client c)
        {
            if (!W1) AddRep(C.N["rep"]["scandal"].Int);
            foreach (var q in _queue) q.Patience -= C.N["patience"]["scandal"].Int;
            Say(Txt.Fill(C.Msg("scandal"), "name", c.Name), true);
        }

        private void Patience(Client c, double minus)
        {
            if (c == null || !PatienceOn) return;
            c.Patience = Math.Max(1, c.Patience - minus);
        }

        // ================= Терминал =================
        public void SelectOp(string service)
        {
            if (Current == null || Busy || Mode != Mode.Normal || !Unlocked.Contains(service)) return;
            if (!Gate("op")) return;
            if (Op != service) { Inputs.Clear(); NeedField = null; }
            Op = service;
            if (S.AutofillUntil >= Day) Autofill();
            CheckLesson();
        }

        /// <summary>«Прошивка» Кирилла (обед): терминал сам берёт поля из документов, как только выбрана операция.</summary>
        private void Autofill()
        {
            var c = Current;
            foreach (var f in C.Fields(Op))
            {
                string v = Op == c.Service && c.Expected.TryGetValue(f, out var want) ? want
                    : c.Docs.SelectMany(d => d.Fields.Where(x => TerminalFieldOf(d, x.Key) == f)).Select(x => x.Value).FirstOrDefault();
                if (!string.IsNullOrEmpty(v)) Inputs[f] = v;
            }
            Say(C.Msg("firmware"), false);
        }

        public void ClearInput(string field)
        {
            if (Current == null || Busy || Mode != Mode.Normal || !Gate("field")) return;
            Inputs.Remove(field);
        }

        /// <summary>Поле документа → поле терминала; null — не переносится.</summary>
        public static string TerminalFieldOf(Doc d, string key)
        {
            switch (key)
            {
                case "name": return d.Kind == DocKind.Certificate ? null : "name";
                case "number": return d.Kind == DocKind.Passport ? "passport" : null;
                case "amount": return d.Kind == DocKind.Certificate ? null : "amount";
                case "currency": return "currency";
                case "country": return "country";
                case "account": return "account";
                case "address": return "address";
                case "box": return "box";
                default: return null;
            }
        }

        public void ClickField(Doc d, string key)
        {
            if (Current == null || Busy || d == null || !Current.Docs.Contains(d)) return;
            if (Mode == Mode.Refuse) { Loupe(d, key); return; }
            if (Mode != Mode.Normal) return;
            string f = TerminalFieldOf(d, key);
            if (f == null || d[key] == null) return;
            if (!Gate("field")) return;
            if (Op == null) { Say(C.Msg("pickOp"), true); return; }
            if (!C.Fields(Op).Contains(f)) return;
            Inputs[f] = d[key];
            if (NeedField == f) NeedField = null;
            CheckLesson();
        }

        /// <summary>Апгрейд «сканер документов»: все поля документа разом.</summary>
        public void ScanDoc(Doc d)
        {
            if (!S.Scanner || Current == null || Busy || Mode != Mode.Normal || d == null || !Current.Docs.Contains(d)) return;
            if (Op == null) { Say(C.Msg("pickOp"), true); return; }
            bool any = false;
            foreach (var fld in d.Fields)
            {
                string f = TerminalFieldOf(d, fld.Key);
                if (f == null || !C.Fields(Op).Contains(f)) continue;
                Inputs[f] = fld.Value;
                any = true;
            }
            if (any) { NeedField = null; Say(C.Msg("scanned"), false); }
        }

        /// <summary>UV-лампа: клик по купюре кладёт её под лампу; в режиме отказа — лупа.</summary>
        public void ClickBill(Bill b)
        {
            if (Current == null || Busy || b == null) return;
            if (Mode == Mode.Refuse) { LoupeBill(b); return; }
            if (Mode != Mode.Normal || !Current.Bills.Contains(b)) return;
            if (!Gate("bill")) return;
            if (LightOut) return; // свет отключили — лампа не работает
            b.Scanned = true;
            CheckLesson();
        }

        public int BillsChecked => Current?.Bills.Count(b => b.Scanned) ?? 0;

        public void Execute()
        {
            if (Current == null) { Say(C.Msg("callNext"), true); return; }
            if (Busy || Mode == Mode.Mini || Mode == Mode.Bribe || !Gate("do")) return;
            SetMode(Mode.Normal);
            if (Op == null) { Say(C.Msg("pickOp"), true); return; }
            var c = Current;
            if (Op == "exchange" && c.Bills.Any(b => !b.Scanned)) { Say(C.Msg("uvNeed"), true); return; }
            var empty = C.Fields(Op).FirstOrDefault(f => string.IsNullOrWhiteSpace(Inputs.TryGetValue(f, out var v) ? v : null));
            NeedField = empty;
            if (empty != null) { Say(C.Msg("fillAll"), true); return; }
            if (c.Vip) { if (CheckTerminal(c) != null) { Finish(c, Outcome.Error, Reply(c, "err"), Stamp.None); return; } VipStep(c); return; }
            // Ошибка в полях губит операцию честного и договорённость; хулиган «проходит» и с ошибкой — он проведён
            if ((c.Honest || c.Dealt) && CheckTerminal(c) != null) { Finish(c, Outcome.Error, Reply(c, "err"), Stamp.None); return; }
            StartMini(c);
        }

        /// <summary>Первое неверное: "op" — не та операция, иначе поле; null — всё верно.</summary>
        public string CheckTerminal(Client c)
        {
            if (Op != c.Service) return "op";
            foreach (var f in C.Fields(c.Service))
            {
                Inputs.TryGetValue(f, out var got);
                c.Expected.TryGetValue(f, out var want);
                if (Txt.Norm(got) != "" && !c.Honest && c.Dealt && c.Docs.Any(d => d.Fields.Any(x => TerminalFieldOf(d, x.Key) == f && Txt.Norm(x.Value) == Txt.Norm(got)))) continue; // мошенник договорился: ему годится любое имя из его бумаг
                if (want == null || Txt.Norm(got) == "" || Txt.Norm(got) != Txt.Norm(want)) return f;
            }
            return null;
        }

        private void VipStep(Client vip)
        {
            vip.OpIndex++;
            if (vip.OpIndex < vip.Ops.Count)
            {
                Factory.LoadVipOp(vip);
                Op = null; Inputs.Clear(); NeedField = null; _pick = null;
                StampSeq++;
                Say(Txt.Fill(C.Msg("vipOp"), "i", vip.OpIndex, "n", vip.Ops.Count), false);
                SetSpeech(Txt.Genderize(Deck("vipNext", C.G["camp"]["vipNext"].Strings()), vip.Gender));
                return;
            }
            if (vip.Dealt) { Finish(vip, Outcome.Shadow, Reply(vip, "paid"), Stamp.Done); return; }
            Finish(vip, vip.Honest ? Outcome.Ok : Outcome.Fooled, Reply(vip, vip.Honest ? "ok" : "fooled"), Stamp.Done);
        }

        // ================= Мини-игры =================
        private void StartMini(Client c)
        {
            ResetMinis();
            if (MiniOverridden(c)) return;
            switch (c.Service)
            {
                case "card": Mini = Mini.CardColor; break;
                case "exchange":
                    if (Fx.NoMath) { AfterMini(c, false); return; } // Римма (обед) уже всё посчитала
                    Mini = Mini.Cash; break;
                case "transfer":
                {
                    Mini = Mini.Quiz;
                    // 50% — «В какой город перевести?» (столица + 2 чужие столицы + 1 абсурдный город), 50% — флаг из 4
                    QuizCity = _r.Chance(0.5);
                    var right = C.Country(c.Country);
                    var others = C.Countries.Where(x => x.Id != c.Country && (!QuizCity || !x.StopCapable)).ToList();
                    _r.Shuffle(others);
                    if (QuizCity)
                    {
                        foreach (var o in others.Take(2)) { QuizOptions.Add(o.Id); QuizLabels.Add(o.Capital); }
                        QuizOptions.Add(""); QuizLabels.Add(_r.Pick(C.G["absurdCities"].Strings().Where(x => x != right.Capital).ToList()));
                    }
                    else foreach (var o in others.Take(3)) { QuizOptions.Add(o.Id); QuizLabels.Add(o.Name); }
                    int at = _r.Int(4);
                    QuizOptions.Insert(at, c.Country); QuizLabels.Insert(at, QuizCity ? right.Capital : right.Name);
                    break;
                }
                case "close":
                {
                    Mini = Mini.Memory;
                    var cards = new List<int> { 0, 0, 1, 1, 2, 2, 3, 3 };
                    _r.Shuffle(cards);
                    MemoryCards.AddRange(cards);
                    break;
                }
                case "deposit": Mini = Mini.Counter; break;
                case "safe": Mini = Mini.Inventory; SafeLine = InventoryLine(c, 0); SetSpeech(SafeLine); break;
                default: AfterMini(c, false); return;
            }
            Mode = Mode.Mini;
            CheckLesson();
        }

        private void ResetMinis()
        {
            CashTray.Clear(); QuizOptions.Clear(); QuizLabels.Clear(); MemoryCards.Clear(); MemoryOpen.Clear(); MemoryDone.Clear();
            CounterSum = 0; CounterWaiting = false; _countT = 0; _counting = null; SafeTray.Clear(); SafeLine = null; _memoryT = 0;
        }

        private bool MiniOk(Mini m) => Current != null && !Busy && Mode == Mode.Mini && Mini == m && Gate("mini");

        public void ChooseCardColor(string color)
        {
            if (!MiniOk(Mini.CardColor)) return;
            var c = Current;
            AfterMini(c, false, !c.AnyColor && color != c.CardColor);
        }

        public int CashSum => CashTray.Sum();
        public void CashAdd(int denom)
        {
            if (!MiniOk(Mini.Cash)) return;
            if (CashTray.Count >= TrayMax) { Say(C.Msg("trayFull"), true); return; }
            CashTray.Add(denom);
        }
        public void CashUndo() { if (MiniOk(Mini.Cash) && CashTray.Count > 0) CashTray.RemoveAt(CashTray.Count - 1); }
        public void CashReset() { if (MiniOk(Mini.Cash)) CashTray.Clear(); }

        public void CashGive()
        {
            if (!MiniOk(Mini.Cash)) return;
            var c = Current;
            if (CashSum != c.Payout)
            {
                Say(C.G["lines"]["recount"][CashSum > c.Payout ? 0 : 1].Str, true);
                Patience(c, C.N["patience"]["recount"].Int);
                return;
            }
            AfterMini(c, false);
        }

        public void QuizPick(int i)
        {
            if (!MiniOk(Mini.Quiz) || i < 0 || i >= QuizOptions.Count) return;
            var c = Current;
            // Ошибка в географии операцию не портит — клиент только ворчит
            AfterMini(c, false, false, QuizOptions[i] != c.Country ? Reply(Current, "geo") : null);
        }

        public void MemoryFlip(int i)
        {
            if (!MiniOk(Mini.Memory) || i < 0 || i >= MemoryCards.Count || MemoryDone.Contains(i) || MemoryOpen.Contains(i) || _memoryT > 0) return;
            MemoryOpen.Add(i);
            var open = MemoryOpen.Where(x => !MemoryDone.Contains(x)).ToList();
            if (open.Count < 2) return;
            if (MemoryCards[open[0]] == MemoryCards[open[1]])
            {
                MemoryDone.Add(open[0]); MemoryDone.Add(open[1]);
                if (MemoryDone.Count == MemoryCards.Count) AfterMini(Current, false);
            }
            else _memoryT = 0.8;
        }

        public void CounterFeed(int i)
        {
            if (!MiniOk(Mini.Counter) || CounterWaiting || CounterBusy || i < 0 || i >= Current.Stacks.Count) return;
            var st = Current.Stacks[i];
            if (st.Scanned) return;
            st.Scanned = true;
            _counting = st;
            _countT = D(C.N["counterSeconds"]);
        }

        /// <summary>Пачка посчитана: сумма, фальшивка из лотка, после последней — итог вклада.</summary>
        private void CounterCounted()
        {
            var st = _counting;
            _counting = null; _countT = 0;
            if (st == null || Current == null || Mode != Mode.Mini || Mini != Mini.Counter) return;
            if (st.Fake)
            {
                int fake = Math.Min(1000, st.Denom);
                CounterSum += st.Denom - fake;
                Current.Ejected = new Bill { Denom = fake, Fake = true, Scanned = true };
                Say(C.Ui("counterFake"), true);
            }
            else CounterSum += st.Denom;
            if (Current.Stacks.All(s => s.Scanned))
            {
                if (Current.Ejected != null) CounterWaiting = true;
                else AfterMini(Current, false);
            }
        }

        /// <summary>Машинка нашла фальшивку, игрок всё равно завершает вклад.</summary>
        public void CounterFinish()
        {
            if (!MiniOk(Mini.Counter) || !CounterWaiting) return;
            AfterMini(Current, false);
        }

        public string SafeItemName(int item) => C.G["safeItems"][item][0].Str;
        private string InventoryLine(Client c, int n) => n < c.Inventory.Count ? SafeItemName(c.Inventory[n]) + ". " + Txt.Genderize(C.G["safeItems"][c.Inventory[n]][1].Str, c.Gender) : C.G["camp"]["invDone"].Str;

        public void SafePick(int item)
        {
            if (!MiniOk(Mini.Inventory) || SafeTray.Contains(item)) return;
            var c = Current;
            if (SafeTray.Count >= c.Inventory.Count) return;
            if (c.Inventory[SafeTray.Count] != item) { SetSpeech(Txt.Genderize(Deck("invWrong", C.G["camp"]["invWrong"].Strings()), c.Gender)); return; }
            SafeTray.Add(item);
            if (SafeTray.Count == c.Inventory.Count) { AfterMini(c, false); return; }
            SafeLine = InventoryLine(c, SafeTray.Count);
            SetSpeech(SafeLine);
        }

        /// <summary>Мини-игра пройдена (как колбэк runMini в прототипе): хулиган проведён, договорённость — «благодарность», не тот цвет — выполнено с −1.</summary>
        private void AfterMini(Client c, bool fail, bool colorWrong = false, string okLine = null)
        {
            Mode = Mode.Normal;
            Mini = Mini.None;
            if (c.Dealt) { if (fail) Finish(c, Outcome.Error, Reply(c, "err"), Stamp.None); else Finish(c, Outcome.Shadow, okLine ?? Reply(c, "paid"), Stamp.Done); return; }
            if (!c.Honest) { Finish(c, Outcome.Fooled, okLine ?? Reply(c, "fooled"), Stamp.Done); return; }
            if (fail) { Finish(c, Outcome.Error, Reply(c, "err"), Stamp.None); return; }
            if (colorWrong) { _colorWrong = true; Finish(c, Outcome.Ok, Reply(c, "color"), Stamp.Done); return; }
            Finish(c, Outcome.Ok, okLine ?? Reply(c, "ok"), Stamp.Done);
        }

        private bool _colorWrong;

        // ================= Спросить и «благодарность» =================
        public void Ask()
        {
            var c = Current;
            if (c == null || Busy || !AskOn || Mode != Mode.Normal || c.Asked >= 2 || !Gate("ask")) return;
            // Как ask() в прототипе: с недели 2 клиент в 20% случаев «врёт» — хулиган отвечает гладко, честный — нервно
            var pn = C.N["patience"]["ask"];
            int mul = TemperK(c) > 1 ? 2 : 1;
            bool lie = Day >= 6 && _r.Chance(D(C.N["askLie"]));
            string line;
            if (c.Asked == 0)
            {
                bool seam = !c.Honest != lie;
                if (seam) line = c.Honest ? Deck("nerv", C.G["nervHonest"].Strings()) : c.Authored ? c.Line("ask") : Seam(c);
                else line = c.Honest && c.Authored ? c.Line("ask") : Deck("smooth", C.G["smooth"].Strings());
                Patience(c, pn[0].Int * mul);
            }
            else
            {
                string t = !c.Honest ? "yes" : c.Corrupt ? "soft" : "strict";
                if (lie) t = t == "strict" ? "soft" : "strict";
                string q2 = c.Line("q2");
                line = q2.Length > 0 && !lie ? q2 : Deck("q2." + t, C.G["q2"][t].Strings());
                Patience(c, pn[1].Int * mul);
                if (c.Lesson == null) line = C.G["irritated"].Str + line;
                if (t == "strict" && c.Honest && !c.Corrupt && !W1)
                {
                    AddRep(C.N["rep"]["strictHint"].Int);
                    if (_r.Chance(D(C.N["complaintAsk"]))) { S.ForceCheck = true; line += C.G["lines"]["askComplaint"].Str; }
                }
            }
            SetSpeech(G2(line, c));
            c.Asked++;
            CheckLesson();
        }

        /// <summary>Оговорка хулигана о том самом поле, где подвох.</summary>
        private string Seam(Client c)
        {
            string k = c.Fraud != null && C.G["seams"][c.Fraud].Exists ? c.Fraud : "other";
            return Deck("seam." + k, C.G["seams"][k].Strings());
        }

        /// <summary>Общая реплика: слова клиента о себе — по полу клиента, обращение к герою — по полу героя.</summary>
        private string G2(string line, Client c) => Txt.HeroGender(Txt.Genderize(line, c.Gender), S.Hero.Gender);

        public void BribeOpen()
        {
            var c = Current;
            if (c == null || Busy || !BribeOn || Mode != Mode.Normal || c.Dealt || (AskOn && c.Asked < 2 && !c.Vip) || !Gate("bribe")) return;
            Mode = Mode.Bribe;
        }

        public void BribeCancel() { if (Mode == Mode.Bribe && Gate("tier")) Mode = Mode.Normal; }

        public int BribeSum(int tier, Client c)
        {
            if (W1) return C.N["bribeW1"][c.Honest ? "honest" : "fraud"][tier].Int;
            if (c.FakeOffer) return 0;
            if (c.BribeBase < 0)
            {
                // База выбирается один раз на клиента; VIP — вдвое (shadowBase)
                var range = C.N["bribeBase"][Math.Max(2, Math.Min(4, Week)).ToString()][c.Honest ? "honest" : "fraud"];
                c.BribeBase = (range[0].Int + _r.Int(range[1].Int - range[0].Int + 1)) * (c.Vip ? 2 : 1);
            }
            return JsRound(c.BribeBase * D(C.N["bribeMult"][tier]) * Fx.BribeX / 10) * 10;
        }

        public void BribeTier(int tier)
        {
            var c = Current;
            if (c == null || Busy || Mode != Mode.Bribe || tier < 0 || tier > 2 || !Gate("tier")) return;
            Mode = Mode.Normal;
            // Согласие (docs/stoika.md «Благодарность»): хулиган — 100/85/60%, подкупный честный — 90/60/30%, строгий — никогда.
            // Наставник и хулиган-VIP соглашаются всегда.
            if (!c.FakeOffer) BribeSum(tier, c);
            var acc = C.N["bribeAccept"];
            double chance = c.Lesson != null || (c.Vip && !c.Honest) ? 1 : !c.Honest ? D(acc["fraud"][tier]) : c.Corrupt ? D(acc["corrupt"][tier]) : 0;
            if (!c.Honest && tier == 2 && !W1 && _r.Chance(D(C.N["stingChance"])))
            {
                // Подставной ЦБ: крупная «благодарность» хулигану недель 2–4
                int lost = Seize(D(C.N["stingTake"]));
                Say(Txt.Fill(C.Msg("sting"), "n", lost), true);
                Finish(c, Outcome.Sting, Reply(c, "sting"), Stamp.None);
                StingPopup("text", lost);
                return;
            }
            if (!(_r.Next() < chance))
            {
                if (!c.Honest) { Finish(c, Outcome.Offended, Reply(c, "offended"), Stamp.None); return; }
                bool complaint = !W1 && _r.Chance(D(C.N["complaintChance"]));
                if (complaint) S.ForceCheck = true;
                Finish(c, Outcome.Angry, Reply(c, complaint ? "complaint" : "angry"), Stamp.None);
                return;
            }
            c.Deal = c.FakeOffer ? 0 : BribeSum(tier, c);
            c.DealTier = tier;
            SetSpeech(G2(Reply(c, c.Honest ? "dealSoft" : "dealFraud"), c));
            Say(c.FakeOffer ? C.Msg("dealFake") : Txt.Fill(C.Msg("bribeDeal"), "n", c.Deal), false);
            CheckLesson();
        }

        // ================= Отказ с лупой =================
        public void ToggleRefuse()
        {
            if (Current == null || Busy || Mode == Mode.Bribe) return;
            if (Mode == Mode.Mini && !(Mini == Mini.Counter && CounterWaiting)) return;
            if (Mode == Mode.Refuse) { BackFromRefuse(); return; }
            if (!Gate("refuse")) return;
            _miniBeforeRefuse = Mode == Mode.Mini;
            SetMode(Mode.Refuse);
            CheckLesson();
        }

        private bool _miniBeforeRefuse;

        public void BackFromRefuse()
        {
            if (Mode != Mode.Refuse || Busy || !Gate("refuseBack")) return;
            SetMode(_miniBeforeRefuse ? Mode.Mini : Mode.Normal);
            _miniBeforeRefuse = false;
        }

        private void SetMode(Mode m)
        {
            Mode = m;
            Refusal = null;
            _pick = null;
        }

        /// <summary>Что проверяет одиночный клик лупой по полю: (плохо?, причина) или null — поле парное либо не причина.</summary>
        private (bool bad, string reason, string okMsg, string badMsg)? Single(Doc d, string key)
        {
            var c = Current;
            switch (key)
            {
                case "photo": return (d.Face != c.Face, "photo", "photoOk", "photoBad");
                case "expires":
                {
                    bool bad = Txt.TryDate(d["expires"], out var exp) && exp < Today;
                    string reason = d.Kind == DocKind.Proxy ? "poa" : d.Kind == DocKind.Contract ? "contract" : "expired";
                    return (bad, reason, "dateOk", "dateBad");
                }
                case "country":
                {
                    var country = C.CountryByName(d["country"]);
                    return (country != null && Rules.Stop.Contains(country.Id), "stoplist", "stopOk", "stopBad");
                }
                case "amount":
                    if (d.Kind == DocKind.Form && c.Service == "transfer") return (Txt.ParseMoney(d["amount"]) > Rules.Limit, "limit", "limitOk", "limitBad");
                    if (d.Kind == DocKind.Form && c.Service == "deposit")
                        return (Txt.ParseMoney(d["amount"]) > Rules.CertSum && c.Doc(DocKind.Certificate) == null, "nocert", "certOk", "noCert");
                    return null;
                case "address": return (Rules.Blacklist.Contains(d["address"]), "blacklist", "addrOk", "addrBad");
                case "color": return (Rules.BannedColor != null && d["color"] == Rules.BannedColor, "color", "colorOk", "colorBad");
                default: return null;
            }
        }

        private static string PairGroup(string key) => key == "name" || key == "sig" || key == "box" ? key : null;

        private void Loupe(Doc d, string key)
        {
            if (!Gate("loupe:" + key) && !Gate("loupe")) return;
            var c = Current;
            var single = Single(d, key);
            if (single.HasValue)
            {
                var s = single.Value;
                if (d.MarkOf(key) == Mark.None)
                {
                    d.SetMark(key, s.bad ? Mark.Bad : Mark.Ok);
                    Patience(c, C.N["patience"]["loupe"].Int * TemperK(c));
                }
                Say(s.bad ? Txt.Fill(C.Msg("mismatch"), "reason", C.ReasonText(s.reason)) : C.Msg("norm"), s.bad);
                Select(s.reason, d, key, null);
                CheckLesson();
                return;
            }
            string grp = PairGroup(key);
            if (grp == null) { Say(C.Msg("notReason"), false); return; }
            string reason = grp == "sig" ? "signature" : grp == "box" ? "key" : "mismatch";
            if (_pick == null || _pick.Value.doc == d || _pick.Value.grp != grp)
            {
                if (_pick != null && _pick.Value.doc.MarkOf(_pick.Value.key) == Mark.Pick) _pick.Value.doc.SetMark(_pick.Value.key, Mark.None);
                _pick = (d, key, grp);
                if (d.MarkOf(key) == Mark.None) d.SetMark(key, Mark.Pick);
                Say(C.Msg("pairPick"), false);
                Select(reason, d, key, null);
                return;
            }
            var a = _pick.Value;
            _pick = null;
            bool same = grp == "sig" ? a.doc.Sig == d.Sig : Txt.Norm(a.doc[a.key]) == Txt.Norm(d[key]);
            a.doc.SetMark(a.key, same ? Mark.Ok : Mark.Bad);
            d.SetMark(key, same ? Mark.Ok : Mark.Bad);
            Patience(c, C.N["patience"]["loupe"].Int * TemperK(c));
            Say(same ? C.Msg("match") : Txt.Fill(C.Msg("mismatch"), "reason", grp == "sig" ? C.ReasonText("signature") : C.Ui("mismatchData")), !same);
            Select(reason, d, key, null);
            CheckLesson();
        }

        private void LoupeBill(Bill b)
        {
            if (!Gate("loupe:bill") && !Gate("loupe")) return;
            if (!b.Scanned) { Say(C.Msg("uvFirst"), false); return; }
            b.Mark = b.Fake ? Mark.Bad : Mark.Ok;
            if (b.Fake) Select("fake", null, "bill", b); else { Say(C.Msg("uvClean"), false); Refusal = null; }
        }

        public void ClickClient()
        {
            if (Current == null || Busy || Mode != Mode.Refuse || !Gate("loupe:client")) return;
            Select("other", null, "client", null);
        }

        private void Select(string reason, Doc d, string key, Bill b)
        {
            Refusal = new RefusalPick { Reason = reason, Doc = d, Key = key, Bill = b, Label = C.ReasonText(reason) };
        }

        public void ConfirmRefuse()
        {
            if (Current == null || Busy || Mode != Mode.Refuse) return;
            if (Refusal == null) return;
            if (!Gate("refuseOk")) return;
            string reason = Refusal.Reason;
            SetMode(Mode.Normal);
            RefuseWith(Current, reason);
        }

        /// <summary>Отказ с причиной (refuseWith): честному — зря; хулигану — пойман, если причина его (у «чужих данных» годится и фото).</summary>
        private void RefuseWith(Client c, string reason)
        {
            Mode = Mode.Normal;
            Mini = Mini.None;
            if (c.Honest) { Finish(c, Outcome.Refused, Reply(c, "no"), Stamp.Refused); return; }
            bool ok = reason == c.Fraud || (c.Fraud == "mismatch" && (reason == "photo" || reason == "mismatch"));
            if (ok) Finish(c, Outcome.Caught, Reply(c, "caught"), Stamp.Refused);
            else Finish(c, Outcome.Wrong, Reply(c, "wrong"), Stamp.Refused);
        }

        // ================= Итог клиента =================
        private void Finish(Client c, Outcome outcome, string line, Stamp stamp)
        {
            Mode = Mode.Normal;
            Mini = Mini.None;
            Refusal = null;
            _pick = null;
            bool lesson = c.Lesson != null;
            int bribe = 0;
            if (outcome == Outcome.Shadow)
            {
                bribe = c.Deal;
                bool repDone = false;
                Say(c.FakeOffer ? C.Msg("dealFakeLost") : Txt.Fill(C.Msg("bribeGot"), "n", bribe), c.FakeOffer);
                if (!lesson && !W1) bribe = CampShadow(c, bribe, out repDone);
                bribe += OutMoney(c, outcome);
                S.Money = Math.Max(0, S.Money + bribe);
                if (!lesson) TakeBribe(c, bribe, repDone);
            }
            else S.Money = Math.Max(0, S.Money + OutMoney(c, outcome));
            if (!lesson) AddResult(c, outcome, bribe);
            SetSpeech(G2(line, c));
            Stamp = stamp;
            if (stamp != Stamp.None) StampSeq++;
            Busy = true;
            _busyT = C.N["busySeconds"].Int;
            if (lesson)
            {
                _steps = null;
                AwaitClick = true;
                _endLines = C.G["lessons"][c.Lesson]["end"].Strings().Select(x => Txt.Genderize(x, S.Hero.Gender)).ToList();
                if (_endLines.Count > 0) { SetSpeech(_endLines[0]); _endLines.RemoveAt(0); }
            }
            if (c.Tag == "beard" && (outcome == Outcome.Fooled || outcome == Outcome.Shadow)) StingPopup("passed", 0);
        }

        private void TakeBribe(Client c, int sum, bool repDone)
        {
            if (sum != 0) S.Bribes.Add(new BribeRecord { Day = Day, Sum = sum, Name = c.Name, Service = c.Service, Fraud = !c.Honest });
            S.BribeSumSince = Math.Max(0, S.BribeSumSince + sum);
            if (W1) { S.BribesSinceCheck++; return; }
            if (!repDone) ResultRep(C.N["rep"]["bribe"].Int + OutRep(c, Outcome.Shadow, C.N["rep"]["bribe"].Int) + (c.Honest ? 0 : C.N["rep"]["fooled"].Int));
        }

        // ================= Свои исходы персонажа («Редакция», outcomes) =================
        // Как finish() прототипа: заданная репутация заменяет обычную за этот исход (надбавки события остаются), деньги прибавляются.
        // Ключи: ok — выполнено, refuse — отказ (пойман или отказ честному), shadow — «благодарность».

        private static string OutKey(Outcome o) => o == Outcome.Ok ? "ok" : o == Outcome.Caught || o == Outcome.Refused ? "refuse" : o == Outcome.Shadow ? "shadow" : null;

        /// <summary>Число из поля «Редакции» (число или строка); пустое поле — не задано.</summary>
        private static bool OutNum(JNode n, out double v)
        {
            v = 0;
            if (n.Raw is double d) { v = d; return true; }
            return n.Raw is string s && s.Trim().Length > 0 && double.TryParse(s.Trim(), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out v);
        }

        /// <summary>Поправка к обычной репутации исхода: своя минус обычная; 0 — своя не задана.</summary>
        private static double OutRep(Client c, Outcome o, double baseRep)
        {
            string k = OutKey(o);
            if (c.Out == null || k == null || c.Vip || !OutNum(c.Out.Value[k]["rep"], out double v)) return 0;
            return v - baseRep;
        }

        private static int OutMoney(Client c, Outcome o)
        {
            string k = OutKey(o);
            if (c.Out == null || k == null || c.Vip || !OutNum(c.Out.Value[k]["bali"], out double v)) return 0;
            return (int)Math.Round(v);
        }

        private void AddResult(Client c, Outcome o, int bribe = 0)
        {
            Results.Add(new Result { Name = c.Name, Service = c.Vip ? "vip" : c.Service, Outcome = o, Fraud = c.Vip ? c.Fraud : c.Fraud, Bribe = bribe, Vip = c.Vip, Seconds = c.Served });
            if (W1) return;
            var rp = C.N["rep"];
            if (o != Outcome.Left) S.LastOp = o == Outcome.Shadow ? "shadow" : "honest";
            if (c.Tag == "beard" && o != Outcome.Left) AddRep(o == Outcome.Caught ? 6 : -8);
            if (c.Tag == "bcap") AddRep(o == Outcome.Ok ? 6 : o == Outcome.Refused ? -4 : 0);
            if (c.Vip)
            {
                var cg = C.G["camp"];
                if (c.Chair) S.ChairRes = o == Outcome.Ok || o == Outcome.Caught ? "good" : "bad";
                if (o == Outcome.Caught) _dayNotes.Add(cg["vipCaught"].Str);
                if (o == Outcome.Left) _dayNotes.Add(cg["vipLost"].Str);
                if (o == Outcome.Shadow) return;
                int d = o == Outcome.Ok ? rp["vipOk"].Int : o == Outcome.Caught ? rp["vipCaught"].Int : o == Outcome.Left ? rp["vipLeft"].Int : o == Outcome.Refused ? rp["vipRefused"].Int : rp["vipError"].Int;
                if (o == Outcome.Left) AddRep(d); else ResultRep(d);
                return;
            }
            bool colorWrong = _colorWrong; _colorWrong = false;
            switch (o)
            {
                case Outcome.Ok: ResultRep((colorWrong ? Math.Max(0, rp["ok"].Int - 1) : rp["ok"].Int) + OutRep(c, o, rp["ok"].Int)); break;
                case Outcome.Sting: ResultRep(rp["sting"].Int); break;
                case Outcome.Caught: ResultRep(rp["caught"].Int + OutRep(c, o, rp["caught"].Int)); break;
                case Outcome.Error: ResultRep(rp["error"].Int); break;
                case Outcome.Refused: ResultRep(rp["refused"].Int + OutRep(c, o, rp["refused"].Int)); break;
                case Outcome.Fooled: case Outcome.Wrong: ResultRep(rp["fooled"].Int); break;
                case Outcome.Left: AddRep(rp["left"].Int); break;
                case Outcome.Offended: ResultRep(rp["left"].Int); break;
                case Outcome.Angry: ResultRep(rp["angry"].Int); break;
            }
        }

        /// <summary>Мягкий потолок: прирост × (1 − репутация/100), штрафы полные.</summary>
        private void AddRep(double d)
        {
            if (d > 0 && C.N["softCap"].Bool) d *= 1 - S.Rep / 100.0;
            S.Rep = Math.Max(0, Math.Min(100, S.Rep + d));
        }

        /// <summary>Клиент уходит от стойки (через 3 с или по «Дальше» после урока).</summary>
        public void Continue()
        {
            if (!Busy) return;
            if (AwaitClick && _endLines != null && _endLines.Count > 0)
            {
                SetSpeech(_endLines[0]);
                _endLines.RemoveAt(0);
                return;
            }
            _endLines = null;
            bool grey = _greyNow; _greyNow = false;
            ResetDesk();
            SetSpeech("");
            if (!grey && AfterClientEvent()) return;
            if (QueueEmpty) { if (!WaitLeave) EndHalf(); return; }
            AutoLesson();
        }

        public void Next()
        {
            if (AwaitClick) { Continue(); return; }
            if (InLesson && Step["next"].Bool) GoStep(_stepIndex + 1);
        }

        // ================= Уроки =================
        private void StartLesson(Client c)
        {
            _lessonClient = c;
            _steps = C.G["lessons"][c.Lesson]["steps"].Items.ToList();
            GoStep(0);
        }

        private void GoStep(int i)
        {
            _stepIndex = i;
            if (_steps == null) return;
            if (_stepIndex >= _steps.Count) { _steps = null; return; }
            var line = Step["line"].Str;
            if (line != null) SetSpeech(Txt.Genderize(line, S.Hero.Gender));
        }

        private bool Gate(string action)
        {
            if (!InLesson || AwaitClick) return true;
            var allow = Step["allow"].Strings();
            if (allow.Contains(action)) return true;
            if (action.StartsWith("loupe:") && allow.Contains("loupe")) return true;
            if (action == "loupe") return false;
            NudgeSeq++;
            var line = Step["line"].Str;
            if (line != null) SetSpeech(Txt.Genderize(line, S.Hero.Gender));
            return false;
        }

        private void CheckLesson()
        {
            if (!InLesson || Busy) return;
            var until = Step["until"].Str;
            if (until == null) return;
            if (until.Split('+').All(Cond)) GoStep(_stepIndex + 1);
        }

        private bool Cond(string u)
        {
            var c = _lessonClient;
            if (u.StartsWith("op:")) return Op == u.Substring(3);
            if (u.StartsWith("inputs:")) return u.Substring(7).Split(',').All(f => Inputs.TryGetValue(f, out var v) && !string.IsNullOrEmpty(v));
            if (u == "refuseMode") return Mode == Mode.Refuse;
            if (u.StartsWith("marks:"))
            {
                var p = u.Split(':');
                var want = p[2] == "bad" ? Mark.Bad : Mark.Ok;
                return c.Docs.Where(d => d.F(p[1]) != null).All(d => d.MarkOf(p[1]) == want);
            }
            if (u == "billsAny") return c.Bills.Any(b => b.Scanned);
            if (u == "billsAll") return c.Bills.All(b => b.Scanned);
            if (u.StartsWith("asked:")) return c.Asked >= int.Parse(u.Substring(6));
            if (u == "deal") return c.Dealt;
            if (u == "mini") return Mode == Mode.Mini;
            return false;
        }

        // ================= Реплики и уведомления =================
        /// <summary>Для сверки с прототипом: каждая реплика и каждое сообщение терминала.</summary>
        public Action<string> OnSpeech, OnToast;

        private void SetSpeech(string text)
        {
            Speech = text ?? "";
            SpeechSeq++;
            if (!string.IsNullOrEmpty(Speech)) OnSpeech?.Invoke(Speech);
        }

        private void Say(string text, bool bad)
        {
            OnToast?.Invoke(text);
            Toast = text;
            ToastBad = bad;
            ToastSeq++;
        }

        // ================= Итог дня =================
        public sealed class Row
        {
            public string Name, Service, Text;
            public bool Good;
        }

        public List<Row> SummaryRows => Results.Select(r =>
        {
            // Как w1Summary / showSummary в прототипе
            bool tail = W1 ? !r.Good : r.Outcome == Outcome.Fooled || r.Outcome == Outcome.Wrong;
            string t = C.ResultText(r.Outcome) + (r.Fraud != null && tail ? " — " + C.FraudText(r.Fraud) : "");
            if (r.Outcome == Outcome.Shadow) t = r.Fraud != null ? Txt.Fill(C.Ui("rowShadowFraud"), "n", r.Bribe, "fraud", C.FraudText(r.Fraud)) : Txt.Fill(C.Ui("rowShadow"), "n", r.Bribe);
            return new Row { Name = r.Name, Service = r.Service == "vip" ? "VIP" : C.Svc(r.Service), Text = t, Good = r.Good || (r.Outcome == Outcome.Shadow && r.Fraud == null) };
        }).ToList();

        // ================= Памятка =================
        public List<(string tag, string text)> MemoLines
        {
            get
            {
                var l = new List<(string, string)>();
                var r = Rules;
                if (r == null) return l;
                l.Add(("", Txt.Fill(C.Ui("memoToday"), "date", Txt.Date(r.Today))));
                if (Day <= 5) l.Add(("", C.Ui("memoCheck")));
                if (r.ShowRates) l.Add((C.Ui("memoTagRates"), $"USD {r.Rates["USD"]} · EUR {r.Rates["EUR"]} · GBP {r.Rates["GBP"]}"));
                if (r.ShowTransfer)
                {
                    l.Add((C.Ui("memoTagStop"), string.Join(", ", r.Stop.Select(id => C.Country(id).Name))));
                    l.Add((C.Ui("memoTagLimit"), Txt.Money(r.Limit)));
                }
                if (r.BannedColor != null) l.Add((C.Ui("memoTagBan"), Txt.Fill(C.Ui("memoColorLong"), "color", r.BannedColor)));
                if (r.ShowDeposit) l.Add((C.Ui("memoTagDeposit"), Txt.Fill(C.Ui("memoDepositLong"), "sum", Txt.Money(r.CertSum))));
                if (r.ShowCrypto) l.Add((C.Ui("memoTagCrypto"), C.Ui("memoCryptoLong") + "\n" + string.Join("\n", r.Blacklist)));
                return l;
            }
        }
    }
}
