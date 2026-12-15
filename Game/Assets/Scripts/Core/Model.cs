using System;
using System.Collections.Generic;

namespace BankOrBali.Core
{
    public enum DocKind { Passport, Form }

    /// <summary>Отметка лупы на поле документа.</summary>
    public enum Mark { None, Ok, Bad, Pick }

    /// <summary>Исход обслуживания (docs/stoika.md, docs/week1.md «Итог дня»).</summary>
    public enum Outcome { Ok, Caught, Fooled, Refused, Error, Wrong, Left }

    public enum Stamp { None, Done, Refused }

    /// <summary>Документ на столе. Поля — строки по ключам (name, number, birth, sex, expires); фото и подпись — отдельно.</summary>
    public sealed class Doc
    {
        public readonly DocKind Kind;
        public readonly Dictionary<string, string> Fields = new Dictionary<string, string>();
        public readonly Dictionary<string, Mark> Marks = new Dictionary<string, Mark>();
        /// <summary>Номер картинки подписи (PNG в Art/Placeholder/Signatures). Разные номера — разные подписи.</summary>
        public int Sig = -1;
        /// <summary>Лицо на фото (только паспорт).</summary>
        public string Face;

        public Doc(DocKind kind) { Kind = kind; }

        public string this[string key]
        {
            get => Fields.TryGetValue(key, out var v) ? v : null;
            set => Fields[key] = value;
        }

        public Mark MarkOf(string key) => Marks.TryGetValue(key, out var m) ? m : Mark.None;
    }

    public sealed class Client
    {
        public string Id;
        public string Name;
        /// <summary>"m" или "f".</summary>
        public string Gender;
        public string Face;
        public string Service;
        public bool Honest = true;
        /// <summary>Подвох: signature, photo, expired, mismatch, other; null — честный.</summary>
        public string Fraud;
        public string CardColor;
        public readonly List<Doc> Docs = new List<Doc>();
        public readonly Dictionary<string, string> Expected = new Dictionary<string, string>();
        public readonly Dictionary<string, string> Lines = new Dictionary<string, string>();
        /// <summary>Урок наставника: card, refuse; null — обычный клиент.</summary>
        public string Lesson;
        public bool AnyColor;
        public double Patience = 100;

        public Doc Passport => Docs.Find(d => d.Kind == DocKind.Passport);
        public Doc Form => Docs.Find(d => d.Kind == DocKind.Form);
        public string Line(string key) => Lines.TryGetValue(key, out var v) ? v : "";
    }

    /// <summary>Строка итога дня.</summary>
    public sealed class Result
    {
        public string Name;
        public string Service;
        public Outcome Outcome;
        public string Fraud;
    }

    public static class Txt
    {
        /// <summary>Сравнение значений полей как в прототипе: без регистра, ё = е, без пробелов и знаков.</summary>
        public static string Norm(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            var sb = new System.Text.StringBuilder(s.Length);
            foreach (char ch in s.ToLowerInvariant())
            {
                if (char.IsWhiteSpace(ch) || "«»\"'.,-–—_/\\".IndexOf(ch) >= 0) continue;
                sb.Append(ch == 'ё' ? 'е' : ch);
            }
            return sb.ToString();
        }

        /// <summary>«просил(а)» → «просила» для женщин, «просил» для мужчин.</summary>
        public static string Genderize(string text, string gender)
        {
            if (string.IsNullOrEmpty(text)) return text ?? "";
            return System.Text.RegularExpressions.Regex.Replace(text, @"([А-Яа-яЁё]+)\(а\)", m => gender == "f" ? m.Groups[1].Value + "а" : m.Groups[1].Value);
        }

        public static string Fill(string template, string key, string value) => (template ?? "").Replace("{" + key + "}", value ?? "");

        public static string Date(DateTime d) => d.ToString("dd.MM.yyyy", System.Globalization.CultureInfo.InvariantCulture);

        public static bool TryDate(string s, out DateTime d) =>
            DateTime.TryParseExact(s ?? "", "dd.MM.yyyy", System.Globalization.CultureInfo.InvariantCulture, System.Globalization.DateTimeStyles.None, out d);
    }
}
