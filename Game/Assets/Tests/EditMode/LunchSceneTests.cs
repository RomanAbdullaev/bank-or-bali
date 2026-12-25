using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Кат-сцены обеда (docs/lunch-scenes.md): порядок кадров, говорящие, последствия и наличие картинок.</summary>
    public class LunchSceneTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));

        private static Game Start(string gender, string face)
        {
            var g = new Game(new Content(Read("game.json"), Read("story.json"), Read("characters.json")));
            g.NewGame(1);
            g.CreateHero(gender, "Тест", "Тестов", face);
            g.PreviewLunch("cutlet");
            return g;
        }

        [Test]
        public void CutletGoesShotByShotToChoice()
        {
            var g = Start("m", "m00");
            Assert.That((g.Scene.Pic, g.Scene.Face, g.Scene.Cont), Is.EqualTo(("lunch-cutlet-1", "valya", false)));
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.Scene.Who, g.Scene.Cont), Is.EqualTo(("lunch-cutlet-2", (string)null, false)));
            g.Choose(0);
            Assert.That((g.Scene.Pic, g.Scene.Face, g.Scene.Cont), Is.EqualTo(("lunch-cutlet-2", "npc_rimma", true)));
            Assert.That(g.Scene.Choices.Select(c => c.Label), Is.EqualTo(new[] { "Уступить", "Не уступить" }));
        }

        [TestCase("m", 0, "lunch-cutlet-3a", "Воспитанный.")]
        [TestCase("f", 0, "lunch-cutlet-3a", "Воспитанная.")]
        [TestCase("f", 1, "lunch-cutlet-3b", "Котлета ваша")]
        public void CutletOutcome(string gender, int pick, string pic, string text)
        {
            var g = Start(gender, gender + "00");
            g.Choose(0); g.Choose(0); g.Choose(pick);
            Assert.That(g.Scene.Pic, Is.EqualTo(pic));
            Assert.That(g.Scene.Pages[0], Does.Contain(text));
            Assert.That(g.Scene.Choices.Count, Is.EqualTo(1));
            Assert.That(g.SalaryCut, Is.EqualTo(pick == 1));
        }

        [Test]
        public void HeroSkinFollowsFace()
        {
            Assert.That(Start("m", "m00").HeroSkin, Is.EqualTo("3"));
            Assert.That(Start("f", "f03").HeroSkin, Is.EqualTo("3"));
            Assert.That(Start("f", "f01").HeroSkin, Is.EqualTo("1"));
        }

        [Test]
        public void EveryShotIsDrawn()
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            foreach (var e in JNode.Parse(Read("story.json"))["lunch"]["events"].Items.Where(e => e["shots"].Exists))
            {
                var shots = e["shots"].Items.Concat(e["opts"].Items.SelectMany(o => new[] { o["shot"], o["then"]["shot"], o["else"]["shot"] }).Where(s => s.Exists));
                foreach (var s in shots)
                    for (int f = 0; f < 4; f++)
                    {
                        string p = s["pic"].Str;
                        bool one = File.Exists(Path.Combine(dir, $"{p}_{f}.png"));
                        bool bySkin = Enumerable.Range(1, 4).All(k => File.Exists(Path.Combine(dir, $"{p}-s{k}_{f}.png")));
                        Assert.That(one || bySkin, Is.True, $"{e["id"].Str}: нет кадра {p}_{f}");
                    }
            }
        }
    }
}
