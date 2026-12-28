using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text.RegularExpressions;

namespace BankOrBali.Core
{
    /// <summary>Эффекты дня (S.fx в прототипе): сбрасываются утром, «carry» переносит часть на завтра.</summary>
    public sealed class DayFx
    {
        public bool Calm, RepX2, NoFraud, NoMath, HardMath;
        public double BribeX = 1, PatMul = 1;
    }

    /// <summary>
    /// События обеда и вечера из data/story.json (lunch, evening): условия, действия, развилки.
    /// Тот же интерпретатор, что в прототипе (evCond, evOp, evRun) — сверка в tools/parity.
    /// </summary>
    public sealed partial class Game
    {
        public DayFx Fx = new DayFx();
        public bool MissFirst, MissOne, Treat, Invited, Dream, SwapBtns;
        public readonly List<string> ExtraHalf = new List<string>();
        public string RumorToday, RumorPick, Invite;
        public double SalaryMul;
        public bool SalaryCut;
        public int ShadowToday;
        public readonly HashSet<string> Achievements = new HashSet<string>();
        /// <summary>Порядок кнопок стойки: «Кирилл перепутал кнопки» меняет его на день.</summary>
        public List<string> ActOrder = new List<string> { "do", "refuse", "bribe", "ask" };

        /// <summary>Подстановки текста события: {v} — сколько просили, {pay} — цена на кнопке, {pick}, {rumor}, {fortune} и {fortuneKey} — рисунок гущи.</summary>
        public sealed class EvX
        {
            public int? V, Pay;
            public string Pick, Rumor, Cook;
            /// <summary>Кадр развязки кат-сцены (shot) сработавшей ветки.</summary>
            public JNode Shot;
        }

        private static double Num(JNode n) => n.Raw is double d ? d : 0;
        private static int JsRound(double x) => (int)Math.Floor(x + 0.5);
        private int BaliPrice => C.N["baliPrice"].Int;

        public bool HasFlag(string k) => S.Flags.Contains(k) || S.Vals.ContainsKey(k) || (k == "posters" && S.Posters.Count > 0) || (k == "dish" && S.Vals.ContainsKey("dish"));
        private bool Anchor => S.Flags.Contains("neighbor") || S.Flags.Contains("dateStay") || S.Flags.Contains("swiperDate") || (S.Vals.TryGetValue("dream", out var d) && d == "life");
        public bool CanFree => S.Life >= C.N["endings"]["ownLife"].Int && Anchor;

        public bool EvCond(JNode c)
        {
            if (!c.Exists) return true;
            if (c.Raw is List<object>) return c.Items.All(EvCond);
            if (c["any"].Exists) return c["any"].Items.Any(EvCond);
            if (c["money"].Exists) return S.Money >= Num(c["money"]);
            if (c["moneyAbove"].Exists) return S.Money > Num(c["moneyAbove"]);
            if (c["flag"].Exists) return HasFlag(c["flag"].Str);
            if (c["notFlag"].Exists) return !HasFlag(c["notFlag"].Str);
            if (c["rep"].Exists) return S.Rep >= Num(c["rep"]);
            if (c["repBelow"].Exists) return S.Rep < Num(c["repBelow"]);
            if (c["baliShare"].Exists) return S.Money >= BaliPrice * Num(c["baliShare"]);
            if (c["canFree"].Bool) return CanFree;
            if (c["invited"].Bool) return Invited;
            if (c["jacket"].Exists) return S.BossAnswer == c["jacket"].Str;
            if (c["goodDay"].Bool) return Results.Count(r => r.Good) >= Results.Count / 2.0;
            return true;
        }

        private int EvPayArg(JNode a) => a.Raw is double d ? (int)d : Math.Max(a["min"].Int, JsRound(S.Money * Num(a["pct"])));

        private int Pay(int x)
        {
            if (Treat) return 0;
            int v = Math.Min(S.Money, Math.Max(0, x));
            S.Money -= v;
            return v;
        }

        private JNode Fortune() => St["evening"]["fortune"].Items.First(f => EvCond(f["if"]));

        private static readonly Regex Ph = new Regex(@"\{(\w+)\}");

        public string EvText(string t, EvX x)
        {
            t = t ?? "";
            string Val(string k)
            {
                switch (k)
                {
                    case "first": return S.Hero.First;
                    case "money": return S.Money.ToString(CultureInfo.InvariantCulture);
                    case "v": return x.V?.ToString(CultureInfo.InvariantCulture);
                    case "pay": return x.Pay?.ToString(CultureInfo.InvariantCulture);
                    case "pick": return x.Pick;
                    case "rumor": return x.Rumor;
                    case "rumorKey": return RumorPick;
                    case "fortune": return Fortune()["text"].Str;
                    case "fortuneKey": return Fortune()["pic"].Str;
                    default: return null;
                }
            }
            t = Ph.Replace(t, m => Val(m.Groups[1].Value) ?? m.Value);
            return Txt.HeroGender(t, S.Hero.Gender);
        }

