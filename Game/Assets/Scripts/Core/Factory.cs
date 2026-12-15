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
            r.Stop.AddRange(stopable.Take(1 + _r.Int(3)));
            var limits = n["limits"].Items.Select(x => x.Int).ToList();
            r.Limit = day <= 5 ? 10000 : _r.Pick(limits);
            if (day > 5 && _r.Chance(0.4)) r.BannedColor = _r.Pick(_c.G["cardColors"].Strings());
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

        /// <summary>Честный адрес, похожий на адрес из списка: те же края, другая середина.</summary>
        private string Lookalike(string bad)
        {
            var p = bad.Split(' ');
            string mid;
            mid = Group();
            if (mid == p[1]) mid = new string(mid.Select(ch => Hex[(Hex.IndexOf(ch) + 1) % Hex.Length]).ToArray());
            return p[0] + " " + mid + " " + p[2];
        }

        // ---------- Общие куски ----------
        private string RandomFace(string g, string not = null)
        {
            var all = Enumerable.Range(0, Faces).Select(i => g + i.ToString("00")).Where(x => x != not).ToList();
            return _r.Pick(all);
        }

        private string RandomName(string g)
        {
            var all = _c.G["names"].Strings();
            var pool = g == null ? all : all.Where(x => GuessGender(x) == g).ToList();
            string n = _r.Pick(pool);
            for (int k = 0; k < 20 && _namesToday.Contains(n); k++) n = _r.Pick(pool);
            _namesToday.Add(n);
            return n;
        }

        private string OtherName(string g, string not)
        {
            var pool = _c.G["names"].Strings().Where(x => x != not).ToList();
            return _r.Pick(pool);
        }

        private string PassNo() => $"{10 + _r.Int(89)} {10 + _r.Int(89)} {100000 + _r.Int(899999)}";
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
            var d = new Doc(DocKind.Passport, "ПАСПОРТ") { Face = c.Face, Sig = sig };
            d.Add("name", "ФИО", passName)
             .Add("number", "Номер", PassNo())
             .Add("birth", "Рождён", Txt.Date(new DateTime(1950 + _r.Int(55), 1 + _r.Int(12), 1 + _r.Int(28))))
             .Add("expires", "Годен до", DateStr(60 + _r.Int(3000)))
             .Add("photo", "Фото", "")
             .Add("sig", "Подпись", "");
            return d;
        }

        private Doc Signed(Doc d, Doc passport)
        {
            d.Sig = passport.Sig;
            d.Add("sig", "Подпись", "");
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
        }

        public Client Make(Spec sp)
        {
            var c = new Client { Id = "c" + _r.Int(int.MaxValue), Service = sp.Svc, Lesson = sp.Lesson, Hints = sp.Hints };
            c.Gender = sp.Gender ?? (sp.Name != null ? GuessGender(sp.Pass ?? sp.Name) : (_r.Chance(0.5) ? "m" : "f"));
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
                    var colors = _c.G["cardColors"].Strings().Where(x => x != Rules.BannedColor).ToList();
                    c.CardColor = sp.Color ?? _r.Pick(colors);
                    var f = new Doc(DocKind.Form, "ЗАЯВЛЕНИЕ", "на открытие карты").Add("name", "ФИО", passName);
                    f.Add("color", "Цвет карты", c.CardColor);
                    c.Docs.Add(Signed(f, pass));
                    break;
                }
                case "exchange":
                {
                    c.Currency = sp.Cur ?? _r.Pick(_c.G["currencies"].Strings());
                    c.Amount = sp.Amount > 0 ? sp.Amount : Round(100 + _r.Int(week == 1 ? 400 : 900), 50);
                    var cash = new Doc(DocKind.Cash, "КУПЮРЫ", "бланк обмена").Add("currency", "Валюта", c.Currency).Add("amount", "Сумма", Txt.Money(c.Amount));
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
                    var country = sp.Hints == null && fictOk.Count > 0 && _r.Chance(0.15) ? _r.Pick(fictOk) : _r.Pick(real);
                    c.Country = country.Id;
                    c.Amount = Round(1000 + _r.Int(Math.Max(1, Rules.Limit - 1000)), 500);
                    var f = new Doc(DocKind.Form, "ЗАЯВЛЕНИЕ", "на перевод за рубеж").Add("name", "ФИО", passName).Add("amount", "Сумма", Txt.Money(c.Amount)).Add("country", "Страна", country.Name);
                    c.Docs.Add(Signed(f, pass));
                    c.Expected["amount"] = f["amount"];
                    c.Expected["country"] = country.Name;
                    break;
                }
                case "close":
                {
                    var st = new Doc(DocKind.Statement, "ЗАЯВЛЕНИЕ", "на закрытие счёта").Add("name", "Владелец", passName).Add("account", "Счёт", Account()).Add("balance", "Остаток", Txt.Money(_r.Int(50) * 1000 + _r.Int(10) * 100));
                    c.Docs.Add(Signed(st, pass));
                    c.Expected["account"] = st["account"];
                    if (Rules.Day > 5 && sp.Fraud == null && _r.Chance(0.25)) AddProxy(c, st, false);
                    c.Expected["name"] = st["name"];
                    break;
                }
                case "deposit":
                {
                    c.Amount = sp.Amount > 0 ? sp.Amount : Round(5000 + _r.Int(26000), 1000);
                    if (sp.Fraud == "nocert" || sp.Fraud == "certname") c.Amount = Math.Max(c.Amount, Rules.CertSum + 1000 + _r.Int(10) * 1000);
                    var f = new Doc(DocKind.Form, "ЗАЯВЛЕНИЕ", "на открытие вклада").Add("name", "ФИО", passName).Add("amount", "Сумма", Txt.Money(c.Amount)).Add("term", "Срок", (3 + _r.Int(4) * 3) + " мес.");
                    c.Docs.Add(Signed(f, pass));
                    if (c.Amount > Rules.CertSum && sp.Fraud != "nocert")
                        c.Docs.Add(new Doc(DocKind.Certificate, "СПРАВКА", "о происхождении денег").Add("name", "Кому", sp.Fraud == "certname" ? OtherName(c.Gender, passName) : passName).Add("src", "Источник", _r.Pick(_c.G["camp"]["source"].Strings())));
                    int stacks = 3 + _r.Int(3), rest = c.Amount;
                    for (int i = 0; i < stacks; i++)
                    {
                        int part = i == stacks - 1 ? rest : Round(rest / (stacks - i), 1000);
                        rest -= part;
                        c.Stacks.Add(new Bill { Denom = part });
                    }
                    c.Expected["amount"] = f["amount"];
                    break;
                }
                case "crypto":
                {
                    string addr = _r.Chance(0.5) ? Lookalike(_r.Pick(Rules.Blacklist)) : Address();
                    c.Amount = Round(2000 + _r.Int(20000), 500);
                    var w = new Doc(DocKind.Wallet, "КОШЕЛЁК", "адрес для зачисления").Add("address", "Адрес", addr).Add("amount", "Сумма", Txt.Money(c.Amount));
                    c.Docs.Add(w);
                    c.Expected["address"] = addr;
                    break;
                }
                case "safe":
                {
                    int box = 100 + _r.Int(899);
                    c.Docs.Add(new Doc(DocKind.Key, "КЛЮЧ", "от ячейки").Add("box", "№", box.ToString()));
                    c.Docs.Add(new Doc(DocKind.Contract, "ДОГОВОР", "аренды ячейки").Add("name", "Арендатор", passName).Add("box", "Ячейка №", box.ToString()).Add("expires", "Действует до", DateStr(30 + _r.Int(700))));
                    c.Expected["box"] = box.ToString();
                    var all = Enumerable.Range(0, _c.G["safeItems"].Count).ToList();
                    _r.Shuffle(all);
                    c.Inventory = all.Take(4).ToList();
                    c.BoxItems = all.Take(12).ToList();
                    _r.Shuffle(c.BoxItems);
                    break;
                }
            }

            if (sp.Fraud != null) ApplyFraud(c, sp.Fraud);

            // Реплики — как genericClient / w1c в прототипе
            var L = _c.G["lines"];
            string colorLine = c.CardColor != null ? Txt.Fill(L["color"].Str, "color", c.CardColor) : "";
            string hello;
            if (sp.Hello != null) hello = sp.Hello + (sp.Svc == "card" && sp.Lesson == null ? " " + colorLine : "");
            else hello = Txt.Fill(_r.Pick(L["hello"][sp.Svc].Strings()), "color", colorLine, "amount", c.Amount.ToString(), "cur", c.Currency ?? "", "country", c.Country != null ? _c.Country(c.Country).Name : "");
            c.Lines["hello"] = Txt.HeroGender(hello, _s.Hero.Gender);
            c.Authored = sp.Hello != null;
            c.Lines["ask"] = sp.Ask ?? (c.Authored ? _r.Pick(_c.G["smooth"].Strings()) : _r.Pick(L["ask"].Strings()));
            c.Corrupt = sp.Corrupt ?? (c.Honest && _r.Chance(_c.N["corruptShare"].Raw is double d ? d : 0.3));
            if (sp.Q2 != null) c.Lines["q2"] = sp.Q2;
            c.Lines["ok"] = _r.Pick(L["ok"].Strings());
            c.Lines["no"] = _r.Pick(L["no"].Strings());
            c.Lines["err"] = _r.Pick(L["err"].Strings());
            foreach (var k in c.Lines.Keys.ToList()) c.Lines[k] = Txt.Genderize(c.Lines[k], c.Gender);
            return c;
        }

        private void AddProxy(Client c, Doc st, bool expired)
        {
            var pass = c.Passport;
            string owner = OtherName(_r.Chance(0.5) ? "m" : "f", pass["name"]);
            st["name"] = owner;
            c.Docs.Add(new Doc(DocKind.Proxy, "ДОВЕРЕННОСТЬ", "на закрытие счёта").Add("from", "Доверитель", owner).Add("name", "Представитель", pass["name"]).Add("expires", "Действует до", expired ? DateStr(-(5 + _r.Int(200))) : DateStr(20 + _r.Int(300))));
        }

        private void ApplyFraud(Client c, string t)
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
                    if (f != null) { f["name"] = OtherName(c.Gender, pass["name"]); if (c.Service == "close") c.Expected["name"] = f["name"]; }
                    break;
                }
                case "stoplist":
                {
                    var country = _c.Country(_r.Pick(Rules.Stop));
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
                    AddProxy(c, st, true);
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
                    if (f.F("color") == null) f.Add("color", "Цвет карты", c.CardColor); else f["color"] = c.CardColor;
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
                Client c = useChars && _r.Chance(0.35) ? FromCharacter(svc, trick) : null;
                list.Add(c ?? Make(new Spec { Svc = svc, Fraud = trick }));
            }
            _r.Shuffle(list);
            return list;
        }

        private static readonly Dictionary<string, string> CharTrick = new Dictionary<string, string>
        {
            { "просроченный паспорт", "expired" }, { "чужой паспорт", "photo" }, { "превышен лимит", "limit" }, { "стоп-лист", "stoplist" },
            { "фальшивые купюры", "fake" }, { "просроченная доверенность", "poa" },
        };

        private static readonly Dictionary<string, string> CharSvc = new Dictionary<string, string>
        {
            { "Открыть карту", "card" }, { "Обмен валюты", "exchange" }, { "Перевод за рубеж", "transfer" }, { "Закрыть счёт", "close" },
        };

        /// <summary>Авторский клиент из data/characters.json (обычный или пасхалка), подходящий по услуге и честности; не повторяется.</summary>
        private Client FromCharacter(string svc, string trick)
        {
            if (!_c.C.Exists) return null;
            var cands = _c.C["chars"].Items.Where(x =>
            {
                var kind = x["kind"].Str;
                if (kind != "Обычный" && kind != "Пасхалка") return false;
                if (x["enabled"].Raw is bool b && !b) return false;
                if (!CharSvc.TryGetValue(x["service"].Str ?? "", out var s) || s != svc) return false;
                if (_s.UsedChars.Contains(x["id"].Str)) return false;
                bool fraud = x["honesty"].Str == "Хулиган";
                if (fraud != (trick != null)) return false;
                if (fraud) { if (!CharTrick.TryGetValue(x["trick"].Str ?? "", out var t) || !TrickPool(Rules.Day, svc).Contains(t)) return false; }
                return true;
            }).ToList();
            if (cands.Count == 0) return null;
            var ch = _r.Pick(cands);
            _s.UsedChars.Add(ch["id"].Str);
            string fr = ch["honesty"].Str == "Хулиган" ? CharTrick[ch["trick"].Str] : null;
            var colors = _c.G["cardColors"].Strings();
            string color = colors.Contains(ch["cardColor"].Str ?? "") && ch["cardColor"].Str != Rules.BannedColor ? ch["cardColor"].Str : null;
            string cur = _c.G["currencies"].Strings().Contains(ch["currency"].Str ?? "") ? ch["currency"].Str : null;
            var c = Make(new Spec
            {
                Svc = svc, Fraud = fr, Name = ch["name"].Str, Face = "c_" + ch["id"].Str, Hello = "«" + ch["hello"].Str + "»", Color = color, Cur = svc == "exchange" ? cur : null,
                Ask = string.IsNullOrEmpty(ch["ask"].Str) ? null : "«" + ch["ask"].Str + "»",
                Q2 = fr != null && !string.IsNullOrEmpty(ch["bribeLine"].Str) ? "«" + ch["bribeLine"].Str + "»" : null,
            });
            if (!string.IsNullOrEmpty(ch["ok"].Str)) c.Lines["ok"] = "«" + ch["ok"].Str + "»";
            if (!string.IsNullOrEmpty(ch["no"].Str)) c.Lines["no"] = "«" + ch["no"].Str + "»";
            return c;
        }

        /// <summary>Заданный клиент недели 1 или сюжетный: из узла data/game.json.</summary>
        public Client Scripted(JNode o)
        {
            string who = o["who"].Str;
            var h = _c.G["hero"];
            string name = o["name"].Str, face = o["face"].Str, g = o["g"].Str;
            if (who == "palych") { name = h["bossName"].Str; face = "palych"; g = "m"; }
            if (who == "ilya") { name = h["ilyaName"].Str; face = "ilya"; g = "m"; }
            var sp = new Spec
            {
                Svc = o["svc"].Str, Fraud = o["trick"].Str, Name = name, Pass = o["pass"].Str ?? (who == "ilya" ? "Илья Соседов" : who == "palych" ? "Аркадий Палыч" : null), Gender = g, Face = face,
                Hello = o["hello"].Str, Ask = o["ask"].Str, Q2 = o["q2"].Str, Lesson = o["lesson"].Str, Color = o["color"].Str, Cur = o["cur"].Str, Amount = o["amount"].Int,
                Hints = o["hints"].Exists ? o["hints"].Strings() : null,
            };
            if (o["corrupt"].Raw is bool b) sp.Corrupt = b;
            var c = Make(sp);
            if (c.Lesson != null) c.AnyColor = true;
            return c;
        }

        /// <summary>VIP недели 4: паспорт и папка из 2–3 операций, подвох — в одной из них.</summary>
        public Client Vip(JNode o)
        {
            string g = o["g"].Str ?? "m";
            var vip = new Client { Id = "vip" + _r.Int(int.MaxValue), Name = o["name"].Str, Gender = g, Face = o["face"].Str, Vip = true, Chair = o["chair"].Bool, Honest = o["honest"].Bool };
            var ops = o["ops"].Strings();
            int trickOp = o["trickOp"].Int;
            Doc pass = null;
            for (int i = 0; i < ops.Count; i++)
            {
                string fraud = !vip.Honest && i == trickOp ? o["trick"].Str : null;
                var sub = Make(new Spec { Svc = ops[i], Fraud = fraud, Name = vip.Chair ? _c.G["camp"]["chairPassport"].Str : vip.Name, Gender = g, Face = vip.Face, Hello = "", Corrupt = false, Amount = o["amounts"][i].Int });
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
            vip.Lines["ok"] = cg["vipOk"].Str;
            vip.Lines["no"] = cg["vipNo"].Str;
            vip.Lines["err"] = cg["vipErr"].Str;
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
                    var c = Make(new Spec { Svc = "transfer", Fraud = "limit", Name = L["name"].Str, Gender = "m", Face = k == "classmate" ? "npc_classmate" : null, Hello = "" });
                    c.Amount = int.Parse(L["amount"].Str);
                    c.Doc(DocKind.Form)["amount"] = Txt.Money(c.Amount);
                    c.Expected["amount"] = Txt.Money(c.Amount);
                    c.Tag = k; c.FakeOffer = k == "classmate"; c.Authored = true;
                    Lines(c, "hello", "ask", "shadow", "ok", "no", "err");
                    return c;
                }
                case "courseAuthor":
                {
                    var c = Make(new Spec { Svc = "transfer", Fraud = "photo", Name = L["name"].Str, Gender = "m", Hello = "" });
                    c.Authored = true; Lines(c, "hello", "ask");
                    return c;
                }
                case "atmGuy":
                {
                    var c = Make(new Spec { Svc = "card" });
                    c.Lines["hello"] = Line("hello", c);
                    return c;
                }
                case "bumHint": return Make(new Spec { Svc = "card", Fraud = "photo" });
                case "granny":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "f", Face = "granny", Hello = "" });
                    c.Lines["hello"] = Line("hello", c); c.Authored = true; c.Patience = 35;
                    return c;
                }
                case "yhat":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "f", Face = "c_granny", Hello = "" });
                    c.Honest = false; c.Fraud = "other"; c.Tag = k; c.Authored = true;
                    Lines(c, "hello", "ask");
                    return c;
                }
                case "bcap":
                {
                    var c = Make(new Spec { Svc = "card", Name = L["name"].Str, Gender = "m", Hello = "" });
                    var f = c.Doc(DocKind.Form);
                    if (f != null) f.Sig = (c.Passport.Sig + 1 + _r.Int(Signatures - 1)) % Signatures;
                    c.Honest = true; c.Tag = k; c.Authored = true;
                    Lines(c, "hello", "ask", "no");
                    return c;
                }
            }
            return null;
        }

        public Client Grey() => new Client { Id = "grey", Name = "Человек в сером", Face = "grey", Grey = true, Gender = "m", Patience = 100, Service = "card" };
    }
}
