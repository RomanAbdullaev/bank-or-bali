using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Вся кампания (4 недели, 20 дней, концовки) проходится ботом разных стилей без зависаний и сырых шаблонов.</summary>
    public class CampaignTests
    {
        private static Content Load()
        {
            string dir = Path.Combine(Application.dataPath, "..", "..", "data");
            return new Content(File.ReadAllText(Path.Combine(dir, "game.json")), File.ReadAllText(Path.Combine(dir, "story.json")),
                File.ReadAllText(Path.Combine(dir, "characters.json")));
        }

        [TestCase(Bot.Style.Honest, "boss")]
        [TestCase(Bot.Style.Greedy, "bali")]
        [TestCase(Bot.Style.Walker, "ownlife")]
        [TestCase(Bot.Style.Sloppy, "employee")]
        public void StyleReachesItsEnding(Bot.Style style, string ending)
        {
            var c = Load();
            for (int seed = 1; seed <= 3; seed++)
            {
                var g = new Game(c);
                g.NewGame(seed * 1013);
                Assert.That(new Bot(g, style, seed).Play(), Is.EqualTo(ending), $"{style}, seed {seed}");
            }
        }

        [Test]
        public void AnyStyleFinishes()
        {
            var c = Load();
            foreach (Bot.Style style in System.Enum.GetValues(typeof(Bot.Style)))
            {
                var g = new Game(c);
                g.NewGame(77);
                Assert.That(new Bot(g, style, 5).Play(), Is.Not.Null, style.ToString());
            }
        }

        [Test]
        public void TrialEndsAfterTrainingWeek()
        {
            var c = Load();
            foreach (Bot.Style style in System.Enum.GetValues(typeof(Bot.Style)))
            {
                var g = new Game(c) { TrialOnly = true };
                g.NewGame(31);
                Assert.That(new Bot(g, style, 3).Play(), Is.EqualTo("trial"), style.ToString());
                Assert.That(g.Day, Is.EqualTo(5), style.ToString());
                Assert.That(g.GameOver, Is.True, style.ToString());
            }
        }

        [Test]
        public void LeaveButtonEndsHalves()
        {
            // Как в игре: половина дня ждёт «Отправиться на перерыв» / «Отправиться домой», а не кончается сама
            var c = Load();
            foreach (Bot.Style style in System.Enum.GetValues(typeof(Bot.Style)))
            {
                var g = new Game(c) { TrialOnly = true, WaitLeave = true };
                g.NewGame(31);
                Assert.That(new Bot(g, style, 3).Play(), Is.EqualTo("trial"), style.ToString());
                Assert.That(g.Day, Is.EqualTo(5), style.ToString());
            }
            var w = new Game(c) { WaitLeave = true };
            w.NewGame(7);
            Assert.That(new Bot(w, Bot.Style.Honest, 1).Play(), Is.Not.Null, "полная кампания с кнопкой ухода");
        }

        [Test]
        public void HonestFirstAnswerIsNotAHurryHint()
        {
            // Плейтест (Q352): «Я спешу…» звучит как намёк на «благодарность» — честный (и строгий, и подкупный)
            // не говорит так на первый вопрос, иначе игрок предлагает и получает отказ с уходом клиента
            var c = Load();
            int asked = 0;
            for (int seed = 1; seed <= 40; seed++)
            {
                var g = new Game(c) { TrialOnly = true };
                g.NewGame(seed);
                var bot = new Bot(g, Bot.Style.Honest, seed);
                int guard = 0;
                while (g.Phase != Phase.Ended && guard++ < 20000)
                {
                    var cur = g.Current;
                    if (g.Phase == Phase.Shift && cur != null && cur.Honest && !cur.Vip && cur.Lesson == null && !g.InLesson
                        && cur.Asked == 0 && !g.Busy && g.Mode == Mode.Normal && g.Day >= 3)
                    {
                        g.Ask();
                        if (cur.Asked != 1) { bot.Step(); continue; }
                        asked++;
                        StringAssert.DoesNotContain("спеш", g.Speech.ToLowerInvariant(), $"сид {seed}, день {g.Day}, {cur.Name}");
                    }
                    bot.Step();
                }
            }
            Assert.That(asked, Is.GreaterThan(100), "тест действительно спрашивал честных");
        }

        [Test]
        public void PalychTalksAboutTheMiniGameWhileItIsOpen()
        {
            // Плейтест: в уроках карты и обмена Палыч твердил «Жми «Выполнить»», когда мини-игра уже открыта
            var c = Load();
            var g = new Game(c) { TrialOnly = true };
            g.NewGame(1);
            var bot = new Bot(g, Bot.Style.Honest, 1);
            // Реплика, сказанная, пока открыта мини-игра урока
            var said = new Dictionary<Mini, string>();
            g.OnSpeech = line => { if (g.InLesson && g.Mode == Mode.Mini && !said.ContainsKey(g.Mini)) said[g.Mini] = line; };
            int guard = 0;
            while (g.Day <= 3 && g.Phase != Phase.Ended && guard++ < 20000) bot.Step();
            said.TryGetValue(Mini.CardColor, out var card);
            said.TryGetValue(Mini.Cash, out var cash);
            Assert.That(card, Is.EqualTo("Глянь в заявление: какой цвет — такую карту и жми."));
            Assert.That(cash, Is.EqualTo("Отсчитывай. Сумма в лотке должна совпасть копейка в копейку. Потом «ВЫДАТЬ»."));
        }

        [Test]
        public void SaveRoundTrip()
        {
            var c = Load();
            var g = new Game(c);
            g.NewGame(42);
            var bot = new Bot(g, Bot.Style.Honest, 1);
            while (g.Day < 7 && g.Phase != Phase.Ended) bot.Step();
            var json = g.S.ToJson();
            var back = State.FromJson(json);
            Assert.That(back.ToJson(), Is.EqualTo(json));
            Assert.That(back.Day, Is.EqualTo(g.S.Day));
            var g2 = new Game(c);
            g2.Load(back);
            Assert.That(g2.Phase, Is.Not.EqualTo(Phase.Title));
        }

        /// <summary>«Продолжить» возвращает то же утро: вчерашний вечер не теряется, проверка ЦБ не проходит дважды.</summary>
        [Test]
        public void ContinueReplaysTheSameMorning()
        {
            var c = Load();
            int checks = 0;
            foreach (var style in new[] { Bot.Style.Honest, Bot.Style.Greedy, Bot.Style.Spam, Bot.Style.Walker })
            {
                var g = new Game(c) { WaitLeave = true };
                g.NewGame(311);
                var bot = new Bot(g, style, 4);
                int seq = -1;
                for (int i = 0; i < 100000 && g.Phase != Phase.Ended && !g.GameOver; i++)
                {
                    bot.Step();
                    if (g.SaveSeq == seq || g.GameOver) continue;
                    seq = g.SaveSeq; checks++;
                    var back = new Game(c) { WaitLeave = true };
                    back.Load(State.FromJson(g.SaveJson));
                    Assert.That(back.S.ToJson(), Is.EqualTo(g.S.ToJson()), $"{style}, день {g.Day}");
                    Assert.That(back.Scene?.Pages, Is.EqualTo(g.Scene?.Pages), $"{style}, день {g.Day}: брифинг");
                    Assert.That(back.Boosts, Is.EqualTo(g.Boosts), $"{style}, день {g.Day}: эффекты дня");
                }
            }
            Assert.That(checks, Is.GreaterThan(50));
        }

        /// <summary>Разговорились с дипломатом — ревизор придёт, даже если остальные события смены уже были, и только один раз.</summary>
        [Test]
        public void PromisedInspectorComesOnce()
        {
            var c = Load();
            var g = new Game(c) { WaitLeave = true };
            g.NewGame(21);
            var bot = new Bot(g, Bot.Style.Honest, 2);
            var days = new HashSet<int>();
            for (int i = 0; i < 100000 && g.Day < 16 && g.Phase != Phase.Ended; i++)
            {
                if (g.Day == 11 && g.Phase == Phase.Scene && g.S.CbFrom == 0 && days.Count == 0)
                {
                    foreach (var k in new[] { "light", "journalist", "boss", "robbery" }) g.S.UsedShift.Add(k);
                    g.S.RobberyDone = true; g.S.CbFrom = 12; g.S.CbTo = 13;
                }
                if (g.EventToday == "cb") days.Add(g.Day);
                bot.Step();
            }
            Assert.That(days, Is.EqualTo(new[] { 12 }));
        }

        /// <summary>События смены обновляются каждую неделю: внутри недели без повторов, ограбление — раз за игру.</summary>
        [Test]
        public void ShiftEventsRenewEveryWeek()
        {
            var c = Load();
            int robberies = 0;
            for (int seed = 1; seed <= 12; seed++)
            {
                var g = new Game(c) { WaitLeave = true };
                g.NewGame(seed);
                var bot = new Bot(g, Bot.Style.Honest, seed);
                var seen = new Dictionary<int, string>();
                for (int i = 0; i < 100000 && g.Phase != Phase.Ended; i++)
                {
                    if (g.EventToday != null) seen[g.Day] = g.EventToday;
                    bot.Step();
                }
                Assert.That(g.Day, Is.EqualTo(20), $"зерно {seed}: дошли до конца");
                foreach (int week in new[] { 2, 3, 4 })
                {
                    var types = seen.Where(x => (x.Key - 1) / 5 + 1 == week).Select(x => x.Value).ToList();
                    Assert.That(types, Is.Unique, $"зерно {seed}, неделя {week}: повтор внутри недели");
                    Assert.That(types, Is.SupersetOf(new[] { "light", "journalist", "boss" }), $"зерно {seed}, неделя {week}");
                }
                int rob = seen.Values.Count(x => x == "robbery"); robberies += rob;
                Assert.That(rob, Is.LessThanOrEqualTo(1), $"зерно {seed}: ограбление раз за игру");
            }
            Assert.That(robberies, Is.GreaterThan(0));
        }

        /// <summary>День 4: сначала брифинг Палыча, а Илюха подходит уже к рабочему месту и говорит репликами у окна.</summary>
        [Test]
        public void DayFourBriefingFirstThenIlyaAtTheWindow()
        {
            var c = Load();
            var g = new Game(c) { TrialOnly = true, WaitLeave = true };
            g.NewGame(5);
            var bot = new Bot(g, Bot.Style.Honest, 3);
            for (int i = 0; i < 20000 && g.Day < 4; i++) bot.Step();
            Assert.AreEqual(4, g.Day);
            Assert.AreEqual("palych", g.Scene.Face, "первым в день 4 говорит Палыч");
            g.Choose(0);
            Assert.AreEqual(Phase.Shift, g.Phase, "после брифинга — сразу смена");
            Assert.AreEqual("ilya", g.Current?.Face, "к окну подошёл Илюха");
            int waiting = g.Waiting;
            StringAssert.Contains("Серёгу", g.Speech);
            g.Next();
            StringAssert.Contains("с оглядкой", g.Speech);
            g.Next();
            Assert.IsNull(g.Current, "Илюха ушёл");
            Assert.AreEqual(waiting, g.Waiting, "очередь не изменилась");
            Assert.AreEqual(0, g.Results.Count, "Илюха — не клиент");
            Assert.IsTrue(g.CanCallNext);
        }

        /// <summary>Без света лампа не работает, купюры не проверить — клиенты с обменом ждут, пока свет не вернётся.</summary>
        [Test]
        public void BlackoutNeverSendsBillsToTheDesk()
        {
            var c = Load();
            int served = 0, blackouts = 0;
            for (int seed = 1; seed <= 25; seed++)
            {
                var g = new Game(c) { WaitLeave = true };
                g.NewGame(seed * 17);
                var bot = new Bot(g, Bot.Style.Honest, seed);
                Client last = null; bool was = false;
                g.OnSpeech = line =>
                {
                    if (g.LightOut && !was) blackouts++;
                    was = g.LightOut;
                    if (!g.LightOut || g.Current == null || g.Current == last) return;
                    last = g.Current; served++;
                    Assert.IsTrue(last.Vip || last.Bills.Count == 0, $"seed {seed}, день {g.Day}: без света пришёл обмен");
                };
                bot.Play();
            }
            Assert.Greater(blackouts, 5);
            Assert.Greater(served, 5);
        }

        /// <summary>Обновку в кабинете Палыч объявляет на ближайшем брифинге; брифинг недели 2 не повторяет памятку и пятницу.</summary>
        [Test]
        public void PalychAnnouncesUpgradesAndDoesNotRepeatHimself()
        {
            var c = Load();
            var g = new Game(c) { WaitLeave = true };
            g.NewGame(5);
            var bot = new Bot(g, Bot.Style.Honest, 3);
            string monday = null; bool had = false, told = false; int seen = -1;
            for (int i = 0; i < 100000 && g.Day <= 10 && g.Phase != Phase.Ended; i++)
            {
                if (g.Phase == Phase.Scene && g.Scene.Title.Contains("БРИФИНГ") && g.Scene.Seq != seen)
                {
                    seen = g.Scene.Seq;
                    string text = string.Join("\n", g.Scene.Pages);
                    if (g.Day == 6) { monday = text; Assert.LessOrEqual(g.Scene.Pages.Count, 2, text); }
                    if (g.Day == 6) StringAssert.Contains("три клиента из восьми", text);
                    if (g.S.Coffee && !had) { had = true; told = text.ToLowerInvariant().Contains("кофемашин"); }
                }
                else if (g.Phase == Phase.Scene)
                    foreach (var line in g.Scene.Info.Concat(g.Scene.Pages))
                        StringAssert.DoesNotContain("Кофемашина", line, "об обновке говорит только Палыч на брифинге: " + g.Scene.Title);
                bot.Step();
            }
            Assert.IsNotNull(monday);
            StringAssert.DoesNotContain("Памятка на сегодня", monday);
            StringAssert.DoesNotContain("Сто в день", c.S["w1End"]["teaser"].Str);
            Assert.IsTrue(had, "кофемашина появилась");
            Assert.IsTrue(told, "Палыч сказал про кофемашину на следующем брифинге");
        }

        [Test]
        public void IntroTellsTheSynopsisInFiveSlides()
        {
            var c = Load();
            var intro = c.G["title"]["intro"].Strings();
            Assert.AreEqual(5, intro.Count);
            string all = string.Join("\n", intro);
            foreach (var word in new[] { "Серогорск", "ЧестноБанк", "отдел обслуживания клиентов", "Аркадий Палыч", "испытательная" }) StringAssert.Contains(word, all);
        }

        [Test]
        public void SceneTextsHaveNoRawTemplates()
        {
            var c = Load();
            var g = new Game(c);
            g.NewGame(9);
            var bot = new Bot(g, Bot.Style.Sloppy, 2);
            int guard = 0;
            while (g.Phase != Phase.Ended && guard++ < 200000)
            {
                if (g.Phase == Phase.Scene && g.Scene != null)
                    foreach (var t in g.Scene.Pages.Concat(g.Scene.Choices.Select(x => x.Label)))
                        Assert.That(t, Does.Not.Contain("{").And.Not.Contain("(а)"), t);
                bot.Step();
            }
        }
    }
}
