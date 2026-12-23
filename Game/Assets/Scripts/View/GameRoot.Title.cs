using System;
using System.Collections.Generic;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Титул (меню на терминале, дождливый Серогорск) и вступление — пять слайдов после «Новая игра».</summary>
    public sealed partial class GameRoot
    {
        // ================= Титул =================
        private const float TermMenuX = 32, TermMenuY = 118, TermMenuW = 208, KeyH = 26;
        private RectTransform _titleRoot, _titleMain, _titleSettings;
        private Button _keyContinue, _keySound, _keyScreen;
        private State _titleSaveCache;

        private string T(string key) => Content.G["title"][key].Str;

        /// <summary>Клавиша меню — та же, что «ВЫПОЛНИТЬ» и «ОТКАЗАТЬ» на терминале.</summary>
        private Button Key(string id, Transform parent, string color, string label, int row, Action onClick)
        {
            var b = _ui.Button(id, parent, color, label.ToUpper(), 0, row * (KeyH + 6), TermMenuW - 40, KeyH, Ui.Paper, onClick);
            _targets[id] = (RectTransform)b.transform;
            return b;
        }

        private void BuildTitle()
        {
            _titleRoot = Ui.Rect("Title", _screen, 0, 0, W, H);
            _ui.Image("Pic", _titleRoot, "title_0", 0, 0, W, H, null, true);
            var logo = _ui.Image1("Logo", _titleRoot, "logo-title", 0, 0);
            float mid = TermMenuX + TermMenuW / 2;
            Ui.Move(logo, Mathf.Max(16, mid - logo.rectTransform.sizeDelta.x / 2), 44);
            string sub = Trial ? U("titleSubTrial") : U("titleSub");
            var tag = _ui.Image("SubBg", _titleRoot, "dark_b3", 16, 84, _ui.Width(sub) + 16, 18);
            if (!Trial) Ui.Move(tag, mid - tag.rectTransform.sizeDelta.x / 2, 84);
            _ui.Label("Sub", tag.transform, sub, 8, 3, 500, 12, Ui.Phos);

            bool web = Application.platform == RuntimePlatform.WebGLPlayer;
            var term = _ui.Image("Term", _titleRoot, "crt_b8", TermMenuX, TermMenuY, TermMenuW, 178, null, true);
            _ui.Image("Chin", term.transform, "pixel", 2, 156, TermMenuW - 4, 20, Ui.C("d6c0c7"));
            _ui.Image("ChinLine", term.transform, "pixel", 7, 155, TermMenuW - 14, 1, Ui.Ink);
            _ui.Image("Plate", term.transform, "pixel", TermMenuW / 2 - 28, 160, 56, 12, Ui.C("cd8d59"));
            _ui.Label("Brand", term.transform, "SUMSANG", TermMenuW / 2 - 28, 160, 56, 12, Ui.Ink, TextAnchor.UpperCenter);
            _ui.Image("Led", term.transform, "pixel", TermMenuW - 22, 165, 6, 3, Ui.Phos);
            _titleMain = Ui.Rect("Main", term.transform, 20, 22, TermMenuW - 40, 130);
            _titleSettings = Ui.Rect("Settings", term.transform, 20, 22, TermMenuW - 40, 130);

            _keyContinue = Key("continue", _titleMain, "green", "", 0, () => { var s = ReadSave(); if (s != null) { _savedSeq = -1; Game.Load(s); } });
            Key("new", _titleMain, "green", T("new"), 1, () =>
            {
                _savedSeq = -1;
                Game.NewGame(Seed != 0 ? Seed : Environment.TickCount & 0x7fffffff);
                OpenCreate();
                StartIntro();
            });
            Key("settings", _titleMain, "green", T("settings"), 2, () => OpenSettings(true));
            Ui.Show(Key("quit", _titleMain, "red", T("quit"), 3, Application.Quit), !web);

            _ui.Label("Head", _titleSettings, T("settings").ToUpper(), 0, 4, TermMenuW - 40, 14, Ui.Phos, TextAnchor.UpperCenter, true);
            _ui.Image("Line", _titleSettings, "pixel", 0, 22, TermMenuW - 40, 1, Ui.PhosDim);
            _keySound = Key("set-sound", _titleSettings, "green", "", 1, () => { _sfx.On = !_sfx.On; PlayerPrefs.SetInt("sound", _sfx.On ? 1 : 0); });
            _keyScreen = Key("set-screen", _titleSettings, "green", "", 2, ToggleScreen);
            Ui.Show(_keyScreen, !web);
            Key("set-back", _titleSettings, "red", T("back"), 3, () => OpenSettings(false));

            _ui.Label("Version", _titleRoot, Txt.Fill(U("version"), "version", GameVersion.Value), 416, 342, 216, 12, Ui.Fog, TextAnchor.UpperRight);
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
        private readonly List<Image> _introRain = new List<Image>();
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

            // 1. Город сверху: улицы, над ними эстакады, сверху дождь
            var city = _introPics[CityI];
            _ui.Image("City", city, "intro-city", 0, 0, W, H);
            // дорога по y 40 и 104 (полупиксели), две полосы: вправо — нижняя, влево — верхняя
            foreach (int road in new[] { 40, 104 })
                for (int k = 0; k < 4; k++)
                {
                    AddCar(city, k == 1 ? "intro-bus-r" : "intro-car-r" + (k + road) % 4, k * 90 + road, road + (k == 1 ? 15 : 16), 34, false);
                    AddCar(city, k == 2 ? "intro-bus-l" : "intro-car-l" + (k + 1 + road / 8) % 4, k * 90 + 30, road + 3, -28, false);
                }
            _ui.Image("Over", city, "intro-over", 0, 0, W, H);
            foreach (int road in new[] { 58, 208 })
                for (int k = 0; k < 2; k++)
                {
                    AddCar(city, k == 0 ? "intro-bus-u" : "intro-car-u" + (road + k) % 4, road + (k == 0 ? 15 : 16), k * 100 + road / 4, -30, true);
                    AddCar(city, "intro-car-d" + (road / 2 + k * 3) % 4, road + 3, k * 100 + 20, 36, true);
                }
            _introRain.Add(_ui.Image("Rain", city, "intro-rain-0", 0, 0, W, H));

            // 2. Наезд на ЧестноБанк
            _introBank = _ui.Image("Bank", _introPics[BankI], "intro-bank-0", 0, 0, W, H);
            _introRain.Add(_ui.Image("Rain", _introPics[BankI], "intro-rain-0", 0, 0, W, H));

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
            foreach (var r in _introRain) _ui.SetSprite(r, "intro-rain-" + (int)(_introT * 10) % 3);
            float t = _introT;
            if (_intro == CityI)
                foreach (var c in _cars)
                {
                    float len = c.Vertical ? 220 : 360, p = Mathf.Round(Mathf.Repeat((c.Vertical ? c.Y : c.X) + 35 + c.Speed * t, len) - 35);
                    Ui.Move(c.Img, 2 * (c.Vertical ? c.X : p), 2 * (c.Vertical ? p : c.Y));
                }
            else if (_intro == BankI)
            {
                int f = Mathf.Clamp((int)((t - 0.6f) / 0.3f), 0, 8);
                float k = (t - 3.4f) % 3f; // приехали — неон барахлит
                bool dim = t > 3.4f && (k > 1.6f && k < 1.7f || k > 1.85f && k < 2.5f);
                _ui.SetSprite(_introBank, dim ? "intro-bank-dim" : "intro-bank-" + f);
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
