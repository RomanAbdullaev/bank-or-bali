using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Кадры концовок: у каждого экрана свой рисунок, и рисунок соответствует развязке.</summary>
    public class EndingSceneTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));

        private static List<string> Pics(string key, bool warm, int money = 1000, int pick = 0)
        {
            var g = new Game(new Content(Read("game.json"), Read("story.json"), Read("characters.json")));
            g.NewGame(1);
            g.CreateHero("m", "Тест", "Тестов", "m00");
            g.S.Money = money;
            g.S.Flags.Add("bum");
            g.PreviewEnding(key, warm);
            var pics = new List<string> { g.Scene.Pic };
            while (!g.GameOver)
            {
                g.Choose(g.Scene.Choices.Count > 1 ? pick : 0);
                pics.Add(g.Scene.Pic);
            }
            return pics;
        }

        [Test]
        public void EveryScreenHasItsOwnPicture([Values("fired", "thai", "bali", "boss", "month", "free")] string key, [Values] bool warm)
        {
            var pics = Pics(key, warm);
            Assert.That(pics.Distinct().Count(), Is.EqualTo(pics.Count));
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            foreach (var p in pics)
                Assert.That(File.Exists(Path.Combine(dir, p + "_0.png")) || Enumerable.Range(1, 4).All(s => File.Exists(Path.Combine(dir, p + "-s" + s + "_0.png"))), p);
        }

        [TestCase("boss", true, "end-boss-warm")]
        [TestCase("boss", false, "end-boss-sad")]
        [TestCase("thai", true, "end-thai-4")]
        public void LastPictureFollowsFriends(string key, bool warm, string pic) => Assert.That(Pics(key, warm).Last(), Is.EqualTo(pic));

        [TestCase(1000, 0, "end-free-jar", "end-free-bum")]
        [TestCase(1000, 1, "end-free-jar", "end-free-mom")]
        [TestCase(1000, 2, "end-free-jar", "end-free-window")]
        [TestCase(0, 0, "end-free-empty", "end-free-coin")]
        public void JarPictureFollowsMoney(int money, int pick, string jar, string after) =>
            Assert.That(Pics("free", true, money, pick).Skip(3), Is.EqualTo(new[] { jar, after, "end-free-last" }));
    }
}
