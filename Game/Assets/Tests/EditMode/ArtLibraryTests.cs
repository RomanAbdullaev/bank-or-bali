using System.IO;
using System.Linq;
using BankOrBali.View;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace BankOrBali.Tests
{
    /// <summary>Кадры кат-сцен грузятся по надобности: имена и английские варианты работают как раньше, память не растёт.</summary>
    public class ArtLibraryTests
    {
        private ArtLibrary _art;
        private static string[] Names(string pattern) => Directory.GetFiles(Path.Combine(Application.dataPath, "Art", "Gen"), pattern, SearchOption.AllDirectories)
            .Select(Path.GetFileNameWithoutExtension).ToArray();

        [SetUp] public void Load() => _art = Object.Instantiate(AssetDatabase.LoadAssetAtPath<ArtLibrary>("Assets/Art/ArtLibrary.asset"));
        [TearDown] public void Drop() => Object.DestroyImmediate(_art);

        [TestCase("lunch-mirror-2_3", "lunch-mirror-2")]
        [TestCase("way-bus-1a_0-en", "way-bus-1a-en")]
        [TestCase("dawn-sky-3", null)]
        [TestCase("frame1_b2x", null)]
        public void PackIsNameWithoutFrame(string sprite, string key) => Assert.That(ScenePack.KeyOf(sprite), Is.EqualTo(key));

        [Test]
        public void EveryPictureIsKnown() => Assert.That(Names("*.png").Where(n => !_art.Has(n)), Is.Empty);

        [Test]
        public void LibraryKeepsNoSceneFrames() => Assert.That(_art.Sprites.Where(s => _art.SceneFrames.Contains(s.name)), Is.Empty);

        [Test]
        public void EveryPackHoldsItsFrames()
        {
            // По ссылкам, без загрузки картинок
            var bad = _art.SceneFrames.GroupBy(ScenePack.KeyOf).Where(g => !AssetDatabase.GetDependencies("Assets/Resources/Scenes/" + g.Key + ".asset", false)
                .Where(p => p.EndsWith(".png")).Select(Path.GetFileNameWithoutExtension).OrderBy(n => n).SequenceEqual(g.OrderBy(n => n))).Select(g => g.Key);
            Assert.That(bad, Is.Empty);
        }

        [Test]
        public void EnglishPictureReplacesRussian()
        {
            string en = _art.SceneFrames.First(n => n.EndsWith("_0-en")), ru = en.Substring(0, en.Length - 3);
            Assert.That(_art.Get(ru).name, Is.EqualTo(ru));
            _art.English = true;
            Assert.That(_art.Get(ru).name, Is.EqualTo(en));
            string common = _art.SceneFrames.First(n => n.EndsWith("_0") && !_art.Has(n + "-en"));
            Assert.That(_art.Get(common).name, Is.EqualTo(common));
        }

        [Test]
        public void OldPacksAreUnloadedButShownOneStays()
        {
            var first = _art.SceneFrames.Where(n => n.EndsWith("_0")).Take(ArtLibrary.KeepPacks * 3).ToArray();
            var go = new GameObject("Pic", typeof(RectTransform));
            try
            {
                var img = go.AddComponent<Image>();
                img.sprite = _art.Get(first[0]);
                _art.Shown(img, img.sprite);
                foreach (var n in first) Assert.That(_art.Get(n).name, Is.EqualTo(n));
                Assert.That(_art.LoadedPacks, Is.EqualTo(ArtLibrary.KeepPacks));
                Assert.That(img.sprite != null && img.sprite.texture != null, Is.True, "картинка на экране выгружена");
                Assert.That(_art.Get(first[1]).texture.width, Is.GreaterThan(0), "выгруженная картинка загружается снова");
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
