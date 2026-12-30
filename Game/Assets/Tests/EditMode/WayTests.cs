using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>Дорога на работу: каждый день другой автобус, другие пассажиры и другие люди у банка.</summary>
    public class WayTests
    {
        private static string Read(string f) => File.ReadAllText(Path.Combine(Application.dataPath, "..", "..", "data", f));
        private static readonly Content C = new Content(Read("game.json"), Read("story.json"), Read("characters.json"));

        private static Game At(int seed, int day)
        {
            var g = new Game(C);
            g.NewGame(seed);
            g.S.Day = day;
            return g;
        }

        [Test]
        public void EveryDayDiffersFromTheDayBefore([Values(1, 7, 12345, -3, int.MaxValue)] int seed)
        {
            for (int day = 1; day < 20; day++)
            {
                var a = At(seed, day).WayToday;
                var b = At(seed, day + 1).WayToday;
                Assert.That((a.Bus != b.Bus, a.Riders != b.Riders, a.Crowd != b.Crowd), Is.EqualTo((true, true, true)), "день " + day);
            }
        }

        [Test]
        public void MonthHasNoRepeatedMorning()
        {
            Assert.That(Enumerable.Range(1, 20).Select(d => At(5, d).WayToday).Distinct().Count(), Is.EqualTo(20));
        }

        [Test]
        public void EveryVariantIsDrawn()
        {
            string dir = Path.Combine(Application.dataPath, "Art", "Gen", "Scenes");
            var need = new List<string>();
            foreach (var p in "ab")
            {
                need.Add("1" + p); need.Add("3" + p);
                for (int c = 0; c < Game.WayBuses; c++) { need.Add($"2{p}-c{c}"); need.Add($"car-1{p}-c{c}"); }
                for (int n = 1; n <= 3; n++) for (int s = 1; s <= 4; s++) { need.Add($"hero-{n}{p}-s{s}"); need.Add($"hero-{n}{p}-lady-s{s}"); }
            }
            for (int i = 0; i < Game.WayRiders; i++) need.Add("ride-r" + i);
            for (int i = 0; i < Game.WayCrowds; i++) need.Add("crowd-p" + i);
            Assert.That(need.SelectMany(n => Enumerable.Range(0, 4).Select(f => $"way-bus-{n}_{f}.png")).Where(f => !File.Exists(Path.Combine(dir, f))), Is.Empty);
        }
    }
}
