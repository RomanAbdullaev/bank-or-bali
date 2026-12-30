using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>Правила дня из памятки (docs/stoika.md «Памятка дня»).</summary>
    public sealed class DayRules
    {
        public int Day;
        public DateTime Today;
        public readonly Dictionary<string, int> Rates = new Dictionary<string, int>();
        public readonly List<string> Stop = new List<string>();
        public int Limit;
        public string BannedColor;
        public readonly List<string> Blacklist = new List<string>();
        public int CertSum;
        public bool ShowRates, ShowTransfer, ShowCrypto, ShowDeposit;
    }

    /// <summary>Клиенты: заданные сценарием, из data/characters.json и из генератора.</summary>
    public sealed class Factory
    {
        private readonly Content _c;
        private readonly Rng _r;
        private readonly State _s;
        public DayRules Rules;
        private readonly HashSet<string> _namesToday = new HashSet<string>();
        public const int Faces = 24, Signatures = 32;

        public Factory(Content c, Rng r, State s) { _c = c; _r = r; _s = s; }

        /// <summary>Документ по шаблону data/game.json → docs: заголовок, подзаголовок, подписи полей.</summary>
        private Doc NewDoc(DocKind kind, string tpl)
        {
            var t = _c.G["docs"][tpl];
            return new Doc(kind, t["title"].Str ?? tpl, t["sub"].Str) { Labels = t["labels"], Common = _c.G["docs"]["common"] };
        }

        // ---------- Памятка ----------
        public DayRules MakeRules(int day)
        {
            var n = _c.N;
            var r = new DayRules { Day = day, Today = _c.DateOfDay(day) };
            foreach (var cur in _c.G["currencies"].Strings())
            {
                var range = n["rates"][cur];
                r.Rates[cur] = range[0].Int + _r.Int(range[1].Int - range[0].Int + 1);
            }
            var stopable = _c.Countries.Where(x => x.StopCapable).Select(x => x.Id).ToList();
            _r.Shuffle(stopable);
            // Как makeMemo: первая памятка (день 1) — два запрета и лимит 10 000, дальше — 1–3 запрета и случайный лимит
            bool first = day == 1;
            r.Stop.AddRange(stopable.Take(first ? 2 : 1 + _r.Int(3)));
            var limits = n["limits"].Items.Select(x => x.Int).ToList();
            r.Limit = first ? n["transferLimit"].Int : _r.Pick(limits);
            if (day > 5 && _r.Chance(Num("memoColor", 0.4))) r.BannedColor = _r.Pick(_c.G["cardColors"].Strings());
            for (int i = 0; i < 4; i++) r.Blacklist.Add(Address());
            r.CertSum = n["depositCert"].Int;
            var unlocked = _c.Unlocked(day);
            r.ShowRates = unlocked.Contains("exchange");
            r.ShowTransfer = unlocked.Contains("transfer");
            r.ShowDeposit = unlocked.Contains("deposit");
            r.ShowCrypto = unlocked.Contains("crypto");
            Rules = r;
            _namesToday.Clear();
            return r;
        }

        private const string Hex = "0123456789ABCDEFabcdef";
        private string Group() => new string(Enumerable.Range(0, 4).Select(_ => Hex[_r.Int(Hex.Length)]).ToArray());
        private string Address() => "0x" + Group() + " " + Group() + " " + Group();

        /// <summary>Честный адрес, похожий на адрес из списка (lookAlike): те же края, в средней группе другие 3–4 знака.</summary>
        private string Lookalike(string bad)
        {
            var p = bad.Split(' ');
            var mid = p[1].ToCharArray();
            var idx = new List<int> { 0, 1, 2, 3 };
            _r.Shuffle(idx);
            foreach (int i in idx.Take(3 + _r.Int(2)))
            {
                char ch = mid[i];
                for (int k = 0; k < 20 && char.ToLowerInvariant(ch) == char.ToLowerInvariant(mid[i]); k++) ch = Hex[_r.Int(Hex.Length)];
                if (char.ToLowerInvariant(ch) == char.ToLowerInvariant(mid[i])) ch = Hex[(Hex.IndexOf(mid[i]) + 3) % Hex.Length];
                mid[i] = ch;
            }
            return p[0] + " " + new string(mid) + " " + p[2];
        }

        /// <summary>Услуги недель 3–4 (c2Client): вклад, крипта, ячейка.</summary>
        public static bool IsC2(string svc) => svc == "deposit" || svc == "crypto" || svc == "safe";
        private static readonly Dictionary<string, string[]> C2Tricks = new Dictionary<string, string[]>
        {
            { "deposit", new[] { "nocert", "mismatch", "fake" } }, { "crypto", new[] { "blacklist" } }, { "safe", new[] { "key", "contract", "mismatch" } },
        };

        /// <summary>Случайный клиент недель 3–4 (c2Gen): 22% — с подвохом своей услуги.</summary>
        public string C2TrickPick(string svc) => C2Tricks.TryGetValue(svc, out var t) ? _r.Pick(t) : null;
        public Client C2Gen(string svc) => Make(new Spec { Svc = svc, Fraud = _r.Next() < Num("c2Trick", 0.22) ? _r.Pick(C2Tricks[svc]) : null });

        private static int JsRound(double v) => (int)Math.Floor(v + 0.5);

        // ---------- Общие куски ----------
        private string RandomFace(string g, string not = null)
        {
            var all = Enumerable.Range(0, Faces).Select(i => g + i.ToString("00")).Where(x => x != not).ToList();
            return _r.Pick(all);
        }

        private string RandomName(string g)
        {
            var all = _c.G["names"].Strings();
            var pool = g == null ? all : all.Where(x => GuessGender(_c.RussianName(x)) == g).ToList();
            string n = _r.Pick(pool);
            for (int k = 0; k < 20 && _namesToday.Contains(n); k++) n = _r.Pick(pool);
            _namesToday.Add(n);
            return n;
        }

        /// <summary>Чужое имя того же пола g: «брат» не окажется Лейлой.</summary>
        private string OtherName(string g, string not)
        {
            var pool = _c.G["names"].Strings().Where(x => x != not && GuessGender(_c.RussianName(x)) == g).ToList();
            return _r.Pick(pool);
        }

        /// <summary>Номер паспорта: две заглавные латинские буквы и 7 цифр (AB1234567). Три вызова генератора, как раньше, — остальная случайность дня не сдвигается.</summary>
        private string PassNo() { char a = (char)('A' + _r.Int(26)), b = (char)('A' + _r.Int(26)); return $"{a}{b}{1000000 + _r.Int(8999999)}"; }
        private string Account() => $"40817-810-{1000 + _r.Int(8999)}-{1000 + _r.Int(8999)}";
        private string DateStr(int daysFromToday) => Txt.Date(Rules.Today.AddDays(daysFromToday));
        private int Round(int v, int step) => Math.Max(step, v / step * step);
        public string Ui(string k) => _c.Ui(k);

        private static readonly string[] MaleA = { "никита", "илья", "кузьма", "фома", "лука", "саша", "миша", "гоша", "лёша", "толя", "коля", "петя", "вася", "дима", "серёжа", "палыч", "кузьмич" };

        /// <summary>Пол по имени — как guessGender в прототипе.</summary>
        public static string GuessGender(string fullName)
        {
            var w = (fullName ?? "").ToLowerInvariant().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            if (w.Any(x => System.Text.RegularExpressions.Regex.IsMatch(x, "(ова|ева|ёва|ина|ына|ская|цкая)$"))) return "f";
            return w.Any(x => System.Text.RegularExpressions.Regex.IsMatch(x, "[ая]$") && !MaleA.Contains(x)) ? "f" : "m";
        }

        private Doc NewPassport(Client c, string passName)
        {
            int sig = _r.Int(Signatures);
            var d = NewDoc(DocKind.Passport, "passport"); d.Face = c.Face; d.Sig = sig;
            d.Put("name", passName)
             .Put("number", PassNo())
             .Put("birth", Txt.Date(new DateTime(1950 + _r.Int(55), 1 + _r.Int(12), 1 + _r.Int(28))))
             .Put("expires", DateStr(60 + _r.Int(3000)))
             .Put("photo", "")
             .Put("sig", "");
            return d;
        }

        private Doc Signed(Doc d, Doc passport)
        {
            d.Sig = passport.Sig;
            d.Put("sig", "");
            return d;
        }

        // ---------- Клиент ----------
        public sealed class Spec
        {
            public string Svc, Fraud, Name, Pass, Gender, Face, Hello, Ask, Q2, Lesson, Color, Cur;
            public int Amount;
            public bool? Corrupt;
            public List<string> Hints;
            public string CharId;
            /// <summary>Из карточки персонажа: сколько и куда переводит, чей счёт закрывает — чтобы документы не спорили с репликой.</summary>
            public int Sum;
            public string Country, Owner;
        }

        public Client Make(Spec sp)
        {
            var c = new Client { Id = "c" + _r.Int(int.MaxValue), Service = sp.Svc, Lesson = sp.Lesson, Hints = sp.Hints };
            c.Gender = sp.Gender ?? (sp.Name != null ? GuessGender(_c.RussianName(sp.Pass ?? sp.Name)) : (_r.Chance(0.5) ? "m" : "f"));
            c.Name = sp.Name ?? RandomName(c.Gender);
            string passName = sp.Pass ?? c.Name;
            c.Face = sp.Face ?? RandomFace(c.Gender);
            var pass = NewPassport(c, passName);
            c.Docs.Add(pass);
            c.Expected["name"] = passName;
            c.Expected["passport"] = pass["number"];
            int week = (Rules.Day - 1) / 5 + 1;

            switch (sp.Svc)
            {
                case "card":
                {
                    // Как genericClient + normalizeClient: цвет — любой; честному с запрещённым цветом его меняют на разрешённый
                    var colors = _c.G["cardColors"].Strings();
                    c.CardColor = sp.Color ?? _r.Pick(colors);
                    if (sp.Color == null && sp.Fraud == null && c.CardColor == Rules.BannedColor) c.CardColor = _r.Pick(colors.Where(x => x != Rules.BannedColor).ToList());
                    var f = NewDoc(DocKind.Form, "card").Put("name", passName);
                    f.Put("color", c.CardColor);
                    c.Docs.Add(Signed(f, pass));
                    break;
                }
                case "exchange":
                {
                    c.Currency = sp.Cur ?? _r.Pick(_c.G["currencies"].Strings());
                    c.Amount = sp.Amount > 0 ? sp.Amount : Round(100 + _r.Int(week == 1 ? 400 : 900), 50);
                    var cash = NewDoc(DocKind.Cash, "cash").Put("currency", c.Currency).Put("amount", Txt.Money(c.Amount));
                    c.Docs.Add(Signed(cash, pass));
                    int left = c.Amount;
                    foreach (var den in new[] { 100, 50 })
                        while (left >= den) { c.Bills.Add(new Bill { Denom = den, Currency = c.Currency }); left -= den; }
                    while (c.Bills.Count > 8) { c.Bills.RemoveAt(c.Bills.Count - 1); }
                    c.Amount = c.Bills.Sum(b => b.Denom);
                    cash["amount"] = Txt.Money(c.Amount);
                    c.Payout = c.Amount * Rules.Rates[c.Currency];
                    c.Expected.Clear();
                    c.Expected["amount"] = cash["amount"];
                    c.Expected["currency"] = c.Currency;
                    break;
                }
                case "transfer":
                {
                    // Честный перевод — в настоящую страну; иногда (15%) — в вымышленную, которой сегодня нет в стоп-листе
                    var real = _c.Countries.Where(x => !x.StopCapable).ToList();
                    var fictOk = _c.Countries.Where(x => x.StopCapable && !Rules.Stop.Contains(x.Id)).ToList();
                    var country = sp.Hints == null && fictOk.Count > 0 && _r.Chance(Num2(_c.N["genTricks"]["fictional"])) ? _r.Pick(fictOk) : _r.Pick(real);
                    if (sp.Country != null) country = _c.CountryByName(sp.Country) ?? country;
                    c.Country = country.Id;
                    c.Amount = Round(1000 + _r.Int(Math.Max(1, Rules.Limit - 1000)), 500);
                    if (sp.Sum > 0) c.Amount = Math.Min(sp.Sum, Rules.Limit);
                    var f = NewDoc(DocKind.Form, "transfer").Put("name", passName).Put("amount", Txt.Money(c.Amount)).Put("country", country.Name);
                    c.Docs.Add(Signed(f, pass));
                    c.Expected["amount"] = f["amount"];
                    c.Expected["country"] = country.Name;
                    break;
                }
                case "close":
                {
                    var st = NewDoc(DocKind.Statement, "close").Put("name", passName).Put("account", Account()).Put("balance", Txt.Money(_r.Int(50) * 1000 + _r.Int(10) * 100));
                    c.Docs.Add(Signed(st, pass));
                    c.Expected["account"] = st["account"];
                    if (Rules.Day > 5 && sp.Fraud == null && _r.Chance(0.25)) AddProxy(c, st, false, sp.Owner);
                    c.Expected["name"] = st["name"];
                    break;
                }
                case "deposit":
                {
                    // Как c2Client: сумма кратна 500; без справки и со справкой на чужое имя — всегда выше порога справки
                    bool big = sp.Fraud == "nocert" || sp.Fraud == "mismatch";
                    c.Amount = sp.Amount > 0 ? sp.Amount : (big ? 32 + _r.Int(50) : 10 + _r.Int(60)) * 500;
                    var f = NewDoc(DocKind.Form, "deposit").Put("name", passName).Put("amount", Txt.Money(c.Amount)).Put("term", _r.Pick(_c.G["docs"]["deposit"]["terms"].Strings()));
                    c.Docs.Add(Signed(f, pass));
                    if (c.Amount > Rules.CertSum && sp.Fraud != "nocert")
                        c.Docs.Add(NewDoc(DocKind.Certificate, "cert").Put("name", sp.Fraud == "mismatch" ? OtherName(c.Gender, passName) : passName).Put("src", _r.Pick(_c.G["camp"]["source"].Strings())));
                    // Пачки для счётной машинки (countMachine): 3–5 пачек, доли кратны 500, фальшивка — в одной из них
                    int stacks = 3 + _r.Int(3), rest = c.Amount;
                    for (int i = 0; i < stacks; i++)
                    {
                        int part = i == stacks - 1 ? rest : Math.Max(500, JsRound(rest / (double)(stacks - i) / 500) * 500);
                        rest -= part;
                        c.Stacks.Add(new Bill { Denom = part });
                    }
                    if (sp.Fraud == "fake") c.Stacks[_r.Int(c.Stacks.Count)].Fake = true;
                    c.Expected["amount"] = f["amount"];
                    break;
                }
                case "crypto":
                {
                    var black = Rules.Blacklist;
                    string addr = sp.Fraud == "blacklist" && black.Count > 0 ? _r.Pick(black) : black.Count > 0 && _r.Next() < 0.4 ? Lookalike(_r.Pick(black)) : Address();
                    c.Docs.Add(NewDoc(DocKind.Wallet, "wallet").Put("address", addr).Put("coin", _r.Pick(_c.G["docs"]["wallet"]["coins"].Strings())));
                    c.Expected["address"] = addr;
                    break;
                }
                case "safe":
                {
                    int box = 100 + _r.Int(400);
                    // Каждый четвёртый честный приходит по доверенности; подвох «чужие данные» — доверенность на другого
                    bool proxy = sp.Fraud == "mismatch" || (sp.Fraud == null && _r.Next() < 0.25);
                    string owner = proxy ? OtherName(_r.Chance(0.5) ? "m" : "f", passName) : passName;
                    int keyBox = sp.Fraud == "key" ? (box + 1 + _r.Int(90)) % 500 + 100 : box;
                    c.Docs.Add(NewDoc(DocKind.Key, "key").Put("box", keyBox.ToString()));
                    c.Docs.Add(NewDoc(DocKind.Contract, "contract").Put("name", owner).Put("box", box.ToString())
                        .Put("expires", sp.Fraud == "contract" ? DateStr(-(5 + _r.Int(90))) : DateStr(30 + _r.Int(300))));
                    if (proxy)
                        c.Docs.Add(NewDoc(DocKind.Proxy, "proxySafe").Put("from", owner)
                            .Put("name", sp.Fraud == "mismatch" ? OtherName(c.Gender, passName) : passName).Put("expires", DateStr(20 + _r.Int(300))));
                    c.Expected["box"] = box.ToString();
                    // Опись: 4 предмета клиента; в ячейке — они и ещё 8 чужих
                    var all = Enumerable.Range(0, _c.G["safeItems"].Count).ToList();
                    _r.Shuffle(all);
                    c.Inventory = all.Take(4).ToList();
                    var others = all.Skip(4).ToList();
                    _r.Shuffle(others);
                    c.BoxItems = c.Inventory.Concat(others.Take(8)).ToList();
                    _r.Shuffle(c.BoxItems);
                    break;
                }
            }

            if (sp.Fraud != null && IsC2(sp.Svc)) { c.Honest = false; c.Fraud = sp.Fraud; }
            else if (sp.Fraud != null) ApplyFraud(c, sp.Fraud, sp);

            // Реплики — как genericClient / w1c в прототипе
            var L = _c.G["lines"];
            string colorLine = c.CardColor != null ? Txt.Fill(L["color"].Str, "color", c.CardColor) : "";
            string hello;
            if (sp.Hello != null) hello = sp.Hello + (sp.Svc == "card" && sp.Lesson == null ? " " + colorLine : "");
            else if (IsC2(sp.Svc)) hello = _r.Pick(_c.G["camp"]["hello"][sp.Svc].Strings()).Replace("{amount}", sp.Svc == "deposit" ? Txt.Money(c.Amount) : "");
            else hello = Txt.Fill(_r.Pick(L["hello"][sp.Svc].Strings()), "color", colorLine, "amount", c.Amount.ToString(), "cur", c.Currency ?? "", "country", c.Country != null ? _c.Country(c.Country).Name : "").Replace(" ,", ",").Replace("  ", " "); // у перевода нет валюты
            c.Lines["hello"] = Txt.HeroGender(hello, _s.Hero.Gender);
            c.Authored = sp.Hello != null;
            c.Lines["ask"] = sp.Ask ?? (c.Authored ? _r.Pick(_c.G["smooth"].Strings()) : _r.Pick(L["ask"].Strings()));
            c.Corrupt = sp.Corrupt ?? (c.Honest && _r.Chance(_c.N["corruptShare"].Raw is double d ? d : 0.3));
            if (sp.Q2 != null) c.Lines["q2"] = sp.Q2;
            foreach (var k in c.Lines.Keys.ToList()) c.Lines[k] = Txt.Genderize(c.Lines[k], c.Gender);
            return c;
        }

        private void AddProxy(Client c, Doc st, bool expired, string owner = null)
        {
            var pass = c.Passport;
            owner = owner ?? OtherName(_r.Chance(0.5) ? "m" : "f", pass["name"]);
            st["name"] = owner;
            c.Docs.Add(NewDoc(DocKind.Proxy, "proxyClose").Put("from", owner).Put("name", pass["name"]).Put("expires", expired ? DateStr(-(5 + _r.Int(200))) : DateStr(20 + _r.Int(300))));
        }

        private void ApplyFraud(Client c, string t, Spec sp = null)
        {
            var pass = c.Passport;
            c.Honest = false;
            c.Fraud = t;
            switch (t)
            {
                case "signature":
                {
                    var f = c.Docs.FirstOrDefault(d => d != pass && d.F("sig") != null);
                    if (f != null) f.Sig = (pass.Sig + 1 + _r.Int(Signatures - 1)) % Signatures;
                    break;
                }
                case "photo": pass.Face = RandomFace(c.Gender, c.Face); break;
                case "expired": pass["expires"] = DateStr(-(30 + _r.Int(300))); break;
                case "mismatch":
                {
                    var f = c.Docs.FirstOrDefault(d => d != pass && d.F("name") != null);
                    if (f != null) { f["name"] = pass["name"] != c.Name ? c.Name : OtherName(c.Gender, pass["name"]); if (c.Service == "close") c.Expected["name"] = f["name"]; }
                    break;
                }
                case "stoplist":
                {
                    var country = _c.Country(sp?.Country != null && Rules.Stop.Contains(c.Country) ? c.Country : _r.Pick(Rules.Stop));
                    c.Country = country.Id;
                    c.Doc(DocKind.Form)["country"] = country.Name;
                    c.Expected["country"] = country.Name;
                    break;
                }
                case "limit":
                {
                    c.Amount = Rules.Limit + Round(500 + _r.Int(6000), 500);
                    c.Doc(DocKind.Form)["amount"] = Txt.Money(c.Amount);
                    c.Expected["amount"] = Txt.Money(c.Amount);
                    break;
                }
                case "fake":
                    if (c.Service == "deposit") c.Stacks[_r.Int(c.Stacks.Count)].Fake = true;
                    else if (c.Bills.Count > 0) c.Bills[_r.Int(c.Bills.Count)].Fake = true;
                    break;
                case "poa":
                {
                    var st = c.Doc(DocKind.Statement);
                    AddProxy(c, st, true, sp?.Owner);
                    c.Expected["name"] = st["name"];
                    break;
                }
                case "blacklist":
                {
                    var w = c.Doc(DocKind.Wallet);
                    w["address"] = _r.Pick(Rules.Blacklist);
                    c.Expected["address"] = w["address"];
                    break;
                }
                case "key":
                {
                    var k = c.Doc(DocKind.Key);
                    int box = int.Parse(k["box"]);
                    k["box"] = (100 + (box - 100 + 1 + _r.Int(800)) % 899).ToString();
                    break;
                }
                case "contract": c.Doc(DocKind.Contract)["expires"] = DateStr(-(3 + _r.Int(200))); break;
                case "color":
                {
                    c.CardColor = Rules.BannedColor;
                    var f = c.Doc(DocKind.Form);
                    if (f.F("color") == null) f.Put("color", c.CardColor); else f["color"] = c.CardColor;
                    break;
                }
            }
        }

        /// <summary>Какие подвохи уже пройдены к этому дню для услуги.</summary>
        public List<string> TrickPool(int day, string svc)
        {
            var t = _c.G["tricks"][Math.Min(day, 6).ToString()];
            var list = t[svc].Strings();
            if (svc == "card" && Rules.BannedColor == null) list.Remove("color");
            return list;
        }

        /// <summary>Генератор: n клиентов, из них nTricks с подвохом (только пройденными), услуги по кругу.</summary>
        public List<Client> GenList(int n, int nTricks, IList<string> svcs, bool useChars)
        {
            var order = Enumerable.Range(0, n).Select(i => i < nTricks).ToList();
            _r.Shuffle(order);
            var list = new List<Client>();
            for (int i = 0; i < n; i++)
            {
                string svc = svcs[i % svcs.Count];
                var pool = TrickPool(Rules.Day, svc);
                string trick = order[i] && pool.Count > 0 ? _r.Pick(pool) : null;
                list.Add(Make(new Spec { Svc = svc, Fraud = trick }));
            }
            _r.Shuffle(list);
            return list;
        }

        private static readonly Dictionary<string, string> CharTrick = new Dictionary<string, string>
        {
            { "стоп-лист", "stoplist" }, { "чужой паспорт", "mismatch" }, { "чужое фото", "photo" }, { "просроченный паспорт", "expired" },
            { "превышен лимит", "limit" }, { "фальшивые купюры", "fake" }, { "просроченная доверенность", "poa" },
        };

        private static readonly Dictionary<string, string> CharSvc = new Dictionary<string, string>
        {
            { "Открыть карту", "card" }, { "Перевод за рубеж", "transfer" }, { "Обмен валюты", "exchange" }, { "Закрыть счёт", "close" },
            { "Открыть вклад", "deposit" }, { "Крипто-обмен", "crypto" }, { "Доступ к ячейке", "safe" },
        };

        private static readonly Dictionary<string, string[]> TrickPoolChar = new Dictionary<string, string[]>
        {
            { "card", new[] { "mismatch", "expired", "photo" } }, { "transfer", new[] { "mismatch", "expired", "photo", "stoplist", "limit" } },
            { "exchange", new[] { "mismatch", "expired", "photo", "fake" } }, { "close", new[] { "mismatch", "expired", "photo" } },
        };

        private static readonly Dictionary<string, string> TemperRu = new Dictionary<string, string> { { "спокойный", "calm" }, { "обычный", "normal" }, { "нервный", "nervous" } };

        /// <summary>Персонажи вида kind, доступные сегодня (avail в buildDay): включены, не были, с нужного дня, услуга уже открыта.</summary>
        public List<JNode> Avail(string kind, IList<string> services, int day)
        {
            if (!_c.C.Exists) return new List<JNode>();
            return _c.C["chars"].Items.Where(x => x["enabled"].Raw is bool b && b && x["kind"].Str == kind && !_s.UsedChars.Contains(x["id"].Str)
                && (x["firstDay"].Int > 0 ? x["firstDay"].Int : 1) <= day && CondOk(x)
                && ((kind == "Уникальный" && x["unique"]["mode"].Str == "choice") || string.IsNullOrEmpty(x["service"].Str) || (CharSvc.TryGetValue(x["service"].Str, out var sv) && services.Contains(sv)))).ToList();
        }

        private bool CondOk(JNode ch)
        {
            // Клиент из запрещённой страны приходит, только когда она в стоп-листе: иначе отказывать не за что
            if (ch["trick"].Str == "стоп-лист" && !Rules.Stop.Contains(_c.CountryByName(ch["country"].Str)?.Id)) return false;
            string cond = ch["unique"]["condition"].Str;
            if (string.IsNullOrEmpty(cond) || cond == "нет") return true;
            if (cond == "после звонка начальника") return _s.Flags.Contains("bossCalled");
            if (cond == "копилка больше") return _s.Money > ch["unique"]["condValue"].Int;
            if (cond == "повторное прохождение") return false;
            return true;
        }

        /// <summary>Свои ответы персонажа на решения игрока: пустых нет — их заменит общая колода (Game.Reply).</summary>
        private static readonly string[] ReplyKeys = { "ok", "no", "err", "left", "deal", "paid", "bribeNo", "wrong" };

        private static void OwnLines(Client c, JNode n)
        {
            foreach (var k in ReplyKeys) if (!string.IsNullOrEmpty(n[k].Str)) c.Lines[k] = Txt.Genderize(n[k].Str, c.Gender);
        }

        /// <summary>Клиент из data/characters.json (clientFromChar): честность, подвох, реплики, темперамент и терпение — из карточки.</summary>
        public Client CharClient(JNode ch, IList<string> services)
        {
            _s.UsedChars.Add(ch["id"].Str);
            string kind = ch["kind"].Str ?? "Обычный";
            string svc = CharSvc.TryGetValue(ch["service"].Str ?? "", out var sv) ? sv : _r.Pick(services.ToList());
            string hon = ch["honesty"].Str;
            bool honest = hon == "Хулиган" ? false : hon == "Хороший" || kind == "Уникальный" ? true : _r.Next() >= 0.5;
            string tr = ch["trick"].Str;
            string trick = string.IsNullOrEmpty(tr) ? (honest || !TrickPoolChar.ContainsKey(svc) ? null : _r.Pick(TrickPoolChar[svc])) : CharTrick.TryGetValue(tr, out var t) ? t : null;
            string name = ch["name"].Str ?? "";
            if (kind != "Уникальный" && !_c.English) name = Content.FirstLast(name);
            string g = ch["gender"].Str == "ж" ? "f" : ch["gender"].Str == "м" ? "m" : null;
            string Line(string k) => string.IsNullOrEmpty(ch[k].Str) ? null : ch[k].Str;
            if (kind == "Уникальный" && ch["unique"]["mode"].Str == "choice")
            {
                var u = Make(new Spec { Svc = "card", Name = name, Gender = g, Face = "c_" + ch["id"].Str, Hello = Line("hello") ?? "", Corrupt = false });
                u.Choices = ch["unique"]["choices"].Items.Where(x => !string.IsNullOrEmpty(x["label"].Str))
                    .Select(x => new UniqueChoice { Label = x["label"].Str, Reply = Txt.Genderize(x["reply"].Str ?? "", u.Gender), Rep = x["rep"].Int, Money = x["bali"].Int }).ToList();
                OwnLines(u, ch);
                return u;
            }
            if (!honest && trick == null) trick = "other";
            var colors = _c.G["cardColors"].Strings();
            string alt = Line("alt");
            var c = Make(new Spec
            {
                Sum = ch["amount"].Int, Country = Line("country"), Owner = alt, Pass = trick == "mismatch" && !honest ? alt : null, // чужой паспорт — на имя из карточки
                Svc = svc, Fraud = honest ? null : trick, Name = name, Gender = g ?? GuessGender(_c.RussianName(name)), Face = "c_" + ch["id"].Str, Hello = Line("hello"),
                Amount = svc == "exchange" ? ch["amount"].Int : 0,
                Color = colors.Contains(ch["cardColor"].Str ?? "") ? ch["cardColor"].Str : null,
                Cur = svc == "exchange" && _c.G["currencies"].Strings().Contains(ch["currency"].Str ?? "") ? ch["currency"].Str : null,
                Ask = Line("ask"),
            });
            c.Lines["hello"] = c.Line("hello").Replace("{amount}", Txt.Money(c.Amount));
            OwnLines(c, ch);
            // Хулиган сам предлагает деньги — на второй вопрос
            if (!c.Honest && Line("bribeLine") != null) c.Lines["q2"] = Txt.Genderize(Line("bribeLine"), c.Gender);
            if (TemperRu.TryGetValue(ch["temper"].Str ?? "", out var tm)) c.Temper = tm;
            if (ch["patience"].Int > 0) c.Patience0 = Math.Max(20, Math.Min(100, ch["patience"].Int));
            if (ch["outcomes"].Exists) c.Out = ch["outcomes"];
            if (honest) Complication(c, true);
            return c;
        }

        /// <summary>Обычный случайный клиент недель 2–4 (genericClient + normalizeClient): осложнение и нарушения памятки.</summary>
        public Client Generic(string svc)
        {
            if (IsC2(svc)) return C2Gen(svc);
            var c = Make(new Spec { Svc = svc });
            Complication(c, false);
            if (!c.Honest) return c;
            // Нарушения памятки (normalizeClient): стоп-лист и лимит у переводов, запрещённый цвет у карт, фальшивка в обмене
            string oldCountry = c.Country != null ? _c.Country(c.Country).Name : null, oldAmount = c.Amount.ToString(), oldColor = c.CardColor;
            if (svc == "transfer")
            {
                var gt = _c.N["genTricks"]; double r = _r.Next();
                if (r < Num2(gt["stoplist"])) ApplyFraud(c, "stoplist");
                else if (r < Num2(gt["stoplist"]) + Num2(gt["limit"])) ApplyFraud(c, "limit");
            }
            if (svc == "card" && Rules.BannedColor != null && _r.Next() < Num("colorFraud", 0.3)) ApplyFraud(c, "color");
            if (svc == "exchange" && _r.Next() < Num2(_c.N["genTricks"]["fake"])) ApplyFraud(c, "fake");
            // Реплика следует за документом, как setCountry/setAmount/setColor
            string h = c.Line("hello");
            if (oldCountry != null && c.Country != null) h = h.Replace(oldCountry, _c.Country(c.Country).Name);
            if (svc == "transfer" && c.Amount.ToString() != oldAmount) h = h.Replace(oldAmount, c.Amount.ToString());
            if (oldColor != null && c.CardColor != oldColor) h = h.Replace(oldColor, c.CardColor);
            c.Lines["hello"] = h;
            return c;
        }

        /// <summary>Осложнение (applyComplication): в 60% случаев проверка подписи или фото; из них 30% — подделка.</summary>
        private static double Num2(JNode n) => n.Raw is double d ? d : 0;
        private double Num(string k, double def) => _c.N[k].Raw is double d ? d : def;

        private void Complication(Client c, bool featured)
        {
            if (_r.Next() > Num("compChance", 0.6)) return;
            var opts = new List<string>();
            if (!featured) opts.Add("photo");
            if (c.Doc(DocKind.Form) != null) opts.Add("signature");
            if (opts.Count == 0) return;
            string k = _r.Pick(opts);
            bool fraud = !featured && _r.Next() < Num("compFraud", 0.3);
            if (fraud) ApplyFraud(c, k);
        }

        /// <summary>Заданный клиент недели 1 или сюжетный: из узла data/game.json.</summary>
        public Client Scripted(JNode o)
        {
            if (o["vip"].Exists) { var v = Vip(_c.G["vip"][o["vip"].Int]); if (o["temper"].Str != null) v.Temper = o["temper"].Str; return v; }
            string who = o["who"].Str;
            var h = _c.G["hero"];
            string name = o["name"].Str, face = o["face"].Str, g = o["g"].Str;
            if (who == "palych") { name = h["bossName"].Str; face = "palych"; g = "m"; }
            if (who == "ilya") { name = h["ilyaName"].Str; face = "ilya"; g = "m"; }
            var sp = new Spec
            {
                Svc = o["svc"].Str, Fraud = o["trick"].Str, Name = name, Pass = o["pass"].Str ?? (who == "ilya" ? _c.G["hero"]["ilyaFull"].Str : who == "palych" ? _c.G["hero"]["bossName"].Str : null), Gender = g, Face = face,
                Hello = o["hello"].Str, Ask = o["ask"].Str, Q2 = o["q2"].Str, Lesson = o["lesson"].Str, Color = o["color"].Str, Cur = o["cur"].Str, Amount = o["amount"].Int,
                Hints = o["hints"].Exists ? o["hints"].Strings() : null,
            };
            if (o["corrupt"].Raw is bool b) sp.Corrupt = b;
            var c = Make(sp);
            c.Temper = o["temper"].Str;
            if (o["out"].Exists) c.Out = o["out"];
            if (c.Lesson != null) c.AnyColor = true;
            OwnLines(c, o["say"]);
            return c;
        }

        /// <summary>VIP недели 4: паспорт и папка из 2–3 операций, подвох — в одной из них.</summary>
        public Client Vip(JNode o)
        {
            string g = o["g"].Str ?? "m";
            var vip = new Client { Id = "vip" + _r.Int(int.MaxValue), Name = o["name"].Str, Gender = g, Face = o["face"].Str, Vip = true, Chair = o["chair"].Bool, Honest = o["honest"].Bool, Temper = "normal", Patience0 = _c.N["patience"]["vip"].Int, Authored = true };
            var ops = o["ops"].Strings();
            int trickOp = o["trickOp"].Int;
            Doc pass = null;
            for (int i = 0; i < ops.Count; i++)
            {
                string fraud = !vip.Honest && i == trickOp ? o["trick"].Str : null;
                var sub = Make(new Spec { Svc = ops[i], Fraud = fraud, Name = vip.Chair ? _c.G["camp"]["chairPassport"].Str : vip.Name, Gender = g, Face = vip.Face, Hello = "", Corrupt = false, Amount = o["amounts"][i].Int });
                // Честный кошелёк VIP всегда похож на адрес из чёрного списка (vipClient)
                if (ops[i] == "crypto" && fraud == null && Rules.Blacklist.Count > 0)
                {
                    var wd = sub.Doc(DocKind.Wallet);
                    wd["address"] = Lookalike(_r.Pick(Rules.Blacklist));
                    sub.Expected["address"] = wd["address"];
                }
                if (pass == null) pass = sub.Passport;
                else
                {
                    // Один паспорт на весь визит: подменяем паспорт операции общим (подвохи паспорта в VIP не используются).
                    int idx = sub.Docs.IndexOf(sub.Passport);
                    sub.Docs[idx] = pass;
                    foreach (var d in sub.Docs) if (d != pass && d.F("sig") != null && fraud != "signature") d.Sig = pass.Sig;
                    if (sub.Expected.ContainsKey("passport")) sub.Expected["passport"] = pass["number"];
                }
                vip.Ops.Add(new VipOp { Service = ops[i], Sub = sub });
            }
            if (!vip.Honest) vip.Fraud = o["trick"].Str;
            vip.Lines["hello"] = o["hello"].Str;
            var cg = _c.G["camp"];
            vip.Lines["ask"] = vip.Honest ? cg["vipAsk"].Str : cg["vipAskFraud"].Str;
            if (!vip.Honest) vip.Lines["q2"] = cg["vipQ2"].Str;
            OwnLines(vip, o["say"]);
            vip.Corrupt = false;
            vip.OpIndex = 0;
            LoadVipOp(vip);
            return vip;
        }

        /// <summary>Документы и ожидаемые поля текущей операции VIP переносятся в самого клиента.</summary>
        public static void LoadVipOp(Client vip)
        {
            var sub = vip.Ops[vip.OpIndex].Sub;
            vip.Service = sub.Service;
            vip.Docs.Clear(); vip.Docs.AddRange(sub.Docs);
            vip.Bills.Clear();
            foreach (var b in sub.Bills) vip.Bills.Add(new Bill { Denom = b.Denom, Currency = b.Currency, Fake = b.Fake, Scanned = true });
            vip.Stacks.Clear();
            vip.Expected.Clear(); foreach (var kv in sub.Expected) vip.Expected[kv.Key] = kv.Value;
            vip.Country = sub.Country; vip.Amount = sub.Amount; vip.Currency = sub.Currency; vip.Payout = sub.Payout; vip.CardColor = sub.CardColor;
        }

        /// <summary>Особые клиенты недель 2–4 (SPECIAL в прототипе): тексты — data/story.json camp.specials.</summary>
        public Client Special(string k)
        {
            var L = _c.S["camp"]["specials"][k];
            string Line(string key, Client c) => L[key].Str == null ? null : Txt.HeroGender(Txt.Genderize(Txt.Fill(L[key].Str, "first", _s.Hero.First, "color", c?.CardColor != null ? Txt.Fill(_c.G["lines"]["color"].Str, "color", c.CardColor) : ""), _s.Hero.Gender), _s.Hero.Gender);
            void Own(Client c) => Lines(c, ReplyKeys);
            void Lines(Client c, params string[] keys) { foreach (var key in keys) { var v = Line(key, c); if (v != null) c.Lines[key == "shadow" ? "q2" : key] = v; } }
            switch (k)
            {
                case "mom":
                case "friendDebt":
                {
                    var c = new Client { Id = "sp_" + k + _r.Int(1000000), Name = L["name"].Str, Gender = k == "mom" ? "f" : "m", Face = k == "mom" ? "npc_mom" : "npc_friend", Service = "card", Honest = true, Authored = true };
                    Lines(c, "hello", "ask");
                    c.Choices = L["choices"].Items.Select(x => new UniqueChoice { Label = x["label"].Str, Reply = x["reply"].Str, Rep = x["rep"].Int, Money = x["money"].Int }).ToList();
                    return c;
                }
                case "classmate":
                case "beard":
                {
                    var c = Make(new Spec { Svc = "transfer", Fraud = "limit", Name = L["name"].Str, Gender = "m", Face = k == "classmate" ? "npc_classmate" : "rumor_beard", Hello = "" });
                    c.Amount = int.Parse(L["amount"].Str);
                    c.Doc(DocKind.Form)["amount"] = Txt.Money(c.Amount);
                    c.Expected["amount"] = Txt.Money(c.Amount);
                    c.Tag = k; c.FakeOffer = k == "classmate"; c.Authored = true;
                    Lines(c, "hello", "ask", "shadow"); Own(c);
                    return c;
                }
                case "courseAuthor":
                {
                    var c = Make(new Spec { Svc = "transfer", Fraud = "photo", Name = L["name"].Str, Gender = "m", Hello = "" });
                    c.Authored = true; Lines(c, "hello", "ask"); Own(c);
                    return c;
                }
                case "atmGuy":
                {
                    var c = Make(new Spec { Svc = "card" });
                    c.Lines["hello"] = Line("hello", c); Own(c);
                    return c;
                }
                case "bumHint": return Make(new Spec { Svc = "card", Fraud = "photo" });
                case "granny":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "f", Face = "granny", Hello = "" });
                    c.Lines["hello"] = Line("hello", c); Own(c); c.Authored = true; c.Patience0 = _c.N["patience"]["short"].Int; c.ShortPatience = true;
                    return c;
                }
                case "yhat":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "f", Face = "rumor_yhat", Hello = "" });
                    c.Honest = false; c.Fraud = "other"; c.Tag = k; c.Authored = true;
                    Lines(c, "hello", "ask"); Own(c);
                    return c;
                }
                case "bcap":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "m", Face = "rumor_bcap", Hello = "" });
                    var f = c.Doc(DocKind.Form);
                    if (f != null) f.Sig = (c.Passport.Sig + 1 + _r.Int(Signatures - 1)) % Signatures;
                    c.Honest = true; c.Tag = k; c.Authored = true;
                    Lines(c, "hello", "ask"); Own(c);
                    return c;
                }
            }
            return null;
        }

        public Client Grey() => new Client { Id = "grey", Name = _c.S["camp"]["morning"]["watcher"].Str, Face = "grey", Grey = true, Visit = true, Gender = "m", Patience = 100, Service = "card" };
    }
}
