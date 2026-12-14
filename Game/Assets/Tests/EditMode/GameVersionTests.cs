using System.Text.RegularExpressions;
using BankOrBali.Core;
using NUnit.Framework;

namespace BankOrBali.Tests
{
    public class GameVersionTests
    {
        [Test]
        public void VersionIsMajorDotMinor()
        {
            Assert.That(Regex.IsMatch(GameVersion.Value, @"^\d+\.\d+$"), Is.True, GameVersion.Value);
        }

        [Test]
        public void CoreHasNoEngineReference()
        {
            foreach (var name in typeof(GameVersion).Assembly.GetReferencedAssemblies())
                Assert.That(name.Name, Does.Not.StartWith("UnityEngine"), "Core должен быть без UnityEngine");
        }
    }
}
