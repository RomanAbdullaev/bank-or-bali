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

    /// <summary>Отложенный эффект вечера или обеда: наутро (S.next в прототипе).</summary>
    public sealed class NextDay
    {
        public List<string> Clients = new List<string>();
        public double Pat;
        public bool MissFirst;
        public int Rep;
        public List<string> Brief = new List<string>(); // «cls|текст»
    }

    /// <summary>Запланированное через N дней (S.sched): клиент, поборы Палыча, крипта Фила, пирамида.</summary>
    public sealed class Planned
    {
        public int Day, Amount;
        public string Kind, Type;
    }

    /// <summary>
    /// Всё, что переживает день: деньги, скрытые шкалы, счётчики концовок, флаги событий.
    /// Сохраняется в начале каждого рабочего дня (docs/tech.md); день из зерна и номера строится заново.
    /// </summary>
    public sealed class State
    {
        public int Version = 2;
        public int Seed;
        public int Day = 1;
        public Hero Hero = new Hero();
        public int Money;
        public double Rep = 50;
        // Засветка и проверки ЦБ (docs/economy.md)
        public double Heat;
        public int AuditStreak, AuditsWeek, BribesSinceCheck;
        /// <summary>Сколько денег принесли «благодарности» с прошлой проверки: изъять могут только долю от них.</summary>
        public int BribeSumSince;
        /// <summary>Сигналы засветки: день последнего визита и «уже приходил, пока засветка выше порога».</summary>
        public int ValyaDay, GreyDay;
        public bool ValyaCame, GreyCame;
        public bool ForceCheck;
        // «Жизнь» и вечера (docs/world.md)
        public int Life, EveningsOut;
        public string LastEvening = "";
        // Норма и неделя
        public int ReprimandsInRow, ReprimandsWeek, WeekBribes, WeekErr;
        public bool Coffee, Scanner, Ficus;
        public int UpWeek;
        /// <summary>Обновка, о которой Палыч ещё не сказал на брифинге: coffee, scanner, ficus.</summary>
        public string UpBrief;
        public int BestUntil;
        public string ChairRes;
        public bool PraiseHero, RobberyDone;
        public string LastOp;
        public string BossAnswer;
        public int CbFrom, CbTo, AuditBoost, AutofillUntil, ShadowTotal;
        public bool Cat, NoMath, HardMath;
        public HashSet<string> Flags = new HashSet<string>();
        /// <summary>Флаги со значением: мечта, блюдо, предмет на столе.</summary>
        public Dictionary<string, string> Vals = new Dictionary<string, string>();
        public List<string> Posters = new List<string>();
        public HashSet<string> UsedChars = new HashSet<string>();
        public HashSet<string> UsedLunch = new HashSet<string>(), UsedEve = new HashSet<string>(), UsedShift = new HashSet<string>();
        /// <summary>Прозвучавшие общие реплики клиентов: «колода#номер».</summary>
        public HashSet<string> UsedLines = new HashSet<string>();
        public NextDay Next = new NextDay();
        public List<Planned> Sched = new List<Planned>();
        public List<string> Forced = new List<string>(); // «место|событие»
        public List<BribeRecord> Bribes = new List<BribeRecord>();
        public int WeekClients, WeekErrors, TotalClients, WeekGood, WeekTimed;
        public double WeekSeconds;
        // Памятка: вчерашняя — для «С сегодняшнего дня…»
        public int MemoDay;
        public List<string> MemoStop = new List<string>(), MemoPrevStop;
        public int MemoLimit, MemoPrevLimit;
        public string MemoColor, MemoPrevColor;

        public int Week => (Day - 1) / 5 + 1;
        public int WeekDay => (Day - 1) % 5 + 1;
        public bool PortraitUp => BestUntil >= Day;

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
                    case null: sb.Append("null"); break;
                    case string s: sb.Append(Q(s)); break;
                    case bool b: sb.Append(b ? "true" : "false"); break;
                    case double d: sb.Append(d.ToString("0.######", CultureInfo.InvariantCulture)); break;
                    case int i: sb.Append(i.ToString(CultureInfo.InvariantCulture)); break;
                    case IEnumerable<string> l: sb.Append('[').Append(string.Join(",", l.Select(Q))).Append(']'); break;
                }
            }
            P("version", Version); P("seed", Seed); P("day", Day);
            P("gender", Hero.Gender); P("first", Hero.First); P("last", Hero.Last); P("face", Hero.Face);
            P("money", Money); P("rep", Rep); P("heat", Heat); P("auditStreak", AuditStreak); P("auditsWeek", AuditsWeek); P("bribesSinceCheck", BribesSinceCheck); P("forceCheck", ForceCheck);
            P("bribeSumSince", BribeSumSince); P("valyaDay", ValyaDay); P("greyDay", GreyDay); P("valyaCame", ValyaCame); P("greyCame", GreyCame);
            P("life", Life); P("eveningsOut", EveningsOut); P("lastEvening", LastEvening);
            P("reprimandsInRow", ReprimandsInRow); P("reprimandsWeek", ReprimandsWeek); P("weekBribes", WeekBribes); P("weekErr", WeekErr);
            P("coffee", Coffee); P("scanner", Scanner); P("ficus", Ficus); P("upWeek", UpWeek); P("upBrief", UpBrief); P("bestUntil", BestUntil); P("chairRes", ChairRes);
            P("praiseHero", PraiseHero); P("robberyDone", RobberyDone); P("lastOp", LastOp); P("bossAnswer", BossAnswer);
            P("cbFrom", CbFrom); P("cbTo", CbTo); P("auditBoost", AuditBoost); P("autofillUntil", AutofillUntil); P("shadowTotal", ShadowTotal);
            P("cat", Cat); P("noMath", NoMath); P("hardMath", HardMath);
            P("flags", Flags); P("vals", Vals.Select(kv => kv.Key + "=" + kv.Value)); P("posters", Posters); P("usedChars", UsedChars);
            P("usedLunch", UsedLunch); P("usedEve", UsedEve); P("usedShift", UsedShift); P("usedLines", UsedLines);
            P("nextClients", Next.Clients); P("nextPat", Next.Pat); P("nextMissFirst", Next.MissFirst); P("nextRep", Next.Rep); P("nextBrief", Next.Brief);
            P("sched", Sched.Select(x => string.Join("|", x.Day, x.Kind, x.Type ?? "", x.Amount)));
            P("forced", Forced);
            P("bribes", Bribes.Select(b => string.Join("|", b.Day, b.Sum, b.Name, b.Service, b.Fraud ? 1 : 0)));
            P("weekClients", WeekClients); P("weekGood", WeekGood); P("weekTimed", WeekTimed); P("weekErrors", WeekErrors); P("totalClients", TotalClients); P("weekSeconds", WeekSeconds);
            P("memoDay", MemoDay); P("memoStop", MemoStop); P("memoLimit", MemoLimit); P("memoColor", MemoColor);
            P("memoPrevStop", MemoPrevStop); P("memoPrevLimit", MemoPrevLimit); P("memoPrevColor", MemoPrevColor);
            return sb.Append('}').ToString();
        }

        /// <summary>Тексты, попавшие в сохранение, — на язык игры (сохранение могли начать на другом).</summary>
        public void Localize(Func<string, string> t)
        {
            MemoColor = t(MemoColor); MemoPrevColor = t(MemoPrevColor); LastOp = t(LastOp);
            MemoStop = MemoStop.Select(t).ToList(); MemoPrevStop = MemoPrevStop?.Select(t).ToList();
            foreach (var b in Bribes) b.Name = t(b.Name);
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
            HashSet<string> Set(string k) => new HashSet<string>(j[k].Strings());
            var s = new State
            {
                Version = j["version"].Int, Seed = j["seed"].Int, Day = Math.Max(1, j["day"].Int),
                Hero = new Hero { Gender = j["gender"].Str ?? "m", First = j["first"].Str ?? "", Last = j["last"].Str ?? "", Face = j["face"].Str ?? "m00" },
                Money = j["money"].Int, Rep = D("rep"), Heat = D("heat"), AuditStreak = j["auditStreak"].Int, AuditsWeek = j["auditsWeek"].Int, BribesSinceCheck = j["bribesSinceCheck"].Int,
                BribeSumSince = j["bribeSumSince"].Exists ? j["bribeSumSince"].Int : j["money"].Int, ValyaDay = j["valyaDay"].Int, GreyDay = j["greyDay"].Int, ValyaCame = j["valyaCame"].Bool, GreyCame = j["greyCame"].Bool, ForceCheck = j["forceCheck"].Bool,
                Life = j["life"].Int, EveningsOut = j["eveningsOut"].Int, LastEvening = j["lastEvening"].Str ?? "",
                ReprimandsInRow = j["reprimandsInRow"].Int, ReprimandsWeek = j["reprimandsWeek"].Int, WeekBribes = j["weekBribes"].Int, WeekErr = j["weekErr"].Int,
                Coffee = j["coffee"].Bool, Scanner = j["scanner"].Bool, Ficus = j["ficus"].Bool, UpWeek = j["upWeek"].Int, UpBrief = j["upBrief"].Str, BestUntil = j["bestUntil"].Int, ChairRes = j["chairRes"].Str,
                PraiseHero = j["praiseHero"].Bool, RobberyDone = j["robberyDone"].Bool, LastOp = j["lastOp"].Str, BossAnswer = j["bossAnswer"].Str,
                CbFrom = j["cbFrom"].Int, CbTo = j["cbTo"].Int, AuditBoost = j["auditBoost"].Int, AutofillUntil = j["autofillUntil"].Int, ShadowTotal = j["shadowTotal"].Int,
                Cat = j["cat"].Bool, NoMath = j["noMath"].Bool, HardMath = j["hardMath"].Bool,
                Flags = Set("flags"), Posters = j["posters"].Strings(), UsedChars = Set("usedChars"), UsedLunch = Set("usedLunch"), UsedEve = Set("usedEve"), UsedShift = Set("usedShift"), UsedLines = Set("usedLines"),
                Forced = j["forced"].Strings(),
                WeekClients = j["weekClients"].Int, WeekGood = j["weekGood"].Int, WeekTimed = j["weekTimed"].Int, WeekErrors = j["weekErrors"].Int, TotalClients = j["totalClients"].Int, WeekSeconds = D("weekSeconds"),
                MemoDay = j["memoDay"].Int, MemoStop = j["memoStop"].Strings(), MemoLimit = j["memoLimit"].Int, MemoColor = j["memoColor"].Str,
                MemoPrevStop = j["memoPrevStop"].Exists ? j["memoPrevStop"].Strings() : null, MemoPrevLimit = j["memoPrevLimit"].Int, MemoPrevColor = j["memoPrevColor"].Str,
            };
            foreach (var v in j["vals"].Strings()) { int i = v.IndexOf('='); if (i > 0) s.Vals[v.Substring(0, i)] = v.Substring(i + 1); }
            s.Next = new NextDay { Clients = j["nextClients"].Strings(), Pat = D("nextPat"), MissFirst = j["nextMissFirst"].Bool, Rep = j["nextRep"].Int, Brief = j["nextBrief"].Strings() };
            foreach (var x in j["sched"].Strings())
            {
                var p = x.Split('|');
                if (p.Length < 4) continue;
                s.Sched.Add(new Planned { Day = int.Parse(p[0]), Kind = p[1], Type = p[2].Length > 0 ? p[2] : null, Amount = int.Parse(p[3]) });
            }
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
