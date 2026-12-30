using System.IO;
using System.Linq;
using BankOrBali.View;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// Настройки проекта и сцены стойки по docs/unity.md и docs/art.md. Повторный запуск безопасен.
    /// Меню: Bank or Bali → Настроить проект. Batchmode: -executeMethod BankOrBali.EditorTools.ProjectSetup.Apply
    /// </summary>
    public static class ProjectSetup
    {
        public const string CounterScene = "Assets/Scenes/Counter.unity";
        public const string ArtLibraryPath = "Assets/Art/ArtLibrary.asset";
        public const string ArtRoot = "Assets/Art/Gen";
        // #080707 — самый тёмный цвет палитры: рамка по бокам и фон камеры.
        public static readonly Color FrameColor = new Color32(0x08, 0x07, 0x07, 0xff);

        [MenuItem("Bank or Bali/Настроить проект")]
        public static void Apply()
        {
            ApplyPlayerSettings();
            DataSync.Sync();
            var art = BuildArtLibrary();
            CreateCounterScene(art);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(CounterScene, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("[BankOrBali] Проект настроен");
        }

        private static void ApplyPlayerSettings()
        {
            PlayerSettings.companyName = "Roman Abdullaev";
            PlayerSettings.productName = "BANK OR BALI?";
            PlayerSettings.bundleVersion = Core.GameVersion.Value;

            // Окно 1280×720 (×2 от 640×360), можно растягивать; на 1080p — ровно ×3, масштаб всегда целый.
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; // окно без рамки на весь экран: крупный целый масштаб; Alt+Enter — в окно
            PlayerSettings.defaultScreenWidth = PixelScreen.Width * 2;
            PlayerSettings.defaultScreenHeight = PixelScreen.Height * 2;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = false;
            PlayerSettings.defaultWebScreenWidth = PixelScreen.Width * 2;
            PlayerSettings.defaultWebScreenHeight = PixelScreen.Height * 2;

            // Direct3D 11 первым: Direct3D 12 занимает на 300 МБ больше памяти, а пиксельному 2D ничего не даёт
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64, false);
            PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { UnityEngine.Rendering.GraphicsDeviceType.Direct3D11, UnityEngine.Rendering.GraphicsDeviceType.Direct3D12 });

            // GitHub Pages не отдаёт заголовки сжатия: Gzip + Decompression Fallback.
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
        }

        /// <summary>Библиотека спрайтов и шрифтов для View: всё из Assets/Art/Gen (рисует tools/art/make_art.py) и Assets/Art/Fonts.</summary>
        private static ArtLibrary BuildArtLibrary()
        {
            AssetDatabase.Refresh();
            ScenePacks.Sync(); // первым: в конце выгружает из памяти всё незанятое
            var art = AssetDatabase.LoadAssetAtPath<ArtLibrary>(ArtLibraryPath);
            if (art == null)
            {
                art = ScriptableObject.CreateInstance<ArtLibrary>();
                AssetDatabase.CreateAsset(art, ArtLibraryPath);
            }
            art.Regular = AssetDatabase.LoadAssetAtPath<Font>("Assets/Art/Fonts/ArkPixel-10.ttf");
            art.Bold = AssetDatabase.LoadAssetAtPath<Font>("Assets/Art/Fonts/ArkPixel-12.ttf");
            var packed = new System.Collections.Generic.HashSet<string>(ScenePacks.Groups().Values.SelectMany(g => g));
            art.SceneFrames = packed.Select(Path.GetFileNameWithoutExtension).OrderBy(n => n, System.StringComparer.Ordinal).ToList();
            art.Sprites = AssetDatabase.FindAssets("t:Sprite", new[] { ArtRoot })
                .Select(AssetDatabase.GUIDToAssetPath).Where(p => !packed.Contains(p)).OrderBy(p => p)
                .Select(AssetDatabase.LoadAssetAtPath<Sprite>).Where(x => x != null).ToList();
            EditorUtility.SetDirty(art);
            AssetDatabase.SaveAssets();
            Debug.Log($"[BankOrBali] ArtLibrary: {art.Sprites.Count} спрайтов, кадров сцен в пакетах {art.SceneFrames.Count}, шрифты {(art.Regular != null && art.Bold != null ? "есть" : "НЕТ")}");
            return art;
        }

        private static void CreateCounterScene(ArtLibrary art)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(CounterScene));
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var cameraGo = new GameObject("Main Camera") { tag = "MainCamera" };
            cameraGo.transform.position = new Vector3(0, 0, -10);
            var camera = cameraGo.AddComponent<Camera>();
            camera.orthographic = true;
            camera.orthographicSize = PixelScreen.Height * 0.5f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = FrameColor;
            cameraGo.AddComponent<UniversalAdditionalCameraData>();
            var ppc = cameraGo.AddComponent<PixelPerfectCamera>();
            ppc.assetsPPU = PixelScreen.PixelsPerUnit;
            ppc.refResolutionX = PixelScreen.Width;
            ppc.refResolutionY = PixelScreen.Height;
            ppc.gridSnapping = PixelPerfectCamera.GridSnapping.PixelSnapping;
            ppc.cropFrame = PixelPerfectCamera.CropFrame.Windowbox;

            // Экран стойки целиком строит GameRoot (View) по состоянию Core.
            var game = new GameObject("Game");
            game.AddComponent<GameRoot>().Art = art;
            game.AddComponent<AutoShots>();

            EditorSceneManager.SaveScene(scene, CounterScene);
        }
    }
}
