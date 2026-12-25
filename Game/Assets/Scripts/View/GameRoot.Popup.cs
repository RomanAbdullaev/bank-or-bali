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

        /// <summary>Наступил следующий день той же игры (не загрузка и не новая игра) — показать рассвет.</summary>
        private void WatchDay()
        {
            if (Game.S == null || Game.Phase == Phase.Title || Game.Phase == Phase.Ended) { _dawnDay = 0; _dawnT = 0; return; }
            if (Game.Day == _dawnDay) return;
            bool next = _dawnDay > 0 && Game.Day == _dawnDay + 1;
            _dawnDay = Game.Day;
            if (!next) return;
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
        public void FinishFade() { _dawnT = 0; _fadeT = 0; }
        public void HoldDawn(float part) { _dawnT = DawnTime * (1 - part); _fadeT = 0; }
    }
}
