using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>
    /// Экран игры 640×360: титул, анкета героя, сцены дня, меню (этот файл), стойка (GameRoot.Counter.cs) и мини-игры (GameRoot.Mini.cs).
    /// Только показывает состояние Core.Game и передаёт ему действия игрока.
    /// </summary>
    public sealed partial class GameRoot : MonoBehaviour
    {
        public ArtLibrary Art;
        public int Seed;

        public Game Game { get; private set; }
        public Content Content { get; private set; }
        private Ui _ui;
        private Camera _cam;
        private Sfx _sfx;
        private RectTransform _screen;
        private readonly Tweens _tw = new Tweens();
        private readonly Dictionary<string, RectTransform> _targets = new Dictionary<string, RectTransform>();
        public RectTransform Target(string id) => _targets.TryGetValue(id, out var rt) && rt != null && rt.gameObject.activeInHierarchy ? rt : null;
        public Camera Camera => _cam;
        public RectTransform ScreenRect => _screen;

#if BOB_TRIAL
        /// <summary>Сборка для тестировщиков (tools/unity.ps1 build-trial): только учебная неделя, своё сохранение.</summary>
        private const bool Trial = true;
#else
        private const bool Trial = false;
#endif
        private string SavePath => Path.Combine(Application.persistentDataPath, Trial ? "save-trial.json" : "save.json");
        private int _savedSeq;
        private bool _menuOpen;
        private const int W = 640, H = 360;

        /// <summary>Кадр анимации иллюстраций и фона (4 кадра, 4 раза в секунду).</summary>
        private static int Frame => (int)(Time.unscaledTime * 4) % 4;

        private void Awake()
        {
            var g = Resources.Load<TextAsset>("Data/game");
            var s = Resources.Load<TextAsset>("Data/story");
            var c = Resources.Load<TextAsset>("Data/characters");
            if (g == null || s == null) { Debug.LogError("[BankOrBali] Нет Resources/Data/*.json — Bank or Bali → Настроить проект"); enabled = false; return; }
            Content = new Content(g.text, s.text, c != null ? c.text : null);
            Game = new Game(Content) { TrialOnly = Trial, WaitLeave = true };
            _ui = new Ui(Art);
            _cam = Camera.main;
            // Без слушателя Unity молчит: сцена собирается кодом и его не содержит
            if (_cam.GetComponent<AudioListener>() == null) _cam.gameObject.AddComponent<AudioListener>();
            _sfx = gameObject.AddComponent<Sfx>();
            _sfx.On = PlayerPrefs.GetInt("sound", 1) == 1;
            _ui.OnClickSound = () => _sfx.Play("click");
            PointFilter(Art.Regular);
            PointFilter(Art.Bold);
            Font.textureRebuilt += PointFilter;
            Build();
        }

        private void OnDestroy() { Font.textureRebuilt -= PointFilter; }

        private static void PointFilter(Font f)
        {
            if (f != null && f.material != null && f.material.mainTexture != null) f.material.mainTexture.filterMode = FilterMode.Point;
        }

        private string U(string key) => Content.Ui(key);
        public void Sound(string name) => _sfx.Play(name);
        public void SoundVoice(string face, string gender, char ch) => _sfx.Voice(face, gender, ch, false);

        /// <summary>Допечатать текст и доиграть анимации сразу (самопроверка снимает экран без ожидания).</summary>
        public void FinishTyping()
        {
            _dawnT = 0;
            Ui.Show(_dawnRoot, false);
            _popTyper.Finish();
            if (Game.Scene != null && Game.Scene.Pages.Count > 0)
            {
                _page = Game.Scene.Pages.Count - 1;
                _sceneTyper.Set(Game.Scene.Pages[_page]);
                _sceneTyper.Finish();
            }
            if (Game.Current != null) { _clientShown = Game.Current.Id; _clientFace = Game.Current.Face; _approach = 3; _leaving = false; _approachT = 0; }
            if (Game.SpeechSeq != _speechSeen) { _speechSeen = Game.SpeechSeq; Paginate(Unquote(Game.Speech)); }
            _speechPage = Mathf.Max(0, _speechPages.Count - 1);
            if (_speechPages.Count > 0) _speech.Set(_speechPages[_speechPage]);
            _speech.Finish();
            _tw.Finish();
            _fadeT = 0;
            Ui.Show(_fade, false);
        }
        private string G(string text) => Txt.Genderize(text, Game.S?.Hero.Gender ?? "m");

        // ================= Сборка =================
        private void Build()
        {
            if (FindAnyObjectByType<EventSystem>() == null)
                new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule));
            var cgo = new GameObject("Canvas", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            cgo.transform.SetParent(transform, false);
            var canvas = cgo.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.WorldSpace;
            canvas.worldCamera = _cam;
            var crt = (RectTransform)cgo.transform;
            crt.sizeDelta = new Vector2(PixelScreen.Width, PixelScreen.Height);
            crt.position = Vector3.zero;
            var scaler = cgo.GetComponent<CanvasScaler>();
            scaler.dynamicPixelsPerUnit = 1;
            scaler.referencePixelsPerUnit = 1;
            _screen = Ui.Rect("Screen", crt, 0, 0, W, H);

            BuildCounter();
            BuildScene();
            BuildPopup();
            BuildCreate();
            BuildTitle();
            BuildDawn();
            BuildMenu();
            _fade = _ui.Image("Fade", _screen, "pixel", 0, 0, W, H, Ui.Ink);
            // Свой пиксельный курсор поверх всего (системный скрыт): стрелка, рука, кулак, лупа
            _cursorLayer = Ui.Rect("CursorLayer", crt, 0, 0, W, H);
            _cursor = _ui.Image1("Cursor", _cursorLayer, "cursor", 0, 0);
            ShowTitle();
        }

        // ================= Кадр =================
        private string _screenKey = "";

        private void Update()
        {
            if (Game == null) return;
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame && Game.Phase != Phase.Title) ToggleMenu();
            Game.Paused = _menuOpen || _memoOpen;
            Game.Tick(dt);

            if (Game.Phase == Phase.Ended) { DeleteSave(); Game.ToTitle(); ShowTitle(); }
            if (Game.S != null && Game.SaveSeq != _savedSeq && !Game.GameOver) { _savedSeq = Game.SaveSeq; WriteSave(); }
            if (Game.GameOver) DeleteSave();

            bool shift = Game.Phase == Phase.Shift;
            bool scene = Game.Phase == Phase.Scene && Game.Scene != null;
            bool create = scene && Game.Scene.Kind == "create";
            // Событие смены — окно поверх терминала: стойка остаётся на экране
            bool popup = scene && Game.Scene.Popup;
            if (popup) { scene = false; shift = true; }
            WatchDay();
            // Смена экрана — переход растворением
            string key = (shift ? "Shift" : Game.Phase.ToString()) + ":" + (scene ? Game.Scene.Seq.ToString() : "") + ":" + (shift ? Game.Day + "/" + Game.Half : "");
            if (key != _screenKey)
            {
                bool bigChange = _screenKey == "" || !scene || _lastWasScene != true || (scene && Game.Scene.Bg != _lastBg);
                _screenKey = key;
                if (bigChange) StartFade();
                _lastWasScene = scene;
                _lastBg = scene ? Game.Scene.Bg : null;
            }
            Ui.Show(_titleRoot, Game.Phase == Phase.Title);
            Ui.Show(_createRoot, create);
            Ui.Show(_sceneRoot, scene && !create && !DawnOn);
            Ui.Show(_counterRoot, shift);
            _sfx.Ambience(shift && !_menuOpen, Game.Weather);
            _sfx.Music(!shift && !_menuOpen);
            Ui.Show(_popRoot, popup);
            if (scene && !create && !DawnOn) RefreshScene(dt);
            if (create) RefreshCreate();
            if (shift) RefreshCounter(dt); else ResetClientView(); // после обеда за стойкой не остаётся прежний клиент
            if (popup) RefreshPopup(dt);
            if (Game.Phase == Phase.Title) RefreshTitle(dt);
            StepDawn(dt);
            Ui.Show(_menuBtn, Game.Phase != Phase.Title && !create);
            if (_menuOpen) RefreshMenu();
            _tw.Step(dt);
            StepFade(dt);
            StepShake(dt);
            StepCursor();
        }

        private bool? _lastWasScene;
        private string _lastBg;

        // ================= Курсор =================
        private RectTransform _cursorLayer;
        private Image _cursor;

        private void StepCursor()
        {
            var m = Mouse.current;
            bool inside = m != null && Application.isFocused;
            if (inside)
            {
                var sp = m.position.ReadValue();
                inside = sp.x >= 0 && sp.y >= 0 && sp.x <= Screen.width && sp.y <= Screen.height;
            }
            Cursor.visible = !inside;
            Ui.Show(_cursor, inside);
            if (!inside) return;
            string sprite; Vector2 hot;
            bool loupe = Game.Phase == Phase.Shift && Game.Mode == Mode.Refuse && !_menuOpen && !_memoOpen;
            if (Drag.Active) { sprite = "cursor-grab"; hot = new Vector2(8, 8); }
            else if (loupe) { sprite = "loupe"; hot = new Vector2(6, 6); }
            else if (Hover.AnyClickable) { sprite = "cursor-hand"; hot = new Vector2(6, 1); }
            else { sprite = "cursor"; hot = Vector2.zero; }
            if (_cursor.sprite == null || _cursor.sprite.name != sprite)
            {
                _ui.SetSprite(_cursor, sprite);
                if (_cursor.sprite != null) _cursor.rectTransform.sizeDelta = _cursor.sprite.rect.size;
            }
            var world = _cam.ScreenToWorldPoint(new Vector3(m.position.ReadValue().x, m.position.ReadValue().y, 10));
            var local = _cursorLayer.InverseTransformPoint(world);
            Ui.Move(_cursor, Mathf.Floor(local.x - hot.x), Mathf.Floor(-local.y - hot.y));
            _cursorLayer.SetAsLastSibling();
        }

        // ================= Переходы и тряска =================
        private Image _fade;
        private float _fadeT;
        private const float FadeTime = 0.36f;

        private void StartFade() { _fadeT = FadeTime; }

        /// <summary>Растворение через пиксельный узор: чёрный → узор 3 → 2 → 1 → картинка.</summary>
        private void StepFade(float dt)
        {
            _fadeT -= dt;
            bool on = _fadeT > 0;
            Ui.Show(_fade, on);
            if (!on) return;
            _fade.transform.SetAsLastSibling();
            int step = Mathf.Clamp((int)(_fadeT / FadeTime * 4), 0, 3);
            string sprite = step == 3 ? "pixel" : "dither-" + (step + 1);
            _ui.SetSprite(_fade, sprite);
            _fade.type = sprite == "pixel" ? Image.Type.Simple : Image.Type.Tiled;
            _fade.color = sprite == "pixel" ? Ui.Ink : Color.white;
        }

        private float _shakeT;
        private void Shake(float t) { _shakeT = Mathf.Max(_shakeT, t); }

        private void StepShake(float dt)
        {
            _shakeT -= dt;
            float s = _shakeT > 0 ? (Mathf.Floor(_shakeT * 40) % 2 == 0 ? 2 : -2) : 0;
            _screen.anchoredPosition = new Vector2(s, _shakeT > 0 ? -Mathf.Abs(s) / 2 : 0);
        }

        // ================= Сохранение =================
        private void WriteSave()
        {
            try { File.WriteAllText(SavePath, Game.S.ToJson()); }
            catch (Exception e) { Debug.LogWarning("[BankOrBali] Сохранение: " + e.Message); }
        }

        private void DeleteSave()
        {
            try { if (File.Exists(SavePath)) File.Delete(SavePath); } catch { /* нет доступа — не страшно */ }
        }

        private State ReadSave()
        {
            try { return File.Exists(SavePath) ? State.FromJson(File.ReadAllText(SavePath)) : null; }
            catch { return null; }
        }

        // ================= Печатная машинка =================
        /// <summary>Постепенная печать: ≈50 знаков/с, паузы после знаков препинания (docs/tech.md).</summary>
        private sealed class Typer
        {
            public string Full = "";
            public float Shown;
            public bool Done => Shown >= Full.Length;
            public void Set(string s) { if (s != Full) { Full = s ?? ""; Shown = 0; } }
            public void Finish() { Shown = Full.Length; }
            public string Step(float dt, Action<char, int> tick)
            {
                if (!Done)
                {
                    int before = (int)Shown;
                    char prev = before > 0 && before <= Full.Length ? Full[before - 1] : ' ';
                    float speed = ".!?…".IndexOf(prev) >= 0 ? 12 : ",;:—".IndexOf(prev) >= 0 ? 22 : 50;
                    Shown = Mathf.Min(Full.Length, Shown + dt * speed);
                    for (int i = before; i < (int)Shown; i++) if (Full[i] != ' ') tick?.Invoke(Full[i], i);
                }
                return Full.Substring(0, (int)Shown);
            }
        }

        /// <summary>Звук печати: у говорящего с лицом — его голос, у рассказчика (без лица) — стук букв.</summary>
        private void Say(string face, string gender, char ch, int i, string full)
        {
            if (string.IsNullOrEmpty(face)) { if (i % 3 == 0) _sfx.Play("type"); }
            else _sfx.Voice(face, gender, ch, full.TrimEnd().EndsWith("?") && i > full.Length - 9);
        }

        // ================= Живое лицо =================
        /// <summary>Лицо говорит (рот открыт через кадр, пока печатается текст) и моргает раз в несколько секунд.</summary>
        private string FaceFrame(string face, bool talking, float seed)
        {
            if (string.IsNullOrEmpty(face)) return null;
            float t = Time.unscaledTime + seed;
            if (talking && (int)(t * 8) % 2 == 0 && _ui.Has(face + "_t")) return face + "_t";
            if (t % 3.4f < 0.12f && _ui.Has(face + "_b")) return face + "_b";
            return face;
        }

        // ================= Список-меню с курсором ▸ =================
        private sealed class MenuRow
        {
            public RectTransform Rt;
            public Text Text, Cursor;
            public Hover Hover;
            public bool Enabled = true;
        }

        private MenuRow Row(Transform parent, string id, string label, float x, float y, float w, Action onClick)
        {
            float h = Mathf.Max(14, _ui.Measure(label, w - 14) + 4);
            var bg = _ui.Image(id, parent, "pixel", x, y, w, h, new Color(0, 0, 0, 0), true);
            var row = new MenuRow { Rt = bg.rectTransform };
            row.Cursor = _ui.Label("Cur", bg.transform, "▸", 0, 2, 10, 12, Ui.Gold);
            row.Text = _ui.Label("T", bg.transform, label, 12, 2, w - 14, h, Ui.Paper);
            row.Hover = bg.gameObject.AddComponent<Hover>();
            bg.gameObject.AddComponent<ClickRelay>().OnClick = () => { if (row.Enabled) { _sfx.Play("click"); onClick(); } };
            _targets[id] = row.Rt;
            return row;
        }

        private void PaintRow(MenuRow r, bool selected = false)
        {
            bool hot = r.Enabled && (r.Hover.In || selected);
            Ui.Show(r.Cursor, hot);
            r.Text.color = !r.Enabled ? Ui.Mist : hot ? Ui.Lamp : Ui.Paper;
            Ui.Move(r.Text, hot ? 13 : 12, 2);
        }

        // ================= Титул =================
        private RectTransform _titleRoot;
        private Image _titlePic, _titleLogo;
        private readonly List<MenuRow> _titleRows = new List<MenuRow>();
        private MenuRow _rowContinue, _rowQuit;

        private void BuildTitle()
        {
            _titleRoot = Ui.Rect("Title", _screen, 0, 0, W, H);
            _titlePic = _ui.Image("Pic", _titleRoot, "title_0", 0, 0, W, H, null, true);
            _titleLogo = _ui.Image1("Logo", _titleRoot, "logo-title", 0, 56);
            Ui.Move(_titleLogo, (W - _titleLogo.rectTransform.sizeDelta.x) / 2, 56);
            _ui.Label("Sub", _titleRoot, Trial ? U("titleSubTrial") : U("titleSub"), 0, 106, W, 14, Ui.Phos, TextAnchor.UpperCenter);
            var p = _ui.Image("Text", _titleRoot, "dlg_b4", 16, 232, 376, 116);
            _ui.Label("T", p.transform, Content.G["title"]["text"].Str.Replace(" — ", "\u00A0— "), 10, 8, 356, 100, Ui.Fog); // тире не уходит в начало строки
            var m = _ui.Image("Menu", _titleRoot, "dlg_b4", 416, 252, 208, 76);
            _rowContinue = Row(m.transform, "continue", "", 10, 8, 188, () => { var s = ReadSave(); if (s != null) { _savedSeq = -1; Game.Load(s); } });
            var rowNew = Row(m.transform, "new", Content.G["title"]["new"].Str, 10, 28, 188, () => { _savedSeq = -1; Game.NewGame(Seed != 0 ? Seed : Environment.TickCount & 0x7fffffff); OpenCreate(); });
            _rowQuit = Row(m.transform, "quit", Content.G["title"]["quit"].Str, 10, 48, 188, Application.Quit);
            _titleRows.AddRange(new[] { _rowContinue, rowNew, _rowQuit });
            _ui.Label("Version", _titleRoot, Txt.Fill(U("version"), "version", GameVersion.Value), 416, 334, 208, 12, Ui.Mist, TextAnchor.UpperRight);
        }

        private void ShowTitle()
        {
            _menuOpen = false;
            Ui.Show(_menuRoot, false);
        }

        private State _titleSaveCache;

        private void RefreshTitle(float dt)
        {
            var s = _titleSaveCache;
            if (Time.frameCount % 30 == 1) s = _titleSaveCache = ReadSave();
            _rowContinue.Enabled = s != null;
            Ui.SetText(_rowContinue.Text, s != null ? Txt.Fill(Content.G["title"]["continue"].Str, "day", s.Day) : Content.G["title"]["continue"].Str.Split('(', '·')[0].Trim());
            Ui.Show(_rowQuit.Rt, Application.platform != RuntimePlatform.WebGLPlayer);
            foreach (var r in _titleRows) PaintRow(r);
            _ui.SetSprite(_titlePic, "title_" + Frame);
            Ui.Move(_titleLogo, Ui.Pos(_titleLogo).x, 56 + ((int)(Time.unscaledTime * 2) % 2));
        }

        // ================= Анкета героя =================
        private RectTransform _createRoot;
        private InputField _inFirst, _inLast;
        private Image _createFace;
        private Button _bMale, _bFemale, _bSign;
        private Text _createNeed;
        private string _cGender = "m";
        private int _cFace;

        private InputField Input(string name, Transform parent, float x, float y, float w)
        {
            var bg = _ui.Image(name, parent, "box_b2", x, y, w, 16, null, true);
            var text = _ui.Label("Text", bg.transform, "", 4, 2, w - 8, 12, Ui.Ink);
            text.supportRichText = false;
            var ph = _ui.Label("Ph", bg.transform, "…", 4, 2, w - 8, 12, Ui.Mist);
            var f = bg.gameObject.AddComponent<InputField>();
            f.textComponent = text;
            f.placeholder = ph;
            f.characterLimit = 14;
            f.caretColor = Ui.Ink;
            f.customCaretColor = true;
            f.selectionColor = new Color(0.85f, 0.66f, 0.3f, 0.6f);
            f.lineType = InputField.LineType.SingleLine;
            return f;
        }

        /// <summary>Анкета ЧестноБанка: бланк с шапкой, поля имени, пол, фото, подпись.</summary>
        private void BuildCreate()
        {
            _createRoot = Ui.Rect("Create", _screen, 0, 0, W, H);
            var pic = _ui.Image("Pic", _createRoot, "corridor_0", 0, 0, W, H, null, true);
            pic.color = new Color(0.4f, 0.4f, 0.45f);
            var p = _ui.Image("Form", _createRoot, "sheet_b8", 150, 14, 340, 332);
            var t = p.transform;
            _ui.Image("Head", t, "pixel", 1, 1, 338, 22, Ui.Green);
            _ui.Image("HeadLine", t, "pixel", 1, 23, 338, 1, Ui.Gold);
            _ui.Image1("Logo", t, "logo", 8, 5);
            _ui.Label("Bank", t, U("bank"), 36, 5, 120, 14, Ui.Lamp, TextAnchor.UpperLeft, true);
            _ui.Label("No", t, U("createForm"), 200, 7, 132, 12, Ui.Phos, TextAnchor.UpperRight);
            _ui.Label("Title", t, U("createTitle"), 0, 30, 340, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("Line", t, "pixel", 16, 46, 308, 1, Ui.Ink);
            _ui.Label("LName", t, U("createName"), 16, 54, 150, 12, Ui.PaperDim);
            _inFirst = Input("First", t, 16, 66, 170);
            _ui.Label("LLast", t, U("createLast"), 16, 88, 150, 12, Ui.PaperDim);
            _inLast = Input("Last", t, 16, 100, 170);
            _ui.Label("LSex", t, U("createSex"), 16, 124, 150, 12, Ui.PaperDim);
            _bMale = _ui.Button("Male", t, "paper", U("male"), 16, 136, 82, 18, Ui.Ink, () => { _cGender = "m"; _cFace = 0; });
            _bFemale = _ui.Button("Female", t, "paper", U("female"), 104, 136, 82, 18, Ui.Ink, () => { _cGender = "f"; _cFace = 0; });
            _ui.Label("LLook", t, U("createLook"), 206, 54, 118, 12, Ui.PaperDim, TextAnchor.UpperCenter);
            var frame = _ui.Image("FaceBg", t, "dark_b3", 230, 66, 70, 82);
            _createFace = _ui.Image("Face", frame.transform, null, 15, 17, 40, 48);
            _ui.Button("Prev", t, "blue", "◂", 208, 98, 18, 18, Ui.Paper, () => _cFace = (_cFace + 23) % 24);
            _ui.Button("Next", t, "blue", "▸", 304, 98, 18, 18, Ui.Paper, () => _cFace = (_cFace + 1) % 24);
            _ui.Button("Random", t, "blue", U("random"), 230, 152, 70, 18, Ui.Paper, RandomHero);
            _ui.Label("Note", t, U("createNote"), 16, 182, 308, 28, Ui.PaperDim);
            _ui.Image("SigLine", t, "pixel", 16, 256, 170, 1, Ui.Ink);
            _ui.Label("SigL", t, U("createSig"), 16, 258, 170, 12, Ui.Mist);
            _ui.Image("StampZone", t, "pixel", 230, 218, 70, 1, Ui.Mist);
            _ui.Label("MP", t, U("createStamp"), 230, 220, 70, 12, Ui.Mist, TextAnchor.UpperCenter);
            _createNeed = _ui.Label("Need", t, U("createNeed"), 16, 280, 308, 12, Ui.RedDark, TextAnchor.UpperCenter);
            _bSign = _ui.Button("Sign", t, "green", U("createGo"), 100, 298, 140, 22, Ui.Paper, () =>
            {
                if (Game.CreateHero(_cGender, _inFirst.text, _inLast.text, _cGender + _cFace.ToString("00"))) { _sfx.Play("stamp"); Shake(0.15f); }
            });
            _targets["sign"] = (RectTransform)_bSign.transform;
            _targets["first"] = (RectTransform)_inFirst.transform;
            _targets["last"] = (RectTransform)_inLast.transform;
        }

        private List<string> HeroNames(string k) => Content.G["hero"]["randomNames"][k].Strings();

        private void RandomHero()
        {
            var r = new System.Random();
            _cGender = r.Next(2) == 0 ? "m" : "f";
            _cFace = r.Next(24);
            var first = HeroNames(_cGender == "m" ? "firstM" : "firstF"); var last = HeroNames(_cGender == "m" ? "lastM" : "lastF");
            _inFirst.text = first[r.Next(first.Count)];
            _inLast.text = last[r.Next(last.Count)];
        }

        private void OpenCreate()
        {
            _inFirst.text = ""; _inLast.text = ""; _cGender = "m"; _cFace = 0;
        }

        private void RefreshCreate()
        {
            _ui.SetSprite(_createFace, FaceFrame(_cGender + _cFace.ToString("00"), false, 0));
            _ui.SetButton(_bMale, true, _cGender == "m" ? "amber" : "paper");
            _ui.SetButton(_bFemale, true, _cGender == "f" ? "amber" : "paper");
            bool ok = _inFirst.text.Trim().Length > 0 && _inLast.text.Trim().Length > 0;
            _ui.SetButton(_bSign, ok, "green");
            Ui.Show(_createNeed, !ok);
            if (Keyboard.current != null && Keyboard.current.tabKey.wasPressedThisFrame)
            {
                if (_inFirst.isFocused) _inLast.ActivateInputField(); else _inFirst.ActivateInputField();
            }
        }

        // ================= Сцены дня =================
        private RectTransform _sceneRoot, _sceneSheet, _sceneRows, _choiceBox;
        private Image _scenePic, _sceneGuest, _sceneCook, _sceneFace, _sceneFaceBg, _sceneBox, _sceneTitleBg, _whoTag;
        private Text _sceneTitle, _sceneWho, _sceneText, _sheetTitle, _sheetInfo;
        private int _sceneSeen = -1, _page;
        private string _scenePicName, _sceneFaceName;
        private readonly Typer _sceneTyper = new Typer();
        private readonly List<Button> _choiceBtns = new List<Button>();
        private Text _choiceCursor;
        private Button _sheetBtn, _scenePageBtn;
        private int _choiceSel;

        // Окно текста — низкое, чтобы не закрывать картинку; кнопки выбора — внутри окна, справа внизу
        private const float BoxX = 8, BoxW = 624, BoxBaseH = 70;
        private float _boxH = BoxBaseH, _boxY = H - 6 - BoxBaseH;

        private void BuildScene()
        {
            _sceneRoot = Ui.Rect("SceneScreen", _screen, 0, 0, W, H);
            // Подложка — для сцен дизайнера, которые меньше экрана (кабинет 512×300)
            _ui.Image("Back", _sceneRoot, "pixel", 0, 0, W, H, Ui.Ink, true);
            _scenePic = _ui.Image("Pic", _sceneRoot, "office_0", 0, 0, W, H, null, true);
            _sceneCook = _ui.Image("Cook", CookBox(), "big_valya", 0, 5, 128, 128);
            _sceneGuest = _ui.Image("Guest", _sceneRoot, null, GuestPos.x, GuestPos.y, 128, 128);
            _sceneTitleBg = _ui.Image("TitleBg", _sceneRoot, "tag_b3", 8, 8, 200, 18);
            _sceneTitle = _ui.Label("Title", _sceneTitleBg.transform, "", 6, 2, 300, 14, Ui.Ink, TextAnchor.UpperLeft, true);
            _sceneBox = _ui.Image("Box", _sceneRoot, "dlg_b4", BoxX, _boxY, BoxW, _boxH, null, true);
            _sceneBox.gameObject.AddComponent<ClickRelay>().OnClick = () => _sceneTyper.Finish(); // клик только допечатывает текст
            _sceneFaceBg = _ui.Image("FaceBg", _sceneBox.transform, "panel_b3", 8, 10, 50, 58);
            _sceneFace = _ui.Image("Face", _sceneFaceBg.transform, null, 5, 5, 40, 48);
            _whoTag = _ui.Image("WhoTag", _sceneRoot, "tag_b3", BoxX + 64, _boxY - 12, 100, 16);
            _sceneWho = _ui.Label("Who", _whoTag.transform, "", 6, 1, 300, 14, Ui.Ink, TextAnchor.UpperLeft, true);
            _sceneText = _ui.Label("Text", _sceneBox.transform, "", 66, 10, 548, 50, Ui.Paper);
            _scenePageBtn = _ui.Button("Page", _sceneBox.transform, "amber", U("next"), BoxW - 96, BoxBaseH - 26, 84, 20, Ui.Ink, ScenePage);
            _targets["page"] = (RectTransform)_scenePageBtn.transform;
            _choiceBox = Ui.Rect("Choices", _sceneBox.transform, 0, 0, BoxW, BoxBaseH);
            _targets["scene"] = (RectTransform)_sceneBox.transform;

            _sceneSheet = Ui.Rect("Sheet", _sceneRoot, 0, 0, W, H);
            _ui.Image("Dim", _sceneSheet, "pixel", 0, 0, W, H, new Color(0.04f, 0.04f, 0.07f, 0.9f), true);
            var paper = _ui.Image("Paper", _sceneSheet, "sheet_b8", 70, 10, 500, 340);
            _ui.Image("Head", paper.transform, "pixel", 1, 1, 498, 20, Ui.Green);
            _ui.Image1("Logo", paper.transform, "logo", 8, 4);
            _sheetTitle = _ui.Label("Title", paper.transform, "", 36, 4, 456, 14, Ui.Lamp, TextAnchor.UpperLeft, true);
            _sceneRows = Ui.Rect("Rows", paper.transform, 14, 28, 474, 220);
            _sheetInfo = _ui.Label("Info", paper.transform, "", 14, 250, 474, 56, Ui.Ink);
            _sheetBtn = _ui.Button("Ok", paper.transform, "green", U("continue"), 170, 310, 160, 22, Ui.Paper, () => Game.Choose(0));
            _targets["sheet"] = (RectTransform)_sheetBtn.transform;
        }

        // Собеседник в столовой сидит за столом (стол нарисован на y 260)
        private static readonly Vector2 GuestPos = new Vector2(112, 132);
        // Тётя Валя — за раздачей (прилавок на y 120)
        private RectTransform CookBox()
        {
            var r = Ui.Rect("CookBox", _sceneRoot, 404, 0, 128, 120);
            r.gameObject.AddComponent<RectMask2D>();
            return r;
        }
        // Курилка: собеседник под навесом, низ портрета прячет окно реплики
        private static readonly Vector2 SmokePos = new Vector2(176, 160);

        /// <summary>Кнопка «Дальше» (или пробел): страницы сцены листает только она.</summary>
        private void ScenePage()
        {
            if (!_sceneTyper.Done) { _sceneTyper.Finish(); return; }
            var sc = Game.Scene;
            if (sc != null && _page < sc.Pages.Count - 1) { _page++; _sceneTyper.Set(sc.Pages[_page]); _sfx.Play("page"); }
        }

        private static string Pic(Scene sc, Game g)
        {
            if (sc.Pic != null) return sc.Pic;
            if (sc.Bg == "canteen") return "canteen2"; // тётю Валю ставит портрет поверх фона
            if (sc.Bg == "office") return "briefing"; // кабинет один — рисунок дизайнера
            if (sc.Bg == "home" && g.S != null && g.W1) return "homew1"; // банка «НА БАЛИ» появляется только в пятницу учебной недели
            if (sc.Bg == "home" && g.S != null && !g.W1) return g.S.Life + g.S.EveningsOut >= 8 ? "home2" : g.S.EveningsOut + g.S.Life <= 1 && g.Day > 8 ? "home0" : "home";
            return sc.Bg;
        }

        private void RefreshScene(float dt)
        {
            var sc = Game.Scene;
            bool sheet = sc.Kind == "summary";
            Ui.Show(_sceneSheet, sheet);
            Ui.Show(_sceneBox, !sheet); Ui.Show(_sceneTitleBg, !sheet && !string.IsNullOrEmpty(sc.Title));
            if (sheet) Ui.Show(_whoTag, false);
            if (sc.Seq != _sceneSeen)
            {
                _sceneSeen = sc.Seq;
                _page = 0;
                _choiceSel = 0;
                _sceneTyper.Set(sc.Pages.Count > 0 ? sc.Pages[0] : "");
                _sceneTyper.Shown = 0;
                _scenePicName = Pic(sc, Game);
                _sceneFaceName = sc.Face == "hero" ? Game.S.Hero.Face : sc.Face;
                bool face = _sceneFaceName != null;
                Ui.Show(_sceneFaceBg, face);
                float tx = face ? 66 : 14;
                float tw = BoxW - tx - 16;
                if (sheet) BuildSheet(sc);
                else
                {
                    // Высота окна — по самой длинной странице и рядам кнопок
                    float textH = 13;
                    foreach (var pg in sc.Pages) textH = Mathf.Max(textH, _ui.Measure(pg, tw));
                    float rowsH = BuildChoices(sc, tx);
                    _boxH = Mathf.Max(face ? 72 : BoxBaseH, 10 + textH + 8 + rowsH + 6);
                    _boxY = H - 6 - _boxH;
                    _sceneBox.rectTransform.sizeDelta = new Vector2(BoxW, _boxH);
                    Ui.Place(_choiceBox, 0, _boxH - 6 - rowsH, BoxW, rowsH);
                    Ui.Place(_sceneText.rectTransform, tx, 10, tw, textH + 2);
                    _tw.Move(_sceneBox, new Vector2(BoxX, H), new Vector2(BoxX, _boxY), 0.22f);
                }
                Ui.Show(_whoTag, sc.Who != null && !sheet);
                if (sc.Who != null)
                {
                    Ui.SetText(_sceneWho, sc.Who);
                    Ui.Place(_whoTag.rectTransform, BoxX + tx - 4, _boxY - 12, _ui.Width(sc.Who, true) + 14, 16);
                }
                string title = sc.Title ?? "";
                Ui.SetText(_sceneTitle, title);
                Ui.Place(_sceneTitleBg.rectTransform, 8, 8, _ui.Width(title, true) + 14, 18);
                if (!string.IsNullOrEmpty(title)) _tw.Move(_sceneTitleBg, new Vector2(-_sceneTitleBg.rectTransform.sizeDelta.x, 8), new Vector2(8, 8), 0.25f, 0.08f);
            }
            if (sheet) return;
            // Ярлык с именем едет вместе с окном
            if (sc.Who != null) Ui.Move(_whoTag, Ui.Pos(_whoTag).x, Ui.Pos(_sceneBox).y - 12);
            string pic = _scenePicName + "_" + Frame;
            _ui.SetSprite(_scenePic, _ui.Has(pic) ? pic : _scenePicName + "_0");
            // Свои сцены 320×180 — ×2 на весь экран; сцена дизайнера — ×1, как нарисована, по центру сверху
            var ps = _scenePic.sprite;
            if (ps != null && ps.rect.width != W / 2) Ui.Place(_scenePic.rectTransform, (W - ps.rect.width) / 2, 0, ps.rect.width, ps.rect.height);
            else Ui.Place(_scenePic.rectTransform, 0, 0, W, H);
            bool smoke = sc.Bg == "smoke";
            string guest = (smoke || sc.Bg.StartsWith("canteen")) && sc.Pic == null ? sc.Guest ?? sc.Face : null;
            bool sits = guest != null && guest != "valya" && guest != "hero" && _ui.Has("big_" + guest);
            Ui.Show(_sceneGuest, sits);
            var gp = smoke ? SmokePos : GuestPos;
            Ui.Move(_sceneGuest, gp.x, gp.y);
            bool cook = sc.Bg == "canteen" && sc.Pic == null;
            Ui.Show(_sceneCook, cook);
            if (cook) _ui.SetSprite(_sceneCook, FaceFrame("big_valya", _sceneFaceName == "valya" && !_sceneTyper.Done, 0.3f));
            if (sits) _ui.SetSprite(_sceneGuest, FaceFrame("big_" + guest, guest == _sceneFaceName && !_sceneTyper.Done, 0.7f));
            string shown = _sceneTyper.Step(dt, (ch, i) => Say(_sceneFaceName, null, ch, i, _sceneTyper.Full));
            Ui.SetText(_sceneText, shown);
            if (_sceneFaceName != null) _ui.SetSprite(_sceneFace, FaceFrame(_sceneFaceName, !_sceneTyper.Done, 0.7f));
            bool last = _page >= sc.Pages.Count - 1;
            bool ready = last && _sceneTyper.Done;
            Ui.Show(_scenePageBtn, !last);
            Ui.Move(_scenePageBtn, BoxW - 96, _boxH - 26);
            if (ready && !_choiceBox.gameObject.activeSelf) { _sfx.Play("pop"); _tw.Move(_choiceBox, new Vector2(12, _boxH - 6 - _choiceBox.sizeDelta.y), new Vector2(0, _boxH - 6 - _choiceBox.sizeDelta.y), 0.15f); }
            Ui.Show(_choiceBox, ready);
            for (int i = 0; i < _choiceBtns.Count; i++)
                if (_choiceBtns[i].GetComponent<Hover>().In) _choiceSel = i;
            if (_choiceBtns.Count > 0 && _choiceSel < _choiceBtns.Count)
            {
                var sel = (RectTransform)_choiceBtns[_choiceSel].transform;
                Ui.Show(_choiceCursor, ready && _choiceBtns.Count > 1);
                Ui.Move(_choiceCursor, sel.anchoredPosition.x - 10 - ((int)(Time.unscaledTime * 3) % 2), -sel.anchoredPosition.y + 4);
            }
            var kb = Keyboard.current;
            if (kb != null && !_menuOpen)
            {
                if (ready && _choiceBtns.Count > 0)
                {
                    if (kb.rightArrowKey.wasPressedThisFrame || kb.downArrowKey.wasPressedThisFrame) _choiceSel = (_choiceSel + 1) % _choiceBtns.Count;
                    if (kb.leftArrowKey.wasPressedThisFrame || kb.upArrowKey.wasPressedThisFrame) _choiceSel = (_choiceSel + _choiceBtns.Count - 1) % _choiceBtns.Count;
                }
                if (kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame)
                {
                    if (!ready) ScenePage();
                    else if (_choiceSel < sc.Choices.Count && sc.Choices[_choiceSel].Enabled) { _sfx.Play("click"); Game.Choose(_choiceSel); }
                }
            }
        }

        /// <summary>Кнопки выбора внутри окна текста, справа внизу; не влезают в ряд — переносятся вверх. Возвращает высоту рядов.</summary>
        private float BuildChoices(Scene sc, float leftEdge)
        {
            Ui.Clear(_choiceBox);
            _choiceBtns.Clear();
            int n = sc.Choices.Count;
            _choiceCursor = _ui.Label("Cursor", _choiceBox, "▸", 0, 0, 10, 12, Ui.Gold);
            if (n == 0) return 0;
            var labels = sc.Choices.Select(ch => ch.Label + (ch.Note != null ? " · " + ch.Note : "")).ToList();
            var widths = labels.Select(l => Mathf.Max(72, _ui.Width(l) + 20)).ToList();
            float maxRow = BoxW - leftEdge - 12;
            var rows = new List<List<int>>();
            var row = new List<int>(); float rw = 0;
            for (int i = 0; i < n; i++)
            {
                if (row.Count > 0 && rw + 14 + widths[i] > maxRow) { rows.Add(row); row = new List<int>(); rw = 0; }
                rw += (row.Count > 0 ? 14 : 0) + widths[i];
                row.Add(i);
            }
            rows.Add(row);
            for (int r = 0; r < rows.Count; r++)
            {
                float x = BoxW - 12;
                for (int k = rows[r].Count - 1; k >= 0; k--)
                {
                    int i = rows[r][k];
                    x -= widths[i];
                    int idx = i;
                    var b = _ui.Button("Choice" + i, _choiceBox, "amber", labels[i], x, r * 24, widths[i], 20, Ui.Ink, () => Game.Choose(idx));
                    _ui.SetButton(b, sc.Choices[i].Enabled, "amber");
                    _choiceBtns.Add(b);
                    _targets["choice" + i] = (RectTransform)b.transform;
                    x -= 14;
                }
            }
            _choiceBtns.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            _choiceCursor.transform.SetAsLastSibling();
            return rows.Count * 24 - 4;
        }

        private void BuildSheet(Scene sc)
        {
            Ui.SetText(_sheetTitle, sc.Title);
            Ui.Clear(_sceneRows);
            float y = 0;
            if (sc.Rows != null)
            {
                foreach (var r in sc.Rows)
                {
                    if (y > 204) { _ui.Label("More", _sceneRows, "…", 0, y, 474, 12, Ui.PaperDim); break; }
                    var n = _ui.Label("N", _sceneRows, r.Name, 0, y, 140, 24, Ui.Ink);
                    var s = _ui.Label("S", _sceneRows, r.Service, 144, y, 100, 24, Ui.PaperDim);
                    var t = _ui.Label("T", _sceneRows, r.Text, 248, y, 226, 24, r.Good ? Ui.Green : Ui.RedDark);
                    float h = Mathf.Max(_ui.Measure(r.Name, 140), _ui.Measure(r.Service, 100), _ui.Measure(r.Text, 226), 12) + 3;
                    y += h;
                    _ui.Image("L", _sceneRows, "pixel", 0, y - 2, 474, 1, Ui.C("d6c0c7"));
                }
            }
            Ui.Place(_sheetInfo.rectTransform, 14, 34 + Mathf.Min(y, 214), 474, 270 - Mathf.Min(y, 214));
            Ui.SetText(_sheetInfo, string.Join("\n", sc.Info));
            Ui.SetLabel(_sheetBtn, sc.Choices.Count > 0 ? sc.Choices[0].Label : U("continue"));
        }

        // ================= Меню =================
        private RectTransform _menuRoot;
        private Button _menuBtn;
        private MenuRow _rowSound, _rowYes, _rowNo;
        private readonly List<MenuRow> _menuRows = new List<MenuRow>();
        private Text _menuAsk;
        private bool _ask;

        private void BuildMenu()
        {
            _menuBtn = _ui.Button("MenuBtn", _screen, "blue", "≡", 618, 4, 18, 20, Ui.Paper, ToggleMenu);
            _targets["menu"] = (RectTransform)_menuBtn.transform;
            _menuRoot = Ui.Rect("Menu", _screen, 0, 0, W, H);
            _ui.Image("Dim", _menuRoot, "pixel", 0, 0, W, H, new Color(0.03f, 0.03f, 0.06f, 0.8f), true);
            var p = _ui.Image("Panel", _menuRoot, "dlg_b4", 220, 90, 200, 176);
            _ui.Label("T", p.transform, U("pause"), 0, 10, 200, 14, Ui.Gold, TextAnchor.UpperCenter, true);
            _menuRows.Add(Row(p.transform, "resume", U("resume"), 14, 32, 172, ToggleMenu));
            _menuRows.Add(_rowSound = Row(p.transform, "sound", "", 14, 50, 172, () => { _sfx.On = !_sfx.On; PlayerPrefs.SetInt("sound", _sfx.On ? 1 : 0); }));
            _menuRows.Add(Row(p.transform, "restart", U("restart"), 14, 68, 172, () => _ask = true));
            _menuRows.Add(Row(p.transform, "totitle", U("toTitle"), 14, 86, 172, () => { ToggleMenu(); Game.ToTitle(); ShowTitle(); }));
            _menuAsk = _ui.Label("Ask", p.transform, U("restartAsk"), 14, 110, 172, 26, Ui.Red, TextAnchor.UpperCenter);
            _rowYes = Row(p.transform, "yes", U("yes"), 30, 138, 60, () =>
            {
                _ask = false; ToggleMenu(); DeleteSave(); _savedSeq = -1;
                Game.NewGame(Environment.TickCount & 0x7fffffff); OpenCreate();
            });
            _rowNo = Row(p.transform, "no", U("no"), 110, 138, 60, () => _ask = false);
            _ui.Label("Ver", p.transform, Txt.Fill(U("version"), "version", GameVersion.Value), 0, 160, 190, 12, Ui.Mist, TextAnchor.UpperRight);
            Ui.Show(_menuRoot, false);
        }

        private void RefreshMenu()
        {
            Ui.SetText(_rowSound.Text, _sfx.On ? U("soundOn") : U("soundOff"));
            Ui.Show(_menuAsk, _ask); Ui.Show(_rowYes.Rt, _ask); Ui.Show(_rowNo.Rt, _ask);
            foreach (var r in _menuRows) PaintRow(r);
            PaintRow(_rowYes); PaintRow(_rowNo);
        }

        private void ToggleMenu()
        {
            _menuOpen = !_menuOpen;
            _ask = false;
            Ui.Show(_menuRoot, _menuOpen);
            _menuRoot.SetAsLastSibling();
            _menuBtn.transform.SetAsLastSibling();
            _fade.transform.SetAsLastSibling();
            if (_menuOpen) RefreshMenu();
        }
    }
}
