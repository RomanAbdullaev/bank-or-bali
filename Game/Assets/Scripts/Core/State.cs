using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;

namespace BankOrBali.Core
{
    public sealed class Hero
    {
        public string Gender = "m", First = "", Last = "", Face = "m00";
        public string Full => (First + " " + Last).Trim();
        public string Short => Last + " " + (First.Length > 0 ? First.Substring(0, 1) + "." : "");
    }

    /// <summary>
    /// Всё, что переживает день: деньги, скрытые шкалы, счётчики концовок, флаги событий.
    /// Сохраняется в начале каждого рабочего дня (docs/tech.md); день из зерна и номера строится заново.
    /// </summary>
    public sealed class State
    {
        public int Version = 1;
        public int Seed;
        public int Day = 1;
        public Hero Hero = new Hero();
        public int Money;
        public double Rep = 50, Exposure;
        public int Life, EveningsOut, Evenings;
        public string LastEvening = "";
        public int ReprimandsInRow, ReprimandsWeek;
        public int Checks, ChecksInRow, CleanMornings;
        public int BribesSinceCheck;
        public bool CheckedThisWeek, ForceCheck;
        public bool Coffee, Scanner, Ficus;
        public bool PortraitUp;
        public bool AgentDone;
        public int Seized;
        public HashSet<string> Flags = new HashSet<string>();
        public HashSet<string> Seen = new HashSet<string>();
        public HashSet<string> UsedChars = new HashSet<string>();
        public List<BribeRecord> Bribes = new List<BribeRecord>();
        public int WeekClients, WeekErrors, TotalClients, WeekGood, WeekTimed;
        public double WeekSeconds;
        public int WeekQuotaDays;

        public int Week => (Day - 1) / 5 + 1;
        public int WeekDay => (Day - 1) % 5 + 1;

        // ---------- Сериализация: плоский JSON без зависимостей ----------
        public string ToJson()
        {
            var sb = new StringBuilder("{");
            void P(string k, object v)
            {
                if (sb.Length > 1) sb.Append(',');
                sb.Append('"').Append(k).Append("\":");
                switch (v)
                {
                    case string s: sb.Append(Q(s)); break;
                    case bool b: sb.Append(b ? "true" : "false"); break;
                    case double d: sb.Append(d.ToString("0.###", CultureInfo.InvariantCulture)); break;
                    case int i: sb.Append(i.ToString(CultureInfo.InvariantCulture)); break;
                    case IEnumerable<string> l: sb.Append('[').Append(string.Join(",", l.Select(Q))).Append(']'); break;
                }
            }
            P("version", Version); P("seed", Seed); P("day", Day);
            P("gender", Hero.Gender); P("first", Hero.First); P("last", Hero.Last); P("face", Hero.Face);
            P("money", Money); P("rep", Rep); P("exposure", Exposure); P("life", Life); P("eveningsOut", EveningsOut); P("evenings", Evenings); P("lastEvening", LastEvening);
            P("reprimandsInRow", ReprimandsInRow); P("reprimandsWeek", ReprimandsWeek); P("checks", Checks); P("checksInRow", ChecksInRow); P("cleanMornings", CleanMornings);
            P("bribesSinceCheck", BribesSinceCheck); P("checkedThisWeek", CheckedThisWeek); P("forceCheck", ForceCheck); P("coffee", Coffee); P("scanner", Scanner); P("ficus", Ficus);
            P("portraitUp", PortraitUp); P("agentDone", AgentDone); P("seized", Seized);
            P("flags", Flags); P("seen", Seen); P("usedChars", UsedChars);
            P("bribes", Bribes.Select(b => string.Join("|", b.Day, b.Sum, b.Name, b.Service, b.Fraud ? 1 : 0)));
            P("weekClients", WeekClients); P("weekGood", WeekGood); P("weekTimed", WeekTimed); P("weekErrors", WeekErrors); P("totalClients", TotalClients); P("weekSeconds", WeekSeconds); P("weekQuotaDays", WeekQuotaDays);
            return sb.Append('}').ToString();
        }

        private static string Q(string s)
        {
            var sb = new StringBuilder("\"");
            foreach (char c in s ?? "")
            {
                if (c == '"' || c == '\\') sb.Append('\\').Append(c);
                else if (c < 32) sb.Append("\\u").Append(((int)c).ToString("x4"));
                else sb.Append(c);
            }
            return sb.Append('"').ToString();
        }

        public static State FromJson(string json)
        {
            var j = JNode.Parse(json);
            double D(string k) => j[k].Raw is double d ? d : 0;
            var s = new State
            {
                Version = j["version"].Int, Seed = j["seed"].Int, Day = Math.Max(1, j["day"].Int),
                Hero = new Hero { Gender = j["gender"].Str ?? "m", First = j["first"].Str ?? "", Last = j["last"].Str ?? "", Face = j["face"].Str ?? "m00" },
                Money = j["money"].Int, Rep = D("rep"), Exposure = D("exposure"), Life = j["life"].Int, EveningsOut = j["eveningsOut"].Int, Evenings = j["evenings"].Int,
                LastEvening = j["lastEvening"].Str ?? "", ReprimandsInRow = j["reprimandsInRow"].Int, ReprimandsWeek = j["reprimandsWeek"].Int,
                Checks = j["checks"].Int, ChecksInRow = j["checksInRow"].Int, CleanMornings = j["cleanMornings"].Int, BribesSinceCheck = j["bribesSinceCheck"].Int,
                CheckedThisWeek = j["checkedThisWeek"].Bool, ForceCheck = j["forceCheck"].Bool, Coffee = j["coffee"].Bool, Scanner = j["scanner"].Bool, Ficus = j["ficus"].Bool,
                PortraitUp = j["portraitUp"].Bool, AgentDone = j["agentDone"].Bool, Seized = j["seized"].Int,
                Flags = new HashSet<string>(j["flags"].Strings()), Seen = new HashSet<string>(j["seen"].Strings()), UsedChars = new HashSet<string>(j["usedChars"].Strings()),
                WeekClients = j["weekClients"].Int, WeekGood = j["weekGood"].Int, WeekTimed = j["weekTimed"].Int, WeekErrors = j["weekErrors"].Int, TotalClients = j["totalClients"].Int, WeekSeconds = D("weekSeconds"), WeekQuotaDays = j["weekQuotaDays"].Int,
            };
            foreach (var b in j["bribes"].Strings())
            {
                var p = b.Split('|');
                if (p.Length < 5) continue;
                s.Bribes.Add(new BribeRecord { Day = int.Parse(p[0]), Sum = int.Parse(p[1]), Name = p[2], Service = p[3], Fraud = p[4] == "1" });
            }
            return s;
        }
    }
}
