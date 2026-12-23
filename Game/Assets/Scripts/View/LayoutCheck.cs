using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>
    /// Проверка вёрстки: на экране не должно быть текста поверх текста, текста, вылезающего из своей карточки, и текста за краем экрана.
    /// Меряются сами буквы, а не рамки надписей. Самопроверка сборки запускает её на каждом снятом кадре.
    /// </summary>
    public static class LayoutCheck
    {
        private const float Slack = 2;

        public static List<string> Run(RectTransform screen, Camera cam)
        {
            var bad = new List<string>();
            var graphics = screen.GetComponentsInChildren<Graphic>(false); // порядок обхода = порядок отрисовки
            var texts = new List<(Text t, Rect r)>();
            for (int i = 0; i < graphics.Length; i++)
            {
                if (!(graphics[i] is Text t) || !t.enabled || t.color.a < 0.1f || string.IsNullOrWhiteSpace(t.text)) continue;
                if (!Bounds(t, screen, out var r)) continue;
                bool covered = false;
                for (int j = i + 1; j < graphics.Length && !covered; j++)
                    covered = graphics[j] is Image im && im.sprite != null && im.color.a > 0.85f && !im.name.StartsWith("HL") && !im.name.StartsWith("Mark")
                              && !im.name.StartsWith("Cursor") && Box(im.rectTransform, screen).Contains(r.center);
                if (covered) continue;
                string id = Path(t.transform);
                if (r.xMin < -1 || r.yMin < -1 || r.xMax > screen.rect.width + 1 || r.yMax > screen.rect.height + 1) bad.Add($"за экраном: {id} «{Cut(t.text)}»");
                var card = Card(t.transform, screen);
                if (card != null)
                {
                    var c = Box(card.rectTransform, screen);
                    if (r.xMin < c.xMin - Slack || r.yMin < c.yMin - Slack || r.xMax > c.xMax + Slack || r.yMax > c.yMax + Slack)
                        bad.Add($"вылез из «{card.name}»: {id} «{Cut(t.text)}» {r} из {c}");
                }
                foreach (var (o, or) in texts)
                {
                    float w = Mathf.Min(r.xMax, or.xMax) - Mathf.Max(r.xMin, or.xMin), h = Mathf.Min(r.yMax, or.yMax) - Mathf.Max(r.yMin, or.yMin);
                    if (w > Slack && h > Slack) bad.Add($"наложение {w:0}×{h:0}: {id} «{Cut(t.text)}» и {Path(o.transform)} «{Cut(o.text)}»");
                }
                texts.Add((t, r));
            }
            return bad;
        }

        /// <summary>Ближайшая карточка, кнопка или бланк, на котором напечатан текст.</summary>
        private static Image Card(Transform t, Transform stop)
        {
            for (var p = t.parent; p != null && p != stop; p = p.parent)
            {
                var im = p.GetComponent<Image>();
                if (im != null && im.enabled && im.sprite != null && im.sprite.name != "pixel" && im.color.a > 0.5f) return im;
            }
            return null;
        }

        private static bool Bounds(Text t, RectTransform screen, out Rect r)
        {
            r = default;
            var v = t.cachedTextGenerator.GetVerticesArray();
            float k = 1f / t.pixelsPerUnit;
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
            for (int i = 0; i + 3 < v.Length; i += 4)
            {
                if (Mathf.Abs(v[i].position.x - v[i + 2].position.x) < 0.5f || Mathf.Abs(v[i].position.y - v[i + 2].position.y) < 0.5f) continue;
                for (int q = 0; q < 4; q++)
                {
                    var p = screen.InverseTransformPoint(t.transform.TransformPoint(v[i + q].position * k));
                    x0 = Mathf.Min(x0, p.x); x1 = Mathf.Max(x1, p.x); y0 = Mathf.Min(y0, -p.y); y1 = Mathf.Max(y1, -p.y);
                }
            }
            if (x1 < x0) return false;
            r = Rect.MinMaxRect(x0, y0, x1, y1);
            return true;
        }

        private static Rect Box(RectTransform rt, RectTransform screen)
        {
            var c = new Vector3[4];
            rt.GetWorldCorners(c);
            Vector3 a = screen.InverseTransformPoint(c[1]), b = screen.InverseTransformPoint(c[3]);
            return Rect.MinMaxRect(a.x, -a.y, b.x, -b.y);
        }

        private static string Path(Transform t) => (t.parent != null ? t.parent.name + "/" : "") + t.name;
        private static string Cut(string s) => (s.Length > 40 ? s.Substring(0, 40) + "…" : s).Replace("\n", " ");
    }
}
