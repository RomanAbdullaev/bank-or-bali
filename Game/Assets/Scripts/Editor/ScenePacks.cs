using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.View;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// Пакеты кадров кат-сцен: Assets/Art/Gen/Scenes/имя_0…3.png → Assets/Resources/Scenes/имя.asset (вне git). Обновляются при
    /// «Настроить проект» и перед каждой сборкой; при открытии редактора — если их ещё нет.
    /// </summary>
    [InitializeOnLoad]
    public static class ScenePacks
    {
        public const string Source = "Assets/Art/Gen/Scenes";
        public const string Target = "Assets/Resources/" + ScenePack.Folder;

        static ScenePacks() { EditorApplication.delayCall += () => { if (!Directory.Exists(Target)) Sync(); }; }

        /// <summary>Пути кадров по пакетам.</summary>
        public static Dictionary<string, List<string>> Groups() => Directory.GetFiles(Source, "*.png")
            .Select(p => p.Replace('\\', '/'))
            .GroupBy(p => ScenePack.KeyOf(Path.GetFileNameWithoutExtension(p)) ?? "")
            .Where(g => g.Key != "")
            .ToDictionary(g => g.Key, g => g.OrderBy(p => p, System.StringComparer.Ordinal).ToList());

        public static void Sync()
        {
            Directory.CreateDirectory(Target);
            AssetDatabase.Refresh();
            var groups = Groups();
            foreach (var old in Directory.GetFiles(Target, "*.asset"))
                if (!groups.ContainsKey(Path.GetFileNameWithoutExtension(old))) AssetDatabase.DeleteAsset(old.Replace('\\', '/'));
            // Сверяем по ссылкам, не загружая картинки: полный набор — почти 3 ГБ
            var stale = groups.Where(g => !File.Exists(PathOf(g.Key)) || !new HashSet<string>(AssetDatabase.GetDependencies(PathOf(g.Key), false).Where(d => d.EndsWith(".png"))).SetEquals(g.Value)).ToList();
            for (int from = 0; from < stale.Count; from += 100)
            {
                AssetDatabase.StartAssetEditing();
                try
                {
                    foreach (var g in stale.Skip(from).Take(100))
                    {
                        var pack = ScriptableObject.CreateInstance<ScenePack>();
                        pack.Frames = g.Value.Select(AssetDatabase.LoadAssetAtPath<Sprite>).ToList();
                        AssetDatabase.CreateAsset(pack, PathOf(g.Key));
                    }
                }
                finally { AssetDatabase.StopAssetEditing(); }
                AssetDatabase.SaveAssets();
                EditorUtility.UnloadUnusedAssetsImmediate();
            }
            Debug.Log($"[BankOrBali] Пакеты кат-сцен: {groups.Count}, обновлено {stale.Count}");
        }

        private static string PathOf(string key) => Target + "/" + key + ".asset";
    }

    public sealed class ScenePacksBeforeBuild : IPreprocessBuildWithReport
    {
        public int callbackOrder => 1;
        public void OnPreprocessBuild(BuildReport report) => ScenePacks.Sync();
    }
}
