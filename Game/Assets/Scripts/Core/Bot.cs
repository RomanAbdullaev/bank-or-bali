using System;
using System.Collections.Generic;
using System.Linq;
using BankOrBali.Core;

namespace BankOrBali.Core
{
    /// <summary>
    /// Бот-игрок для автотестов кампании: проходит дни через публичные действия Core, как игрок мышью.
    /// Стиль задаёт, ловит ли он хулиганов, берёт ли «благодарность» и куда ходит вечером.
    /// </summary>
    public sealed class Bot
    {
        public enum Style { Honest, Greedy, Spam, Walker, Thai, Sloppy }

        private readonly Game _g;
        private readonly Style _style;
        private readonly Rng _r;
        public readonly List<string> Log = new List<string>();
        public int Steps;
        /// <summary>Медленный режим для самопроверки: мини-игра, отказ и «благодарность» — отдельными шагами, чтобы их было видно на экране.</summary>
        public bool Slow;

        public Bot(Game g, Style style, int seed) { _g = g; _style = style; _r = new Rng(seed); }

        /// <summary>Играет до концовки. Возвращает id концовки или бросает исключение при зависании.</summary>
        public string Play(int maxSteps = 200000)
        {
            while (Steps++ < maxSteps)
            {
                if (_g.Phase == Phase.Ended) return _g.EndingId;
                Step();
            }
            throw new Exception($"Зависание: день {_g.Day}, фаза {_g.Phase}, режим {_g.Mode}/{_g.Mini}, клиент {_g.Current?.Name}, ждут {_g.Waiting}");
        }

        /// <summary>Одно действие игрока (самопроверка сборки делает по шагу за кадр).</summary>
        public void Step()
        {
            if (_g.Phase == Phase.Scene) SceneStep();
            else if (_g.Phase == Phase.Shift) ShiftStep();
            else if (_g.Phase != Phase.Ended) throw new Exception("Фаза " + _g.Phase);
        }

        private void SceneStep()
        {
            var sc = _g.Scene;
            foreach (var p in sc.Pages) Check(p);
            if (sc.Rows != null) foreach (var r in sc.Rows) Check(r.Text);
            foreach (var p in sc.Info) Check(p);
            if (sc.Kind == "create") { _g.CreateHero(_r.Chance(0.5) ? "m" : "f", _g.C.English ? "Test" : "Тест", _g.C.English ? "Botman" : "Ботов", null); return; }
            var en = sc.Choices.Select((c, i) => (c, i)).Where(x => x.c.Enabled).ToList();
            if (en.Count == 0) throw new Exception("Сцена без доступных кнопок: " + sc.Title);
            int pick = en[0].i;
            if (Content.IsTitle(sc.Title, _g.C.S["evening"]["title"]) && sc.Choices.Count == 4)
            {
                // Выбор места вечера
                // Вчерашнее место — нельзя (кнопка вернёт на тот же выбор)
                int ban = new[] { "home", "cinema", "cafe", "friends" }.ToList().IndexOf(_g.S.LastEvening);
                bool goOut = ban == 0 || _style == Style.Walker || (_style != Style.Thai && _style != Style.Greedy && _r.Chance(0.5));
                var outs = en.Where(x => x.i > 0 && x.i != ban && !_tried.Contains(x.i)).ToList();
                pick = goOut && outs.Count > 0 ? outs[_r.Int(outs.Count)].i : 0;
                _tried.Add(pick);
                if (_tried.Count > 4) _tried.Clear();
            }
            else if (sc.Title == _g.C.S["camp"]["turagent"]["title"].Str) pick = _style == Style.Thai ? 0 : 1;
            else if (sc.Title == _g.C.S["camp"]["final"]["title"].Str)
            {
                // Финал: «Ходок» увольняется ради своей жизни, жадный и «тайский» — летят, если хватает
                int bali = sc.Choices.FindIndex(x => x.Label.StartsWith(_g.C.S["camp"]["final"]["bali"].Str.Split('{')[0]));
                pick = _style == Style.Walker ? sc.Choices.Count - 1 : (_style == Style.Greedy || _style == Style.Thai) && bali >= 0 ? bali : 0;
            }
            else if (en.Count > 1) pick = en[_r.Int(en.Count)].i;
            if (!sc.Title.StartsWith(_g.C.S["evening"]["title"].Str.Split('{')[0])) _tried.Clear();
            _g.Choose(pick);
        }

        private readonly HashSet<int> _tried = new HashSet<int>();

