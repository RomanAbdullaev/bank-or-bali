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
    /// Экран игры 640×480: титул, анкета героя, сцены дня (этот файл) и стойка (GameRoot.Counter.cs).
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
        private readonly Dictionary<string, RectTransform> _targets = new Dictionary<string, RectTransform>();
        public RectTransform Target(string id) => _targets.TryGetValue(id, out var rt) && rt != null && rt.gameObject.activeInHierarchy ? rt : null;
        public Camera Camera => _cam;

        private string SavePath => Path.Combine(Application.persistentDataPath, "save.json");
        private int _savedSeq;
        private bool _menuOpen;

        private void Awake()
        {
            var g = Resources.Load<TextAsset>("Data/game");
            var s = Resources.Load<TextAsset>("Data/story");
            var c = Resources.Load<TextAsset>("Data/characters");
            if (g == null || s == null) { Debug.LogError("[BankOrBali] Нет Resources/Data/*.json — Bank or Bali → Настроить проект"); enabled = false; return; }
            Content = new Content(g.text, s.text, c != null ? c.text : null);
            Game = new Game(Content);
            _ui = new Ui(Art);
            _cam = Camera.main;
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

        /// <summary>Допечатать текст сцены и облачка сразу (самопроверка снимает экран без ожидания).</summary>
        public void FinishTyping()
        {
            _sceneTyper.Finish();
            if (Game.Scene != null) _page = Mathf.Max(0, Game.Scene.Pages.Count - 1);
            if (Game.Scene != null && Game.Scene.Pages.Count > 0) { _sceneTyper.Set(Game.Scene.Pages[_page]); _sceneTyper.Finish(); }
            _speech.Finish();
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
            _screen = Ui.Rect("Screen", crt, 0, 0, PixelScreen.Width, PixelScreen.Height);

            BuildCounter();
            BuildScene();
            BuildCreate();
            BuildTitle();
            BuildMenu();
            ShowTitle();
        }

        // ================= Кадр =================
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
            Ui.Show(_titleRoot, Game.Phase == Phase.Title);
            Ui.Show(_createRoot, scene && Game.Scene.Kind == "create");
            Ui.Show(_sceneRoot, scene && Game.Scene.Kind != "create");
            Ui.Show(_counterRoot, shift);
            _sfx.Ambience(shift && !_menuOpen);
            if (scene && Game.Scene.Kind != "create") RefreshScene(dt);
            if (scene && Game.Scene.Kind == "create") RefreshCreate();
            if (shift) RefreshCounter(dt);
            if (Game.Phase == Phase.Title) RefreshTitle();
            Ui.Show(_menuBtn, Game.Phase != Phase.Title && !(scene && Game.Scene.Kind == "create"));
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
            public string Step(float dt, Action tick)
            {
                if (!Done)
                {
                    int before = (int)Shown;
                    char prev = before > 0 && before <= Full.Length ? Full[before - 1] : ' ';
                    float speed = ".!?…".IndexOf(prev) >= 0 ? 12 : ",;:—".IndexOf(prev) >= 0 ? 22 : 50;
                    Shown = Mathf.Min(Full.Length, Shown + dt * speed);
                    if ((int)Shown != before && Full[(int)Shown - 1] != ' ' && (int)Shown % 3 == 0) tick?.Invoke();
                }
                return Full.Substring(0, (int)Shown);
            }
        }

        // ================= Титул =================
        private RectTransform _titleRoot;
        private Button _bContinue, _bNew, _bQuit;
        private Text _titleVersion;

        private void BuildTitle()
        {
            _titleRoot = Ui.Rect("Title", _screen, 0, 0, 640, 480);
            _ui.Image("Bg", _titleRoot, "pixel", 0, 0, 640, 480, Ui.Ink, true);
            _ui.Image2("Pic", _titleRoot, "title", 0, 0);
            var name = _ui.Label("Name", _titleRoot, Content.G["title"]["name"].Str, 120, 92, 400, 40, Ui.Lamp, TextAnchor.UpperCenter, true);
            name.fontSize = 24;
            _ui.Label("Sub", _titleRoot, "ЧЕСТНОБАНК · СЕРОГОРСК", 120, 132, 400, 14, Ui.Phos, TextAnchor.UpperCenter);
            var p = _ui.Image("Text", _titleRoot, "dark_b3", 16, 300, 400, 168);
            _ui.Label("T", p.transform, Content.G["title"]["text"].Str, 10, 8, 380, 152, Ui.Fog);
            _bContinue = _ui.Button("Continue", _titleRoot, "btn-amber_b3", "", 432, 320, 192, 26, Ui.Ink, () => { var s = ReadSave(); if (s != null) { _savedSeq = -1; Game.Load(s); } });
            _bNew = _ui.Button("New", _titleRoot, "btn-green_b3", Content.G["title"]["new"].Str, 432, 354, 192, 26, Ui.Paper, () => { _savedSeq = -1; Game.NewGame(Seed != 0 ? Seed : Environment.TickCount & 0x7fffffff); OpenCreate(); });
            _bQuit = _ui.Button("Quit", _titleRoot, "btn-blue_b3", Content.G["title"]["quit"].Str, 432, 388, 192, 26, Ui.Paper, Application.Quit);
            _titleVersion = _ui.Label("Version", _titleRoot, Txt.Fill(U("version"), "version", GameVersion.Value), 432, 452, 192, 14, Ui.Mist, TextAnchor.UpperRight);
            _targets["new"] = (RectTransform)_bNew.transform;
        }

        private void ShowTitle()
        {
            _menuOpen = false;
            Ui.Show(_menuRoot, false);
        }

        private void RefreshTitle()
        {
            var s = _titleSaveCache;
            if (Time.frameCount % 30 == 1) s = _titleSaveCache = ReadSave();
            Ui.Show(_bContinue, s != null);
            if (s != null) Ui.SetLabel(_bContinue, Txt.Fill(Content.G["title"]["continue"].Str, "day", s.Day));
            Ui.Show(_bQuit, Application.platform != RuntimePlatform.WebGLPlayer);
        }

        private State _titleSaveCache;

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
            var bg = _ui.Image(name, parent, "paper2_b3", x, y, w, 20, null, true);
            var text = _ui.Label("Text", bg.transform, "", 6, 4, w - 12, 14, Ui.Ink);
            text.supportRichText = false;
            var ph = _ui.Label("Ph", bg.transform, "…", 6, 4, w - 12, 14, Ui.PaperDim);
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

        private void BuildCreate()
        {
            _createRoot = Ui.Rect("Create", _screen, 0, 0, 640, 480);
            _ui.Image("Bg", _createRoot, "pixel", 0, 0, 640, 480, Ui.Ink, true);
            var pic = _ui.Image2("Pic", _createRoot, "corridor", 0, 60);
            pic.color = new Color(0.45f, 0.45f, 0.5f);
            var p = _ui.Image("Form", _createRoot, "paper_b3", 110, 30, 420, 420);
            _ui.Label("Title", p.transform, U("createTitle"), 0, 12, 420, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("Line", p.transform, "pixel", 20, 30, 380, 2, Ui.Ink);
            _ui.Label("LName", p.transform, U("createName"), 24, 48, 120, 14, Ui.PaperDim, TextAnchor.UpperLeft, true);
            _inFirst = Input("First", p.transform, 24, 64, 200);
            _ui.Label("LLast", p.transform, U("createLast"), 24, 96, 120, 14, Ui.PaperDim, TextAnchor.UpperLeft, true);
            _inLast = Input("Last", p.transform, 24, 112, 200);
            _ui.Label("LSex", p.transform, U("createSex"), 24, 146, 120, 14, Ui.PaperDim, TextAnchor.UpperLeft, true);
            _bMale = _ui.Button("Male", p.transform, "btn-amber_b3", U("male"), 24, 162, 96, 20, Ui.Ink, () => { _cGender = "m"; _cFace = 0; });
            _bFemale = _ui.Button("Female", p.transform, "btn-paper_b3", U("female"), 128, 162, 96, 20, Ui.Ink, () => { _cGender = "f"; _cFace = 0; });
            _ui.Label("LLook", p.transform, U("createLook"), 250, 48, 150, 14, Ui.PaperDim, TextAnchor.UpperCenter, true);
            var frame = _ui.Image("FaceBg", p.transform, "dark_b3", 274, 64, 104, 120);
            _createFace = _ui.Image("Face", frame.transform, null, 12, 12, 80, 96);
            _ui.Button("Prev", p.transform, "btn-blue_b3", "◂", 248, 112, 22, 24, Ui.Paper, () => _cFace = (_cFace + 23) % 24);
            _ui.Button("Next", p.transform, "btn-blue_b3", "▸", 382, 112, 22, 24, Ui.Paper, () => _cFace = (_cFace + 1) % 24);
            _ui.Button("Random", p.transform, "btn-blue_b3", U("random"), 274, 190, 104, 20, Ui.Paper, RandomHero);
            _ui.Label("Note", p.transform, "Палыч обращается по имени. Полное имя — на доске почёта и в финале.", 24, 232, 372, 40, Ui.PaperDim);
            _createNeed = _ui.Label("Need", p.transform, U("createNeed"), 24, 340, 372, 14, Ui.RedDark, TextAnchor.UpperCenter);
            _bSign = _ui.Button("Sign", p.transform, "btn-green_b3", U("createGo"), 110, 362, 200, 26, Ui.Paper, () =>
            {
                if (Game.CreateHero(_cGender, _inFirst.text, _inLast.text, _cGender + _cFace.ToString("00"))) _sfx.Play("stamp");
            });
            _targets["sign"] = (RectTransform)_bSign.transform;
            _targets["first"] = (RectTransform)_inFirst.transform;
            _targets["last"] = (RectTransform)_inLast.transform;
        }

        private static readonly string[] FirstM = { "Артём", "Денис", "Кирилл", "Олег", "Макс", "Егор" }, FirstF = { "Алёна", "Вика", "Ксения", "Ольга", "Таня", "Дина" },
            LastM = { "Смирнов", "Кузнецов", "Тучин", "Серов", "Дождиков" }, LastF = { "Смирнова", "Кузнецова", "Тучина", "Серова", "Дождикова" };

        private void RandomHero()
        {
            var r = new System.Random();
            _cGender = r.Next(2) == 0 ? "m" : "f";
            _cFace = r.Next(24);
            _inFirst.text = _cGender == "m" ? FirstM[r.Next(FirstM.Length)] : FirstF[r.Next(FirstF.Length)];
            _inLast.text = _cGender == "m" ? LastM[r.Next(LastM.Length)] : LastF[r.Next(LastF.Length)];
        }

        private void OpenCreate()
        {
            _inFirst.text = ""; _inLast.text = ""; _cGender = "m"; _cFace = 0;
        }

        private void RefreshCreate()
        {
            _ui.SetSprite(_createFace, _cGender + _cFace.ToString("00"));
            _ui.SetSprite((Image)_bMale.targetGraphic, _cGender == "m" ? "btn-amber_b3" : "btn-paper_b3");
            _ui.SetSprite((Image)_bFemale.targetGraphic, _cGender == "f" ? "btn-amber_b3" : "btn-paper_b3");
            bool ok = _inFirst.text.Trim().Length > 0 && _inLast.text.Trim().Length > 0;
            _ui.SetEnabled(_bSign, ok, "btn-green_b3");
            Ui.Show(_createNeed, !ok);
            if (Keyboard.current != null && Keyboard.current.tabKey.wasPressedThisFrame)
            {
                if (_inFirst.isFocused) _inLast.ActivateInputField(); else _inFirst.ActivateInputField();
            }
        }

        // ================= Сцены дня =================
        private RectTransform _sceneRoot, _sceneSheet, _sceneRows, _choiceBox;
        private Image _scenePic, _sceneFace, _scenePanel, _sceneTitleBg;
        private Text _sceneTitle, _sceneWho, _sceneText, _sceneMore, _sheetTitle, _sheetInfo;
        private int _sceneSeen = -1, _page;
        private readonly Typer _sceneTyper = new Typer();
        private readonly List<Button> _choiceButtons = new List<Button>();
        private Button _sheetBtn;

        private void BuildScene()
        {
            _sceneRoot = Ui.Rect("SceneScreen", _screen, 0, 0, 640, 480);
            _ui.Image("Bg", _sceneRoot, "pixel", 0, 0, 640, 480, Ui.Ink, true).gameObject.AddComponent<ClickRelay>().OnClick = SceneClick;
            _scenePic = _ui.Image("Pic", _sceneRoot, "office", 0, 0, 640, 360);
            _scenePic.raycastTarget = true;
            _scenePic.gameObject.AddComponent<ClickRelay>().OnClick = SceneClick;
            _sceneTitleBg = _ui.Image("TitleBg", _sceneRoot, "pixel", 0, 0, 640, 18, new Color(0.04f, 0.04f, 0.07f, 0.85f));
            _sceneTitle = _ui.Label("Title", _sceneRoot, "", 8, 3, 560, 14, Ui.Gold, TextAnchor.UpperLeft, true);
            _scenePanel = _ui.Image("Panel", _sceneRoot, "dark_b3", 6, 360, 628, 116, null, true);
            _scenePanel.gameObject.AddComponent<ClickRelay>().OnClick = SceneClick;
            var faceBg = _ui.Image("FaceBg", _scenePanel.transform, "panel_b3", 8, 10, 48, 56);
            _sceneFace = _ui.Image("Face", faceBg.transform, null, 4, 4, 40, 48);
            _sceneWho = _ui.Label("Who", _scenePanel.transform, "", 66, 8, 400, 14, Ui.Gold, TextAnchor.UpperLeft, true);
            _sceneText = _ui.Label("Text", _scenePanel.transform, "", 66, 24, 552, 86, Ui.Paper);
            _sceneMore = _ui.Label("More", _scenePanel.transform, "▸", 604, 96, 16, 14, Ui.Gold);
            _choiceBox = Ui.Rect("Choices", _sceneRoot, 0, 0, 640, 480);
            _targets["scene"] = (RectTransform)_scenePanel.transform;

            _sceneSheet = Ui.Rect("Sheet", _sceneRoot, 0, 0, 640, 480);
            _ui.Image("Dim", _sceneSheet, "pixel", 0, 0, 640, 480, new Color(0.04f, 0.04f, 0.07f, 0.92f), true);
            var paper = _ui.Image("Paper", _sceneSheet, "paper_b3", 40, 20, 560, 440);
            _sheetTitle = _ui.Label("Title", paper.transform, "", 0, 12, 560, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("Line", paper.transform, "pixel", 20, 30, 520, 2, Ui.Ink);
            _sceneRows = Ui.Rect("Rows", paper.transform, 20, 38, 520, 300);
            _sheetInfo = _ui.Label("Info", paper.transform, "", 20, 340, 520, 60, Ui.Ink);
            _sheetBtn = _ui.Button("Ok", paper.transform, "btn-green_b3", U("continue"), 190, 404, 180, 24, Ui.Paper, () => Game.Choose(0));
            _targets["sheet"] = (RectTransform)_sheetBtn.transform;
        }

        private void SceneClick()
        {
            if (!_sceneTyper.Done) { _sceneTyper.Finish(); return; }
            var sc = Game.Scene;
            if (sc != null && _page < sc.Pages.Count - 1) { _page++; _sceneTyper.Set(sc.Pages[_page]); }
        }

        private static string Pic(Scene sc, Game g)
        {
            if (sc.Pic != null) return sc.Pic;
            if (sc.Bg == "home" && g.S != null && !g.W1) return g.S.Life + g.S.EveningsOut >= 8 ? "home2" : g.S.EveningsOut + g.S.Life <= 1 && g.Day > 8 ? "home0" : "home";
            return sc.Bg;
        }

        private void RefreshScene(float dt)
        {
            var sc = Game.Scene;
            bool sheet = sc.Kind == "summary";
            Ui.Show(_sceneSheet, sheet);
            Ui.Show(_scenePic, !sheet); Ui.Show(_scenePanel, !sheet); Ui.Show(_sceneTitle, !sheet); Ui.Show(_sceneTitleBg, !sheet && !string.IsNullOrEmpty(sc.Title));
            if (sc.Seq != _sceneSeen)
            {
                _sceneSeen = sc.Seq;
                _page = 0;
                _sceneTyper.Set(sc.Pages.Count > 0 ? sc.Pages[0] : "");
                _sceneTyper.Shown = 0;
                if (sheet) BuildSheet(sc);
                else BuildChoices(sc);
                _ui.SetSprite(_scenePic, Pic(sc, Game));
                string face = sc.Face == "hero" ? Game.S.Hero.Face : sc.Face;
                Ui.Show(_sceneFace.transform.parent, face != null);
                if (face != null) _ui.SetSprite(_sceneFace, face);
                float tx = face != null ? 66 : 12;
                Ui.Place(_sceneWho.rectTransform, tx, 8, 540, 14);
                Ui.Place(_sceneText.rectTransform, tx, sc.Who != null ? 26 : 12, 618 - tx, 84);
                Ui.SetText(_sceneWho, sc.Who ?? "");
                Ui.SetText(_sceneTitle, sc.Title ?? "");
            }
            if (sheet) return;
            string shown = _sceneTyper.Step(dt, () => _sfx.Play("type"));
            Ui.SetText(_sceneText, shown);
            bool last = _page >= sc.Pages.Count - 1;
            bool ready = last && _sceneTyper.Done;
            Ui.Show(_sceneMore, !ready && _sceneTyper.Done);
            Ui.Show(_choiceBox, ready);
            if (Keyboard.current != null && (Keyboard.current.spaceKey.wasPressedThisFrame || Keyboard.current.enterKey.wasPressedThisFrame) && !_menuOpen)
            {
                if (!ready) SceneClick();
                else if (sc.Choices.Count == 1 && sc.Choices[0].Enabled) Game.Choose(0);
            }
        }

        private void BuildChoices(Scene sc)
        {
            Ui.Clear(_choiceBox);
            _choiceButtons.Clear();
            int n = sc.Choices.Count;
            bool row = n <= 2 && sc.Choices.All(c => (c.Label?.Length ?? 0) <= 26 && c.Note == null);
            for (int i = 0; i < n; i++)
            {
                var ch = sc.Choices[i];
                int k = i;
                string label = ch.Label + (ch.Note != null ? "  · " + ch.Note : "");
                Button b;
                if (row)
                {
                    float w = 176, x = 634 - 8 - (n - i) * (w + 6) + 6;
                    b = _ui.Button("Choice" + i, _choiceBox, i == 0 ? "btn-green_b3" : "btn-blue_b3", label, x, 446, w, 24, Ui.Paper, () => Game.Choose(k));
                }
                else
                {
                    float w = Mathf.Min(560, Mathf.Max(260, label.Length * 6 + 24));
                    b = _ui.Button("Choice" + i, _choiceBox, "btn-blue_b3", label, 634 - 8 - w, 354 - (n - i) * 26, w, 22, Ui.Paper, () => Game.Choose(k));
                }
                _ui.SetEnabled(b, ch.Enabled, row && i == 0 ? "btn-green_b3" : "btn-blue_b3");
                _choiceButtons.Add(b);
                _targets["choice" + i] = (RectTransform)b.transform;
            }
            // Текст не должен прятаться под рядом кнопок
            if (row) Ui.Place(_sceneText.rectTransform, ((RectTransform)_sceneText.transform).anchoredPosition.x, -((RectTransform)_sceneText.transform).anchoredPosition.y, 618 - ((RectTransform)_sceneText.transform).anchoredPosition.x, 56);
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
                    var n = _ui.Label("N", _sceneRows, r.Name, 0, y, 150, 28, Ui.Ink, TextAnchor.UpperLeft, true);
                    var s = _ui.Label("S", _sceneRows, r.Service, 154, y, 120, 28, Ui.PaperDim);
                    var t = _ui.Label("T", _sceneRows, r.Text, 278, y, 242, 28, r.Good ? Ui.Green : Ui.RedDark);
                    float h = Mathf.Max(n.preferredHeight, s.preferredHeight, t.preferredHeight, 13) + 3;
                    y += h;
                    _ui.Image("L", _sceneRows, "pixel", 0, y - 2, 520, 1, Ui.C("c9b593"));
                }
            }
            Ui.Place(_sheetInfo.rectTransform, 20, 46 + Mathf.Min(y, 280), 520, 80);
            Ui.SetText(_sheetInfo, string.Join("\n", sc.Info));
            Ui.SetLabel(_sheetBtn, sc.Choices.Count > 0 ? sc.Choices[0].Label : U("continue"));
        }

        // ================= Меню =================
        private RectTransform _menuRoot;
        private Button _menuBtn, _bSound, _bRestart, _bYes, _bNo;
        private Text _menuAsk;

        private void BuildMenu()
        {
            _menuBtn = _ui.Button("MenuBtn", _screen, "btn-blue_b3", U("menu"), 580, 2, 56, 16, Ui.Paper, ToggleMenu);
            _targets["menu"] = (RectTransform)_menuBtn.transform;
            _menuRoot = Ui.Rect("Menu", _screen, 0, 0, 640, 480);
            _ui.Image("Dim", _menuRoot, "pixel", 0, 0, 640, 480, new Color(0.03f, 0.03f, 0.06f, 0.8f), true);
            var p = _ui.Image("Panel", _menuRoot, "panel_b3", 200, 110, 240, 250);
            _ui.Label("T", p.transform, U("pause"), 0, 12, 240, 14, Ui.Gold, TextAnchor.UpperCenter, true);
            _ui.Button("Resume", p.transform, "btn-green_b3", U("resume"), 30, 40, 180, 24, Ui.Paper, ToggleMenu);
            _bSound = _ui.Button("Sound", p.transform, "btn-blue_b3", "", 30, 72, 180, 24, Ui.Paper, () => { _sfx.On = !_sfx.On; PlayerPrefs.SetInt("sound", _sfx.On ? 1 : 0); });
            _bRestart = _ui.Button("Restart", p.transform, "btn-red_b3", U("restart"), 30, 104, 180, 24, Ui.Paper, () => SetAsk(true));
            _ui.Button("ToTitle", p.transform, "btn-blue_b3", U("toTitle"), 30, 136, 180, 24, Ui.Paper, () => { ToggleMenu(); Game.ToTitle(); ShowTitle(); });
            _menuAsk = _ui.Label("Ask", p.transform, U("restartAsk"), 14, 172, 212, 30, Ui.Paper, TextAnchor.UpperCenter);
            _bYes = _ui.Button("Yes", p.transform, "btn-red_b3", U("yes"), 30, 210, 84, 24, Ui.Paper, () =>
            {
                SetAsk(false); ToggleMenu(); DeleteSave(); _savedSeq = -1;
                Game.NewGame(Environment.TickCount & 0x7fffffff); OpenCreate();
            });
            _bNo = _ui.Button("No", p.transform, "btn-blue_b3", U("no"), 126, 210, 84, 24, Ui.Paper, () => SetAsk(false));
            _ui.Label("Ver", p.transform, Txt.Fill(U("version"), "version", GameVersion.Value), 0, 232, 228, 14, Ui.Mist, TextAnchor.UpperRight);
            SetAsk(false);
            Ui.Show(_menuRoot, false);
        }

        private void SetAsk(bool on)
        {
            Ui.Show(_menuAsk, on); Ui.Show(_bYes, on); Ui.Show(_bNo, on);
        }

        private void ToggleMenu()
        {
            _menuOpen = !_menuOpen;
            SetAsk(false);
            Ui.Show(_menuRoot, _menuOpen);
            _menuRoot.SetAsLastSibling();
            _menuBtn.transform.SetAsLastSibling();
            Ui.SetLabel(_bSound, _sfx.On ? U("soundOn") : U("soundOff"));
        }

        private void LateUpdate()
        {
            if (_menuRoot != null && _menuOpen) Ui.SetLabel(_bSound, _sfx.On ? U("soundOn") : U("soundOff"));
        }
    }
}
