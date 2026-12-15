using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// Всё из Assets/Art импортируется как пиксель-арт (docs/unity.md): Point, без сжатия, без mip-map, 1 px = 1 юнит.
    /// Суффикс имени _bN (frame1_b2.png) — поля 9-slice по N px. Шрифты — растр без сглаживания.
    /// </summary>
    public class PixelArtImporter : AssetPostprocessor
    {
        private static readonly Regex Border = new Regex(@"_b(\d+)\.png$");

        private void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Art/")) return;
            var importer = (TextureImporter)assetImporter;
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = View.PixelScreen.PixelsPerUnit;
            importer.filterMode = FilterMode.Point;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.mipmapEnabled = false;
            importer.npotScale = TextureImporterNPOTScale.None;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.alphaIsTransparency = true;
            importer.maxTextureSize = 2048;
            var m = Border.Match(assetPath);
            var settings = new TextureImporterSettings();
            importer.ReadTextureSettings(settings);
            settings.spriteMeshType = SpriteMeshType.FullRect;
            settings.spriteBorder = m.Success ? Vector4.one * int.Parse(m.Groups[1].Value) : Vector4.zero;
            importer.SetTextureSettings(settings);
        }

        private void OnPreprocessAsset()
        {
            if (!assetPath.StartsWith("Assets/Art/") || !(assetImporter is TrueTypeFontImporter font)) return;
            // Пиксельный шрифт — ровно своего размера (ArkPixel-10 → 10 px), иначе буквы размываются
            var size = Regex.Match(assetPath, @"-(\d+)\.ttf$");
            font.fontSize = size.Success ? int.Parse(size.Groups[1].Value) : 10;
            font.fontRenderingMode = FontRenderingMode.HintedRaster;
            font.fontTextureCase = FontTextureCase.Dynamic;
        }
    }
}
