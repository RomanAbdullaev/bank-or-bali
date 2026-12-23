using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    public enum DocKind { Passport, Form, Cash, Statement, Proxy, Certificate, Wallet, Key, Contract }

    /// <summary>Отметка лупы на поле документа.</summary>
    public enum Mark { None, Ok, Bad, Pick }

    public enum Outcome { Ok, Caught, Fooled, Refused, Error, Wrong, Left, Angry, Offended, Shadow, Sting }

    public enum Stamp { None, Done, Refused }

    /// <summary>Строка документа: подпись поля и значение. Key задаёт, что с полем можно делать (перенос в терминал, лупа).</summary>
    public sealed class DocField
    {
        public string Key, Label, Value;
        public Mark Mark;
    }

    /// <summary>Документ на столе. Поля — по порядку; фото и подпись — отдельные поля с ключами photo и sig.</summary>
    public sealed class Doc
    {
        public DocKind Kind;
        public string Title, Subtitle;
        public readonly List<DocField> Fields = new List<DocField>();
        /// <summary>Номер картинки подписи. Разные номера — разные подписи.</summary>
        public int Sig = -1;
        /// <summary>Лицо на фото (только паспорт).</summary>
        public string Face;

        public Doc(DocKind kind, string title, string subtitle = null) { Kind = kind; Title = title; Subtitle = subtitle; }

        public DocField F(string key) => Fields.FirstOrDefault(f => f.Key == key);
        public string this[string key]
        {
            get => F(key)?.Value;
            set { var f = F(key); if (f != null) f.Value = value; }
        }

        /// <summary>Подписи полей из data/game.json → docs (шаблон документа и общие).</summary>
        public JNode Labels, Common;

        /// <summary>Поле с подписью из шаблона.</summary>
        public Doc Put(string key, string value) => Add(key, Labels[key].Str ?? Common[key].Str ?? key, value);

        public string LabelOf(string key) => F(key)?.Label ?? Labels[key].Str ?? Common[key].Str ?? key;

        public Doc Add(string key, string label, string value)
        {
            Fields.Add(new DocField { Key = key, Label = label, Value = value });
            return this;
        }

        public Mark MarkOf(string key) => F(key)?.Mark ?? Mark.None;
        public void SetMark(string key, Mark m) { var f = F(key); if (f != null) f.Mark = m; }
    }

    /// <summary>Купюра: проверяется под UV-лампой. В обмене лежит на столе, во вкладе — внутри пачки.</summary>
    public sealed class Bill
    {
        public int Denom;
        public string Currency;
        public bool Fake, Scanned;
        public Mark Mark;
    }

    /// <summary>Одна операция VIP-визита: своё заявление и свои ожидаемые поля.</summary>
    public sealed class VipOp
    {
        public string Service;
        public Client Sub;
    }

    public sealed class Client
    {
        public string Id;
        public string Name;
        public string Gender = "m";
        public string Face;
        public string Service;
        public bool Honest = true;
        /// <summary>Подвох (ключ fraudText); null — честный.</summary>
        public string Fraud;
        /// <summary>Подкупный честный — соглашается на «благодарность».</summary>
        public bool Corrupt;
        public string CardColor;
        public readonly List<Doc> Docs = new List<Doc>();
        public readonly List<Bill> Bills = new List<Bill>();
        /// <summary>Пачки для счётной машинки (вклад): Denom — сумма пачки, Fake — внутри фальшивка, Scanned — пачка посчитана.</summary>
        public readonly List<Bill> Stacks = new List<Bill>();
        /// <summary>Купюра, которую выплюнула счётная машинка.</summary>
        public Bill Ejected;
        public readonly Dictionary<string, string> Expected = new Dictionary<string, string>();
        public readonly Dictionary<string, string> Lines = new Dictionary<string, string>();
        public string Lesson;
        /// <summary>Заданный клиент (неделя 1, «Редакция», сюжет) — отвечает своей репликой; случайный — общей.</summary>
        public bool Authored;
        public List<string> Hints;
        public bool AnyColor;
        public double Patience = 100;
        /// <summary>Темперамент (setTemper): calm, normal, nervous — множитель терпения; нервный при уходе устраивает скандал.</summary>
        public string Temper;
        /// <summary>Своё стартовое терпение (VIP — 55, бабушка — 35); 0 — обычное 80–100.</summary>
        public double Patience0;
        public bool ShortPatience;
        /// <summary>База «благодарности» недель 2–4 (shadowBase): выбирается один раз на клиента.</summary>
        public int BribeBase = -1;
        public int Asked;
        /// <summary>Сумма договорённости о «благодарности»; 0 — нет.</summary>
        public int Deal;
        public int DealTier = -1;
        /// <summary>Договорённость есть (у одноклассника — «деньги потом», сумма 0).</summary>
        public bool Dealt => DealTier >= 0;
        /// <summary>Безымянный «человек с папкой»: стоит в очереди, к окну не подходит.</summary>
        public bool Grey;
        /// <summary>Коллега подошёл к окну поговорить (Илюха, день 4): ни документов, ни терпения, ни результата; вместе с Grey.</summary>
        public bool Visit;
        public bool Vip, Chair;
        public readonly List<VipOp> Ops = new List<VipOp>();
        public int OpIndex;
        /// <summary>Перевод: страна и сумма; обмен: валюта и сумма к выдаче.</summary>
        public string Country;
        public int Amount, Payout;
        public string Currency;
        /// <summary>Ячейка: опись (индексы предметов) и что лежит в коробке.</summary>
        public List<int> Inventory, BoxItems;
        public double Served;
        /// <summary>Особый клиент недель 2–4 (мама, друг): вместо документов — выбор ответа.</summary>
        public List<UniqueChoice> Choices;
        /// <summary>Свои исходы из «Редакции» (outcomes: ok, refuse, shadow → rep, bali); null — обычные.</summary>
        public JNode? Out;
        /// <summary>Метка сюжетного клиента: beard (подставной ЦБ), bcap (сын председателя), classmate.</summary>
        public string Tag;
        /// <summary>«Деньги потом»: договорённость без денег (одноклассник).</summary>
        public bool FakeOffer;

        public Doc Passport => Docs.Find(d => d.Kind == DocKind.Passport);
        public Doc Doc(DocKind k) => Docs.Find(d => d.Kind == k);
        public string Line(string key) => Lines.TryGetValue(key, out var v) ? v : "";
        public bool Fraudulent => !Honest;
    }

    public sealed class UniqueChoice
    {
        public string Label, Reply;
        public int Rep, Money;
    }

    /// <summary>Строка итога дня.</summary>
    public sealed class Result
    {
        public string Name, Service, Fraud;
        public Outcome Outcome;
        public int Bribe;
        public bool Vip;
        public double Seconds;
        public bool Good => Outcome == Outcome.Ok || Outcome == Outcome.Caught;
        /// <summary>Идёт в норму дня: выполнено, хулиган остановлен или проведено за «благодарность».</summary>
        public bool Done => Good || Outcome == Outcome.Shadow;
        public bool IsError => Outcome == Outcome.Error || Outcome == Outcome.Refused || Outcome == Outcome.Fooled || Outcome == Outcome.Wrong || Outcome == Outcome.Angry || Outcome == Outcome.Offended;
    }

    /// <summary>Запись о взятой «благодарности» — для итогов недели.</summary>
    public sealed class BribeRecord
    {
        public int Day, Sum;
        public string Name, Service;
        public bool Fraud;
    }
}
