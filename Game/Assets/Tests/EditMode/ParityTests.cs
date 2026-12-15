using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>
    /// Стойка Unity = стойка прототипа: сценарии tools/parity/scenarios.json дают те же реплики, сообщения и числа,
    /// что записал прототип в tools/parity/expected.json (node tools/parity/proto_trace.js).
    /// </summary>
    public class ParityTests
    {
        private static string Root => Path.Combine(Application.dataPath, "..", "..");

        private static IEnumerable<string> Ids()
        {
            foreach (var s in JNode.Parse(File.ReadAllText(Path.Combine(Root, "tools", "parity", "scenarios.json")))["scenarios"].Items) yield return s["id"].Str;
        }

        [TestCaseSource(nameof(Ids))]
        public void SameAsPrototype(string id)
        {
            string dir = Path.Combine(Root, "data");
            var c = new Content(File.ReadAllText(Path.Combine(dir, "game.json")), File.ReadAllText(Path.Combine(dir, "story.json")),
                File.ReadAllText(Path.Combine(dir, "characters.json")));
            var sc = JNode.Parse(File.ReadAllText(Path.Combine(Root, "tools", "parity", "scenarios.json")))["scenarios"].Items.First(s => s["id"].Str == id);
            var want = ParityTrace.FromExpected(JNode.Parse(File.ReadAllText(Path.Combine(Root, "tools", "parity", "expected.json")))[id]);
            Assert.That(new Game(c).RunScenario(sc).ToString(), Is.EqualTo(want.ToString()), id);
        }
    }
}
