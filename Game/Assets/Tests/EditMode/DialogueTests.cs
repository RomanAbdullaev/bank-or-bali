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
    /// <summary>Слова клиента не спорят с игрой: сумма «благодарности» гибкая, документы — как в просьбе, родня — своего пола.</summary>
    public class DialogueTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));
        private static Content Make(bool en) => new Content(Read("game.json"), Read("story.json"), Read("characters.json"), Read("en.json"), en);

        private static Factory Day(Content c, int seed, int day = 9)
        {
            var f = new Factory(c, new Rng(seed), new State { Seed = seed });
            f.MakeRules(day);
            return f;
        }

        private static readonly string[] Services = { "card", "transfer", "exchange", "close" };
        private static JNode Char(Content c, string id) => c.C["chars"].Items.First(x => x["id"].Str == id);

        [Test]
        public void BribeOffersNameNoSum([Values(false, true)] bool en)
        {
            var c = Make(en);
            var lines = c.C["chars"].Items.Select(x => x["bribeLine"].Str)
                .Concat(c.S["camp"]["specials"].Fields.Select(x => x.Value["shadow"].Str))
                .Concat(c.G["q2"].Fields.SelectMany(x => x.Value.Strings()))
                .Concat(c.G["replies"]["offended"].Strings())
                .Concat(c.G["week1"].Fields.SelectMany(d => new[] { "am", "pm" }.SelectMany(h => d.Value[h].Items.Select(x => x["q2"].Str))))
                .Append(c.G["camp"]["vipQ2"].Str).Where(x => !string.IsNullOrEmpty(x)).ToList();
            Assert.That(lines.Count, Is.GreaterThan(40));
            Assert.That(lines.Where(x => Regex.IsMatch(x, @"\d|тысяч|сотн|сотк|двест|трист|пятьс|thousand|hundred", RegexOptions.IgnoreCase)), Is.Empty);
        }

        [Test]
        public void UncleIsAMan([Values(false, true)] bool en, [Values("heir", "o_gena")] string id)
        {
            var c = Make(en);
            for (int seed = 1; seed <= 40; seed++)
            {
                var ch = Char(c, id);
                var who = Day(c, seed).CharClient(ch, Services);
                Assert.That(who.Doc(DocKind.Statement)["name"], Is.EqualTo(ch["alt"].Str));
                Assert.That((who.Passport["name"], who.Fraud), Is.EqualTo((who.Name, "mismatch")));
            }
        }

        [Test]
        public void NobodyBringsAProxy([Values(false, true)] bool en)
        {
            var c = Make(en);
            foreach (var f in new[] { "game.json", "story.json", "characters.json", "en.json" })
                Assert.That(Regex.IsMatch(Read(f), "доверенност|\"poa\"", RegexOptions.IgnoreCase), Is.False, f);
            for (int seed = 1; seed <= 120; seed++)
                foreach (var svc in new[] { "close", "safe" })
                {
                    var honest = Day(c, seed, 18).Make(new Factory.Spec { Svc = svc });
                    Assert.That(honest.Docs.Where(d => d.F("name") != null).Select(d => Txt.Norm(d["name"])).Distinct().Count(), Is.EqualTo(1), svc + " " + seed);
                    var liar = Day(c, seed, 18).Make(new Factory.Spec { Svc = svc, Fraud = "mismatch" });
                    Assert.That(liar.Docs.Where(d => d.F("name") != null).Select(d => Txt.Norm(d["name"])).Distinct().Count(), Is.EqualTo(2), svc + " " + seed);
                    Assert.That(liar.Docs.Count, Is.EqualTo(honest.Docs.Count), svc + " " + seed);
                }
        }

        [Test]
        public void BrothersPassportIsTheBrothers([Values(false, true)] bool en)
        {
            var c = Make(en);
            var ch = Char(c, "zheka");
            var who = Day(c, 5).CharClient(ch, Services);
            Assert.That((who.Passport["name"], who.Doc(DocKind.Form)["name"]), Is.EqualTo((ch["alt"].Str, who.Name)));
        }

        [Test]
        public void SomeoneElsesNameIsOfTheSameGender()
        {
            var c = Make(false);
            for (int seed = 1; seed <= 120; seed++)
            {
                var who = Day(c, seed).Make(new Factory.Spec { Svc = "card", Fraud = "mismatch" });
                Assert.That(Factory.GuessGender(who.Doc(DocKind.Form)["name"]), Is.EqualTo(who.Gender), "seed " + seed);
            }
        }

        [Test]
        public void DocumentsSayWhatTheClientSays([Values(false, true)] bool en)
        {
            var c = Make(en);
            foreach (var ch in c.C["chars"].Items.Where(x => x["amount"].Int > 0))
                for (int seed = 1; seed <= 30; seed++)
                {
                    var f = Day(c, seed);
                    string land = ch["country"].Str;
                    if (ch["trick"].Str == "стоп-лист" && !f.Rules.Stop.Contains(c.CountryByName(land).Id)) continue;
                    var who = f.CharClient(ch, Services);
                    string where = ch["id"].Str + ", seed " + seed;
                    Assert.That(who.Line("hello"), Does.Not.Contain("{"), where);
                    if (ch["hello"].Str.Contains("{amount}")) Assert.That(who.Line("hello"), Does.Contain(Txt.Money(who.Amount)), where);
                    else Assert.That(ch["hello"].Str, Does.Not.Match(@"\d"), where);
                    if (who.Service != "transfer") continue;
                    var form = who.Doc(DocKind.Form);
                    Assert.That((form["amount"], form["country"]), Is.EqualTo((Txt.Money(who.Amount), land)), where);
                    Assert.That(who.Expected["country"], Is.EqualTo(land), where);
                    Assert.That(who.Amount > f.Rules.Limit, Is.EqualTo(ch["trick"].Str == "превышен лимит"), where);
                }
        }

        [Test]
        public void StopListCharacterComesOnlyWhenTheCountryIsBanned()
        {
            var c = Make(false);
            var seen = new HashSet<bool>();
            for (int seed = 1; seed <= 60; seed++)
            {
                var f = Day(c, seed);
                bool banned = f.Rules.Stop.Contains(c.CountryByName(Char(c, "vader")["country"].Str).Id);
                seen.Add(banned);
                Assert.That(f.Avail("Пасхалка", Services, 9).Any(x => x["id"].Str == "vader"), Is.EqualTo(banned));
            }
            Assert.That(seen.Count, Is.EqualTo(2));
        }

        [Test]
        public void TransferRequestHasNoHole()
        {
            var c = Make(false);
            for (int seed = 1; seed <= 40; seed++) Assert.That(Day(c, seed).Make(new Factory.Spec { Svc = "transfer" }).Line("hello"), Does.Not.Contain("  ").And.Not.Contain(" ,"));
        }
    }
}
