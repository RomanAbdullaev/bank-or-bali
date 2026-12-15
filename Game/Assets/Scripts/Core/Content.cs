using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>Тексты и числа игры: data/game.json (стойка), data/story.json (сюжет), data/characters.json (клиенты).</summary>
    public sealed class Content
    {
        public readonly JNode G, S, C;

        public Content(string game, string story, string characters)
        {
            G = JNode.Parse(game);
            S = JNode.Parse(story);
            C = characters != null ? JNode.Parse(characters) : default;
        }

        public JNode N => G["numbers"];
        public string Ui(string key) => G["ui"][key].Str ?? key;
        public string Msg(string key) => G["msg"][key].Str ?? key;
        public string Svc(string s) => G["services"][s]["name"].Str ?? s;
        public string Tab(string s) => G["services"][s]["tab"].Str ?? s;
        public List<string> Fields(string s) => G["services"][s]["fields"].Strings();
        public string FieldLabel(string f) => G["fieldLabels"][f].Str ?? f;
        public string FraudText(string f) => G["fraudText"][f ?? "other"].Str ?? f;
        public string ReasonText(string r) => G["reasonText"][r ?? "other"].Str ?? r;
        public string ResultText(Outcome o) => G["results"][o.ToString().ToLowerInvariant()].Str ?? o.ToString();
        public List<string> ServiceOrder => G["serviceOrder"].Strings();
        public int Days => G["calendar"]["days"].Int;

        public DateTime DateOfDay(int day)
        {
            var c = G["calendar"];
            var d0 = new DateTime(c["year"].Int, c["month"].Int, c["day0"].Int);
            int week = (day - 1) / 5, wd = (day - 1) % 5;
            return d0.AddDays(week * 7 + wd);
        }

        public string Weekday(int day) => G["weekdays"][(day - 1) % 5].Str;

        public List<string> Unlocked(int day) => ServiceOrder.Where(s => G["services"][s]["day"].Int <= day).ToList();

        public List<Country> Countries => G["countries"].Items.Select(x => new Country { Id = x["id"].Str, Name = x["name"].Str, Capital = x["capital"].Str, StopCapable = x["stop"].Bool }).ToList();
        public Country Country(string id) => Countries.FirstOrDefault(c => c.Id == id);
        public Country CountryByName(string name) => Countries.FirstOrDefault(c => c.Name == name);
    }

    public sealed class Country
    {
        public string Id, Name, Capital;
        public bool StopCapable;
    }

    public static class Txt
    {
        /// <summary>Сравнение значений полей: без регистра, ё = е, без пробелов и знаков.</summary>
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

        /// <summary>«просил(а)» → «просила» для женщин; «один(одна)» → «одна».</summary>
        public static string Genderize(string text, string gender)
        {
            if (string.IsNullOrEmpty(text)) return text ?? "";
            text = System.Text.RegularExpressions.Regex.Replace(text, @"([А-Яа-яЁё]+)\(([А-Яа-яЁё]+)\)", m =>
            {
                string a = m.Groups[1].Value, b = m.Groups[2].Value;
                if (b == "а" || b == "ая") return gender == "f" ? (b == "ая" ? a.Substring(0, Math.Max(0, a.Length - 2)) + "ая" : a + "а") : a;
                return gender == "f" ? b : a;
            });
            return text;
        }

        /// <summary>«[для героя|для героини]» — по полу героя (реплики клиента о герое).</summary>
        public static string HeroGender(string text, string gender)
        {
            if (string.IsNullOrEmpty(text)) return text ?? "";
            return System.Text.RegularExpressions.Regex.Replace(text, @"\[([^|\]]*)\|([^\]]*)\]", m => gender == "f" ? m.Groups[2].Value : m.Groups[1].Value);
        }

        public static string Fill(string t, params object[] kv)
        {
            t = t ?? "";
            for (int i = 0; i + 1 < kv.Length; i += 2) t = t.Replace("{" + kv[i] + "}", Convert.ToString(kv[i + 1], System.Globalization.CultureInfo.InvariantCulture));
            return t;
        }

        public static string Date(DateTime d) => d.ToString("dd.MM.yyyy", System.Globalization.CultureInfo.InvariantCulture);

        public static bool TryDate(string s, out DateTime d) =>
            DateTime.TryParseExact(s ?? "", "dd.MM.yyyy", System.Globalization.CultureInfo.InvariantCulture, System.Globalization.DateTimeStyles.None, out d);

        /// <summary>12 500 — группы разрядов через пробел.</summary>
        public static string Money(int n)
        {
            string s = Math.Abs(n).ToString(System.Globalization.CultureInfo.InvariantCulture);
            var sb = new System.Text.StringBuilder();
            for (int i = 0; i < s.Length; i++)
            {
                if (i > 0 && (s.Length - i) % 3 == 0) sb.Append(' ');
                sb.Append(s[i]);
            }
            return (n < 0 ? "-" : "") + sb;
        }

        public static int ParseMoney(string s)
        {
            if (string.IsNullOrEmpty(s)) return 0;
            var digits = new string(s.Where(char.IsDigit).ToArray());
            return digits.Length == 0 ? 0 : int.Parse(digits.Length > 9 ? digits.Substring(0, 9) : digits);
        }
    }
}
