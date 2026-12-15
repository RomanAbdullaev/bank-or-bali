using System.Collections.Generic;
using System.IO;
using BankOrBali.Core;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    /// <summary>
    /// События обеда и вечера Unity = прототип: для каждого события, состояния и случайности из tools/parity/events.json
    /// реплика, подписи, текст исхода и состояние после выбора совпадают с events_expected.json (node tools/parity/events_trace.js).
    /// </summary>
    public class EventParityTests
    {
        private static string Root => Path.Combine(Application.dataPath, "..", "..");
        private static Dictionary<string, string> _got;
        private static JNode _want;

        private static string Read(params string[] p) => File.ReadAllText(Path.Combine(Root, Path.Combine(p)));

        private static IEnumerable<string> Keys()
        {
            foreach (var kv in JNode.Parse(Read("tools", "parity", "events_expected.json")).Fields) yield return kv.Key;
        }

        [TestCaseSource(nameof(Keys))]
        public void SameAsPrototype(string key)
        {
            if (_got == null)
            {
                var c = new Content(Read("data", "game.json"), Read("data", "story.json"), Read("data", "characters.json"));
                _got = new Game(c).EventParity(JNode.Parse(Read("tools", "parity", "events.json")));
                _want = JNode.Parse(Read("tools", "parity", "events_expected.json"));
            }
            Assert.That(_got.TryGetValue(key, out var got) ? got : "<нет случая>", Is.EqualTo(_want[key].Str), key);
        }

        [Test]
        public void SameCaseCount()
        {
            var c = new Content(Read("data", "game.json"), Read("data", "story.json"), Read("data", "characters.json"));
            Assert.That(new Game(c).EventParity(JNode.Parse(Read("tools", "parity", "events.json"))).Count, Is.EqualTo(JNode.Parse(Read("tools", "parity", "events_expected.json")).Count));
        }
    }
}
