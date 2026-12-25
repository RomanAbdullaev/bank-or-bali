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
        public void EveryHomeEveningIsDrawn()
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            var eve = JNode.Parse(Read("story.json"))["evening"];
            var home = eve["events"].Items.Where(e => e["place"].Str == "home").ToList();
            var g = Start("m");
            Assert.That(home.Count, Is.EqualTo(6));
            foreach (var e in home)
            {
                string id = e["id"].Str;
                Assert.That(e["shots"].Items.Count(), Is.EqualTo(2), id);
                foreach (var o in e["opts"].Items) Assert.That(o["shot"].Exists || o["do"].Items.Any(q => q["cook"].Exists), Is.True, $"{id}: нет развязки у «{o["label"].Str}»");
                foreach (var say in e["shots"].Items.Concat(e["opts"].Items.Where(o => o["shot"].Exists).Select(o => o["shot"])).SelectMany(s => s["say"].Items).Where(s => s["who"].Exists && s["who"].Str != "hero"))
                    Assert.That(eve["npcs"][say["who"].Str].Exists, Is.True, $"{id}: кто такой {say["who"].Str}?");
                foreach (var p in g.EvePics(id).Append("eve-flood-note"))
                    for (int f = 0; f < 4; f++)
                        Assert.That(File.Exists(Path.Combine(dir, $"{p}_{f}.png")) || Enumerable.Range(1, 4).All(k => File.Exists(Path.Combine(dir, $"{p}-s{k}_{f}.png"))), Is.True, $"{id}: нет кадра {p}_{f}");
            }
        }
    }
}
