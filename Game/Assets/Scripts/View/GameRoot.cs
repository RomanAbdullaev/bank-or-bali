using System;
using System.Collections.Generic;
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
    /// Экран стойки 640×480 (раскладка — docs/art.md). Только показывает состояние Core.Game и передаёт ему действия игрока.
    /// </summary>
    public sealed class GameRoot : MonoBehaviour
    {
        public ArtLibrary Art;
        public int Seed;

        public Game Game { get; private set; }
        private GameData _d;
        private Ui _ui;
        private Camera _cam;

        private RectTransform _screen, _desk, _overlayLayer;
        private Text _memo;

        // Терминал
        private Text _termHeader, _termHint;
        private RectTransform _tabsRow, _fieldsRow, _cardMini;
        private readonly Dictionary<string, Button> _tabs = new Dictionary<string, Button>();
        private readonly List<(string field, Image need, Text value)> _fieldUi = new List<(string, Image, Text)>();
        private string _fieldsFor;
        private Button _bDo, _bRefuse, _bRefOk, _bRefBack;

        // Клиент и облачко
        private Image _face, _portraitFrame;
        private Text _free, _queue;
        private Button _bInvite;
        private RectTransform _bubble;
        private Text _bubbleText;
        private Button _bNext;
        private Image _tail;

        // Документы
        private Client _shown;
        private readonly List<GameObject> _docObjs = new List<GameObject>();
        private readonly List<(Doc doc, string key, Image frame)> _docFields = new List<(Doc, string, Image)>();
        private readonly Dictionary<string, RectTransform> _targets = new Dictionary<string, RectTransform>();

        // Штамп, уведомление, лупа, подсветка урока
        private Image _stamp;
        private Text _stampText;
        private Image _toast;
        private Text _toastText;
        private Image _loupe;
        private readonly List<Image> _hl = new List<Image>();

        // Оверлей фаз дня
        private Image _overlay;
        private Text _ovTitle, _ovBody, _ovWho;
        private Image _ovFace;
        private Button _ovBtn;
        private string _ovKey;
        private int _sub;

        private float _busyT, _toastT, _nudgeT;
        private int _toastSeen, _nudgeSeen;
        private Vector2 _bubbleHome;

        private string U(string key) => _d["ui"][key].Str ?? key;

        /// <summary>Элемент экрана по id подсветки урока (do, refuse, op:card, passport:name…) — для самопроверки.</summary>
        public RectTransform Target(string id) => _targets.TryGetValue(id, out var rt) ? rt : null;
        public Camera Camera => _cam;

        private void Awake()
        {
            var json = Resources.Load<TextAsset>("Data/week1");
            if (json == null) { Debug.LogError("[BankOrBali] Нет Resources/Data/week1.json — запустите Bank or Bali → Настроить проект"); enabled = false; return; }
            _d = new GameData(json.text);
            Game = new Game(_d, Seed != 0 ? Seed : Environment.TickCount);
            _ui = new Ui(Art);
            _cam = Camera.main;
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

        // ================= Сборка экрана =================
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
            _ui.Image("Background", _screen, "counter-bg", 0, 0, 640, 480);

            _memo = _ui.Label("Memo", _screen, "", 236, 37, 206, 72, Ui.Ink);

            BuildTerminal();
            BuildClient();

            _desk = Ui.Rect("Desk", _screen, 0, 0, 640, 480);
            _stamp = _ui.Image("Stamp", _screen, "frame2_b3", 0, 0, 116, 26, Ui.Green);
            _stampText = _ui.Label("Text", _stamp.transform, "", 0, 0, 116, 26, Ui.Green, TextAnchor.MiddleCenter, true, 16);
            Ui.Show(_stamp, false);

            _toast = _ui.Image("Toast", _screen, "toast_b3", 14, 454, 312, 20);
            _toastText = _ui.Label("Text", _toast.transform, "", 6, 3, 300, 14, Ui.Paper, TextAnchor.UpperCenter);
            Ui.Show(_toast, false);

            _loupe = _ui.Image("Loupe", _screen, "loupe", 0, 0, 16, 16);
            Ui.Show(_loupe, false);

            BuildOverlay();
        }

        private void BuildTerminal()
        {
            var t = Ui.Rect("Terminal", _screen, 64, 178, 294, 196);
            _termHeader = _ui.Label("Header", t, "", 4, 2, 286, 12, Ui.Phosphor);
            _ui.Image("Line", t, "pixel", 4, 16, 286, 1, Ui.Green);
            _tabsRow = Ui.Rect("Tabs", t, 4, 20, 286, 16);
            _fieldsRow = Ui.Rect("Fields", t, 4, 44, 286, 76);
            _termHint = _ui.Label("Hint", t, "", 6, 124, 282, 26, Ui.Rose);
            _bDo = _ui.Button("Do", t, "btn-green_b3", U("do"), 6, 154, 128, 20, Ui.Paper, () => Game.Execute());
            _bRefuse = _ui.Button("Refuse", t, "btn-red_b3", U("refuse"), 144, 154, 128, 20, Ui.Paper, () => Game.ToggleRefuse());
            _bRefOk = _ui.Button("RefuseOk", t, "btn-red_b3", U("refuseOk"), 6, 154, 150, 20, Ui.Paper, () => Game.ConfirmRefuse());
            _bRefBack = _ui.Button("RefuseBack", t, "btn-blue_b3", U("refuseBack"), 162, 154, 110, 20, Ui.Paper, () => Game.BackFromRefuse());
            _targets["do"] = (RectTransform)_bDo.transform;
            _targets["refuse"] = (RectTransform)_bRefuse.transform;
            _targets["refuseOk"] = (RectTransform)_bRefOk.transform;

            foreach (var svc in new[] { "card", "transfer", "exchange", "close" })
            {
                string s = svc;
                var b = _ui.Button("Tab-" + s, _tabsRow, "tab_b3", _d["tabs"][s].Str, 0, 0, 70, 16, Ui.Phosphor, () => Game.SelectOp(s));
                _tabs[s] = b;
                _targets["op:" + s] = (RectTransform)b.transform;
            }

            _cardMini = Ui.Rect("CardMini", t, 0, 18, 294, 134);
            _ui.Image("Bg", _cardMini, "pixel", 0, 0, 294, 134, Ui.C("141e20"), true);
            _ui.Label("Title", _cardMini, U("cardTitle"), 4, 4, 286, 14, Ui.Amber, TextAnchor.UpperCenter, true);
            _ui.Label("Hint", _cardMini, U("cardHint"), 4, 20, 286, 14, Ui.PhosphorDim, TextAnchor.UpperCenter);
            var colors = Game.CardColors;
            for (int i = 0; i < colors.Count; i++)
            {
                string color = colors[i];
                int x = 13 + i * 70;
                var img = _ui.Image("Card-" + i, _cardMini, "card-" + i, x, 44, 40, 26, null, true);
                var b = img.gameObject.AddComponent<Button>();
                b.transition = Selectable.Transition.None;
                b.onClick.AddListener(() => Game.ChooseCardColor(color));
                _ui.Label("Name", _cardMini, color, x - 13, 76, 66, 14, Ui.Phosphor, TextAnchor.UpperCenter);
            }
            Ui.Show(_cardMini, false);
        }

        private void BuildClient()
        {
            _portraitFrame = _ui.Image("Portrait", _screen, "portrait_b4", 406, 194, 100, 100, null, true);
            _face = _ui.Image("Face", _portraitFrame.transform, null, 2, 2, 96, 96);
            _portraitFrame.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickClient();
            _free = _ui.Label("Free", _screen, U("freeWindow").Replace("\\n", "\n"), 406, 226, 100, 30, Ui.Gold, TextAnchor.MiddleCenter, true);
            _queue = _ui.Label("Queue", _screen, "", 384, 296, 144, 12, Ui.Paper, TextAnchor.UpperCenter);
            _bInvite = _ui.Button("Invite", _screen, "btn-blue_b3", U("invite"), 410, 262, 92, 18, Ui.Paper, () => Game.CallNext(0));

            _bubble = Ui.Rect("Bubble", _screen, 512, 140, 124, 80);
            _bubbleHome = _bubble.anchoredPosition;
            var bimg = _ui.Image("Bg", _bubble, "bubble_b4", 0, 0, 124, 80);
            Ui.Stretch(bimg.rectTransform);
            _tail = _ui.Image("Tail", _bubble, "bubble-tail", -6, 26, 8, 8);
            _bubbleText = _ui.Label("Text", _bubble, "", 7, 6, 110, 60, Ui.Ink);
            _bNext = _ui.Button("Next", _bubble, "btn-amber_b3", U("next"), 52, 58, 66, 16, Ui.Ink, () => Game.Next());
        }

        private void BuildOverlay()
        {
            _overlayLayer = Ui.Rect("Overlay", _screen, 0, 0, 640, 480);
            _overlay = _ui.Image("Dim", _overlayLayer, "pixel", 0, 0, 640, 480, new Color(0.03f, 0.03f, 0.03f, 0.82f), true);
            var panel = _ui.Image("Panel", _overlay.transform, "panel_b4", 70, 40, 500, 400);
            _ovTitle = _ui.Label("Title", panel.transform, "", 16, 14, 468, 40, Ui.Lamp, TextAnchor.UpperCenter, true, 24);
            _ovFace = _ui.Image("Face", panel.transform, null, 20, 64, 72, 72);
            _ovWho = _ui.Label("Who", panel.transform, "", 20, 140, 120, 30, Ui.PaperShade);
            _ovBody = _ui.Label("Body", panel.transform, "", 108, 64, 372, 280, Ui.Paper);
            _ovBtn = _ui.Button("Button", panel.transform, "btn-amber_b3", "", 170, 354, 160, 26, Ui.Ink, OverlayButton);
            _ui.Label("Version", _overlay.transform, "", 560, 464, 76, 12, Ui.PaperShade, TextAnchor.UpperRight).name = "Version";
        }

        // ================= Кадр =================
        private void Update()
        {
            if (Game == null) return;
            float dt = Time.deltaTime;
            if (Game.Busy && !Game.AwaitClick)
            {
                _busyT += dt;
                if (_busyT >= 3f) { _busyT = 0; Game.Continue(); }
            }
            else _busyT = 0;

            if (Game.ToastSeq != _toastSeen) { _toastSeen = Game.ToastSeq; _toastT = 3f; }
            if (Game.NudgeSeq != _nudgeSeen) { _nudgeSeen = Game.NudgeSeq; _nudgeT = 0.3f; }
            _toastT -= dt;
            _nudgeT -= dt;

            RefreshOverlay();
            RefreshDesk();
            RefreshTerminal();
            RefreshClient();
            RefreshFeedback();
        }

        // ---------- Оверлеи: титул, брифинг, обед, итог, вечер ----------
        private void RefreshOverlay()
        {
            var g = Game;
            string key = g.Phase + ":" + g.Day + ":" + _sub;
            bool on = g.Phase != Phase.Shift;
            Ui.Show(_overlay, on);
            if (!on) { _ovKey = null; _sub = 0; return; }
            if (key == _ovKey) return;
            _ovKey = key;

            string title = "", body = "", who = "", face = null, btn = "";
            var version = _overlay.transform.Find("Version").GetComponent<Text>();
            version.text = g.Phase == Phase.Title ? Txt.Fill(U("version"), "version", GameVersion.Value) : "";
            switch (g.Phase)
            {
                case Phase.Title:
                    title = _d["title"]["name"].Str;
                    body = _d["title"]["text"].Str;
                    btn = _d["title"]["start"].Str;
                    break;
                case Phase.Briefing:
                    title = Txt.Fill(U("briefingTitle"), "day", g.Day.ToString());
                    body = string.Join("\n\n", g.BriefingLines.Select(l => "— " + l));
                    who = _d["boss"]["role"].Str;
                    face = _d["boss"]["face"].Str;
                    btn = U("toWork");
                    break;
                case Phase.ExtraIntro:
                    title = _d["extraShift"]["title"].Str;
                    body = _d["extraShift"]["text"].Str;
                    btn = U("extraBtn");
                    break;
                case Phase.Lunch:
                    var lunch = _d["lunch"][g.Day.ToString()];
                    if (_sub == 0) { title = U("lunchTitle"); body = _d["lunchWalk"].Str; btn = lunch.Exists ? U("toLunch") : U("afterLunch"); }
                    else { title = U("canteenTitle"); who = lunch["who"].Str; face = lunch["face"].Str; body = "— " + lunch["line"].Str; btn = U("afterLunch"); }
                    break;
                case Phase.Summary:
                    if (_sub == 0)
                    {
                        title = Txt.Fill(U("summaryTitle"), "day", g.Day.ToString());
                        body = Txt.Fill(Txt.Fill(U("summaryDone"), "done", g.DoneToday.ToString()), "total", g.Results.Count.ToString()) + "\n\n"
                            + string.Join("\n", g.SummaryRows.Select(r => $"{r.Name} · {r.Service}: <color=#{(r.Good ? "95d999" : "b55f54")}>{r.Text}</color>"))
                            + "\n\n" + U("summaryWallet");
                        btn = U("summaryNext");
                    }
                    else { title = U("homeTitle"); body = _d["homeWalk"].Str; btn = U("home"); }
                    break;
                case Phase.Evening:
                    title = U("eveningTitle");
                    who = U("eveningWho");
                    body = "«" + Txt.Genderize(g.EveningLine ?? "", "m") + "»";
                    btn = U("sleep");
                    break;
            }
            _ovTitle.text = title;
            _ovBody.text = body;
            _ovWho.text = who;
            bool hasFace = face != null;
            Ui.Show(_ovFace, hasFace);
            if (hasFace) _ovFace.sprite = Art.Get(face);
            var bodyRt = _ovBody.rectTransform;
            Ui.Place(bodyRt, hasFace || who != "" ? 108 : 24, 64, hasFace || who != "" ? 372 : 452, 280);
            Ui.SetLabel(_ovBtn, btn);
        }

        private void OverlayButton()
        {
            var g = Game;
            switch (g.Phase)
            {
                case Phase.Title: g.Begin(); break;
                case Phase.Briefing:
                case Phase.ExtraIntro: g.BriefingDone(); break;
                case Phase.Lunch:
                    if (_sub == 0 && _d["lunch"][g.Day.ToString()].Exists && !g.Extra) _sub = 1;
                    else { _sub = 0; g.LunchDone(); }
                    break;
                case Phase.Summary:
                    if (_sub == 0) _sub = 1;
                    else { _sub = 0; g.SummaryDone(); }
                    break;
                case Phase.Evening: g.EveningDone(); break;
            }
        }

        // ---------- Документы ----------
        private void RefreshDesk()
        {
            var c = Game.Phase == Phase.Shift ? Game.Current : null;
            if (c != _shown)
            {
                foreach (var o in _docObjs) Destroy(o);
                _docObjs.Clear();
                _docFields.Clear();
                foreach (var k in _targets.Keys.Where(k => k.StartsWith("passport") || k.StartsWith("form")).ToList()) _targets.Remove(k);
                _shown = c;
                if (c != null) BuildDocs(c);
            }

            var pick = Game.Refusal;
            foreach (var (doc, key, frame) in _docFields)
            {
                var m = doc.MarkOf(key);
                bool selected = pick != null && pick.Doc == doc && pick.Key == key;
                Color col = selected ? Ui.Rose : m == Mark.Bad ? Ui.Rose : m == Mark.Ok ? Ui.Green : m == Mark.Pick ? Ui.Gold : Color.clear;
                frame.color = col;
                frame.sprite = Art.Get(selected ? "frame2_b3" : "frame1_b2");
            }
        }

        private void BuildDocs(Client c)
        {
            var p = c.Passport;
            if (p != null)
            {
                var root = DocRoot("Passport", "passport", 344, 328, 170, 110);
                _ui.Label("Title", root, U("passport"), 8, 3, 150, 12, Ui.Paper, TextAnchor.UpperLeft, true);
                Field(root, p, "name", U("lName"), p["name"], 6, 20, 126, 26, true);
                Field(root, p, "number", U("lNumber"), p["number"], 6, 48, 126, 11);
                Field(root, p, "birth", U("lBirth"), p["birth"], 6, 60, 126, 11);
                Field(root, p, "sex", U("lSex"), p["sex"], 6, 72, 126, 11);
                Field(root, p, "expires", U("lExpires"), p["expires"], 6, 84, 126, 11);
                var photo = FieldArea(root, p, "photo", 134, 22, 30, 30);
                _ui.Image("Face", photo, p.Face, 3, 3, 24, 24);
                var sig = FieldArea(root, p, "sig", 6, 94, 124, 14);
                _ui.Label("L", sig, U("lSig"), 2, 1, 50, 12, Ui.Brown);
                _ui.Image("Sig", sig, "sig" + p.Sig.ToString("00"), 56, 1, 40, 12);
            }
            var f = c.Form;
            if (f != null)
            {
                var root = DocRoot("Form", "form", 506, 338, 130, 110);
                _ui.Label("Title", root, U("formTitle"), 4, 5, 122, 12, Ui.Ink, TextAnchor.UpperCenter, true);
                _ui.Label("Sub", root, U("formCard"), 4, 16, 122, 12, Ui.Ink, TextAnchor.UpperCenter);
                Field(root, f, "name", U("lName"), f["name"], 6, 34, 118, 24, true);
                var sig = FieldArea(root, f, "sig", 6, 84, 118, 16);
                _ui.Label("L", sig, U("lSig"), 2, 2, 50, 12, Ui.Brown);
                _ui.Image("Sig", sig, "sig" + f.Sig.ToString("00"), 56, 2, 40, 12);
            }
        }

        private RectTransform DocRoot(string name, string sprite, int x, int y, int w, int h)
        {
            var img = _ui.Image(name, _desk, sprite, x, y, w, h, null, true);
            img.gameObject.AddComponent<Draggable>().Area = _desk;
            _docObjs.Add(img.gameObject);
            _targets[sprite] = img.rectTransform;
            return img.rectTransform;
        }

        private RectTransform FieldArea(RectTransform doc, Doc d, string key, int x, int y, int w, int h)
        {
            var hit = _ui.Image("F-" + key, doc, "pixel", x, y, w, h, Color.clear, true);
            hit.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickField(d, key);
            var frame = _ui.Image("Mark", hit.transform, "frame1_b2", 0, 0, w, h, Color.clear);
            Ui.Stretch(frame.rectTransform, 1);
            _docFields.Add((d, key, frame));
            _targets[(d.Kind == DocKind.Passport ? "passport:" : "form:") + key] = hit.rectTransform;
            return hit.rectTransform;
        }

        private void Field(RectTransform doc, Doc d, string key, string label, string value, int x, int y, int w, int h, bool twoLines = false)
        {
            var area = FieldArea(doc, d, key, x, y, w, h);
            if (twoLines)
            {
                _ui.Label("L", area, label, 2, 0, w - 4, 12, Ui.Brown);
                _ui.Label("V", area, value, 30, 0, w - 32, 24, Ui.Ink, TextAnchor.UpperLeft, true);
            }
            else
            {
                _ui.Label("L", area, label, 2, 0, 52, 11, Ui.Brown);
                _ui.Label("V", area, value, 54, 0, w - 56, 11, Ui.Ink, TextAnchor.UpperLeft, true);
            }
        }

        // ---------- Терминал ----------
        private void RefreshTerminal()
        {
            var g = Game;
            bool shift = g.Phase == Phase.Shift;
            _memo.text = shift ? string.Join("\n", g.MemoLines) : "";
            _termHeader.text = shift ? Txt.Fill(Txt.Fill(U("terminal"), "day", g.Day.ToString()), "date", Txt.Date(g.Today)) : "";

            var unlocked = g.Unlocked;
            int x = 0;
            foreach (var kv in _tabs)
            {
                bool on = shift && unlocked.Contains(kv.Key);
                Ui.Show(kv.Value, on);
                if (!on) continue;
                var rt = (RectTransform)kv.Value.transform;
                int w = Math.Max(54, _d["tabs"][kv.Key].Str.Length * 6 + 14);
                Ui.Place(rt, x, 0, w, 16);
                x += w + 4;
                bool active = g.Op == kv.Key;
                var img = kv.Value.GetComponent<Image>();
                img.sprite = Art.Get(active ? "btn-amber_b3" : "tab_b3");
                kv.Value.GetComponentInChildren<Text>().color = active ? Ui.Ink : Ui.Phosphor;
            }

            string fieldsKey = g.Current == null ? null : g.Op ?? "";
            if (fieldsKey != _fieldsFor)
            {
                _fieldsFor = fieldsKey;
                foreach (Transform ch in _fieldsRow) Destroy(ch.gameObject);
                _fieldUi.Clear();
                if (!string.IsNullOrEmpty(g.Op))
                {
                    int y = 0;
                    foreach (var f in _d.ServiceFields(g.Op))
                    {
                        string field = f;
                        _ui.Label("L-" + f, _fieldsRow, _d.FieldLabel(f) + ":", 2, y + 3, 78, 12, Ui.PhosphorDim);
                        var box = _ui.Image("B-" + f, _fieldsRow, "field_b3", 82, y, 204, 16, null, true);
                        box.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClearInput(field);
                        var val = _ui.Label("V", box.transform, "", 4, 2, 196, 12, Ui.Phosphor);
                        var need = _ui.Image("Need", box.transform, "frame1_b2", 0, 0, 204, 16, Ui.Rose);
                        Ui.Stretch(need.rectTransform, 1);
                        _fieldUi.Add((f, need, val));
                        y += 20;
                    }
                }
            }
            foreach (var (field, need, value) in _fieldUi)
            {
                g.Inputs.TryGetValue(field, out var v);
                value.text = v ?? "";
                Ui.Show(need, g.NeedField == field);
            }

            bool refuse = g.Mode == Mode.Refuse;
            Ui.Show(_bDo, shift && !refuse);
            Ui.Show(_bRefuse, shift && !refuse);
            Ui.Show(_bRefOk, shift && refuse);
            Ui.Show(_bRefBack, shift && refuse);
            _bRefOk.GetComponent<Image>().color = g.Refusal != null ? Color.white : new Color(0.6f, 0.6f, 0.6f, 1f);
            Ui.Show(_cardMini, shift && g.Mode == Mode.CardColor);

            if (refuse)
            {
                _termHint.color = Ui.Amber;
                _termHint.text = g.Refusal == null ? _d.Msg("refuseHint") : Txt.Fill(U("reason"), "reason", g.Refusal.Label);
            }
            else
            {
                _termHint.color = Ui.Rose;
                _termHint.text = shift ? g.TerminalHint : "";
            }
        }

        // ---------- Клиент, очередь, облачко ----------
        private void RefreshClient()
        {
            var g = Game;
            bool shift = g.Phase == Phase.Shift;
            var c = shift ? g.Current : null;
            Ui.Show(_face, c != null);
            if (c != null && (_face.sprite == null || _face.sprite.name != c.Face)) _face.sprite = Art.Get(c.Face);
            Ui.Show(_free, shift && c == null);
            _portraitFrame.color = g.Refusal != null && g.Refusal.Key == "client" ? Ui.Rose : Color.white;

            _queue.text = !shift ? "" : c != null ? c.Name : Txt.Fill(U("queue"), "n", g.Queue.Count.ToString());
            Ui.Show(_bInvite, shift && c == null && g.Queue.Count > 0 && !g.Busy);

            string speech = shift ? g.Speech : "";
            bool showBubble = !string.IsNullOrEmpty(speech);
            Ui.Show(_bubble, showBubble);
            if (showBubble)
            {
                if (_bubbleText.text != speech) _bubbleText.text = speech;
                bool next = g.CanNext;
                Ui.Show(_bNext, next);
                int textH = Mathf.CeilToInt(_bubbleText.preferredHeight);
                int h = Mathf.Clamp(textH + 12 + (next ? 20 : 0), 40, 178);
                _bubble.sizeDelta = new Vector2(124, h);
                _bubbleText.rectTransform.sizeDelta = new Vector2(110, textH + 2);
                if (next) Ui.Place((RectTransform)_bNext.transform, 52, h - 22, 66, 16);
                int shake = _nudgeT > 0 ? (Mathf.FloorToInt(_nudgeT * 40) % 2 == 0 ? 2 : -2) : 0;
                _bubble.anchoredPosition = _bubbleHome + new Vector2(shake, 0);
            }
        }

        // ---------- Штамп, уведомление, лупа, подсветка урока ----------
        private void RefreshFeedback()
        {
            var g = Game;
            bool stamp = g.Phase == Phase.Shift && g.Stamp != Stamp.None;
            Ui.Show(_stamp, stamp);
            if (stamp)
            {
                var col = g.Stamp == Stamp.Done ? Ui.Green : Ui.Rose;
                _stamp.color = col;
                _stampText.color = col;
                _stampText.text = g.Stamp == Stamp.Done ? U("stampDone") : U("stampRefused");
                // Оттиск — на заявлении (или паспорте, если заявления нет), там, где документ сейчас лежит.
                var doc = Target("form") ?? Target("passport");
                if (doc != null) _stamp.rectTransform.anchoredPosition = doc.anchoredPosition + new Vector2(7, -60);
                _stamp.rectTransform.SetAsLastSibling();
            }

            bool toast = _toastT > 0 && !string.IsNullOrEmpty(g.Toast) && g.Phase == Phase.Shift;
            Ui.Show(_toast, toast);
            if (toast)
            {
                _toastText.text = g.Toast;
                _toastText.color = g.ToastBad ? Ui.C("e9be72") : Ui.Paper;
                _toast.rectTransform.SetAsLastSibling();
            }

            bool loupe = g.Phase == Phase.Shift && g.Mode == Mode.Refuse && Mouse.current != null;
            Ui.Show(_loupe, loupe);
            if (loupe)
            {
                var sp = Mouse.current.position.ReadValue();
                if (RectTransformUtility.ScreenPointToLocalPointInRectangle(_screen, sp, _cam, out var lp))
                {
                    var r = _screen.rect;
                    _loupe.rectTransform.anchoredPosition = new Vector2(Mathf.Round(lp.x - r.xMin) + 4, Mathf.Round(lp.y - r.yMax) - 4);
                }
                _loupe.rectTransform.SetAsLastSibling();
            }

            var want = g.Phase == Phase.Shift ? g.Highlights : Array.Empty<string>();
            bool blink = Mathf.FloorToInt(Time.unscaledTime * 3) % 2 == 0;
            _hl.RemoveAll(h => h == null);
            int used = 0;
            foreach (var id in want)
            {
                if (!_targets.TryGetValue(id, out var target) || target == null || !target.gameObject.activeInHierarchy) continue;
                if (used == _hl.Count) _hl.Add(_ui.Image("Highlight", _screen, "frame2_b3", 0, 0, 10, 10, Ui.Lamp));
                var frame = _hl[used++];
                if (frame.transform.parent != target) frame.transform.SetParent(target, false);
                Ui.Stretch(frame.rectTransform, 3);
                frame.color = blink ? Ui.Lamp : new Color(0, 0, 0, 0);
                frame.transform.SetAsLastSibling();
                Ui.Show(frame, true);
            }
            for (int i = used; i < _hl.Count; i++) Ui.Show(_hl[i], false);
        }
    }
}
