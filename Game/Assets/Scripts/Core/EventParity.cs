using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;

namespace BankOrBali.Core
{
    /// <summary>
    /// Сверка событий обеда и вечера с прототипом (tools/parity/events.json → events_expected.json):
    /// реплика, подписи, текст исхода и состояние после выбора — в той же записи, что пишет events_trace.js.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>Все случаи сверки: ключ «lunch/место/событие/состояние/случайность» → строка-эталон.</summary>
        public Dictionary<string, string> EventParity(JNode cfg)
        {
            var res = new Dictionary<string, string>();
            foreach (var kind in new[] { "lunch", "evening" })
            {
                foreach (var e in St[kind]["events"].Items)
                {
                    int si = 0;
                    foreach (var st in cfg["states"].Items)
                    {
                        foreach (var rn in cfg["rands"].Items)
                        {
                            double r = (double)rn.Raw;
                            Probe(cfg, st, r);
                            string line = EvLine(e);
                            var opts = new List<object>();
                            foreach (var o in e["opts"].Items)
                            {
                                Probe(cfg, st, r);
                                bool shown = !o["show"].Exists || EvCond(o["show"]);
                                string label = EvLabel(o);
                                string text = null, cook = null;
                                if (shown) { var x = new EvX(); text = EvRun(o, x); cook = x.Cook; }
                                opts.Add(new Dictionary<string, object> { { "label", label }, { "shown", shown }, { "text", text }, { "cook", cook }, { "state", shown ? Norm() : null } });
                            }
                            res[$"{kind}/{e["place"].Str}/{e["id"].Str}/{si}/{r.ToString(CultureInfo.InvariantCulture)}"] = Canon(new Dictionary<string, object> { { "line", line }, { "opts", opts } });
                        }
                        si++;
                    }
                }
            }
            return res;
        }

        private void Probe(JNode cfg, JNode st, double r)
        {
            S = new State { Seed = 1, Day = cfg["day"].Int, Money = st["money"].Int, Rep = Num(st["rep"]), Hero = new Hero { First = "Тест", Last = "Тестов", Gender = st["gender"].Str } };
            foreach (var f in st["flags"].Strings()) S.Flags.Add(f);
            S.BossAnswer = "motley";
            _r = Rng.Fixed(r);
            F = new Factory(C, _r, S);
            Rules = F.MakeRules(Day);
            Fx = new DayFx(); MissOne = false; Treat = false; Dream = false; SwapBtns = false; ExtraHalf.Clear(); RumorToday = null; RumorPick = null; Invite = null;
            SalaryMul = 0; SalaryCut = false; ShadowToday = 0; Achievements.Clear();
            Results.Clear();
            foreach (var o in st["good"].Bool ? new[] { Outcome.Ok, Outcome.Caught, Outcome.Error } : new[] { Outcome.Error, Outcome.Ok, Outcome.Left }) Results.Add(new Result { Outcome = o });
            _later.Clear();
            _later.Add(F.Make(new Factory.Spec { Svc = "card" }));
            _later.Add(F.Make(new Factory.Spec { Svc = "card", Fraud = "photo" }));
        }

        private Dictionary<string, object> Norm() => new Dictionary<string, object>
        {
            { "money", S.Money }, { "rep", Math.Floor(S.Rep * 1000 + 0.5) / 1000 }, { "life", S.Life },
            { "flags", S.Flags.Where(f => f != "bossCalled").OrderBy(f => f, StringComparer.Ordinal).Cast<object>().ToList() },
            { "vals", S.Vals.ToDictionary(kv => kv.Key, kv => (object)kv.Value) }, { "posters", S.Posters.Cast<object>().ToList() },
            { "next", new Dictionary<string, object> { { "clients", S.Next.Clients.Cast<object>().ToList() }, { "pat", S.Next.Pat }, { "missFirst", S.Next.MissFirst }, { "rep", S.Next.Rep }, { "brief", S.Next.Brief.Cast<object>().ToList() } } },
            { "sched", S.Sched.Select(x => (object)new List<object> { x.Day, x.Kind, x.Type ?? "", x.Amount }).ToList() },
            { "invite", Invite }, { "forced", S.Forced.Cast<object>().ToList() }, { "extraHalf", ExtraHalf.Cast<object>().ToList() }, { "cat", S.Cat }, { "missOne", MissOne },
            { "rumorToday", RumorToday }, { "salaryMul", SalaryMul }, { "salaryCut", SalaryCut }, { "autofill", S.AutofillUntil }, { "cb", new List<object> { S.CbFrom, S.CbTo } },
            { "auditBoost", S.AuditBoost }, { "shadow", ShadowToday }, { "dream", Dream }, { "bossCalled", S.Flags.Contains("bossCalled") }, { "swap", SwapBtns },
            { "fx", new Dictionary<string, object> { { "calm", Fx.Calm }, { "repX2", Fx.RepX2 }, { "bribeX", Fx.BribeX }, { "noFraud", Fx.NoFraud } } },
            { "carry", new Dictionary<string, object> { { "noMath", S.NoMath }, { "hardMath", S.HardMath } } },
            { "frauds", _later.Count(c => !c.Honest) }, { "ach", Achievements.OrderBy(a => a, StringComparer.Ordinal).Cast<object>().ToList() },
        };

        /// <summary>JSON с ключами по алфавиту — как canon() в events_trace.js.</summary>
        public static string Canon(object v)
        {
            switch (v)
            {
                case null: return "null";
                case string s: return Str(s);
                case bool b: return b ? "true" : "false";
                case int i: return i.ToString(CultureInfo.InvariantCulture);
                case double d: return d.ToString("R", CultureInfo.InvariantCulture);
                case Dictionary<string, object> m: return "{" + string.Join(",", m.Keys.OrderBy(k => k, StringComparer.Ordinal).Select(k => Str(k) + ":" + Canon(m[k]))) + "}";
                case List<object> l: return "[" + string.Join(",", l.Select(Canon)) + "]";
            }
            return Str(v.ToString());
        }

        private static string Str(string s)
        {
            var sb = new StringBuilder("\"");
            foreach (char c in s)
            {
                if (c == '"') sb.Append("\\\""); else if (c == '\\') sb.Append("\\\\"); else if (c == '\n') sb.Append("\\n");
                else if (c < 32) sb.Append("\\u").Append(((int)c).ToString("x4")); else sb.Append(c);
            }
            return sb.Append('"').ToString();
        }
    }
}
