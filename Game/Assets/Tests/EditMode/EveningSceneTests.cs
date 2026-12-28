using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Вечерние кат-сцены (docs/evening-scenes.md): кадры, говорящие, последствия, пол героя.</summary>
    public class EveningSceneTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));

        private static Game Start(string gender)
        {
            var g = new Game(new Content(Read("game.json"), Read("story.json"), Read("characters.json")));
            g.NewGame(1);
            g.CreateHero(gender, "Тест", "Тестов", gender + "00");
            g.S.Money = 1000;
            return g;
        }

        private static Game Outcome(string gender, string id, int pick)
        {
            var g = Start(gender);
            g.PreviewEvening(id);
            while (g.Scene.Choices.Count == 1) g.Choose(0);
            g.Choose(pick);
            return g;
        }

        private static void ToSleep(Game g)
        {
            while (!g.AtSleep) g.Choose(0);
        }

        [TestCase("m", "eve-flood-3a-f", "npc_neigh", "Соседка сверху")]
        [TestCase("f", "eve-flood-3a-m", "npc_neigh_m", "Сосед сверху")]
        public void NeighbourIsOfOppositeGender(string gender, string pic, string face, string who)
        {
            var g = Outcome(gender, "hFlood", 0);
            Assert.That((g.Scene.Pic, g.Scene.Face, g.Scene.Who), Is.EqualTo((pic, face, who)));
            ToSleep(g);
            Assert.That(g.S.Life, Is.EqualTo(3));
            Assert.That(g.S.Flags.Contains("neighbor"), Is.True);
        }

        [TestCase("m", "Соседка видела", "«Козёл»")]
        [TestCase("f", "Сосед видел", "«Коза»")]
        public void NoteEndsRomance(string gender, string who, string word)
        {
            var g = Start(gender);
            g.PreviewNote();
            Assert.That(g.Scene.Pic, Is.EqualTo("eve-flood-note"));
            Assert.That(g.Scene.Pages[0], Does.Contain(who).And.Contain(word));
            Assert.That(g.S.Flags.Contains("neighbor"), Is.False);
            g.Choose(0);
            Assert.That(g.Scene.Choices.Count, Is.EqualTo(4), "после записки — выбор вечера");
        }

        [TestCase("tiramisu", 0)]
        [TestCase("turkey", 1)]
        [TestCase("burger", 2)]
        public void CookingSucceeds(string dish, int pick)
        {
            var g = Outcome("m", "hCook", pick);
            while (g.CookStep != null)
            {
                Assert.That(g.Scene.Pic, Is.EqualTo("eve-cook-game"));
                g.Choose(g.Scene.Choices.FindIndex(c => c.Label == g.CookStep));
            }
            Assert.That((g.Scene.Pic, g.S.Life, g.AtSleep), Is.EqualTo(("eve-cook-3a-" + dish, 1, true)));
            Assert.That(g.S.Vals["dish"], Is.EqualTo(dish));
        }

        [Test]
        public void CookingFails()
        {
            var g = Outcome("f", "hCook", 0);
            g.Choose(g.Scene.Choices.FindIndex(c => c.Label != g.CookStep));
            Assert.That((g.Scene.Pic, g.S.Life, g.AtSleep, g.CookStep), Is.EqualTo(("eve-cook-3b", 1, true, (string)null)));
            Assert.That(g.S.Vals.ContainsKey("dish"), Is.False);
        }

        [Test]
        public void SleepStartsNextDayAndDreamDoesNotStick()
        {
            var g = Outcome("m", "hSeries", 1);
            Assert.That((g.Scene.Pic, g.Dream), Is.EqualTo(("eve-series-3b", false)));
            int day = g.Day;
            g.Choose(0);
            Assert.That(g.Day, Is.EqualTo(day + 1));
        }

        [Test]
        public void InvitedPremiereMentionsTicket()
        {
            var g = Start("m");
            g.PreviewEvening("kBlock", true);
            Assert.That(g.Scene.Pages[0], Does.Contain("Лёшин билет"));
            Assert.That(g.S.Money, Is.EqualTo(1000), "по приглашению — бесплатно");
            g = Start("m");
            g.PreviewEvening("kBlock");
            Assert.That(g.Scene.Pages[0], Does.StartWith("Премьера"));
            Assert.That(g.S.Money, Is.EqualTo(900));
        }

        [TestCase("m", "eve-date-2-f", "npc_date_f", "Незнакомка")]
        [TestCase("f", "eve-date-2-m", "npc_date_m", "Незнакомец")]
        public void DateIsOfOppositeGender(string gender, string pic, string face, string who)
        {
            var g = Start(gender);
            g.PreviewEvening("kDate");
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.Scene.Face, g.Scene.Who), Is.EqualTo((pic, face, who)));
        }

        [TestCase(0, "eve-date-3a", 3)]
        [TestCase(1, "eve-date-3b", 1)]
        public void DateOutcome(int pick, string pic, int life)
        {
            var g = Outcome("m", "kDate", pick);
            Assert.That((g.Scene.Pic, g.S.Life, g.S.Forced.Contains("smoke|tolik_mock")), Is.EqualTo((pic, life, pick == 1)));
        }

        [TestCase("m", "eve-swiper-2-f", "npc_match_f")]
        [TestCase("f", "eve-swiper-2-m", "npc_match_m")]
        public void MatchIsOfOppositeGender(string gender, string pic, string face)
        {
            var g = Start(gender);
            g.PreviewEvening("cSwiper");
            Assert.That(g.Scene.Pic, Is.EqualTo(pic.Replace("-2-", "-1-")));
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.Scene.Face, g.Scene.Who), Is.EqualTo((pic, face, "Мэтч из «Свайпера»")));
            ToSleep(g);
            Assert.That((g.Scene.Pic, g.S.Life, g.S.Flags.Contains("swiperDate")), Is.EqualTo(("eve-swiper-3", 3, true)));
        }

        [TestCase("m", "door", "Ты выходишь в неё сам —")]
        [TestCase("f", "door", "Ты выходишь в неё сама —")]
        [TestCase("m", "beach", "пустой телефон")]
        [TestCase("m", "office", "табличку с твоим именем")]
        [TestCase("m", "box", "Береги фикус")]
        [TestCase("m", "mug", "Большую кружку")]
        public void FortuneDrawsItsProphecy(string gender, string key, string text)
        {
            var g = Start(gender);
            g.PreviewFate(key);
            int money = g.S.Money;
            g.PreviewEvening("cFortune");
            g.Choose(0);
            Assert.That(g.Scene.Choices[0].Label, Is.EqualTo("Заплатить 100"));
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.S.Money), Is.EqualTo(("eve-fortune-3a-" + key, money - 100)));
            Assert.That(g.Scene.Pages[0], Does.Contain(text));
        }

        [Test]
        public void FortuneIsFreeFromValya()
        {
            var g = Start("m");
            g.PreviewEvening("cFortune", true);
            g.Choose(0);
            Assert.That(g.Scene.Pages[0], Does.Contain("От Валентины"));
            Assert.That(g.Scene.Choices[0].Label, Is.EqualTo("Послушать"));
            g.Choose(0);
            Assert.That(g.S.Money, Is.EqualTo(1000));
        }

        [TestCase(false, "eve-recog-3a", 2)]
        [TestCase(true, "eve-recog-3b", 0)]
        public void RecognitionDependsOnShift(bool bad, string pic, int life)
        {
            var g = Start("m");
            if (bad) g.PreviewBadDay();
            g.PreviewEvening("cRecog");
            while (g.Scene.Choices[0].Label != "Признаться") g.Choose(0);
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.S.Life), Is.EqualTo((pic, life)));
        }

        /// <summary>У каждого конца варианта — своя развязка или мини-игра.</summary>
        private static bool Ends(JNode o) => o["shot"].Exists || o["do"].Items.Any(q => q["cook"].Exists) || (o["then"].Exists && o["else"].Exists && Ends(o["then"]) && Ends(o["else"]));

        private static System.Collections.Generic.IEnumerable<JNode> EndShots(JNode o)
        {
            if (o["shot"].Exists) yield return o["shot"];
            foreach (var k in new[] { "then", "else" })
                if (o[k].Exists) foreach (var s in EndShots(o[k])) yield return s;
        }

        [Test]
        public void FriendsCallWhenNowhereToGo()
        {
            var g = Start("m");
            g.PreviewTreat();
            Assert.That((g.Scene.Pic, g.Scene.Choices.Count), Is.EqualTo(("eve-treat-1", 1)));
            g.Choose(0);
            Assert.That(g.Treat, Is.True);
            Assert.That(g.Scene.Pic, Does.StartWith("eve-debt").Or.StartWith("eve-kitchen").Or.StartWith("eve-board"));
        }

        [Test]
        public void FriendsTreatOnlyToFreeEvenings()
        {
            var g = Start("m");
            g.Treat = true;
            Assert.That(g.EveAvail("friends").Select(e => e["id"].Str), Is.EquivalentTo(new[] { "fDebt", "fKitchen", "fBoard" }));
        }

        [TestCase(true)]
        [TestCase(false)]
        public void LoanIsAlwaysYourOwnMoney(bool treat)
        {
            var g = Start("m");
            g.PreviewEvening("fDebt", treat);
            while (g.Scene.Choices.Count == 1) g.Choose(0);
            g.Choose(0);
            Assert.That(g.S.Money, Is.EqualTo(900));
        }

        [Test]
        public void PyramidTakesExactlyHundred()
        {
            var g = Outcome("m", "fPyramid", 0);
            Assert.That((g.Scene.Pic, g.S.Money), Is.EqualTo(("eve-pyramid-4a", 900)));
        }

        [TestCase("home", 6)]
        [TestCase("cinema", 6)]
        [TestCase("cafe", 6)]
        [TestCase("friends", 5)]
        public void EveryEveningIsDrawn(string place, int count)
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            var eve = JNode.Parse(Read("story.json"))["evening"];
            var home = eve["events"].Items.Where(e => e["place"].Str == place).ToList();
            var g = Start("m");
            Assert.That(home.Count, Is.EqualTo(count));
            foreach (var e in home)
            {
                string id = e["id"].Str;
                Assert.That(e["shots"].Items.Count(), Is.EqualTo(id == "fBday" ? 4 : id == "fPyramid" ? 3 : 2), id);
                foreach (var o in e["opts"].Items) Assert.That(Ends(o), Is.True, $"{id}: нет развязки у «{o["label"].Str}»");
                foreach (var say in e["shots"].Items.Concat(e["opts"].Items.SelectMany(EndShots)).SelectMany(s => s["say"].Items).Where(s => s["who"].Exists && s["who"].Str != "hero" && s["who"].Str != "boss"))
                    Assert.That(eve["npcs"][say["who"].Str].Exists, Is.True, $"{id}: кто такой {say["who"].Str}?");
                foreach (var p in g.EvePics(id).Append("eve-flood-note").Append("eve-treat-1"))
                    for (int f = 0; f < 4; f++)
                        Assert.That(File.Exists(Path.Combine(dir, $"{p}_{f}.png")) || Enumerable.Range(1, 4).All(k => File.Exists(Path.Combine(dir, $"{p}-s{k}_{f}.png"))), Is.True, $"{id}: нет кадра {p}_{f}");
            }
        }
    }
}
