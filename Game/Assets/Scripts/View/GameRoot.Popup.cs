using System.Collections.Generic;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>
    /// События смены — окно поверх терминала (рабочее место остаётся на экране), темнота без света
    /// и переход на новый день: Серогорск, луна заходит, солнце встаёт.
    /// </summary>
    public sealed partial class GameRoot
    {
        // ================= Окно события поверх терминала =================
        private const float PopX = 138, PopY = 10, PopW = 244;
        private RectTransform _popRoot;
        private Image _popBox;
        private Text _popTitle, _popText;
        private readonly Typer _popTyper = new Typer();
        private readonly List<Button> _popBtns = new List<Button>();
        private int _popSeen = -1;

        private void BuildPopup()
        {
            _popRoot = Ui.Rect("Popup", _screen, 0, 0, W, H);
            _popBox = _ui.Image("Box", _popRoot, "dlg_b4", PopX, PopY, PopW, 160, null, true);
            _popTitle = _ui.Label("Title", _popBox.transform, "", 8, 6, PopW - 16, 14, Ui.Gold, TextAnchor.UpperCenter, true);
            _popText = _ui.Label("Text", _popBox.transform, "", 10, 26, PopW - 20, 60, Ui.Paper);
            _popBox.gameObject.AddComponent<ClickRelay>().OnClick = () => _popTyper.Finish();
            Ui.Show(_popRoot, false);
        }

        private void RefreshPopup(float dt)
        {
            var sc = Game.Scene;
            if (sc.Seq != _popSeen)
            {
                _popSeen = sc.Seq;
                string text = string.Join("\n\n", sc.Pages);
                _popTyper.Set(text);
                _popTyper.Shown = 0;
                foreach (var b in _popBtns) Destroy(b.gameObject);
                _popBtns.Clear();
                float titleH = _ui.Measure(sc.Title, PopW - 16, true), textH = _ui.Measure(text, PopW - 20);
                Ui.SetText(_popTitle, sc.Title);
                Ui.Place(_popText.rectTransform, 10, titleH + 12, PopW - 20, textH + 2);
                float h = Mathf.Max(160, titleH + 12 + textH + 12 + sc.Choices.Count * 24 + 4);
                float y = h - 4 - sc.Choices.Count * 24;
                for (int i = 0; i < sc.Choices.Count; i++)
                {
                    int k = i;
                    string label = sc.Choices[i].Label;
                    float w = Mathf.Clamp(_ui.Width(label) + 24, 110, PopW - 16);
                    var b = _ui.Button("Pop" + i, _popBox.transform, "amber", label, (PopW - w) / 2, y + i * 24, w, 20, Ui.Ink, () => Game.Choose(k));
                    _ui.SetButton(b, sc.Choices[i].Enabled, "amber");
                    _targets["pop" + i] = (RectTransform)b.transform;
                    _popBtns.Add(b);
                }
                _popBox.rectTransform.sizeDelta = new Vector2(PopW, h);
                _tw.Move(_popBox, new Vector2(PopX, PopY - 12), new Vector2(PopX, PopY), 0.16f);
                _sfx.Play("pop");
            }
            Ui.SetText(_popText, _popTyper.Step(dt, (ch, i) => Say(null, null, ch, i, _popTyper.Full)));
            foreach (var b in _popBtns) Ui.Show(b, _popTyper.Done);
            var kb = Keyboard.current;
            if (kb != null && !_menuOpen && (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame))
            {
                if (!_popTyper.Done) _popTyper.Finish();
                else if (sc.Choices.Count == 1) { _sfx.Play("click"); Game.Choose(0); }
            }
        }

        // ================= Свет отключили: темно везде, кроме экрана терминала =================
        private RectTransform _dark;

        private void BuildDark(Transform r)
        {
            _dark = Ui.Rect("Dark", r, 0, 0, W, H);
            var c = new Color(0.03f, 0.03f, 0.08f, 0.6f);
            _ui.Image("Top", _dark, "pixel", 0, 0, W, 13, c);
            _ui.Image("Left", _dark, "pixel", 0, 13, 132, 163, c);
            _ui.Image("Right", _dark, "pixel", 384, 13, W - 384, 163, c);
            _ui.Image("Bottom", _dark, "pixel", 0, 176, W, H - 176, c);
            Ui.Show(_dark, false);
        }

        // ================= Новый день: Серогорск на рассвете =================
        private const float DawnTime = 5f;
        private RectTransform _dawnRoot;
        private Image _dawnSky, _dawnCity, _dawnMoon, _dawnSun, _dawnTag;
        private Text _dawnText;
        private float _dawnT;
        private int _dawnDay;

        private void BuildDawn()
        {
            _dawnRoot = Ui.Rect("Dawn", _screen, 0, 0, W, H);
            _dawnSky = _ui.Image("Sky", _dawnRoot, "dawn-sky-0", 0, 0, W, H, null, true);
            _dawnMoon = _ui.Image2("Moon", _dawnRoot, "dawn-moon", 0, 0);
            _dawnSun = _ui.Image2("Sun", _dawnRoot, "dawn-sun", 0, 0);
            _dawnCity = _ui.Image("City", _dawnRoot, "dawn-city-0", 0, 0, W, H);
            _dawnTag = _ui.Image("Tag", _dawnRoot, "tag_b3", 8, 8, 200, 18);
            _dawnText = _ui.Label("Text", _dawnTag.transform, "", 6, 2, 300, 14, Ui.Ink, TextAnchor.UpperLeft, true);
            Ui.Show(_dawnRoot, false);
        }

        private bool DawnOn => _dawnT > 0;

        // ================= Дорога на работу: дом → автобус → банк (tools/art/shots/way_bus.py) =================
        private const float WayStep = 0.3f;
        private const int WayScenes = 3, WaySteps = 8, WayHold = 2; // последний шаг держится дольше
        private RectTransform _wayRoot;
        private readonly Image[] _wayPics = new Image[3]; // фон, автобус или люди, герой
        private float _wayT = -1;
        private int _wayAt = -1;
        private bool _wasCreate;
        public bool WayOn => _wayT >= 0;
        /// <summary>Идёт утро: рассвет или дорога — экран дня ещё не показан.</summary>
        private bool MorningOn => DawnOn || WayOn;

        private void BuildWay()
        {
            _wayRoot = Ui.Rect("Way", _screen, 0, 0, W, H);
            _ui.Image("Back", _wayRoot, "pixel", 0, 0, W, H, Ui.Ink, true);
            for (int i = 0; i < _wayPics.Length; i++) _wayPics[i] = _ui.Image("Pic" + i, _wayRoot, "pixel", (W - 512) / 2, (H - 300) / 2, 512, 300);
            var skip = _ui.Button("Skip", _wayRoot, "amber", U("skip"), W - 104, H - 26, 96, 20, Ui.Ink, EndWay);
            _targets["skip"] = (RectTransform)skip.transform;
            Ui.Show(_wayRoot, false);
        }

        private void StartWay()
        {
            _wayT = 0; _wayAt = -1;
            foreach (var pic in WayFrame(0, 0)) Art.Preload(pic);
        }
        private void EndWay() { if (!WayOn) return; _wayT = -1; Ui.Show(_wayRoot, false); StartFade(); }

        /// <summary>Слои шага 0–7 сцены 0–2: фон, автобус или люди, герой. a — первые четыре шага, b — последние.</summary>
        private string[] WayFrame(int scene, int step)
        {
            var way = Game.WayToday;
            string at = (scene + 1) + (step < 4 ? "a" : "b"), f = "_" + step % 4, w = "way-bus-";
            string mid = scene == 0 ? "car-" + at + "-c" + way.Bus : scene == 1 ? "ride-r" + way.Riders : "crowd-p" + way.Crowd;
            return new[] { w + at + (scene == 1 ? "-c" + way.Bus : "") + f, w + mid + f, Game.HeroPic(w + "hero-" + at, _ui.Has) + f };
        }

        private void StepWay(float dt)
        {
            Ui.Show(_wayRoot, WayOn && !DawnOn);
            if (!WayOn || DawnOn) return;
            var kb = Keyboard.current;
            if (kb != null && !_menuOpen && (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame)) { EndWay(); return; }
            int per = WaySteps + WayHold, at = (int)(_wayT / WayStep);
            if (at >= per * WayScenes) { EndWay(); return; }
            if (at != _wayAt)
            {
                if (_wayAt < 0 || at / per != _wayAt / per) StartFade();
                int step = Mathf.Min(at % per, WaySteps - 1);
                var pics = WayFrame(at / per, step);
                for (int i = 0; i < pics.Length; i++) _ui.SetSprite(_wayPics[i], pics[i]);
                // Следующие четыре шага — заранее, чтобы автобус не дёрнулся
                int half = at / per * 2 + step / 4 + 1;
                if (half < WayScenes * 2) foreach (var pic in WayFrame(half / 2, half % 2 * 4)) Art.Preload(pic);
                if (at % per < WaySteps && step % 2 == 0) _sfx.Play(at / per == 1 && step == 6 ? "drawer" : "steps");
                _wayAt = at;
            }
            if (!_menuOpen) _wayT += dt;
        }

        /// <summary>Для самопроверки: показать шаг дороги.</summary>
        public string HoldWay(int scene, int step)
        {
            _dawnT = 0; _wayT = (scene * (WaySteps + WayHold) + step + 0.5f) * WayStep; _wayAt = -1;
            StepWay(0); _fadeT = 0;
            foreach (var pic in WayFrame(scene, step)) if (!_ui.Has(pic)) return pic;
            return null;
        }

        /// <summary>Наступил следующий день той же игры (не загрузка) — рассвет и дорога на работу; в первый день — только дорога.</summary>
        private void WatchDay()
        {
            if (Game.S == null || Game.Phase == Phase.Title || Game.Phase == Phase.Ended) { _dawnDay = 0; _dawnT = 0; _wayT = -1; _wasCreate = false; return; }
            if (Game.Scene != null && Game.Scene.Kind == "create") { _wasCreate = true; _dawnDay = Game.Day; return; }
            if (_wasCreate) { _wasCreate = false; StartWay(); }
            if (Game.Day == _dawnDay) return;
            bool next = _dawnDay > 0 && Game.Day == _dawnDay + 1;
            _dawnDay = Game.Day;
            if (!next) return;
            StartWay();
            _dawnT = DawnTime;
            Ui.SetText(_dawnText, Txt.Fill(Content.S["titles"]["dawn"].Str, "n", Game.Day));
            _dawnTag.rectTransform.sizeDelta = new Vector2(_ui.Width(_dawnText.text, true) + 14, 18);
        }

        private void StepDawn(float dt)
        {
            if (DawnOn && !_menuOpen)
            {
                _dawnT -= dt;
                var kb = Keyboard.current;
                if (kb != null && (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame)) _dawnT = 0;
                if (!DawnOn) StartFade();
            }
            Ui.Show(_dawnRoot, DawnOn);
            if (!DawnOn) return;
            float t = 1 - _dawnT / DawnTime;
            _ui.SetSprite(_dawnSky, "dawn-sky-" + Mathf.Clamp((int)(t * 6), 0, 5));
            _ui.SetSprite(_dawnCity, "dawn-city-" + (t > 0.6f ? 1 : 0));
            // Луна уходит за дома справа, потом слева поднимается солнце; шаг — 2 px, как у остальной графики
            float m = Mathf.Clamp01(t / 0.55f), s = Mathf.Clamp01((t - 0.4f) / 0.6f);
            Ui.Move(_dawnMoon, 2 * Mathf.Round((430 + 60 * m) / 2), 2 * Mathf.Round((40 + 260 * m * m) / 2));
            Ui.Move(_dawnSun, 2 * Mathf.Round((130 + 40 * s) / 2), 2 * Mathf.Round((310 - 240 * Ui.EaseOut(s)) / 2));
        }

        /// <summary>Для самопроверки (AutoShots): остановить рассвет на доле пути, чтобы снять его.</summary>
        /// <summary>Для самопроверки: снять кадр без растворения.</summary>
        public void FinishFade() { _dawnT = 0; _wayT = -1; _fadeT = 0; }
        public void HoldDawn(float part) { _dawnT = DawnTime * (1 - part); _wayT = -1; _fadeT = 0; }
    }
}