        private void EvOp(JNode o, EvX x)
        {
            var f = o.Fields.First();
            string k = f.Key;
            var a = f.Value;
            switch (k)
            {
                case "if": if (EvCond(a)) foreach (var q in o["do"].Items) EvOp(q, x); return;
                case "rep": { double d = Num(a); AddRep(d > 0 && Fx.RepX2 ? d * 2 : d); return; }
                case "money": S.Money += a.Int; return;
                case "life": S.Life += a.Int; return;
                case "pay": x.V = EvPayArg(a); Pay(x.V.Value); return;
                case "lend": x.V = a.Int; S.Money -= Math.Min(S.Money, x.V.Value); return; // в долг — свои, даже когда друзья угощают
                case "flag":
                    if (a.Str != null) S.Flags.Add(a.Str);
                    else foreach (var kv in a.Fields) { if (kv.Value.Str != null) S.Vals[kv.Key] = kv.Value.Str; else if (kv.Value.Bool) S.Flags.Add(kv.Key); else S.Flags.Remove(kv.Key); }
                    return;
                case "poster": if (!S.Posters.Contains(a.Str)) S.Posters.Add(a.Str); return;
                case "cat": S.Cat = true; return;
                case "shadow": ShadowToday += a.Int; S.ShadowTotal += a.Int; return;
                case "fx": SetFx(a, false); return;
                case "carry": SetFx(a, true); return;
                case "missOne": MissOne = true; return;
                case "next":
                    if (a["client"].Exists) S.Next.Clients.Add(a["client"].Str);
                    if (a["pat"].Exists) S.Next.Pat = Num(a["pat"]);
                    if (a["missFirst"].Bool) S.Next.MissFirst = true;
                    if (a["rep"].Exists) S.Next.Rep += a["rep"].Int;
                    if (a["brief"].Exists) S.Next.Brief.Add((a["cls"].Str ?? "") + "|" + EvText(a["brief"].Str, x));
                    return;
                case "sched":
                {
                    var p = new Planned { Day = Day + a["in"].Int, Kind = a["kind"].Str };
                    if (p.Kind == "client") p.Type = a["type"].Str;
                    else if (a["amount"].Exists) p.Amount = x.V ?? 0;
                    S.Sched.Add(p);
                    return;
                }
                case "invite": Invite = a["place"].Str + "|" + a["id"].Str; return;
                case "forced": S.Forced.Add(a["loc"].Str + "|" + a["id"].Str); return;
                case "extraHalf": ExtraHalf.Add(a.Str); return;
                case "rumor": RumorToday = RumorPick; return;
                case "salaryMul": SalaryMul = Num(a); return;
                case "salaryCut": SalaryCut = true; return;
                case "ach": Achievements.Add(a.Str); return;
                case "cbWindow": S.CbFrom = Day + a[0].Int; S.CbTo = Day + a[1].Int; return;
                case "auditBoost": S.AuditBoost = a.Int; return;
                case "dream": Dream = true; return;
                case "jealous": if (S.Flags.Contains("neighbor")) S.Flags.Add("jealous"); return;
                case "autofill": S.AutofillUntil = Day + a.Int; return;
                case "swapBtns":
                {
                    SwapBtns = true;
                    var order = new List<string> { "do", "refuse", "bribe", "ask" };
                    _r.Shuffle(order);
                    ActOrder = order;
                    return;
                }
                case "noFraud":
                    Fx.NoFraud = true;
                    for (int i = 0; i < _later.Count; i++)
                        if (!_later[i].Honest && !_later[i].Vip && F != null) _later[i] = F.Make(new Factory.Spec { Svc = _later[i].Service });
                    return;
                case "bossCalled": S.Flags.Add("bossCalled"); return;
                case "cook": x.Cook = a.Str; return;
            }
        }

        private void SetFx(JNode a, bool carry)
        {
            foreach (var kv in a.Fields)
            {
                bool b = kv.Value.Bool;
                switch (kv.Key)
                {
                    case "calm": Fx.Calm = b; break;
                    case "repX2": Fx.RepX2 = b; break;
                    case "noFraud": Fx.NoFraud = b; break;
                    case "bribeX": Fx.BribeX = Num(kv.Value); break;
                    case "noMath": if (carry) S.NoMath = b; else Fx.NoMath = b; break;
                    case "hardMath": if (carry) S.HardMath = b; else Fx.HardMath = b; break;
                }
            }
        }

        /// <summary>Исход варианта: действия, затем развилка (шанс или условие), текст. null — текста нет (например, готовка).</summary>
        public string EvRun(JNode o, EvX x)
        {
            foreach (var q in o["do"].Items) EvOp(q, x);
            if (o["shot"].Exists) x.Shot = o["shot"];
            if (o["pick"].Exists) x.Pick = _r.Pick(o["pick"].Strings());
            string t = o["text"].Str;
            if (o["chance"].Exists || o["if"].Exists)
            {
                var b = (o["chance"].Exists ? _r.Next() < Num(o["chance"]) : EvCond(o["if"])) ? o["then"] : o["else"];
                if (b.Exists) { var r = EvRun(b, x); if (r != null) t = r; }
            }
            return t == null ? null : EvText(t, x);
        }

        public string EvLabel(JNode o)
        {
            var p = o["do"].Items.FirstOrDefault(q => q["pay"].Exists);
            int? pay = p.Exists ? (Treat ? 0 : Math.Min(S.Money, Math.Max(0, EvPayArg(p["pay"])))) : (int?)null;
            return EvText(EvPick(o["label"]), new EvX { Pay = pay });
        }

        /// <summary>Главная реплика события. Для слуха заодно выбирает примету — она останется в x.</summary>
        public string EvLine(JNode e, EvX x = null)
        {
            x = x ?? new EvX();
            if (e["rumor"].Bool)
            {
                var keys = St["lunch"]["rumors"].Fields.Select(f => f.Key).ToList();
                RumorPick = _r.Pick(keys);
                x.Rumor = St["lunch"]["rumors"][RumorPick].Str;
            }
            return EvText(EvPick(e["line"]), x);
        }

        /// <summary>Текст строкой или развилкой {if, then, else}.</summary>
        private string EvPick(JNode l) => l.Str ?? (EvCond(l["if"]) ? l["then"].Str : l["else"].Str);

        public List<JNode> EvOpts(JNode e) => e["opts"].Items.Where(o => !o["show"].Exists || EvCond(o["show"])).ToList();
    }
}
