using System;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>
    /// Очередь недель 2–4 Unity = прототип: доли услуг, хулиганов, подвохов и персонажей по многим дням
    /// совпадают с tools/parity/day_expected.json (node tools/parity/day_stats.js) с допуском 3 п.п.
    /// </summary>
    public class DayStatsTests
    {
        private static string Root => Path.Combine(Application.dataPath, "..", "..");
        private static string Read(params string[] p) => File.ReadAllText(Path.Combine(Root, Path.Combine(p)));

        [TestCase(2)]
        [TestCase(3)]
        [TestCase(4)]
        public void SameQueueAsPrototype(int week)
        {
            var c = new Content(Read("data", "game.json"), Read("data", "story.json"), Read("data", "characters.json"));
            var got = new Game(c).DayStats(week, 600, 11);
            var want = JNode.Parse(Read("tools", "parity", "day_expected.json"))["week" + week];
            foreach (var key in want.Fields.Select(f => f.Key).Union(got.Keys))
            {
                double js = want[key].Raw is double d ? d : 0, cs = got.TryGetValue(key, out var v) ? v : 0;
                Assert.That(cs, Is.EqualTo(js).Within(key == "perDay" ? 0.01 : 0.03), $"неделя {week}, {key}");
            }
        }
    }
}