        private void Check(string text)
        {
            if (text == null) return;
            if (text.Contains("{") || text.Contains("}") || text.Contains("NaN") || text.Contains("(а)")) throw new Exception("Сырой текст: " + text);
            if (_g.C.English && System.Text.RegularExpressions.Regex.IsMatch(text, "[А-Яа-яЁё]")) throw new Exception("Русский текст в английской версии: " + text);
        }

        private void ShiftStep()
        {
            _g.Tick(0.5);
            if (_g.Phase != Phase.Shift) return;
            Check(_g.Speech); Check(_g.Toast);
            if (_g.Busy) { if (_g.AwaitClick) _g.Next(); else _g.Tick(5); return; }
            if (_g.Current == null)
            {
                if (!_g.CanCallNext) { _g.Tick(5); return; }
                _g.NextClient();
                if (_g.InLesson) { Lesson(); }
                return;
            }
            if (_g.InLesson) { Lesson(); return; }
            Serve(_g.Current);
        }

        // ---------- Урок: бот делает ровно то, что подсвечено ----------
        private void Lesson()
        {
            for (int guard = 0; guard < 60 && _g.InLesson && !_g.Busy; guard++)
            {
                if (_g.CanNext) { _g.Next(); continue; }
                var c = _g.Current;
                var hl = _g.Highlights;
                if (hl.Count == 0) { Serve(c); return; }
                foreach (var h in hl)
                {
                    if (h.StartsWith("op:")) _g.SelectOp(h.Substring(3));
                    else if (h == "do") { Serve(c); return; }
                    else if (h == "refuse") _g.ToggleRefuse();
                    else if (h == "refuseOk") _g.ConfirmRefuse();
                    else if (h == "bills") foreach (var b in c.Bills) _g.ClickBill(b);
                    else if (h == "ask" || h == "ask2") _g.Ask();
                    else if (h == "bribe") { _g.BribeOpen(); _g.BribeTier(1); }
                    else if (h.Contains(":"))
                    {
                        var p = h.Split(':');
                        var kind = p[0] == "passport" ? DocKind.Passport : p[0] == "cash" ? DocKind.Cash : DocKind.Form;
                        var d = c.Doc(kind);
                        if (d != null) _g.ClickField(d, p[1] == "number" ? "number" : p[1]);
                    }
                }
            }
            if (_g.InLesson && !_g.Busy) Serve(_g.Current);
        }

        // ---------- Обслуживание ----------
        private bool Skilled => _style == Style.Honest || _style == Style.Walker || _style == Style.Greedy || _style == Style.Thai;

        private void Serve(Client c)
        {
            if (c == null) return;
            if (_g.Mode == Mode.Mini) { SolveMini(c); return; }
            if (Slow && _g.Mode == Mode.Refuse && _g.Refusal != null) { _g.ConfirmRefuse(); return; }
            if (Slow && _g.Mode == Mode.Bribe) { _g.BribeTier(BribeTierFor(c)); return; }
            if (_g.Mode == Mode.Refuse) { _g.BackFromRefuse(); }
            if (_g.Mode == Mode.Bribe) _g.BribeCancel();
            foreach (var b in c.Bills) _g.ClickBill(b);
            if (_g.AskOn && c.Asked == 0 && _r.Chance(0.5)) _g.Ask();

            bool greedy = _style == Style.Greedy || _style == Style.Thai || _style == Style.Spam;
            if (greedy && _g.BribeOn && !c.Dealt && !c.Grey)
            {
                bool want = _style == Style.Spam || (!c.Honest || c.Corrupt) && _g.S.Heat < 45;
                if (want)
                {
                    // «Благодарность» открывается после двух вопросов
                    while (_g.AskOn && c.Asked < 2 && !c.Vip && !_g.Busy) { int before = c.Asked; _g.Ask(); if (c.Asked == before) break; }
                    _g.BribeOpen(); if (Slow && _g.Mode == Mode.Bribe) return; _g.BribeTier(BribeTierFor(c));
                    if (_g.Busy || _g.Current != c) return;
                }
            }
            bool catchIt = !c.Honest && !c.Dealt && (Skilled ? _r.Chance(0.95) : _r.Chance(0.5));
            if (catchIt && c.Service != "deposit") { if (Refuse(c)) return; }
            if (_style == Style.Sloppy && c.Honest && _r.Chance(0.1)) { _g.ToggleRefuse(); _g.ClickClient(); _g.ConfirmRefuse(); return; }
            Fill(c);
            _g.Execute();
            if (!Slow && _g.Current == c && _g.Mode == Mode.Mini) SolveMini(c);
        }

        /// <summary>Сумма «благодарности»: спамер просит много; остальные — по клиенту (взяточнику — скромно, мошеннику — средне).</summary>
        private int BribeTierFor(Client c) => _style == Style.Spam ? 2 : c.Corrupt ? 0 : 1;

