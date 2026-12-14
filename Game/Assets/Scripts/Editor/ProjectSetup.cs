using System.IO;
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
        public const string BackgroundSprite = "Assets/Art/Background/counter-reference.png";
        // #080707 — самый тёмный цвет палитры: рамка по бокам и фон камеры.
        public static readonly Color FrameColor = new Color32(0x08, 0x07, 0x07, 0xff);

        [MenuItem("Bank or Bali/Настроить проект")]
        public static void Apply()
        {
            ApplyPlayerSettings();
            CreateCounterScene();
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(CounterScene, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("[BankOrBali] Проект настроен");
        }

        private static void ApplyPlayerSettings()
        {
            PlayerSettings.companyName = "Roman Abdullaev";
            PlayerSettings.productName = "BANK OR BALI?";
            PlayerSettings.bundleVersion = Core.GameVersion.Value;

            // Окно 1280×960 (×2 от 640×480), можно растягивать; масштаб остаётся целым, по бокам рамка.
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.defaultScreenWidth = PixelScreen.Width * 2;
            PlayerSettings.defaultScreenHeight = PixelScreen.Height * 2;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = false;
            PlayerSettings.defaultWebScreenWidth = PixelScreen.Width * 2;
            PlayerSettings.defaultWebScreenHeight = PixelScreen.Height * 2;

            // GitHub Pages не отдаёт заголовки сжатия: Gzip + Decompression Fallback.
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
        }

        private static void CreateCounterScene()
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

            // Фон стойки: пока эталон 640×480 в палитре (docs/art.md, «Как получаем фон», шаг 1).
            var background = new GameObject("Background");
            background.transform.position = PixelScreen.CenterOf(0, 0, PixelScreen.Width, PixelScreen.Height);
            var renderer = background.AddComponent<SpriteRenderer>();
            renderer.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(BackgroundSprite);
            renderer.sortingOrder = -100;
            if (renderer.sprite == null) Debug.LogError("[BankOrBali] Нет спрайта " + BackgroundSprite);

            EditorSceneManager.SaveScene(scene, CounterScene);
        }
    }
}
