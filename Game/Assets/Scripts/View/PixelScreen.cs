using UnityEngine;

namespace BankOrBali.View
{
    /// <summary>
    /// Холст 640×360 (16:9), 1 пиксель = 1 юнит (docs/art.md). Координаты в docs/art.md отсчитываются
    /// от левого верхнего угла; мир Unity — от центра экрана, ось Y вверх. Здесь — перевод между ними.
    /// </summary>
    public static class PixelScreen
    {
        public const int Width = 640;
        public const int Height = 360;
        public const int PixelsPerUnit = 1;

        /// <summary>Центр прямоугольника x0–x1 × y0–y1 из docs/art.md (правая и нижняя границы не включаются) в мировых координатах.</summary>
        public static Vector3 CenterOf(int x0, int y0, int x1, int y1, float z = 0f)
        {
            return new Vector3((x0 + x1) * 0.5f - Width * 0.5f, Height * 0.5f - (y0 + y1) * 0.5f, z);
        }

        /// <summary>Левый верхний угол пикселя (x, y) из docs/art.md в мировых координатах.</summary>
        public static Vector3 TopLeftOf(int x, int y, float z = 0f)
        {
            return new Vector3(x - Width * 0.5f, Height * 0.5f - y, z);
        }
    }
}