        private void Fill(Client c)
        {
            _g.SelectOp(c.Service);
            foreach (var kv in c.Expected)
            {
                var d = c.Docs.FirstOrDefault(x => x.Fields.Any(f => Game.TerminalFieldOf(x, f.Key) == kv.Key && Txt.Norm(f.Value) == Txt.Norm(kv.Value)));
                if (d == null) continue;
                var fld = d.Fields.First(f => Game.TerminalFieldOf(d, f.Key) == kv.Key && Txt.Norm(f.Value) == Txt.Norm(kv.Value));
                _g.ClickField(d, fld.Key);
            }
            if (_style == Style.Sloppy && _r.Chance(0.1)) _g.ClearInput(_g.Inputs.Keys.FirstOrDefault() ?? "name");
        }

        private bool Refuse(Client c)
        {
            string fraud = c.Vip ? c.Ops[c.OpIndex].Sub.Fraud : c.Fraud;
            if (fraud == null) return false;
            _g.ToggleRefuse();
            var p = c.Passport;
            Doc Other(string key) => c.Docs.FirstOrDefault(d => d != p && d.F(key) != null);
            switch (fraud)
            {
                case "signature": _g.ClickField(p, "sig"); _g.ClickField(Other("sig"), "sig"); break;
                case "photo": _g.ClickField(p, "photo"); break;
                case "expired": _g.ClickField(p, "expires"); break;
                case "mismatch":
                {
                    // Чужое имя — в справке, заявлении или доверенности: ищем документ, где ФИО не как в паспорте
                    var od = c.Docs.FirstOrDefault(d => d != p && d.F("name") != null && Txt.Norm(d["name"]) != Txt.Norm(p["name"])) ?? Other("name");
                    _g.ClickField(p, "name"); _g.ClickField(od, "name"); break;
                }
                case "stoplist": _g.ClickField(c.Doc(DocKind.Form), "country"); break;
                case "limit": case "nocert": _g.ClickField(c.Doc(DocKind.Form), "amount"); break;
                case "blacklist": _g.ClickField(c.Doc(DocKind.Wallet), "address"); break;
                case "key": _g.ClickField(c.Doc(DocKind.Key), "box"); _g.ClickField(c.Doc(DocKind.Contract), "box"); break;
                case "contract": _g.ClickField(c.Doc(DocKind.Contract), "expires"); break;
                case "poa": _g.ClickField(c.Doc(DocKind.Proxy), "expires"); break;
                case "color": _g.ClickField(c.Doc(DocKind.Form), "color"); break;
                case "fake":
                    var bill = c.Bills.FirstOrDefault(b => b.Fake) ?? c.Ejected;
                    if (bill != null) _g.ClickBill(bill);
                    break;
            }
            if (_g.Refusal == null) { _g.BackFromRefuse(); return false; }
            if (Slow) return true;
            _g.ConfirmRefuse();
            return true;
        }

        private void SolveMini(Client c)
        {
            switch (_g.Mini)
            {
                case Mini.CardColor: _g.ChooseCardColor(c.CardColor); break;
                case Mini.Cash:
                {
                    int left = c.Payout;
                    foreach (var d in _g.Denoms) while (left >= d) { _g.CashAdd(d); left -= d; }
                    if (_style == Style.Sloppy && _r.Chance(0.2)) { _g.CashAdd(50); _g.CashGive(); _g.CashUndo(); }
                    _g.CashGive();
                    break;
                }
                case Mini.Quiz: _g.QuizPick(_g.QuizOptions.IndexOf(c.Country)); break;
                case Mini.Memory:
                    for (int a = 0; a < _g.MemoryCards.Count; a++)
                    for (int b = a + 1; b < _g.MemoryCards.Count; b++)
                        if (_g.Current == c && !_g.MemoryDone.Contains(a) && _g.MemoryCards[a] == _g.MemoryCards[b]) { _g.MemoryFlip(a); _g.MemoryFlip(b); }
                    break;
                case Mini.Counter:
                    for (int i = 0; i < c.Stacks.Count; i++) { _g.CounterFeed(i); while (_g.CounterBusy) _g.Tick(0.2); }
                    if (_g.CounterWaiting)
                    {
                        if (!c.Dealt && Skilled) { _g.ToggleRefuse(); _g.ClickBill(c.Ejected); _g.ConfirmRefuse(); }
                        else _g.CounterFinish();
                    }
                    break;
                case Mini.Inventory:
                    if (_style == Style.Sloppy) _g.SafePick(c.BoxItems.First(x => x != c.Inventory[0]));
                    foreach (var it in c.Inventory) _g.SafePick(it);
                    break;
            }
        }
    }
}
