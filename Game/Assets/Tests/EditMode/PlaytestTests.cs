using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Замечания плейтеста 27.12.2026: эффекты обеда и вечера действуют, мини-игры ждут, события понятны.</summary>
    public class PlaytestTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));
        private static readonly Lazy<Content> Data = new Lazy<Content>(() => new Content(Read("game.json"), Read("story.json"), Read("characters.json")));

        /// <summary>Играет ботом (по шагам, мини-игры отдельно), пока проверка не вернёт true.</summary>
        private static Game Until(Func<Game, bool> stop, Action<Game> each = null, Bot.Style style = Bot.Style.Honest, int seeds = 12, int minDay = 1)
        {
            for (int seed = 1; seed <= seeds; seed++)
            {
                var g = new Game(Data.Value) { WaitLeave = true };
                g.NewGame(seed * 101);
                var bot = new Bot(g, style, seed) { Slow = true };
                for (int i = 0; i < 30000 && g.Phase != Phase.Ended; i++)
                {
                    if (g.Day >= minDay) { each?.Invoke(g); if (stop(g)) return g; }
                    bot.Step();
                }
            }
            Assert.Fail("Нужная ситуация не встретилась");
            return null;
        }

        private static bool Ready(Game g) => g.Phase == Phase.Shift && g.Current != null && !g.Current.Grey && !g.Current.Vip && !g.Busy && !g.InLesson && g.Mode == Mode.Normal;

        private static void Fill(Game g)
        {
            var c = g.Current;
            g.SelectOp(c.Service);
            foreach (var kv in c.Expected)
                foreach (var d in c.Docs)
                    foreach (var f in d.Fields.ToList())
                        if (Game.TerminalFieldOf(d, f.Key) == kv.Key && Txt.Norm(f.Value) == Txt.Norm(kv.Value)) g.ClickField(d, f.Key);
        }

        [Test]
        public void RimmaCountsTheExchangeForYou()
        {
            var g = Until(x => Ready(x) && x.Current.Service == "exchange" && x.Current.Honest && !x.LightOut, null, minDay: 6);
            g.Fx.NoMath = true;
            foreach (var b in g.Current.Bills) g.ClickBill(b);
            Fill(g);
            g.Execute();
            Assert.That((g.Mode, g.Results.Last().Outcome), Is.EqualTo((Mode.Normal, Outcome.Ok)));
        }

        [Test]
        public void FirmwareFillsTheTerminal()
        {
            foreach (var svc in new[] { "card", "exchange", "transfer", "close" })
            {
                var g = Until(x => Ready(x) && x.Current.Service == svc && x.Current.Honest, null, minDay: 6);
                g.S.AutofillUntil = g.Day;
                g.SelectOp(svc);
                Assert.That(g.CheckTerminal(g.Current), Is.Null, svc);
                g.S.AutofillUntil = 0;
            }
        }

        [Test]
        public void WrongFlagIsOnlyARemark()
        {
            var g = Until(x => x.Mode == Mode.Mini && x.Mini == Mini.Quiz && x.Current.Honest && !x.Current.Vip);
            g.QuizPick(g.QuizOptions.FindIndex(o => o != g.Current.Country));
            Assert.That(g.Results.Last().Outcome, Is.EqualTo(Outcome.Ok));
            Assert.That(g.C.G["lines"]["geography"].Strings().Select(l => Txt.Genderize(l, "m")).Concat(g.C.G["lines"]["geography"].Strings().Select(l => Txt.Genderize(l, "f"))), Does.Contain(g.Speech));
        }

        [Test]
        public void DealtFraudAcceptsTheNameFromTheForm()
        {
            var g = Until(x => Ready(x) && !x.Current.Honest && x.Current.Fraud == "mismatch" && x.Current.Service == "card" && x.Current.Tag == null, null, Bot.Style.Sloppy, 30, 3);
            var c = g.Current;
            c.Deal = 100; c.DealTier = 1;
            Fill(g);
            var form = c.Doc(DocKind.Form);
            Assert.That(Txt.Norm(form["name"]), Is.Not.EqualTo(Txt.Norm(c.Passport["name"])));
            g.ClickField(form, "name");
            Assert.That(g.CheckTerminal(c), Is.Null);
        }

        [Test]
        public void CountingMachineTakesOneStackAtATime()
        {
            var g = Until(x => x.Mode == Mode.Mini && x.Mini == Mini.Counter && x.Current.Honest);
            var c = g.Current;
            g.CounterFeed(0); g.CounterFeed(1);
            Assert.That(c.Stacks.Count(s => s.Scanned), Is.EqualTo(1), "вторая пачка ждёт");
            for (int i = 1; i < c.Stacks.Count; i++) { while (g.CounterBusy) g.Tick(0.1); g.CounterFeed(i); }
            Assert.That((g.Stamp, g.Mode), Is.EqualTo((Stamp.None, Mode.Mini)), "последняя пачка ещё считается");
            while (g.CounterBusy) g.Tick(0.1);
            Assert.That(g.Stamp, Is.EqualTo(Stamp.Done));
        }

        [Test]
        public void SafeOwnerNamesTheFirstItem()
        {
            var g = Until(x => x.Mode == Mode.Mini && x.Mini == Mini.Inventory && x.SafeTray.Count == 0);
            Assert.That(g.Speech, Does.StartWith(g.SafeItemName(g.Current.Inventory[0])));
        }

        [Test]
        public void SecondWeekHasOneBriefingAfterTheNight()
        {
            var seen = new List<string>();
            int seq = -1;
            Until(x => x.Day == 6 && x.Phase == Phase.Shift, x =>
            {
                if (x.Phase != Phase.Scene || x.Scene.Seq == seq) return;
                seq = x.Scene.Seq;
                seen.Add(x.Day + ":" + x.Scene.Bg + ":" + x.Scene.Kind);
            }, minDay: 5);
            int week = seen.FindLastIndex(s => s.StartsWith("5:") && s.EndsWith(":summary"));
            Assert.That(seen.Skip(week + 1), Is.EqualTo(new[] { "6:briefing:" + seen.Last().Split(':')[2] }));
        }

        [Test]
        public void ValyaWarnsAtTheWindow()
        {
            var said = new List<string>();
            var g = Until(x => x.Day >= 8 && x.Phase == Phase.Shift && x.Half == 0, x => { if (x.Day == 7) x.S.Heat = 80; if (x.Phase == Phase.Scene && x.Day == 8) said.Add(x.Scene.Bg); }, minDay: 7);
            Assert.That((g.Current?.Id, g.Current?.Face), Is.EqualTo(("visit-valya", "valya")));
            Assert.That(said, Does.Not.Contain("corridor"));
        }

        /// <summary>Проверка забирает долю только недавних «благодарностей»: старые накопления не трогает.</summary>
        [TestCase(2, 200, 1000, 40)]
        [TestCase(4, 1000, 3000, 350)]
        [TestCase(7, 1000, 3000, 500)]
        [TestCase(7, 1000, 100, 50)] // деньги уже потрачены — берут от того, что осталось
        public void AuditTakesOnlyRecentBribes(int count, int taken, int money, int lost)
        {
            var g = Until(x => Ready(x), minDay: 6);
            g.S.Money = money; g.S.BribesSinceCheck = count; g.S.BribeSumSince = taken; g.S.ForceCheck = true;
            g.MorningAudit(0);
            Assert.That((money - g.S.Money, g.S.BribeSumSince), Is.EqualTo((lost, 0)));
        }

        /// <summary>Каждый сигнал — когда засветка перешла порог; пока она высокая, он не повторяется, и не чаще раза в 3 дня.</summary>
        [Test]
        public void SignalsComeOnceNotEveryDay()
        {
            var audits = new List<int>(); var valya = new List<int>(); var grey = new List<(int day, int half)>(); string last = null;
            Until(x => x.Day >= 13, x =>
            {
                string id = x.Phase == Phase.Shift ? x.Current?.Id : null;
                if (id != last) { if (id == "visit-valya") valya.Add(x.Day); if (id == "grey") grey.Add((x.Day, x.Half)); }
                last = id;
                if (x.S.Heat < 55 && !audits.Contains(x.Day)) audits.Add(x.Day);
                x.S.Heat = 100;
            }, minDay: 6);
            string log = "Валя: " + string.Join(",", valya) + "; Серый: " + string.Join(",", grey) + "; засветка упала утром: " + string.Join(",", audits);
            TestContext.WriteLine(log);
            Assert.That(valya.Count, Is.EqualTo(1), log);
            for (int i = 1; i < grey.Count; i++)
            {
                Assert.That(grey[i].day - grey[i - 1].day, Is.GreaterThanOrEqualTo(3), log);
                Assert.That(audits.Any(d => d > grey[i - 1].day && d <= grey[i].day), Is.True, "второй раз — только если засветка успела упасть (проверка ЦБ). " + log);
            }
            Assert.That(grey[0].half, Is.EqualTo(0), "Серый — только до обеда");
        }

        [Test]
        public void GreyManSpeaksPlainly()
        {
            var g = Until(x => x.Current?.Id == "grey", x => x.S.Heat = 100, minDay: 6);
            var said = new List<string>();
            while (g.Current?.Id == "grey") { said.Add(g.Speech); g.Next(); }
            Assert.That(said, Is.EqualTo(g.C.S["camp"]["morning"]["greyTalk"].Strings()));
            Assert.That(said.Count, Is.GreaterThan(1));
            foreach (var s in said) Assert.That(s, Does.Not.Contain("«").And.Not.Contain("в сером"));
        }

        /// <summary>Злая Римма: крупных купюр в кассе нет, но любую сумму ещё можно собрать в лоток.</summary>
        [Test]
        public void AngryRimmaTakesTheBiggestNotes()
        {
            var g = Until(x => Ready(x) && x.Current.Service == "exchange", minDay: 6);
            int top = g.Denoms.Max();
            g.Fx.HardMath = true;
            Assert.That(g.Denoms.Max(), Is.LessThan(top));
            for (int i = 0; i < 400; i++)
            {
                int left = g.F.Make(new Factory.Spec { Svc = "exchange" }).Payout, n = 0;
                foreach (var d in g.Denoms) { n += left / d; left %= d; }
                Assert.That((left, n <= g.TrayMax), Is.EqualTo((0, true)));
            }
        }

        [Test]
        public void ActiveBoostsAreListed()
        {
            var g = Until(x => Ready(x), minDay: 6);
            g.S.AutofillUntil = 0; g.Fx = new DayFx(); g.MissOne = false; g.SalaryCut = false; g.SalaryMul = 0; g.SwapBtns = false;
            Assert.That(g.Boosts, Is.Empty);
            g.S.AutofillUntil = g.Day; g.Fx.HardMath = true; g.Fx.PatMul = 1.3; g.Fx.BribeX = 1.5;
            var T = g.C.S["camp"]["boosts"];
            Assert.That(g.Boosts, Is.EqualTo(new[] { T["autofill"].Str, T["hardMath"].Str, T["patLess"].Str, T["bribeMore"].Str }));
        }

        [Test]
        public void RumoredClientsLookAsValyaSaid()
        {
            var g = Until(x => x.Day == 6 && x.Phase == Phase.Shift);
            foreach (var k in new[] { "beard", "yhat", "bcap" }) Assert.That(g.F.Special(k).Face, Is.EqualTo("rumor_" + k));
        }

        [Test]
        public void StingIsExplained()
        {
            var g = Until(x => x.Results.Any(r => r.Outcome == Outcome.Sting) && x.Phase == Phase.Scene, null, Bot.Style.Spam, 20, 6);
            Assert.That(g.Scene.Popup, Is.True);
            Assert.That(g.Scene.Title, Is.EqualTo(g.C.S["camp"]["sting"]["title"].Str));
            Assert.That(g.Current, Is.Not.Null, "проверяющий ещё у окошка — с удостоверением");
            g.Choose(0);
            Assert.That(g.Phase, Is.EqualTo(Phase.Shift));
        }

        [Test]
        public void RobberStandsAtTheWindow()
        {
            var g = Until(x => x.Phase == Phase.Scene && x.Scene.Popup && x.EventToday == "robbery", null, Bot.Style.Greedy, 20, 6);
            Assert.That((g.Current?.Face, g.Robbing), Is.EqualTo(("robber", true)));
            g.Choose(0);
            g.Choose(0);
            Assert.That((g.Current, g.Phase), Is.EqualTo(((Client)null, Phase.Shift)));
        }

        [Test]
        public void SharedLinesFollowTheClientsGender()
        {
            // Общие реплики говорят и мужчины, и женщины: слова мужского рода в них — только через «жадный(жадная)»
            var bad = new System.Text.RegularExpressions.Regex(@"(?<![а-яё\[])(жадный|творческий|готов|должен|согласен|уверен|нашёл|забыл|хотел|купил|решил|знал|урвал|выбрал|запомнил|потянул|фотографировался|менял|был|сказал|молодой человек)(?![а-яё(])");
            var g = Data.Value.G;
            var pools = new List<string>();
            void Add(JNode n) { if (n.Str != null) pools.Add(n.Str); else if (n.Raw is List<object>) { foreach (var x in n.Items) Add(x); } else if (n.Raw is Dictionary<string, object>) foreach (var f in n.Fields) Add(f.Value); }
            foreach (var k in new[] { "nervHonest", "seams", "smooth", "q2", "safeItems" }) Add(g[k]);
            foreach (var k in new[] { "ok", "no", "err", "colorWrong", "wrongRefusal", "dealSoft", "dealFraud", "bribeAngry", "bribeComplaint", "bribeOffended", "ask", "askComplaint", "geography" }) Add(g["lines"][k]);
            Add(g["camp"]["invWrong"]); Add(g["camp"]["vipQ2"]);
            Assert.That(pools.Count, Is.GreaterThan(40));
            Assert.That(pools.Where(t => bad.IsMatch(t)), Is.Empty);
        }
    }
}
