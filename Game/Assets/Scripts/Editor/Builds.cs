using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// Сборки и скриншот для batchmode (tools/unity.ps1). Пути — от папки Game/.
    /// Windows → Game/Builds/Windows (вне git), Web → ../play (GitHub Pages).
    /// </summary>
    public static class Builds
    {
        [MenuItem("Bank or Bali/Собрать Windows")]
        public static void BuildWindows() => Build(BuildTarget.StandaloneWindows64, "Builds/Windows/BankOrBali.exe");

        [MenuItem("Bank or Bali/Собрать Web (play/)")]
        public static void BuildWeb() => Build(BuildTarget.WebGL, "../play");

        /// <summary>Сборка для тестировщиков: только учебная неделя (BOB_TRIAL), Game/Builds/Trial.</summary>
        [MenuItem("Bank or Bali/Собрать для тестировщиков (учебная неделя)")]
        public static void BuildTrial() => Build(BuildTarget.StandaloneWindows64, "Builds/Trial/BankOrBali.exe", "BOB_TRIAL");

        private static void Build(BuildTarget target, string path, params string[] defines)
        {
            var options = new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                locationPathName = path,
                target = target,
                // Кадры кат-сцен без сжатия занимают больше 2 ГБ; LZ4 — без потерь и распаковывается на лету по кускам
                options = target == BuildTarget.WebGL ? BuildOptions.None : BuildOptions.CompressWithLz4HC,
                extraScriptingDefines = defines,
            };
            var report = BuildPipeline.BuildPlayer(options);
            var summary = report.summary;
            Debug.Log($"[BankOrBali] Сборка {target}: {summary.result}, {summary.totalSize / 1024 / 1024} МБ, {summary.totalErrors} ошибок");
            if (Application.isBatchMode && summary.result != BuildResult.Succeeded) EditorApplication.Exit(1);
        }

        /// <summary>Кадр сцены стойки 640×480 в Builds/Screens/counter.png — для проверки без открытия редактора.</summary>
        public static void Screenshot()
        {
            EditorSceneManager.OpenScene(ProjectSetup.CounterScene);
            var camera = Camera.main;
            var rt = new RenderTexture(View.PixelScreen.Width, View.PixelScreen.Height, 24) { filterMode = FilterMode.Point };
            camera.targetTexture = rt;
            camera.Render();
            RenderTexture.active = rt;
            var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            tex.Apply();
            camera.targetTexture = null;
            RenderTexture.active = null;
            Directory.CreateDirectory("Builds/Screens");
            File.WriteAllBytes("Builds/Screens/counter.png", tex.EncodeToPNG());
            Debug.Log("[BankOrBali] Скриншот: Builds/Screens/counter.png " + DateTime.Now);
        }
    }
}
