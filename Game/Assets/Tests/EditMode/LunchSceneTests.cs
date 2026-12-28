using System;
using System.Collections.Generic;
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

        private static Game Start(string gender, string face, string id = "cutlet", Action<Game> setup = null)
        {
            var g = new Game(new Content(Read("game.json"), Read("story.json"), Read("characters.json")));
            g.NewGame(1);
            g.CreateHero(gender, "Тест", "Тестов", face);
            setup?.Invoke(g);
            g.PreviewLunch(id);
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

        [TestCase("eve-pyramid-1", "f", "f01", "eve-pyramid-1-lady")]
        [TestCase("eve-pyramid-1", "m", "m00", "eve-pyramid-1")]
        [TestCase("eve-debt-1", "f", "f03", "eve-debt-1-lady-s3")]
        [TestCase("eve-debt-1", "m", "m00", "eve-debt-1-s3")]
        [TestCase("eve-board-3a", "f", "f01", "eve-board-3a-s1")]
        [TestCase("eve-bday-2", "f", "f01", "eve-bday-2")]
        public void PictureFollowsHero(string pic, string gender, string face, string want)
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            Assert.That(Start(gender, face).HeroPic(pic, s => File.Exists(Path.Combine(dir, s + ".png"))), Is.EqualTo(want));
        }

        [Test]
        public void HeroSkinFollowsFace()
        {
            Assert.That(Start("m", "m00").HeroSkin, Is.EqualTo("3"));
            Assert.That(Start("f", "f03").HeroSkin, Is.EqualTo("3"));
            Assert.That(Start("f", "f01").HeroSkin, Is.EqualTo("1"));
        }

        /// <summary>Пролистать до выбора, выбрать, вернуть первый экран развязки.</summary>
        private static Scene Outcome(Game g, int pick)
        {
            while (g.Scene.Choices[0].Label == g.C.Ui("continue")) g.Choose(0);
            g.Choose(pick);
            return g.Scene;
        }

        [TestCase(0, "classic", "lunch-boss-3a-classic")]
        [TestCase(1, "classic", "lunch-boss-3b-motley")]
        [TestCase(2, "white", "lunch-boss-3a-white")]
        public void PalychWearsChosenJacket(int pick, string answer, string pic)
            => Assert.That(Outcome(Start("m", "m00", "boss", g => g.S.BossAnswer = answer), pick).Pic, Is.EqualTo(pic));

        [TestCase(90, "lunch-gossip-3a-high")]
        [TestCase(50, "lunch-gossip-3a-mid")]
        [TestCase(10, "lunch-gossip-3a-low")]
        public void GossipShadowFollowsReputation(int rep, string pic)
            => Assert.That(Outcome(Start("f", "f00", "gossip", g => { g.S.Rep = rep; g.S.Money = 500; }), 0).Pic, Is.EqualTo(pic));

        [Test]
        public void GossipIsFreeAfterCinema()
        {
            var g = Start("m", "m00", "gossip", x => { x.S.Money = 500; x.S.Flags.Add("greetedBoss"); });
            g.Choose(0);
            Assert.That(g.Scene.Pages[0], Does.Contain("бесплатно"));
            g.Choose(0);
            Assert.That(g.S.Money, Is.EqualTo(500));
        }

        [Test]
        public void RumorPictureMatchesWords()
        {
            var words = new Dictionary<string, string> { { "beard", "бородой" }, { "yhat", "жёлтой шляпе" }, { "bcap", "синей кепке" } };
            var g = Start("m", "m00", "rumor");
            g.Choose(0);
            string key = g.Scene.Pic.Replace("lunch-rumor-2-", "");
            Assert.That(words.ContainsKey(key), Is.True, g.Scene.Pic);
            Assert.That(g.Scene.Pages[0], Does.Contain(words[key]));
            g.Choose(0);
            Assert.That(g.RumorToday, Is.EqualTo(key));
        }

        [TestCase("m", "такой красотки")]
        [TestCase("f", "такого парня")]
        public void TolikMocksByGender(string gender, string words)
        {
            var g = Start(gender, gender + "00", "tolik_mock");
            g.Choose(0);
            Assert.That(g.Scene.Pages[0], Does.Contain(words));
        }

        [TestCase("cat", 0, 1)]
        [TestCase("cat", 1, 0)]
        [TestCase("granny", 0, 1)]
        [TestCase("pigeons", 0, 1)]
        public void KindnessAddsLife(string id, int pick, int life)
        {
            var g = Start("m", "m00", id);
            Outcome(g, pick);
            Assert.That(g.S.Life, Is.EqualTo(life));
        }

        [Test]
        public void SingleLunchesHaveOwnPictures()
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            var pics = new HashSet<string>();
            var g = Start("m", "m00");
            foreach (var show in g.LunchSingles())
            {
                show();
                Assert.That(File.Exists(Path.Combine(dir, g.Scene.Pic + "_0.png")) || File.Exists(Path.Combine(dir, g.Scene.Pic + "-s1_0.png")), Is.True, g.Scene.Pic);
                Assert.That(g.Scene.Choices.Count, Is.EqualTo(1));
                pics.Add(g.Scene.Pic);
            }
            Assert.That(pics.Count, Is.EqualTo(18), string.Join(", ", pics));
        }

        private static IEnumerable<JNode> Shots(JNode o)
        {
            if (o["shot"].Exists) yield return o["shot"];
            foreach (var k in new[] { "then", "else" })
                if (o[k].Exists) foreach (var s in Shots(o[k])) yield return s;
        }

        /// <summary>У каждого конца варианта — своя развязка: иначе сцена оборвётся на старом экране.</summary>
        private static bool Ends(JNode o) => o["shot"].Exists || (o["then"].Exists && o["else"].Exists && Ends(o["then"]) && Ends(o["else"]));

        [Test]
        public void EveryShotIsDrawn()
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            var lunch = JNode.Parse(Read("story.json"))["lunch"];
            foreach (var e in lunch["events"].Items)
            {
                Assert.That(e["shots"].Items.Count(), Is.EqualTo(2), $"{e["id"].Str}: до выбора два экрана");
                foreach (var o in e["opts"].Items) Assert.That(Ends(o), Is.True, $"{e["id"].Str}: нет развязки у «{o["label"].Str}»");
                foreach (var s in e["shots"].Items.Concat(e["opts"].Items.SelectMany(Shots)))
                {
                    foreach (var say in s["say"].Items.Where(x => x["who"].Exists && x["who"].Str != "boss" && x["who"].Str != "hero"))
                        Assert.That(lunch["npcs"][say["who"].Str].Exists, Is.True, $"{e["id"].Str}: кто такой {say["who"].Str}?");
                    var pics = s["pic"].Str.Contains("{rumorKey}") ? lunch["rumors"].Fields.Select(r => s["pic"].Str.Replace("{rumorKey}", r.Key)) : new[] { s["pic"].Str };
                    foreach (var p in pics)
                        for (int f = 0; f < 4; f++)
                        {
                            bool one = File.Exists(Path.Combine(dir, $"{p}_{f}.png"));
                            bool bySkin = Enumerable.Range(1, 4).All(k => File.Exists(Path.Combine(dir, $"{p}-s{k}_{f}.png")));
                            Assert.That(one || bySkin, Is.True, $"{e["id"].Str}: нет кадра {p}_{f}");
                        }
                }
            }
        }
    }
}
