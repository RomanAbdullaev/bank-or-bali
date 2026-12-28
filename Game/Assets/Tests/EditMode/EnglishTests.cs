using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Английская версия: словарь data/en.json покрывает все тексты, кампания проходится на английском (docs/tech.md «Языки»).</summary>
    public class EnglishTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));
        private static Content Make(bool english) => new Content(Read("game.json"), Read("story.json"), Read("characters.json"), Read("en.json"), english);
        private static readonly Regex Cyr = new Regex("[А-Яа-яЁё]");

        private static IEnumerable<(string Path, string Text)> Texts(object node, string path, HashSet<string> skip)
        {
            if (node is string s) yield return (path, s);
            else if (node is Dictionary<string, object> d)
            {
                foreach (var kv in d)
                    if (skip == null || !skip.Contains(kv.Key))
                        foreach (var t in Texts(kv.Value, path + "/" + kv.Key, skip)) yield return t;
            }
            else if (node is List<object> a)
                for (int i = 0; i < a.Count; i++) foreach (var t in Texts(a[i], path + "/" + i, skip)) yield return t;
        }

        private static IEnumerable<(string Path, string Text)> All(Content c) =>
            Texts(c.G.Raw, "game", null).Concat(Texts(c.S.Raw, "story", null)).Concat(Texts(c.C.Raw, "characters", Content.ServiceKeys)).Where(x => !x.Path.EndsWith("/about"));

        [Test]
        public void EveryTextIsTranslated()
        {
            Assert.That(All(Make(true)).Where(x => Cyr.IsMatch(x.Text)).Select(x => x.Path + ": " + x.Text), Is.Empty, "нет перевода в data/en.json");
        }

        [Test]
        public void PlaceholdersSurvive()
        {
            string Marks(string s) => string.Join(" ", Regex.Matches(s, @"\{\w+\}").Cast<Match>().Select(m => m.Value).Distinct().OrderBy(x => x));
            var ru = All(Make(false)).ToList(); var en = All(Make(true)).ToList();
            Assert.That(en.Count, Is.EqualTo(ru.Count));
            Assert.That(ru.Zip(en, (r, e) => (r, e)).Where(x => Marks(x.r.Text) != Marks(x.e.Text)).Select(x => x.r.Path + ": " + x.e.Text), Is.Empty);
        }

        [Test]
        public void RussianStaysTheSame()
        {
            var plain = new Content(Read("game.json"), Read("story.json"), Read("characters.json"));
            Assert.That(All(Make(false)).Select(x => x.Text), Is.EqualTo(All(plain).Select(x => x.Text)));
        }

        [Test]
        public void NamesKeepTheirGender()
        {
            var ru = Make(false).G["names"].Strings(); var c = Make(true); var en = c.G["names"].Strings();
            Assert.That(en.Distinct().Count(), Is.EqualTo(en.Count));
            for (int i = 0; i < ru.Count; i++) Assert.That(Factory.GuessGender(c.RussianName(en[i])), Is.EqualTo(Factory.GuessGender(ru[i])), en[i]);
        }

        [Test]
        public void SaveMovesBetweenLanguages()
        {
            var ru = Make(false); var en = Make(true);
            string color = ru.G["cardColors"][0].Str, stop = ru.Countries.First(x => x.StopCapable).Name;
            var s = new State { Hero = new Hero { First = "Алёна", Last = "Тучина" }, MemoColor = color, MemoStop = new List<string> { stop } };
            s.Localize(en.Localize);
            Assert.That(Cyr.IsMatch(s.MemoColor + s.MemoStop[0]), Is.False);
            Assert.That(s.Hero.First, Is.EqualTo("Алёна"), "имя героя вписал игрок");
            s.Localize(ru.Localize);
            Assert.That(s.MemoColor + s.MemoStop[0], Is.EqualTo(color + stop));
        }

        /// <summary>Бот проходит кампанию на английском разными стилями: ни одной сырой или русской строки в сценах.</summary>
        [Test]
        public void CampaignPlaysInEnglish([Values] Bot.Style style, [Values(3, 17)] int seed)
        {
            var g = new Game(Make(true));
            g.NewGame(seed);
            new Bot(g, style, seed).Play();
            Assert.That(g.EndingId, Is.Not.Null);
        }

        [Test]
        public void EnglishPicturesHaveRussianOriginals()
        {
            var lost = Directory.GetFiles(Path.Combine(Application.dataPath, "Art", "Gen"), "*-en.png", SearchOption.AllDirectories)
                .Where(f => !File.Exists(f.Replace("-en.png", ".png"))).Select(Path.GetFileName).ToList();
            Assert.That(lost, Is.Empty);
        }
    }
}
