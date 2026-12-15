using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace BankOrBali.EditorTools
{
    /// <summary>
    /// Временная графика до арт-теста U1: PNG в Assets/Art/Placeholder, сделанные из эталона docs/art/reference-640.png
    /// и палитры docs/art/palette.hex. Игра их только показывает — во время игры ничего не рисуется кодом.
    /// Повторный запуск перезаписывает файлы (меню Bank or Bali → Пересобрать временную графику).
    /// Лица — генератор портретов из прототипа (drawFace), запечённый в набор PNG 24×24.
    /// </summary>
    public static class PlaceholderArt
    {
        public const string Root = "Assets/Art/Placeholder";
        private const string Reference = "../docs/art/reference-640.png";
        public const int FacesPerGender = 24;
        public const int Signatures = 32;

        // Палитра docs/art/palette.hex
        private static readonly Color32 Ink = Hex("080707"), Screen = Hex("141e20"), DarkWood = Hex("2a2323"), Wood = Hex("3c2d28"),
            WoodLight = Hex("533a2f"), Brown = Hex("744837"), Nail = Hex("7f3b39"), Green = Hex("416b49"), Red = Hex("934846"),
            Brass = Hex("a87649"), Rose = Hex("b55f54"), PaperShade = Hex("b59d83"), PaperBase = Hex("dbc2a4"), PaperLight = Hex("e9d8c0"),
            Gold = Hex("d7ae69"), Amber = Hex("e9be72"), Lamp = Hex("f7d274"), Blue = Hex("384355"), BlueLight = Hex("495a6f"),
            Phosphor = Hex("95d999"), White = new Color32(255, 255, 255, 255), Clear = new Color32(0, 0, 0, 0);

        [MenuItem("Bank or Bali/Пересобрать временную графику")]
        public static void Generate()
        {
            Directory.CreateDirectory(Root + "/UI");
            Directory.CreateDirectory(Root + "/Faces");
            Directory.CreateDirectory(Root + "/Signatures");
            Background();
            Documents();
            Ui();
            Faces();
            SignatureSet();
            AssetDatabase.Refresh();
            Debug.Log("[BankOrBali] Временная графика: " + Root);
        }

        // ---------- Холст с началом в левом верхнем углу, как в docs/art.md ----------
        private sealed class Img
        {
            public readonly int W, H;
            public readonly Color32[] Px;
            public Img(int w, int h, Color32 fill) { W = w; H = h; Px = new Color32[w * h]; for (int i = 0; i < Px.Length; i++) Px[i] = fill; }

            public Img(Texture2D t)
            {
                W = t.width; H = t.height; Px = new Color32[W * H];
                var src = t.GetPixels32();
                for (int y = 0; y < H; y++) Array.Copy(src, (H - 1 - y) * W, Px, y * W, W);
            }

            public Color32 Get(int x, int y) => Px[Mathf.Clamp(y, 0, H - 1) * W + Mathf.Clamp(x, 0, W - 1)];
            public void Set(int x, int y, Color32 c) { if (x >= 0 && y >= 0 && x < W && y < H) Px[y * W + x] = c; }
            public void Rect(int x, int y, int w, int h, Color32 c) { for (int j = y; j < y + h; j++) for (int i = x; i < x + w; i++) Set(i, j, c); }

            public void Frame(int x, int y, int w, int h, int t, Color32 c)
            {
                Rect(x, y, w, t, c); Rect(x, y + h - t, w, t, c); Rect(x, y, t, h, c); Rect(x + w - t, y, t, h, c);
            }

            /// <summary>Срезанные углы-лесенка: убирает n пикселей у каждого угла.</summary>
            public void CutCorners(int n)
            {
                for (int k = 0; k < n; k++)
                    for (int j = 0; j < n - k; j++)
                    {
                        Set(k, j, Clear); Set(W - 1 - k, j, Clear); Set(k, H - 1 - j, Clear); Set(W - 1 - k, H - 1 - j, Clear);
                    }
            }

            public void Save(string path)
            {
                var t = new Texture2D(W, H, TextureFormat.RGBA32, false);
                var flipped = new Color32[Px.Length];
                for (int y = 0; y < H; y++) Array.Copy(Px, y * W, flipped, (H - 1 - y) * W, W);
                t.SetPixels32(flipped);
                t.Apply();
                File.WriteAllBytes(path, t.EncodeToPNG());
                UnityEngine.Object.DestroyImmediate(t);
            }
        }

        private static Color32 Hex(string h) =>
            new Color32(Convert.ToByte(h.Substring(0, 2), 16), Convert.ToByte(h.Substring(2, 2), 16), Convert.ToByte(h.Substring(4, 2), 16), 255);

        private static Color32 ModeColor(Img img, int x0, int y0, int x1, int y1)
        {
            var count = new Dictionary<int, int>();
            int best = 0, bestKey = 0;
            for (int y = y0; y < y1; y++)
                for (int x = x0; x < x1; x++)
                {
                    var c = img.Get(x, y);
                    int k = (c.r << 16) | (c.g << 8) | c.b;
                    count.TryGetValue(k, out var n);
                    count[k] = ++n;
                    if (n > best) { best = n; bestKey = k; }
                }
            return new Color32((byte)(bestKey >> 16), (byte)(bestKey >> 8), (byte)bestKey, 255);
        }

        // ---------- Фон стойки: эталон без «живых» зон ----------
        private static void Background()
        {
            var tex = new Texture2D(2, 2);
            tex.LoadImage(File.ReadAllBytes(Reference));
            var bg = new Img(tex);
            UnityEngine.Object.DestroyImmediate(tex);

            var src = new Img(bg.W, bg.H, Clear);
            Array.Copy(bg.Px, src.Px, bg.Px.Length);

            // Экран терминала (57–367 × 170–385): чистый фосфорный фон. Слева в экран заходит абажур лампы:
            // там стираются только «холодные» пиксели интерфейса (зелёного больше, чем красного), тёплая латунь остаётся.
            var screen = ModeColor(bg, 120, 300, 300, 310);
            bg.Rect(86, 177, 277, 199, screen);
            for (int y = 176; y < 378; y++)
                for (int x = 61; x < 86; x++)
                {
                    var c = bg.Get(x, y);
                    bool lampRows = y >= 252 && y < 322;
                    if (!lampRows || c.g > c.r) bg.Set(x, y, screen);
                }

            // Зал за окошком: клиентка и облачко эталона убраны. Верх (окна) — плиткой из чистого куска слева,
            // низ (силуэты очереди, скамья) — из правой части зала.
            for (int y = 140; y < 219; y++)
                for (int x = 428; x < 640; x++)
                    bg.Set(x, y, src.Get(372 + (x - 428) % 56, y));
            for (int y = 219; y < 306; y++)
                for (int x = 406; x < 540; x++)
                    bg.Set(x, y, src.Get(x < 440 ? x + 200 : x + 100, y));
            for (int y = 173; y < 219; y++)
                for (int x = 406; x < 428; x++)
                    bg.Set(x, y, src.Get(372 + (x - 406), y));

            // Памятка (225–451 × 4–126): заголовок «ПАМЯТКА ДНЯ» и линия остаются, строки рисует игра.
            var paper = ModeColor(bg, 229, 36, 236, 106);
            bg.Rect(232, 35, 212, 74, paper);
            bg.Rect(232, 109, 198, 6, paper);

            // Стол справа: документы эталона закрыты кожаным бюваром, по нему двигаются документы игры.
            int mx = 340, my = 322, mw = 300, mh = 158;
            bg.Rect(mx, my, mw, mh, Wood);
            bg.Frame(mx, my, mw, mh, 2, Ink);
            bg.Rect(mx + 2, my + 2, mw - 4, 1, WoodLight);
            bg.Rect(mx + 2, my + 2, 1, mh - 4, WoodLight);
            for (int x = mx + 8; x < mx + mw - 8; x += 4) { bg.Set(x, my + 6, WoodLight); bg.Set(x, my + mh - 7, WoodLight); }
            for (int y = my + 8; y < my + mh - 8; y += 4) { bg.Set(mx + 6, y, WoodLight); bg.Set(mx + mw - 7, y, WoodLight); }
            for (int y = my + 14; y < my + mh - 12; y += 9)
                for (int x = mx + 14 + (y * 7) % 23; x < mx + mw - 14; x += 31) bg.Rect(x, y, 6 + (x + y) % 9, 1, DarkWood);

            bg.Save(Root + "/counter-bg.png");
        }

        // ---------- Документы: плоские бланки по правилам docs/art.md ----------
        private static void Paper(Img d)
        {
            d.Rect(0, 0, d.W, d.H, PaperLight);
            d.Frame(0, 0, d.W, d.H, 2, Ink);
            d.Rect(2, 2, d.W - 4, 1, White);
            d.Rect(2, d.H - 3, d.W - 4, 1, PaperShade);
            d.Rect(d.W - 3, 2, 1, d.H - 4, PaperShade);
            int seed = d.W * 31 + d.H;
            for (int i = 0; i < 14; i++)
            {
                seed = seed * 1103515245 + 12345;
                int x = 4 + Math.Abs(seed >> 8) % (d.W - 8), y = 4 + Math.Abs(seed >> 16) % (d.H - 8);
                if (x < 8 || y < 8 || x > d.W - 9 || y > d.H - 9) d.Set(x, y, PaperBase);
            }
            d.CutCorners(2);
        }

        private static void Documents()
        {
            // Паспорт 170×110: шапка, рамка фото 28×28 справа, линии строк.
            var p = new Img(170, 110, PaperLight);
            Paper(p);
            p.Rect(2, 2, 166, 15, Wood);
            p.Rect(2, 2, 166, 1, WoodLight);
            p.Rect(2, 17, 166, 1, Ink);
            p.Frame(134, 22, 30, 30, 1, Brown);
            foreach (int y in new[] { 47, 59, 71, 83 }) p.Rect(6, y, 124, 1, PaperBase);
            p.Rect(6, 101, 158, 1, PaperBase);
            p.Save(Root + "/passport.png");

            // Заявление 130×110: заголовок в 2 строки, линия 2 px.
            var f = new Img(130, 110, PaperLight);
            Paper(f);
            f.Rect(6, 29, 118, 2, Ink);
            foreach (int y in new[] { 59, 101 }) f.Rect(6, y, 118, 1, PaperBase);
            f.Save(Root + "/form.png");
        }

        // ---------- Интерфейс: 9-slice плашки (суффикс _bN — поля N px), карты, лупа ----------
        private static void Ui()
        {
            string ui = Root + "/UI/";
            new Img(1, 1, White).Save(ui + "pixel.png");

            var frame1 = new Img(8, 8, Clear);
            frame1.Frame(0, 0, 8, 8, 1, White);
            frame1.Save(ui + "frame1_b2.png");
            var frame2 = new Img(8, 8, Clear);
            frame2.Frame(0, 0, 8, 8, 2, White);
            frame2.Save(ui + "frame2_b3.png");

            // Облачко: бумага, контур 2 px, углы срезаны на 2 px.
            var bubble = new Img(16, 16, PaperLight);
            bubble.Frame(0, 0, 16, 16, 2, Ink);
            bubble.Set(2, 2, Ink); bubble.Set(13, 2, Ink); bubble.Set(2, 13, Ink); bubble.Set(13, 13, Ink);
            bubble.CutCorners(2);
            bubble.Save(ui + "bubble_b4.png");

            // Хвост облачка влево-вниз, 8×8.
            var tail = new Img(8, 8, Clear);
            for (int y = 0; y < 8; y++)
            {
                int from = Math.Max(0, 7 - y);
                for (int x = from; x < 8; x++) tail.Set(x, y, x <= from + 1 ? Ink : PaperLight);
            }
            for (int x = 0; x < 8; x++) tail.Set(x, 7, Ink);
            tail.Rect(6, 0, 2, 7, PaperLight);
            tail.Save(ui + "bubble-tail.png");

            // Кнопки терминала: заливка, светлый верхний кант 1 px, тёмный контур 1 px.
            Button(ui + "btn-green_b3.png", Green, Hex("7e9165"));
            Button(ui + "btn-red_b3.png", Red, Rose);
            Button(ui + "btn-blue_b3.png", Blue, BlueLight);
            Button(ui + "btn-amber_b3.png", Amber, Lamp);
            var tab = new Img(10, 10, Screen);
            tab.Frame(0, 0, 10, 10, 1, Green);
            tab.Save(ui + "tab_b3.png");
            var field = new Img(10, 10, Screen);
            field.Frame(0, 0, 10, 10, 1, Hex("1c3024"));
            field.Rect(1, 9, 8, 1, Green);
            field.Save(ui + "field_b3.png");

            // Панель оверлея (брифинг, итог): тёмная доска с фаской.
            var panel = new Img(16, 16, DarkWood);
            panel.Frame(0, 0, 16, 16, 2, Ink);
            panel.Rect(2, 2, 12, 1, WoodLight);
            panel.Rect(2, 2, 1, 12, WoodLight);
            panel.Save(ui + "panel_b4.png");

            // Плашка уведомления.
            var toast = new Img(10, 10, Ink);
            toast.Frame(0, 0, 10, 10, 1, Gold);
            toast.Save(ui + "toast_b3.png");

            // Рамка портрета клиента.
            var portrait = new Img(10, 10, Clear);
            portrait.Frame(0, 0, 10, 10, 2, Ink);
            portrait.Frame(2, 2, 6, 6, 1, Brass);
            portrait.Save(ui + "portrait_b4.png");

            // Карты для мини-игры: 40×26, цвета из палитры; номер — порядок cardColors в data/week1.json.
            Card(ui + "card-0.png", Lamp, Gold);
            Card(ui + "card-1.png", PaperLight, PaperShade);
            Card(ui + "card-2.png", Screen, Hex("3d433b"));
            Card(ui + "card-3.png", Blue, BlueLight);

            // Лупа 16×16.
            var loupe = new Img(16, 16, Clear);
            for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++)
                {
                    float dx = x - 6f, dy = y - 6f, r = Mathf.Sqrt(dx * dx + dy * dy);
                    if (r <= 5.6f && r > 3.6f) loupe.Set(x, y, r > 4.6f ? Ink : Gold);
                    else if (r <= 3.6f) loupe.Set(x, y, new Color32(149, 217, 153, 90));
                }
            for (int i = 0; i < 5; i++) { loupe.Rect(10 + i, 10 + i, 2, 2, Brown); loupe.Set(11 + i, 10 + i, Ink); }
            loupe.Save(ui + "loupe.png");
        }

        private static void Button(string path, Color32 fill, Color32 light)
        {
            var b = new Img(10, 10, fill);
            b.Frame(0, 0, 10, 10, 1, Ink);
            b.Rect(1, 1, 8, 1, light);
            b.CutCorners(1);
            b.Save(path);
        }

        private static void Card(string path, Color32 body, Color32 light)
        {
            var c = new Img(40, 26, body);
            c.Frame(0, 0, 40, 26, 2, Ink);
            c.Rect(2, 2, 36, 1, light);
            c.Rect(5, 7, 8, 6, Gold);
            c.Frame(5, 7, 8, 6, 1, Brass);
            c.Rect(5, 18, 22, 1, light);
            c.CutCorners(1);
            c.Save(path);
        }

        // ---------- Лица 24×24: генератор портретов прототипа (drawFace) ----------
        private sealed class Look
        {
            public string Skin = "f2c9a0", Hair = "2b1d14", Shirt = "3b5dc9", Bg = "29366f", HatColor = "5d275d";
            public int Style;
            public bool Beard, Mustache, Glasses, Suit, Wide, Combover, Badge, Cap;
        }

        private static readonly string[] SkinTones = { "f2c9a0", "e0a878", "c68b59", "8d5a3b", "f5d6c6" };
        private static readonly string[] HairTones = { "2b1d14", "5a3a1a", "a0522d", "d4a84b", "888888", "1a1c2c", "b13e53" };
        private static readonly string[] ShirtTones = { "3b5dc9", "b13e53", "38b764", "5d275d", "ef7d57", "566c86", "257179", "8a6a3b" };
        private static readonly string[] BgTones = { "29366f", "333c57", "3a3f58", "1a1c2c", "257179", "5d275d" };

        private static void Faces()
        {
            var rnd = new System.Random(20261215);
            foreach (var g in new[] { "m", "f" })
                for (int i = 0; i < FacesPerGender; i++)
                {
                    var lk = new Look
                    {
                        Skin = SkinTones[rnd.Next(SkinTones.Length)], Hair = HairTones[rnd.Next(HairTones.Length)], Style = rnd.Next(4),
                        Shirt = ShirtTones[rnd.Next(ShirtTones.Length)], Glasses = rnd.NextDouble() < .25, Beard = rnd.NextDouble() < .15,
                        Mustache = rnd.NextDouble() < .15, Bg = BgTones[rnd.Next(BgTones.Length)],
                    };
                    if (g == "f") { lk.Beard = lk.Mustache = false; if (lk.Style == 0 || lk.Style == 2) lk.Style = rnd.Next(2) == 0 ? 1 : 3; }
                    else if (lk.Style == 1) lk.Style = rnd.Next(2) == 0 ? 0 : 2;
                    Face(lk).Save($"{Root}/Faces/{g}{i:00}.png");
                }
            Face(new Look { Skin = "e0a878", Hair = "888888", Style = 2, Combover = true, Wide = true, Suit = true, Badge = true, Bg = "29366f" }).Save(Root + "/Faces/palych.png");
            Face(new Look { Skin = "f5d6c6", Hair = "d0d0d0", Style = 3, Glasses = true, Shirt = "5d275d", Bg = "3a3f58" }).Save(Root + "/Faces/granny.png");
            Face(new Look { Skin = "c68b59", Hair = "1a1c2c", Style = 0, Shirt = "ffcd75", Cap = true, HatColor = "ffcd75", Bg = "3a3f58" }).Save(Root + "/Faces/courier.png");
            Face(new Look { Skin = "f2c9a0", Hair = "c2a14d", Style = 0, Shirt = "38b764", Badge = true, Bg = "333c57" }).Save(Root + "/Faces/ilya.png");
            Face(new Look { Skin = "f2c9a0", Hair = "d4a84b", Style = 3, Shirt = "f4f4f4", Cap = true, HatColor = "f4f4f4", Bg = "8a6a3b" }).Save(Root + "/Faces/valya.png");
        }

        private static Img Face(Look lk)
        {
            var g = new Img(24, 24, Hex(lk.Bg));
            void P(string c, int x, int y, int w = 1, int h = 1) => g.Rect(x, y, w, h, Hex(c));
            if (lk.Suit) { P("1a1c2c", 3, 18, 18, 6); P("f4f4f4", 10, 18, 4, 6); P("b13e53", 11, 19, 2, 4); }
            else P(lk.Shirt, 3, 18, 18, 6);
            P(lk.Skin, 10, 16, 4, 2); P(lk.Skin, 7, 5, 10, 11);
            if (lk.Wide) { P(lk.Skin, 6, 7, 12, 9); P(lk.Skin, 8, 16, 8, 1); }
            string h = lk.Hair;
            if (lk.Style == 0) { P(h, 7, 4, 10, 2); P(h, 6, 5, 1, 4); P(h, 17, 5, 1, 4); }
            if (lk.Style == 1) { P(h, 7, 3, 10, 3); P(h, 5, 5, 2, 12); P(h, 17, 5, 2, 12); }
            if (lk.Style == 2) { P(h, 6, 7, 1, 3); P(h, 17, 7, 1, 3); }
            if (lk.Style == 3) { P(h, 6, 2, 12, 4); P(h, 5, 4, 2, 4); P(h, 17, 4, 2, 4); }
            P("1a1c2c", 9, 10); P("1a1c2c", 14, 10); P("7a3b3b", 11, 13, 2, 1);
            if (lk.Beard) { P(h, 7, 13, 10, 3); P(h, 8, 16, 8, 1); P("7a3b3b", 11, 13, 2, 1); }
            if (lk.Mustache) P(h, 9, 12, 6, 1);
            if (lk.Glasses)
            {
                const string c = "94b0c2";
                P(c, 8, 9, 3, 1); P(c, 13, 9, 3, 1); P(c, 8, 11, 3, 1); P(c, 13, 11, 3, 1);
                P(c, 8, 10); P(c, 10, 10); P(c, 13, 10); P(c, 15, 10); P(c, 11, 10, 2, 1);
            }
            if (lk.Cap) { P(lk.HatColor, 7, 3, 10, 2); P(lk.HatColor, 15, 5, 5, 1); }
            if (lk.Combover) { P(h, 7, 5, 9, 1); P(h, 8, 4, 6, 1); }
            if (lk.Badge) { P("ffcd75", 5, 20, 2, 2); P("38b764", 6, 20, 1, 1); }
            return g;
        }

        // ---------- Подписи 40×12: случайная линия чернилами ----------
        private static void SignatureSet()
        {
            for (int i = 0; i < Signatures; i++)
            {
                var rnd = new System.Random(7919 * (i + 1));
                var s = new Img(40, 12, Clear);
                float y = 4 + (float)rnd.NextDouble() * 4;
                int prev = Mathf.RoundToInt(y);
                int loopAt = 6 + rnd.Next(20);
                for (int x = 2; x < 38; x++)
                {
                    y += ((float)rnd.NextDouble() - 0.5f) * 3.2f;
                    y = Mathf.Clamp(y, 2, 10);
                    int yi = Mathf.RoundToInt(y);
                    for (int k = Math.Min(prev, yi); k <= Math.Max(prev, yi); k++) s.Set(x, k, Blue);
                    if (x == loopAt) { s.Frame(x - 2, yi - 3, 4, 4, 1, Blue); }
                    prev = yi;
                }
                s.Rect(4 + rnd.Next(10), 10, 10 + rnd.Next(16), 1, Blue);
                s.Save($"{Root}/Signatures/sig{i:00}.png");
            }
        }
    }
}
