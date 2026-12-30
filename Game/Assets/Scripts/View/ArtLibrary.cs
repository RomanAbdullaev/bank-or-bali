using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using Debug = UnityEngine.Debug;

namespace BankOrBali.View
{
    /// <summary>
    /// Спрайты и шрифты игры по именам файлов. Заполняется редактором (Bank or Bali → Настроить проект).
    /// Лица, интерфейс и стойка — в памяти всегда; кадры кат-сцен (их в 60 раз больше) — пакетами ScenePack по надобности.
    /// </summary>
    public sealed class ArtLibrary : ScriptableObject
    {
        /// <summary>Сколько последних пакетов держать: дороге на работу нужны три слоя сейчас и три следующих. Пакет — до 2,5 МБ.</summary>
        public const int KeepPacks = 8;

        public Font Regular;
        public Font Bold;
        public List<Sprite> Sprites = new List<Sprite>();
        /// <summary>Имена кадров, которые лежат в пакетах: Has отвечает, не загружая картинку.</summary>
        public List<string> SceneFrames = new List<string>();

        private sealed class Pack
        {
            public ScenePack Asset;
            public readonly Dictionary<string, Sprite> Frames = new Dictionary<string, Sprite>();
            public readonly List<Image> Users = new List<Image>();
            public long Used;
        }

        [System.NonSerialized] private Dictionary<string, Sprite> _byName;
        [System.NonSerialized] private Dictionary<string, string> _packOf;
        [System.NonSerialized] private Dictionary<string, Pack> _packs;
        [System.NonSerialized] private Dictionary<string, ResourceRequest> _pending;
        [System.NonSerialized] private long _clock;

        // Для самопроверки (AutoShots)
        public int LoadedPacks => _packs?.Count ?? 0;
        [System.NonSerialized] public int MaxPacks, Loads;
        [System.NonSerialized] public double SlowestLoadMs;

        private void Index()
        {
            if (_byName != null) return;
            _byName = new Dictionary<string, Sprite>();
            foreach (var s in Sprites) if (s != null) _byName[s.name] = s;
            _packOf = new Dictionary<string, string>();
            foreach (var n in SceneFrames) _packOf[n] = ScenePack.KeyOf(n);
            _packs = new Dictionary<string, Pack>();
            _pending = new Dictionary<string, ResourceRequest>();
        }

        /// <summary>Английская версия: картинка с надписью берётся из «имя-en», остальные — общие (docs/art.md).</summary>
        [System.NonSerialized] public bool English;

        public bool Has(string name) { Index(); return _byName.ContainsKey(name) || _packOf.ContainsKey(name); }

        private string Localized(string name) => English && Has(name + "-en") ? name + "-en" : name;

        public Sprite Get(string name)
        {
            Index();
            name = Localized(name);
            if (_byName.TryGetValue(name, out var sprite)) return sprite;
            if (_packOf.TryGetValue(name, out var key) && Load(key).Frames.TryGetValue(name, out sprite)) return sprite;
            Debug.LogWarning("[BankOrBali] Нет спрайта " + name);
            return null;
        }

        /// <summary>Подгрузить картинку заранее, не задерживая кадр: к моменту показа она уже в памяти.</summary>
        public void Preload(string name)
        {
            Index();
            if (!_packOf.TryGetValue(Localized(name), out var key) || _pending.ContainsKey(key)) return;
            if (_packs.TryGetValue(key, out var pack)) { pack.Used = ++_clock; return; }
            _pending[key] = Resources.LoadAsync<ScenePack>(ScenePack.Folder + "/" + key);
        }

        /// <summary>Картинка показана на экране: пока она там, её пакет не выгружается.</summary>
        public void Shown(Image img, Sprite sprite)
        {
            if (sprite == null || _packOf == null || !_packOf.TryGetValue(sprite.name, out var key) || !_packs.TryGetValue(key, out var pack)) return;
            if (!pack.Users.Contains(img)) pack.Users.Add(img);
        }

        private Pack Load(string key)
        {
            if (!_packs.TryGetValue(key, out var pack))
            {
                var watch = Stopwatch.StartNew();
                // Не успевшая предзагрузка не мешает: Load дождётся её и вернёт тот же файл
                pack = Add(key, Resources.Load<ScenePack>(ScenePack.Folder + "/" + key));
                _pending.Remove(key);
                SlowestLoadMs = System.Math.Max(SlowestLoadMs, watch.Elapsed.TotalMilliseconds);
                foreach (var done in _pending.Where(p => p.Value.isDone).ToList())
                {
                    _pending.Remove(done.Key);
                    Add(done.Key, (ScenePack)done.Value.asset);
                }
                pack.Used = ++_clock;
                Trim(key);
            }
            pack.Used = ++_clock;
            return pack;
        }

        private Pack Add(string key, ScenePack asset)
        {
            var pack = new Pack { Asset = asset, Used = ++_clock };
            if (asset != null) foreach (var s in asset.Frames) if (s != null) pack.Frames[s.name] = s;
            _packs[key] = pack;
            Loads++;
            return pack;
        }

        /// <summary>Выгрузить самые давние пакеты, которых нет на экране.</summary>
        private void Trim(string keep)
        {
            foreach (var old in _packs.OrderBy(p => p.Value.Used).ToList())
            {
                if (_packs.Count <= KeepPacks) break;
                var pack = old.Value;
                pack.Users.RemoveAll(i => i == null || i.sprite == null || !pack.Frames.ContainsValue(i.sprite));
                if (old.Key == keep || pack.Users.Count > 0) continue;
                _packs.Remove(old.Key);
                foreach (var s in pack.Frames.Values)
                {
                    Resources.UnloadAsset(s.texture);
                    Resources.UnloadAsset(s);
                }
                if (pack.Asset != null) Resources.UnloadAsset(pack.Asset);
            }
            MaxPacks = Mathf.Max(MaxPacks, _packs.Count);
        }
    }
}
