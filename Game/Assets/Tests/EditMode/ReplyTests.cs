using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Ответы клиентов на решения игрока: у персонажа — свои, у остальных — из колод без повторов (docs/stoika.md).</summary>
    public class ReplyTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));
        private static readonly Lazy<Content> Data = new Lazy<Content>(() => new Content(Read("game.json"), Read("story.json"), Read("characters.json")));

        private static IEnumerable<(string Key, List<string> Lines)> Decks()
        {
            foreach (var f in Data.Value.G["replies"].Fields)
                if (f.Key == "ok") foreach (var s in f.Value.Fields) yield return ("ok." + s.Key, s.Value.Strings().ToList());
                else yield return (f.Key, f.Value.Strings().ToList());
        }

        [Test]
        public void EveryOutcomeHasAFullDeck()
        {
            var decks = Decks().ToList();
            Assert.That(decks.Where(d => d.Key != "sting" && d.Lines.Count < 20).Select(d => d.Key), Is.Empty);
            Assert.That(decks.Where(d => d.Key.StartsWith("ok.")).Select(d => d.Key.Substring(3)), Is.EquivalentTo(new[] { "card", "transfer", "exchange", "close", "deposit", "crypto", "safe" }));
            Assert.That(decks.SelectMany(d => d.Lines).GroupBy(l => l).Where(x => x.Count() > 1).Select(x => x.Key), Is.Empty, "одна фраза — в одной колоде");
        }

        [Test]
        public void CharactersAnswerInTheirOwnWords()
        {
            var own = new List<string>();
            var missing = new List<string>();
            foreach (var ch in Data.Value.C["chars"].Items.Where(c => c["kind"].Str != "Постоянный"))
            {
                bool choice = ch["unique"]["mode"].Str == "choice";
                foreach (var k in choice ? new[] { "left" } : new[] { "ok", "no", "err", "left", "deal", "paid", "bribeNo" })
                    if (string.IsNullOrEmpty(ch[k].Str)) missing.Add(ch["id"].Str + "." + k); else own.Add(ch[k].Str);
            }
            Assert.That(missing, Is.Empty);
            Assert.That(own.GroupBy(l => l).Where(x => x.Count() > 1).Select(x => x.Key), Is.Empty);
        }

        /// <summary>Общие фразы не повторяются, пока колода не кончилась: проверка на целых кампаниях.</summary>
        [Test]
        public void SharedLinesDoNotRepeat([Values(Bot.Style.Honest, Bot.Style.Greedy, Bot.Style.Sloppy)] Bot.Style style)
        {
            var decks = Decks().ToDictionary(d => d.Key, d => d.Lines);
            var g = new Game(Data.Value) { WaitLeave = true };
            g.NewGame(4242);
            var bot = new Bot(g, style, 4242);
            var left = new HashSet<string>();
            int seen = 0;
            for (int i = 0; i < 60000 && g.Phase != Phase.Ended; i++)
            {
                bot.Step();
                foreach (var id in g.S.UsedLines) if (left.Add(id)) seen++;
                // Колода началась заново — забыть её прежние фразы
                foreach (var d in decks)
                {
                    var now = g.S.UsedLines.Count(x => x.StartsWith(d.Key + "#"));
                    var was = left.Count(x => x.StartsWith(d.Key + "#"));
                    if (now < was) { Assert.That(was, Is.EqualTo(d.Value.Count), d.Key + ": сброс раньше конца колоды"); left.RemoveWhere(x => x.StartsWith(d.Key + "#") && !g.S.UsedLines.Contains(x)); }
                }
            }
            Assert.That(seen, Is.GreaterThan(30));
        }

        [Test]
        public void UsedLinesAreSaved()
        {
            var s = new State();
            s.UsedLines.Add("no#3");
            Assert.That(State.FromJson(s.ToJson()).UsedLines, Is.EquivalentTo(new[] { "no#3" }));
        }

        /// <summary>Ответ виден три секунды: он должен помещаться в облачко целиком.</summary>
        [Test]
        public void AnswersFitTheBubble()
        {
            var all = Decks().SelectMany(d => d.Lines).ToList();
            var keys = new[] { "ok", "no", "err", "left", "deal", "paid", "bribeNo", "wrong" };
            void Add(JNode n) { foreach (var k in keys) if (!string.IsNullOrEmpty(n[k].Str)) all.Add(n[k].Str); }
            foreach (var ch in Data.Value.C["chars"].Items) Add(ch);
            foreach (var v in Data.Value.G["vip"].Items) Add(v["say"]);
            foreach (var sp in Data.Value.S["camp"]["specials"].Fields.Where(f => f.Key != "beard")) Add(sp.Value);
            var longest = all.SelectMany(l => new[] { Txt.HeroGender(Txt.Genderize(l, "m"), "m"), Txt.HeroGender(Txt.Genderize(l, "f"), "f") }).Where(l => l.Length > 84);
            Assert.That(longest, Is.Empty);
        }
    }
}
