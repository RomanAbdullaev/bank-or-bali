using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;

namespace BankOrBali.View
{
    /// <summary>
    /// Кадры одной картинки кат-сцены (имя_0 … имя_3): грузятся из Resources/Scenes вместе и вместе выгружаются (ArtLibrary).
    /// Файлы пакетов собирает редактор (Editor/ScenePacks.cs), в git их нет.
    /// </summary>
    public sealed class ScenePack : ScriptableObject
    {
        public const string Folder = "Scenes";
        public List<Sprite> Frames = new List<Sprite>();

        private static readonly Regex Name = new Regex(@"^(.+)_\d(-en)?$");

        /// <summary>Пакет кадра: «lunch-tea-1_2-en» → «lunch-tea-1-en». null — не кадр анимации, такая картинка живёт в ArtLibrary всегда.</summary>
        public static string KeyOf(string sprite)
        {
            var m = Name.Match(sprite);
            return m.Success ? m.Groups[1].Value + m.Groups[2].Value : null;
        }
    }
}
