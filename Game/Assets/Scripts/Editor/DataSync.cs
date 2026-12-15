using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// data/*.json (единый источник для прототипа и Unity) → Assets/Resources/Data/ (копия вне git): при открытии редактора,
    /// при «Настроить проект» и перед каждой сборкой.
    /// </summary>
    [InitializeOnLoad]
    public static class DataSync
    {
        public const string Source = "../data";
        public const string Target = "Assets/Resources/Data";

        static DataSync() { EditorApplication.delayCall += () => Sync(); }

        [MenuItem("Bank or Bali/Обновить данные из data/")]
        public static void SyncMenu() => Sync();

        public static bool Sync()
        {
            if (!Directory.Exists(Source)) return false;
            Directory.CreateDirectory(Target);
            bool changed = false;
            foreach (var src in Directory.GetFiles(Source, "*.json"))
            {
                var dst = Path.Combine(Target, Path.GetFileName(src)).Replace('\\', '/');
                var text = File.ReadAllText(src);
                if (File.Exists(dst) && File.ReadAllText(dst) == text) continue;
                File.WriteAllText(dst, text);
                AssetDatabase.ImportAsset(dst);
                changed = true;
            }
            return changed;
        }
    }

    public sealed class DataSyncBeforeBuild : IPreprocessBuildWithReport
    {
        public int callbackOrder => 0;
        public void OnPreprocessBuild(BuildReport report) => DataSync.Sync();
    }
}
