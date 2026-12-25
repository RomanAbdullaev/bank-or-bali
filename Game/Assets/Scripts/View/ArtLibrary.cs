using System.Collections.Generic;
using UnityEngine;

namespace BankOrBali.View
{
    /// <summary>Спрайты и шрифты игры по именам файлов. Заполняется редактором (Bank or Bali → Настроить проект).</summary>
    public sealed class ArtLibrary : ScriptableObject
    {
        public Font Regular;
        public Font Bold;
        public List<Sprite> Sprites = new List<Sprite>();

        private Dictionary<string, Sprite> _byName;

        private Dictionary<string, Sprite> ByName
        {
            get
            {
                if (_byName == null)
                {
                    _byName = new Dictionary<string, Sprite>();
                    foreach (var s in Sprites) if (s != null) _byName[s.name] = s;
                }
                return _byName;
            }
        }

        public bool Has(string name) => ByName.ContainsKey(name);

        public Sprite Get(string name)
        {
            if (ByName.TryGetValue(name, out var sprite)) return sprite;
            Debug.LogWarning("[BankOrBali] Нет спрайта " + name);
            return null;
        }
    }
}
