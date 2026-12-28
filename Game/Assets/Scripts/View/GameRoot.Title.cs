using System;
using System.Collections.Generic;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Титул (меню на терминале, дождливый Серогорск со щитом SUNNY BALI) и вступление — пять слайдов после «Новая игра».</summary>
    public sealed partial class GameRoot
    {
        // ================= Титул =================
        private const float TermMenuX = 32, TermMenuY = 118, TermMenuW = 208, KeyH = 26, KeyStep = 32, MainKeyH = 22, MainKeyStep = 26;
        private RectTransform _titleRoot, _titleMain, _titleSettings;
        private Button _keyContinue, _keySound, _keyScreen;
        private State _titleSaveCache;
        private Image _titleBoard, _titleWet;
        private RainFx _titleRain;
        private float _titleT;

        /// <summary>Дождь: три слоя бесшовных плиток 640×360, каждый едет непрерывно со своей скоростью; внизу — брызги на асфальте.</summary>
        private sealed class RainFx
        {
            private static readonly float[] Speed = { 130, 200, 300 }, Alpha = { 0.55f, 0.8f, 0.85f }; // полупикселей в секунду
            private readonly Ui _ui;
            private readonly RectTransform[] _layers = new RectTransform[3];
            private readonly Image[] _drops;
            private readonly float _top, _bottom;

            /// <summary>Брызги — между строками top и bottom (полупиксели).</summary>
            public RainFx(Ui ui, Transform parent, float top, float bottom, int drops)
            {
                _ui = ui; _top = top; _bottom = bottom;
                _drops = new Image[drops];
                for (int i = 0; i < drops; i++) _drops[i] = ui.Image2("Splash", parent, "intro-splash-0", 0, 0);
                for (int i = 0; i < 3; i++)
                {
                    _layers[i] = Ui.Rect("Rain" + i, parent, 0, 0, W, H);
                    for (int k = 0; k < 4; k++) ui.Image("Tile", _layers[i], "intro-rain-" + i, -W * (k % 2), -H * (k / 2), W, H, new Color(1, 1, 1, Alpha[i]));
                }
            }

            public void Step(float t)
            {
                for (int i = 0; i < 3; i++) Ui.Move(_layers[i], Mathf.Repeat(-t * Speed[i] / 4, W / 2) * 2, Mathf.Repeat(t * Speed[i], H / 2) * 2);
                for (int i = 0; i < _drops.Length; i++)
                {
                    float p = t * 2.2f + i * 0.37f, n = Mathf.Floor(p), f = p - n;
                    bool on = f < 0.5f;
                    Ui.Show(_drops[i], on);
                    if (!on) continue;
                    _ui.SetSprite(_drops[i], f < 0.2f ? "intro-splash-0" : "intro-splash-1");
                    Ui.Move(_drops[i], 2 * Mathf.Round(Hash(n + 1, i + 3) * 320), 2 * Mathf.Round(_top + Hash(n + 7, i + 5) * (_bottom - _top)));
                }
            }

            private static float Hash(float a, float b) => Mathf.Repeat(Mathf.Abs(Mathf.Sin(a * 12.9898f + b * 78.233f)) * 43758.547f, 1);
        }

        private string T(string key) => Content.G["title"][key].Str;

        /// <summary>Клавиша меню — та же, что «ВЫПОЛНИТЬ» и «ОТКАЗАТЬ» на терминале.</summary>
        private Button Key(string id, Transform parent, string color, string label, int row, Action onClick, float h = KeyH, float step = KeyStep)
        {
            var b = _ui.Button(id, parent, color, label.ToUpper(), 0, row * step, TermMenuW - 40, h, Ui.Paper, onClick);
            _targets[id] = (RectTransform)b.transform;
            return b;
        }

        private void BuildTitle()
        {
            _titleRoot = Ui.Rect("Title", _screen, 0, 0, W, H);
            _ui.Image("Pic", _titleRoot, "title_0", 0, 0, W, H, null, true);
            _ui.Image("Glow", _titleRoot, "title-glow", 0, 0, W, H);
            _titleWet = _ui.Image("Wet", _titleRoot, "title-wet-0", 0, 0, W, H);
            _titleBoard = _ui.Image2("Board", _titleRoot, "title-board-0", 392, 16);
            _titleRain = new RainFx(_ui, _titleRoot, 146, 178, 16);
            var logo = _ui.Image1("Logo", _titleRoot, "logo-title", 0, 0);
            float mid = TermMenuX + TermMenuW / 2;
            Ui.Move(logo, Mathf.Max(16, mid - logo.rectTransform.sizeDelta.x / 2), 60);

            bool web = Application.platform == RuntimePlatform.WebGLPlayer;
            var term = _ui.Image("Term", _titleRoot, "crt_b8", TermMenuX, TermMenuY, TermMenuW, 178, null, true);
            _ui.Image("Chin", term.transform, "pixel", 2, 156, TermMenuW - 4, 20, Ui.C("d6c0c7"));
            _ui.Image("ChinLine", term.transform, "pixel", 7, 155, TermMenuW - 14, 1, Ui.Ink);
            _ui.Image("Plate", term.transform, "pixel", TermMenuW / 2 - 28, 160, 56, 12, Ui.C("cd8d59"));
            _ui.Label("Brand", term.transform, "SUMSANG", TermMenuW / 2 - 28, 160, 56, 12, Ui.Ink, TextAnchor.UpperCenter);
            _ui.Image("Led", term.transform, "pixel", TermMenuW - 22, 165, 6, 3, Ui.Phos);
            _titleMain = Ui.Rect("Main", term.transform, 20, 22, TermMenuW - 40, 130);
            _titleSettings = Ui.Rect("Settings", term.transform, 20, 22, TermMenuW - 40, 130);

            _keyContinue = Key("continue", _titleMain, "green", "", 0, () => { var s = ReadSave(); if (s != null) { _savedSeq = -1; Game.Load(s); } }, MainKeyH, MainKeyStep);
            Key("new", _titleMain, "green", T("new"), 1, () =>
            {
                _savedSeq = -1;
                Game.NewGame(Seed != 0 ? Seed : Environment.TickCount & 0x7fffffff);
                OpenCreate();
                StartIntro();
            }, MainKeyH, MainKeyStep);
            Key("settings", _titleMain, "green", T("settings"), 2, () => OpenSettings(true), MainKeyH, MainKeyStep);
            Key("lang", _titleMain, "blue", Content.English ? "Language: English" : "Language: Русский", 3, SwitchLanguage, MainKeyH, MainKeyStep);
            Ui.Show(Key("quit", _titleMain, "red", T("quit"), 4, Application.Quit, MainKeyH, MainKeyStep), !web);

            _ui.Label("Head", _titleSettings, T("settings").ToUpper(), 0, 4, TermMenuW - 40, 14, Ui.Phos, TextAnchor.UpperCenter, true);
            _ui.Image("Line", _titleSettings, "pixel", 0, 22, TermMenuW - 40, 1, Ui.PhosDim);
            _keySound = Key("set-sound", _titleSettings, "green", "", 1, () => { _sfx.On = !_sfx.On; PlayerPrefs.SetInt("sound", _sfx.On ? 1 : 0); });
            _keyScreen = Key("set-screen", _titleSettings, "green", "", 2, ToggleScreen);
            Ui.Show(_keyScreen, !web);
            Key("set-back", _titleSettings, "red", T("back"), 3, () => OpenSettings(false));

            string ver = Txt.Fill(U("version"), "version", GameVersion.Value);
            if (Trial) ver = U("titleSubTrial") + " · " + ver;
            float vw = _ui.Width(ver) + 16;
            var tag = _ui.Image("VersionBg", _titleRoot, "dark_b3", W - 6 - vw, 338, vw, 18);
            _ui.Label("Version", tag.transform, ver, 8, 3, vw, 12, Ui.Fog);
        }

        /// <summary>Русский ↔ английский: тексты и картинки собираются заново, сохранение остаётся.</summary>
        private void SwitchLanguage()
        {
            PlayerPrefs.SetString("lang", Content.English ? "ru" : "en");
            PlayerPrefs.Save();
            UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex);
        }

        private void ShowTitle()
        {
            _menuOpen = false;
            _titleSaveCache = ReadSave();
            Ui.Show(_menuRoot, false);
            OpenSettings(false);
        }

        public void OpenSettings(bool on)
        {
            Ui.Show(_titleMain, !on);
            Ui.Show(_titleSettings, on);
        }

        private static void ToggleScreen()
        {
            if (Screen.fullScreen) Screen.SetResolution(1280, 720, FullScreenMode.Windowed);
            else Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow);
        }

        private void RefreshTitle(float dt)
        {
            if (Time.frameCount % 30 == 1) _titleSaveCache = ReadSave();
            _titleT += dt;
            _titleRain.Step(_titleT);
            _ui.SetSprite(_titleBoard, "title-board-" + (int)(_titleT * 6) % 8);
            _ui.SetSprite(_titleWet, "title-wet-" + (int)(_titleT * 4) % 4);
            var s = _titleSaveCache;
            _ui.SetButton(_keyContinue, s != null, "green");
            string label = s != null ? Txt.Fill(T("continue"), "day", s.Day) : T("continue").Split('·')[0].Trim();
            Ui.SetLabel(_keyContinue, label.ToUpper());
            Ui.SetLabel(_keySound, U(_sfx.On ? "soundOn" : "soundOff").ToUpper());
            Ui.SetLabel(_keyScreen, T(Screen.fullScreen ? "fullscreen" : "windowed").ToUpper());
            var kb = Keyboard.current;
            if (kb != null && kb.escapeKey.wasPressedThisFrame) OpenSettings(false);
        }

        // ================= Вступление =================
        private const int CityI = 0, BankI = 1, HallI = 2, BossI = 3, DeskI = 4;
        private RectTransform _introRoot;
        private readonly RectTransform[] _introPics = new RectTransform[5];
        private Image _introBank, _introDesk, _introArm, _introSteam;
        private readonly RainFx[] _introRain = new RainFx[2];
        private const float CityW = 640, CamSpeed = 13; // полупиксели: ширина плитки города и ход камеры в секунду
        private readonly List<RectTransform> _cityLayers = new List<RectTransform>();
        private readonly RectTransform[] _cityLights = new RectTransform[2];
        private sealed class Walker { public Image Img, Shade; public int Look, Side; public float Speed, X, Y; }
        private readonly List<Walker> _walkers = new List<Walker>();
        private Text _introText;
        private readonly Typer _introTyper = new Typer();
        private int _intro = -1;
        private float _introT;

        private sealed class Mover { public Image Img; public float X, Y, Speed, Phase; public bool Vertical; }
        private readonly List<Mover> _cars = new List<Mover>(), _crowd = new List<Mover>();

        public bool IntroOn => _intro >= 0;
        public int IntroCount => Content.G["title"]["intro"].Strings().Count;

        private void BuildIntro()
        {
            _introRoot = Ui.Rect("Intro", _screen, 0, 0, W, H);
            _ui.Image("Back", _introRoot, "pixel", 0, 0, W, H, Ui.Ink, true);
            for (int i = 0; i < _introPics.Length; i++) _introPics[i] = Ui.Rect("Pic" + i, _introRoot, 0, 0, W, H);

            // 1. Город сверху: камера едет вправо по бесшовной плитке; небоскрёбы закрывают улицу за собой
            var city = _introPics[CityI];
            CityLayer(city, "intro-city"); CityLayer(city, "intro-row-0");
            CityCars(city, 40); CityLayer(city, "intro-row-1");
            CityCars(city, 104); CityLayer(city, "intro-row-2");
            CityLayer(city, "intro-over");
            int j = 0;
            foreach (int road in new[] { 58, 262, 470 })
            {
                for (int k = 0; k < 2; k++)
                {
                    AddCar(city, k == 0 ? "intro-bus-u" : "intro-car-u" + (j + k) % 4, road + (k == 0 ? 15 : 16), k * 100 + road / 4, -30, true);
                    AddCar(city, "intro-car-d" + (j + k * 3) % 4, road + 3, k * 100 + 20 + j * 15, 36, true);
                }
                j++;
            }
            for (int k = 0; k < 2; k++) _cityLights[k] = CityLayer(city, "intro-lights-" + k);
            _introRain[0] = new RainFx(_ui, city, 0, 0, 0);

            // 2. ЧестноБанк: прохожие с зонтами, дальние — первыми
            _introBank = _ui.Image("Bank", _introPics[BankI], "intro-bank", 0, 0, W, H);
            AddWalker(0, 1, 17, 82, 0); AddWalker(4, 1, 20, 83, 250); AddWalker(1, -1, 14, 84, 150); AddWalker(5, -1, 18, 85, 40);
            AddWalker(2, 1, 15, 92, 90); AddWalker(0, -1, 16, 93, 330); AddWalker(3, -1, 19, 94, 260); AddWalker(1, 1, 21, 95, 200);
            _introRain[1] = new RainFx(_ui, _introPics[BankI], 118, 140, 14);

            // 3. Толпа идёт к окошку: дальний ряд, потом ближний
            var hall = _introPics[HallI];
            _ui.Image("Hall", hall, "intro-hall", 0, 0, W, H);
            int[] far = { 74, 108, 143, 178, 212 }, near = { 34, 94, 154, 214 };
            for (int i = 0; i < far.Length; i++) AddMan(hall, "intro-man-" + i, far[i], 78, i < 2 ? -1 : 1, i * 0.35f);
            for (int i = 0; i < near.Length; i++) AddMan(hall, "intro-big-" + (6 - i), near[i], 84, i < 2 ? -1 : 1, 1.2f + i * 0.45f);

            // 4. Палыч пьёт чай
            var boss = _introPics[BossI];
            _ui.Image("Palych", boss, "intro-palych", 0, 0, W, H);
            _introSteam = _ui.Image2("Steam", boss, "intro-steam-0", 0, 0);
            _introArm = _ui.Image2("Arm", boss, "intro-arm", 0, 0);
            _ui.Image("Monitor", boss, "intro-monitor", 0, 0, W, H);

            // 5. Рабочее место
            _introDesk = _ui.Image("Desk", _introPics[DeskI], "intro-desk-0", 0, 0, W, H);

            var box = _ui.Image("Box", _introRoot, "dlg_b4", BoxX, H - 6 - BoxBaseH, BoxW, BoxBaseH, null, true);
            box.gameObject.AddComponent<ClickRelay>().OnClick = () => _introTyper.Finish();
            _introText = _ui.Label("Text", box.transform, "", 14, 10, BoxW - 28, 50, Ui.Paper);
            var next = _ui.Button("Next", box.transform, "amber", U("next"), BoxW - 96, BoxBaseH - 26, 84, 20, Ui.Ink, IntroNext);
            _targets["intro"] = (RectTransform)next.transform;
            Ui.Show(_introRoot, false);
        }

        private void AddCar(Transform p, string sprite, float x, float y, float speed, bool vertical) =>
            _cars.Add(new Mover { Img = _ui.Image2("Car", p, sprite, x * 2, y * 2), X = x, Y = y, Speed = speed, Vertical = vertical });

        private RectTransform CityLayer(Transform p, string sprite)
        {
            var r = Ui.Rect(sprite, p, 0, 0, W, H);
            for (int k = 0; k < 2; k++) _ui.Image2("Tile", r, sprite, k * CityW * 2, 0);
            _cityLayers.Add(r);
            return r;
        }

        /// <summary>Две полосы: вправо — нижняя, влево — верхняя.</summary>
        private void CityCars(Transform p, int road)
        {
            for (int k = 0; k < 7; k++)
            {
                AddCar(p, k % 4 == 1 ? "intro-bus-r" : "intro-car-r" + (k + road) % 4, k * 91 + road, road + (k % 4 == 1 ? 15 : 16), 34, false);
                AddCar(p, k % 4 == 2 ? "intro-bus-l" : "intro-car-l" + (k + 1 + road / 8) % 4, k * 91 + 30, road + 3, -28, false);
            }
        }

        private void AddWalker(int look, int side, float speed, float y, float x)
        {
            var shade = _ui.Image("Shade", _introPics[BankI], "pixel", 0, 0, 30, 4, new Color(0.086f, 0.1f, 0.15f, 0.55f));
            _walkers.Add(new Walker { Img = _ui.Image2("Walker", _introPics[BankI], $"intro-walk{look}-0-r", 0, 0), Shade = shade, Look = look, Side = side, Speed = speed, X = x, Y = y });
        }

        private void AddMan(Transform p, string sprite, float x, float y, int side, float delay) =>
            _crowd.Add(new Mover { Img = _ui.Image2("Man", p, sprite, x * 2, y * 2), X = x, Y = y, Speed = side, Phase = delay });

        public void StartIntro() => ShowIntro(0);

        private void ShowIntro(int i)
        {
            _intro = i;
            _introT = 0;
            for (int k = 0; k < _introPics.Length; k++) Ui.Show(_introPics[k], k == i);
            _introTyper.Set(Content.G["title"]["intro"].Strings()[i].Replace(" — ", "\u00A0— ")); // тире не уходит в начало строки
            _introTyper.Shown = 0;
            StartFade();
        }

        /// <summary>«Дальше»: сначала допечатать текст, потом следующий слайд, после последнего — анкета.</summary>
        public void IntroNext()
        {
            if (!IntroOn) return;
            if (!_introTyper.Done) { _introTyper.Finish(); return; }
            if (_intro + 1 < IntroCount) { ShowIntro(_intro + 1); return; }
            _intro = -1;
            StartFade();
        }

        /// <summary>Для самопроверки (AutoShots): показать слайд в заданный момент анимации.</summary>
        public void HoldIntro(float t) { _introT = t; _fadeT = 0; }

        private void RefreshIntro(float dt)
        {
            if (_menuOpen) return;
            _introT += dt;
            Ui.SetText(_introText, _introTyper.Step(dt, (ch, i) => Say(null, null, ch, i, _introTyper.Full)));
            float t = _introT;
            if (_intro == CityI)
            {
                float cam = Mathf.Round(t * CamSpeed * 2) / 2; // все слои и машины сдвигаются на один и тот же целый пиксель
                foreach (var l in _cityLayers) Ui.Move(l, -2 * Mathf.Repeat(cam, CityW), 0);
                for (int k = 0; k < 2; k++) Ui.Show(_cityLights[k], Mathf.Repeat(t + k * 0.8f, 1.6f) < 0.8f);
                foreach (var c in _cars)
                {
                    float x = c.Vertical ? c.X : Mathf.Round((c.X + c.Speed * t) * 2) / 2;
                    float y = c.Vertical ? Mathf.Repeat(c.Y + 35 + c.Speed * t, 220) - 35 : c.Y;
                    Ui.Move(c.Img, 2 * (Mathf.Repeat(x - cam + 60, CityW) - 60), 2 * y);
                }
                _introRain[0].Step(t);
            }
            else if (_intro == BankI)
            {
                float k = Mathf.Repeat(t - 3.4f, 5); // неон барахлит: «ЧЕСТНО» гаснет
                bool dim = t > 3.4f && (k > 1.6f && k < 1.7f || k > 1.85f && k < 2.9f);
                _ui.SetSprite(_introBank, dim ? "intro-bank-dim" : "intro-bank");
                for (int i = 0; i < _walkers.Count; i++)
                {
                    var m = _walkers[i];
                    float x = Mathf.Repeat(m.X + m.Side * m.Speed * t, 380) - 35;
                    _ui.SetSprite(m.Img, $"intro-walk{m.Look}-{(int)(t * m.Speed / 4.2f + i) % 4}-{(m.Side > 0 ? "r" : "l")}");
                    Ui.Move(m.Img, 2 * x, 2 * m.Y);
                    Ui.Move(m.Shade, 2 * x + 16, 2 * (m.Y + 46));
                }
                _introRain[1].Step(t);
            }
            else if (_intro == HallI)
                foreach (var m in _crowd)
                {
                    float w = Mathf.Clamp01((t - m.Phase) / 2.6f);
                    float x = m.X + (1 - w) * m.Speed * 260;
                    float bob = w < 1 ? ((int)(t * 6 + m.Phase * 5) % 2) * 2 : ((int)(t * 1.4f + m.Phase * 3) % 3 == 0 ? 1 : 0);
                    Ui.Move(m.Img, 2 * Mathf.Round(x), 2 * (m.Y - bob));
                }
            else if (_intro == BossI)
            {
                // Кружка у груди → глоток → обратно, цикл 4,5 с
                float c = Mathf.Repeat(t, 4.5f);
                float up = Ui.EaseOut((c - 1.4f) / 0.6f) - Ui.EaseOut((c - 3.3f) / 0.6f);
                float ax = Mathf.Round(143 + 19 * up), ay = Mathf.Round(108 - 17 * up);
                Ui.Move(_introArm, 2 * ax, 2 * ay);
                Ui.Show(_introSteam, up < 0.05f);
                Ui.Move(_introSteam, 2 * (ax + 7), 2 * (ay - 16));
                _ui.SetSprite(_introSteam, "intro-steam-" + (int)(t * 4) % 3);
            }
            else if (_intro == DeskI)
            {
                // Лампа мигнула и загорелась, терминал загрузился
                int f = t < 0.7f || t > 0.8f && t < 1f ? 0 : t < 1.7f ? 1 : t < 2.4f ? 2 : t < 3.1f ? 3 : 4;
                _ui.SetSprite(_introDesk, "intro-desk-" + f);
            }
            var kb = Keyboard.current;
            if (kb != null && (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame)) { _sfx.Play("click"); IntroNext(); }
        }
    }
}
