using System;
using System.Collections.Generic;
using System.Linq;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Экран стойки: окно с погодой, памятка, зал с очередью, терминал, стол с документами, мини-игры.</summary>
    public sealed partial class GameRoot
    {
        private RectTransform _counterRoot;
        private Image _sky, _rain, _lampHead, _lampPool, _coffee, _ficus, _bestFace, _jar;
        private Text _topLeft, _topRight, _memoText, _jarText, _plate;

        // Зал
        private RectTransform _queueRoot;
        private string _queueKey = "";
        private readonly List<(Client c, Image bar)> _queueUi = new List<(Client, Image)>();
        private Image _client, _clientBar, _clientBarBg;
        private Text _clientName, _hallHint;
        private RectTransform _bubble;
        private Text _bubbleText;
        private Button _bNext;
        private readonly Typer _speech = new Typer();
        private int _speechSeen = -1, _nudgeSeen;
        private float _nudgeT;

        // Кнопки клиента, «благодарность», подсказка
        private Button _bAsk, _bAsk2, _bBribe;
        private RectTransform _bribeBox;
        private Image _hintBox;
        private Text _hintText;
        private Button _bHint;

        // Терминал
        private Text _termHeader, _termRight, _termStatus, _termEmpty;
        private readonly Dictionary<string, Button> _tabs = new Dictionary<string, Button>();
        private RectTransform _fieldsRoot;
        private string _fieldsFor;
        private readonly List<(string f, Image box, Text val)> _fieldUi = new List<(string, Image, Text)>();
        private Button _bDo, _bRefuse, _bRefOk, _bRefBack;
        private RectTransform _miniRoot;
        private Mini _miniBuilt = Mini.None;
        private string _miniFor;
        private readonly List<Action> _miniRefresh = new List<Action>();
        private Text _tip;

        // Стол
        private RectTransform _docsRoot, _billsRoot;
        private string _deskKey = "";
        private readonly List<(Doc d, string key, Image mark)> _docMarks = new List<(Doc, string, Image)>();
        private readonly List<(Bill b, Image dot, Image mark)> _billUi = new List<(Bill, Image, Image)>();
        private Image _stamp;
        private Text _stampText;
        private float _stampT;
        private int _stampSeen;
        private Image _toast;
        private Text _toastText;
        private float _toastT;
        private int _toastSeen;
        private Image _loupe;
        private readonly List<Image> _hl = new List<Image>();
        private RectTransform _hlRoot;

        // Памятка крупно
        private RectTransform _memoRoot;
        private Text _memoBig;
        private bool _memoOpen;

        private static readonly string[] DocId = { "passport", "form", "cash", "statement", "proxy", "cert", "wallet", "key", "contract" };

        private void BuildCounter()
        {
            _counterRoot = Ui.Rect("Counter", _screen, 0, 0, 640, 480);
            var r = _counterRoot;
            _sky = _ui.Image2("Sky", r, "sky-3", 10, 30);
            _rain = _ui.Image2("Rain", r, "rain-0", 10, 30);
            _ui.Image2("Bg", r, "counter-bg", 0, 0);
            _ficus = _ui.Image2("Ficus", r, "ficus", 60, 70);
            _coffee = _ui.Image2("Coffee", r, "coffee", 116, 78);
            _lampPool = _ui.Image2("LampPool", r, "lamp-pool-0", -6, 352);
            _lampHead = _ui.Image2("LampHead", r, "lamp-head-0", 8, 332);

            _topLeft = _ui.Label("TopLeft", r, "", 6, 3, 400, 14, Ui.Phos);
            _topRight = _ui.Label("TopRight", r, "", 300, 3, 172, 14, Ui.Gold, TextAnchor.UpperRight, true);
            _plate = _ui.Label("Plate", r, "ОКНО №3", 480, 10, 80, 14, Ui.Ink, TextAnchor.UpperCenter, true);

            // Памятка
            var memo = _ui.Image("Memo", r, "memo_b7", 168, 28, 178, 122, null, true);
            memo.gameObject.AddComponent<ClickRelay>().OnClick = () => { _memoOpen = true; Ui.Show(_memoRoot, true); };
            memo.gameObject.AddComponent<Hover>();
            _ui.Label("T", memo.transform, U("memoTitle"), 0, 8, 178, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("L", memo.transform, "pixel", 10, 22, 158, 1, Ui.Ink);
            _memoText = _ui.Label("Text", memo.transform, "", 8, 26, 164, 90, Ui.Ink);
            _targets["memo"] = (RectTransform)memo.transform;

            // Лучший сотрудник
            _ui.Image("Best", r, "frame-best", 392, 24, 52, 68);
            _bestFace = _ui.Image("BestFace", r, "m05", 398, 30, 40, 48);

            // Зал и клиент
            _queueRoot = Ui.Rect("Queue", r, 448, 24, 190, 76);
            _hallHint = _ui.Label("HallHint", r, "", 392, 120, 244, 40, Ui.Lamp, TextAnchor.UpperCenter, true);
            _client = _ui.Image("Client", r, null, 470, 88, 80, 96, null, true);
            _client.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickClient();
            _targets["client"] = _client.rectTransform;
            _clientBarBg = _ui.Image("BarBg", r, "pixel", 470, 199, 80, 3, Ui.Ink);
            _clientBar = _ui.Image("Bar", r, "pixel", 470, 199, 80, 3, Ui.Phos);
            _ui.Image2("Front", r, "counter-front", 386, 184);
            _clientName = _ui.Label("Name", r, "", 392, 186, 244, 14, Ui.Lamp, TextAnchor.UpperCenter, true);

            _bubble = Ui.Rect("Bubble", r, 392, 202, 244, 70);
            _ui.Image("Bg", _bubble, "bubble_b4", 0, 0, 244, 70, null, true).gameObject.AddComponent<ClickRelay>().OnClick = () => _speech.Finish();
            _ui.Image("Tail", _bubble, "bubble-tail", 70, -6, 10, 7);
            _bubbleText = _ui.Label("Text", _bubble, "", 8, 6, 228, 50, Ui.Ink);
            _bNext = _ui.Button("Next", _bubble, "btn-amber_b3", U("next"), 164, 50, 74, 16, Ui.Ink, () =>
            {
                if (!_speech.Done) { _speech.Finish(); return; }
                Game.Next();
            });
            _targets["next"] = (RectTransform)_bNext.transform;

            _bAsk = _ui.Button("Ask", r, "btn-blue_b3", U("ask"), 392, 276, 78, 18, Ui.Paper, () => Game.Ask());
            _bAsk2 = _ui.Button("Ask2", r, "btn-blue_b3", U("ask2"), 474, 276, 70, 18, Ui.Paper, () => Game.Ask());
            _bBribe = _ui.Button("Bribe", r, "btn-amber_b3", U("bribe"), 548, 276, 88, 18, Ui.Ink, () => Game.BribeOpen());
            _targets["ask"] = (RectTransform)_bAsk.transform; _targets["ask2"] = (RectTransform)_bAsk2.transform; _targets["bribe"] = (RectTransform)_bBribe.transform;

            _bribeBox = Ui.Rect("BribeBox", r, 392, 202, 244, 92);
            _ui.Image("Bg", _bribeBox, "panel_b3", 0, 0, 244, 92, null, true);
            _ui.Label("T", _bribeBox, U("bribeTitle"), 0, 8, 244, 14, Ui.Gold, TextAnchor.UpperCenter, true);
            var tiers = Content.G["ui"]["bribeTiers"].Strings();
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                var b = _ui.Button("Tier" + i, _bribeBox, "btn-amber_b3", tiers[i], 8 + i * 77, 28, 74, 22, Ui.Ink, () => Game.BribeTier(k));
                _targets["tier" + i] = (RectTransform)b.transform;
            }
            _ui.Button("Cancel", _bribeBox, "btn-blue_b3", G(U("bribeCancel")), 62, 60, 120, 20, Ui.Paper, () => Game.BribeCancel());

            _hintBox = _ui.Image("Hint", r, "btn-amber_b3", 392, 298, 244, 38);
            _hintText = _ui.Label("T", _hintBox.transform, "", 6, 4, 196, 32, Ui.Ink);
            _bHint = _ui.Button("HintNext", _hintBox.transform, "btn-paper_b3", "✓", 208, 9, 28, 20, Ui.Ink, () => Game.NextHint());

            BuildTerminal(r);

            // Стол
            _billsRoot = Ui.Rect("Bills", r, 4, 356, 122, 122);
            _docsRoot = Ui.Rect("Docs", r, 128, 340, 436, 140);
            _jar = _ui.Image2("Jar", r, "jar-0", 572, 338);
            _jarText = _ui.Label("JarText", r, "", 560, 388, 76, 14, Ui.Lamp, TextAnchor.UpperCenter, true);

            _stamp = _ui.Image("Stamp", r, "stamp-ok_b4", 250, 380, 150, 34);
            _stampText = _ui.Label("T", _stamp.transform, "", 0, 10, 150, 14, Ui.Green, TextAnchor.UpperCenter, true);
            Ui.Show(_stamp, false);

            _toast = _ui.Image("Toast", r, "toast_b3", 16, 318, 360, 18);
            _toastText = _ui.Label("T", _toast.transform, "", 6, 2, 348, 14, Ui.Paper, TextAnchor.UpperCenter);
            Ui.Show(_toast, false);

            _hlRoot = Ui.Rect("Highlights", r, 0, 0, 640, 480);
            _tip = _ui.Label("Tip", r, "", 0, 0, 200, 14, Ui.Lamp, TextAnchor.UpperLeft, true);
            Ui.Show(_tip, false);
            _loupe = _ui.Image("Loupe", r, "loupe", 0, 0, 16, 16);
            Ui.Show(_loupe, false);

            // Памятка крупно
            _memoRoot = Ui.Rect("MemoBig", r, 0, 0, 640, 480);
            _ui.Image("Dim", _memoRoot, "pixel", 0, 0, 640, 480, new Color(0.03f, 0.03f, 0.06f, 0.75f), true).gameObject.AddComponent<ClickRelay>().OnClick = CloseMemo;
            var big = _ui.Image("Paper", _memoRoot, "memo_b7", 150, 40, 340, 380, null, true);
            _ui.Label("T", big.transform, U("memoTitle"), 0, 14, 340, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("L", big.transform, "pixel", 16, 32, 308, 2, Ui.Ink);
            _memoBig = _ui.Label("Text", big.transform, "", 18, 40, 304, 300, Ui.Ink);
            _ui.Button("Close", big.transform, "btn-blue_b3", U("memoClose"), 110, 348, 120, 20, Ui.Paper, CloseMemo);
            Ui.Show(_memoRoot, false);
        }

        private string _stampClient;

        /// <summary>Памятка на доске: строки обрезаны по ширине, не больше 7; полностью — по клику.</summary>
        private static string MemoShort(Game g)
        {
            const int width = 27, max = 7;
            var lines = new List<string>();
            foreach (var l in g.MemoLines)
                lines.AddRange(Wrap((l.tag != "" ? l.tag + ": " : "") + l.text.Replace("\n", " "), width));
            if (lines.Count > max) { lines = lines.Take(max - 1).ToList(); lines.Add("▸ клик — вся памятка"); }
            return string.Join("\n", lines);
        }

        /// <summary>Перенос по словам для моноширинного шрифта.</summary>
        private static List<string> Wrap(string s, int width)
        {
            var res = new List<string>();
            var line = "";
            foreach (var w in s.Split(' '))
            {
                if (line.Length == 0) line = w;
                else if (line.Length + 1 + w.Length <= width) line += " " + w;
                else { res.Add(line); line = w; }
                while (line.Length > width) { res.Add(line.Substring(0, width)); line = line.Substring(width); }
            }
            if (line.Length > 0) res.Add(line);
            return res;
        }

        private void CloseMemo() { _memoOpen = false; Ui.Show(_memoRoot, false); }

        private void BuildTerminal(Transform r)
        {
            _termHeader = _ui.Label("Header", r, "", 22, 168, 180, 14, Ui.Phos);
            _termRight = _ui.Label("Right", r, "", 202, 168, 168, 14, Ui.Gold, TextAnchor.UpperRight);
            _ui.Image("Line", r, "pixel", 22, 182, 348, 1, Ui.PhosDim);
            var order = Content.ServiceOrder;
            for (int i = 0; i < order.Count; i++)
            {
                string s = order[i];
                var b = _ui.Button("Tab-" + s, r, "tab-off_b2", Content.Tab(s), 22 + i * 50, 186, 48, 14, Ui.Phos, () => Game.SelectOp(s));
                b.GetComponentInChildren<Text>().fontStyle = FontStyle.Normal;
                Ui.Place(b.GetComponentInChildren<Text>().rectTransform, 1, 1, 46, 13);
                _tabs[s] = b;
                _targets["op:" + s] = (RectTransform)b.transform;
            }
            _fieldsRoot = Ui.Rect("Fields", r, 22, 206, 348, 70);
            _termStatus = _ui.Label("Status", r, "", 22, 274, 348, 14, Ui.Red);
            _bDo = _ui.Button("Do", r, "btn-green_b3", U("do"), 22, 292, 168, 22, Ui.Paper, () => Game.Execute());
            _bRefuse = _ui.Button("Refuse", r, "btn-red_b3", U("refuse"), 202, 292, 168, 22, Ui.Paper, () => Game.ToggleRefuse());
            _bRefOk = _ui.Button("RefuseOk", r, "btn-red_b3", U("refuseOk"), 22, 292, 168, 22, Ui.Paper, () => Game.ConfirmRefuse());
            _bRefBack = _ui.Button("RefuseBack", r, "btn-blue_b3", U("refuseBack"), 202, 292, 168, 22, Ui.Paper, () => Game.BackFromRefuse());
            _targets["do"] = (RectTransform)_bDo.transform; _targets["refuse"] = (RectTransform)_bRefuse.transform;
            _targets["refuseOk"] = (RectTransform)_bRefOk.transform; _targets["refuseBack"] = (RectTransform)_bRefBack.transform;
            _termEmpty = _ui.Label("Empty", r, "", 22, 220, 348, 60, Ui.PhosDim, TextAnchor.UpperCenter, true);
            _miniRoot = Ui.Rect("Mini", r, 16, 184, 360, 140);
        }

        // ================= Обновление =================
        private void RefreshCounter(float dt)
        {
            var g = Game;
            var c = g.Current;
            var S = g.S;

            // Окно и предметы
            _ui.SetSprite(_sky, "sky-" + g.Weather);
            Ui.Show(_rain, g.Weather >= 3);
            if (g.Weather >= 3) _ui.SetSprite(_rain, (g.Weather == 4 ? "rainh-" : "rain-") + ((int)(Time.time * 8) % 3));
            Ui.Show(_coffee, S.Coffee);
            Ui.Show(_ficus, S.Ficus);
            bool uv = c != null && (c.Bills.Count > 0 || c.Ejected != null) && !c.Vip;
            _ui.SetSprite(_lampHead, uv ? "lamp-head-1" : "lamp-head-0");
            _ui.SetSprite(_lampPool, uv ? "lamp-pool-1" : "lamp-pool-0");
            _ui.SetSprite(_bestFace, S.PortraitUp ? S.Hero.Face : "m05");

            Ui.SetText(_topLeft, $"ЧЕСТНОБАНК · {Content.Weekday(g.Day).ToUpperInvariant()} {Txt.Date(g.Today)} · ДЕНЬ {g.Day} из {Content.Days}");
            Ui.SetText(_topRight, g.W1 ? Txt.Fill(U("wallet"), "n", Txt.Money(S.Money)) : "");
            Ui.Show(_jar, !g.W1);
            Ui.Show(_jarText, !g.W1);
            if (!g.W1)
            {
                int price = Content.N["baliPrice"].Int;
                _ui.SetSprite(_jar, "jar-" + Mathf.Clamp(S.Money * 4 / Mathf.Max(1, price), 0, 3));
                Ui.SetText(_jarText, Txt.Money(S.Money));
            }
            Ui.SetText(_memoText, MemoShort(g));
            if (_memoOpen) Ui.SetText(_memoBig, string.Join("\n\n", g.MemoLines.Select(l => (l.tag != "" ? l.tag + ": " : "") + l.text)));

            RefreshQueue();
            RefreshClient(dt);
            RefreshTerminal();
            RefreshDesk();
            RefreshFeedback(dt);
        }

        private string FaceOf(Client c) => c.Face;

        private void RefreshQueue()
        {
            var g = Game;
            string key = string.Join(",", g.Queue.Select(q => q.Id));
            if (key != _queueKey)
            {
                _queueKey = key;
                Ui.Clear(_queueRoot);
                _queueUi.Clear();
                int shown = Mathf.Min(g.Queue.Count, 5);
                for (int i = 0; i < shown; i++)
                {
                    var q = g.Queue[i];
                    int idx = i;
                    float x = i * 36;
                    var f = _ui.Image("Q" + i, _queueRoot, FaceOf(q), x, 8, 40, 48, null, true);
                    f.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("click"); Game.CallNext(Game.Queue.IndexOf(q)); };
                    f.gameObject.AddComponent<Hover>();
                    var tip = f.gameObject.AddComponent<Tip>();
                    tip.Root = this; tip.Text = q.Grey ? U("grey") : q.Name;
                    _targets["queue" + i] = f.rectTransform;
                    Image bar = null;
                    if (!q.Grey)
                    {
                        _ui.Image("BarBg", _queueRoot, "pixel", x + 4, 2, 32, 4, Ui.Ink);
                        bar = _ui.Image("Bar", _queueRoot, "pixel", x + 4, 2, 32, 4, Ui.Phos);
                    }
                    else _ui.Label("Grey", _queueRoot, "…", x + 4, -6, 32, 14, Ui.Mist, TextAnchor.UpperCenter);
                    _queueUi.Add((q, bar));
                }
                if (g.Queue.Count > shown) _ui.Label("More", _queueRoot, "+" + (g.Queue.Count - shown), 0, 58, 186, 14, Ui.Fog, TextAnchor.UpperRight, true);
            }
            foreach (var (q, bar) in _queueUi)
            {
                if (bar == null) continue;
                Ui.Show(bar.transform.parent.Find("BarBg"), g.PatienceOn);
                Ui.Show(bar, g.PatienceOn);
                SetBar(bar, q.Patience, 32);
            }
        }

        private static void SetBar(Image bar, double p, float w)
        {
            float v = Mathf.Clamp01((float)p / 100f);
            bar.rectTransform.sizeDelta = new Vector2(Mathf.Max(1, Mathf.Round(w * v)), bar.rectTransform.sizeDelta.y);
            bar.color = v > 0.5f ? Ui.Phos : v > 0.25f ? Ui.Gold : Ui.Red;
        }

        private void RefreshClient(float dt)
        {
            var g = Game;
            var c = g.Current;
            Ui.Show(_client, c != null);
            Ui.Show(_clientName, c != null);
            bool bar = c != null && g.PatienceOn && !g.Busy;
            Ui.Show(_clientBar, bar); Ui.Show(_clientBarBg, bar);
            if (bar) SetBar(_clientBar, c.Patience, 80);
            if (c != null)
            {
                _ui.SetSprite(_client, FaceOf(c));
                Ui.SetText(_clientName, c.Name + (c.Vip ? " · VIP" : ""));
            }
            string hall = c == null && !g.Busy ? (g.Queue.Any(q => !q.Grey) ? U("free") + "\n" + U("invite") : U("free")) : "";
            Ui.SetText(_hallHint, hall);

            // Облачко
            if (g.SpeechSeq != _speechSeen) { _speechSeen = g.SpeechSeq; _speech.Set(g.Speech); _speech.Shown = 0; }
            bool hasSpeech = !string.IsNullOrEmpty(g.Speech);
            Ui.Show(_bubble, hasSpeech && g.Mode != Mode.Bribe);
            Ui.SetText(_bubbleText, _speech.Step(dt, () => _sfx.Play("type")));
            Ui.Show(_bNext, g.CanNext);
            if (g.NudgeSeq != _nudgeSeen) { _nudgeSeen = g.NudgeSeq; _nudgeT = 0.3f; _sfx.Play("bad"); }
            _nudgeT -= dt;
            _bubble.anchoredPosition = new Vector2(392 + (_nudgeT > 0 ? (Mathf.Floor(_nudgeT * 30) % 2 == 0 ? 2 : -2) : 0), -202);

            bool normal = c != null && !g.Busy && g.Mode == Mode.Normal;
            Ui.Show(_bAsk, g.AskOn && c != null && !g.Busy);
            Ui.Show(_bAsk2, g.AskOn && c != null && !g.Busy);
            Ui.Show(_bBribe, g.BribeOn && c != null && !g.Busy);
            if (c != null)
            {
                _ui.SetEnabled(_bAsk, normal && c.Asked == 0, "btn-blue_b3");
                _ui.SetEnabled(_bAsk2, normal && c.Asked == 1, "btn-blue_b3");
                _ui.SetEnabled(_bBribe, normal && c.Deal == 0, "btn-amber_b3");
            }
            Ui.Show(_bribeBox, g.Mode == Mode.Bribe);

            string hint = g.Hint;
            Ui.Show(_hintBox, hint != null && c != null && !g.Busy);
            if (hint != null) Ui.SetText(_hintText, $"Подсказка {g.HintIndex + 1}/{g.Hints.Count}: {hint}");
        }

        private void RefreshTerminal()
        {
            var g = Game;
            var c = g.Current;
            string wd = Content.Weekday(g.Day).ToUpperInvariant();
            Ui.SetText(_termHeader, Txt.Fill(U("terminal"), "wd", wd, "date", Txt.Date(g.Today)));
            var q = g.Quota;
            string right = c != null && c.Vip ? Txt.Fill(U("vipOp"), "i", c.OpIndex + 1, "n", c.Ops.Count) : q.need > 0 ? Txt.Fill(U("quota"), "n", g.DoneToday, "m", q.need) : "";
            Ui.SetText(_termRight, right);

            bool mini = g.Mode == Mode.Mini;
            bool refuse = g.Mode == Mode.Refuse;
            bool has = c != null;
            var unlocked = g.Unlocked;
            foreach (var kv in _tabs)
            {
                bool vis = has && !mini && unlocked.Contains(kv.Key);
                Ui.Show(kv.Value, vis);
                if (!vis) continue;
                bool on = g.Op == kv.Key;
                _ui.SetSprite((Image)kv.Value.targetGraphic, on ? "tab-on_b2" : "tab-off_b2");
                kv.Value.GetComponentInChildren<Text>().color = on ? Ui.Ink : refuse ? Ui.PhosDim : Ui.Phos;
            }
            // Поля операции
            string key = has && !mini ? g.Op ?? "" : "";
            if (key != _fieldsFor)
            {
                _fieldsFor = key;
                Ui.Clear(_fieldsRoot);
                _fieldUi.Clear();
                if (key != "")
                {
                    var fields = Content.Fields(key);
                    for (int i = 0; i < fields.Count; i++)
                    {
                        string f = fields[i];
                        _ui.Label("L" + i, _fieldsRoot, Content.FieldLabel(f) + ":", 0, i * 17 + 2, 92, 14, Ui.PhosDim);
                        var box = _ui.Image("F" + i, _fieldsRoot, "field_b2", 94, i * 17, 254, 15, null, true);
                        box.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClearInput(f);
                        var val = _ui.Label("V", box.transform, "", 4, 1, 246, 14, Ui.Phos);
                        _fieldUi.Add((f, box, val));
                        _targets["field:" + f] = box.rectTransform;
                    }
                }
            }
            foreach (var (f, box, val) in _fieldUi)
            {
                g.Inputs.TryGetValue(f, out var v);
                Ui.SetText(val, v ?? "");
                _ui.SetSprite(box, g.NeedField == f ? "field-need_b2" : "field_b2");
            }
            Ui.Show(_fieldsRoot, has && !mini);

            // Строка состояния
            string status = "";
            Color sc = Ui.Red;
            if (has && refuse) { status = g.Refusal != null ? Txt.Fill(U("reason"), "reason", g.Refusal.Label) : U("refuseHint"); sc = g.Refusal != null ? Ui.Red : Ui.Lamp; }
            else if (has && c.Deal > 0) { status = Txt.Fill(U("deal"), "n", c.Deal); sc = Ui.Gold; }
            else if (has && !c.Vip && c.Bills.Count > 0) { status = Txt.Fill(U("uvChecked"), "n", g.BillsChecked, "m", c.Bills.Count); sc = g.BillsChecked == c.Bills.Count ? Ui.PhosDim : Ui.Lamp; }
            else if (has && g.Op == null) { status = "Выберите операцию на вкладке."; sc = Ui.PhosDim; }
            else if (has && g.NeedField != null) status = Content.Msg("fillAll");
            else if (has && g.Op != null) { status = "Кликайте значения в документах — они перенесутся сюда."; sc = Ui.PhosDim; }
            Ui.SetText(_termStatus, status);
            _termStatus.color = sc;
            Ui.Show(_termStatus, has && !mini);

            bool busy = g.Busy;
            Ui.Show(_bDo, has && !refuse && !mini && !busy);
            Ui.Show(_bRefuse, has && !refuse && !mini && !busy);
            Ui.Show(_bRefOk, has && refuse && !busy);
            Ui.Show(_bRefBack, has && refuse && !busy);
            if (has && refuse) _ui.SetEnabled(_bRefOk, g.Refusal != null, "btn-red_b3");
            if (has && !refuse && !mini) { _ui.SetEnabled(_bDo, g.Mode == Mode.Normal, "btn-green_b3"); _ui.SetEnabled(_bRefuse, g.Mode == Mode.Normal, "btn-red_b3"); }

            Ui.Show(_termEmpty, !has);
            Ui.SetText(_termEmpty, !has ? (g.Queue.Any(x => !x.Grey) ? "ОКНО №3 СВОБОДНО\n\nКликните клиента в очереди справа" : "ОКНО №3 СВОБОДНО") : "");

            // Мини-игры
            string mf = mini ? g.Mini + ":" + c?.Id : null;
            if (mf != _miniFor) { _miniFor = mf; BuildMini(); }
            Ui.Show(_miniRoot, mini);
            if (mini) foreach (var a in _miniRefresh) a();
        }

        // ================= Документы и купюры =================
        private void RefreshDesk()
        {
            var g = Game;
            var c = g.Current;
            string key = c == null ? "" : c.Id + ":" + c.OpIndex + ":" + c.Docs.Count + ":" + c.Bills.Count + ":" + (c.Ejected != null) + ":" + g.S.Scanner;
            if (key != _deskKey)
            {
                _deskKey = key;
                Ui.Clear(_docsRoot); Ui.Clear(_billsRoot);
                _docMarks.Clear(); _billUi.Clear();
                foreach (var id in DocId) { _targets.Remove("doc:" + id); }
                if (c != null) BuildDesk(c);
            }
            foreach (var (d, k, mark) in _docMarks)
            {
                var m = d.MarkOf(k);
                Ui.Show(mark, m != Mark.None);
                if (m != Mark.None) _ui.SetSprite(mark, m == Mark.Ok ? "mark-ok_b2" : m == Mark.Bad ? "mark-bad_b2" : "mark-pick_b2");
            }
            foreach (var (b, dot, mark) in _billUi)
            {
                Ui.Show(dot, b.Scanned);
                if (b.Scanned) _ui.SetSprite(dot, b.Fake ? ((int)(Time.time * 4) % 2 == 0 ? "uv-bad" : "uv-ok") : "uv-ok");
                if (b.Scanned && b.Fake) _ui.SetSprite(dot, (int)(Time.time * 4) % 2 == 0 ? "uv-bad" : "pixel");
                Ui.Show(mark, b.Mark != Mark.None);
                if (b.Mark != Mark.None) _ui.SetSprite(mark, b.Mark == Mark.Ok ? "mark-ok_b2" : "mark-bad_b2");
            }
        }

        private void BuildDesk(Client c)
        {
            float x = 0;
            for (int i = 0; i < c.Docs.Count && i < 3; i++)
            {
                var d = c.Docs[i];
                float w = d.Kind == DocKind.Passport ? 150 : 138;
                BuildDoc(d, x, w);
                x += w + 4;
            }
            var bills = c.Vip ? new List<Bill>() : c.Bills.ToList();
            if (c.Ejected != null) bills.Add(c.Ejected);
            for (int i = 0; i < bills.Count; i++)
            {
                var b = bills[i];
                float bx = (i % 2) * 60, by = (i / 2) * 30;
                var img = _ui.Image2("Bill" + i, _billsRoot, b.Currency != null ? "bill-" + b.Currency : "note-1000", bx, by);
                img.raycastTarget = true;
                img.gameObject.AddComponent<ClickRelay>().OnClick = () => { if (!b.Scanned) _sfx.Play("uv"); Game.ClickBill(b); };
                img.gameObject.AddComponent<Hover>();
                var dot = _ui.Image("Dot", img.transform, "uv-ok", 23, 9, 9, 9);
                var mark = _ui.Image("Mark", img.transform, "mark-ok_b2", -2, -2, 60, 32);
                _billUi.Add((b, dot, mark));
                if (i == 0) _targets["bills"] = _billsRoot;
            }
            if (bills.Count > 0) _ui.Label("LampHint", _billsRoot, "", 0, 0, 1, 1, Ui.Lamp);
        }

        private string Id(Doc d) => DocId[(int)d.Kind];

        private void BuildDoc(Doc d, float x, float w)
        {
            string id = Id(d);
            var paper = _ui.Image("Doc-" + id, _docsRoot, d.Kind == DocKind.Passport ? "paper2_b3" : "paper_b3", x, 2, w, 136, null, true);
            _targets["doc:" + id] = paper.rectTransform;
            var t = paper.transform;
            if (Game.S.Scanner && d.Fields.Any(f => Game_TerminalField(d, f.Key) != null))
            {
                var sb = _ui.Button("Scan", t, "btn-blue_b3", U("scan"), w - 38, 4, 34, 13, Ui.Paper, () => { _sfx.Play("uv"); Game.ScanDoc(d); });
                Ui.Place(sb.GetComponentInChildren<Text>().rectTransform, 1, 0, 32, 13);
            }
            if (d.Kind == DocKind.Passport)
            {
                _ui.Image("Head", t, "pixel", 3, 3, w - 6, 13, Ui.C("3a2622"));
                _ui.Label("Title", t, d.Title, 6, 3, 80, 14, Ui.Gold, TextAnchor.UpperLeft, true);
                Field(d, "photo", t, 102, 18, 44, 52, (p) => { _ui.Image("Photo", p, "pixel", 1, 1, 42, 50, Ui.C("8797b0")); _ui.Image("Face", p, d.Face, 2, 2, 40, 48); });
                Field(d, "name", t, 4, 18, 96, 52, (p) =>
                {
                    _ui.Label("L", p, "ФИО", 2, 1, 90, 12, Ui.PaperDim);
                    _ui.Label("V", p, d["name"], 2, 13, 92, 38, Ui.Ink, TextAnchor.UpperLeft, true);
                });
                float y = 72;
                foreach (var k in new[] { "number", "birth", "expires" })
                {
                    var f = d.F(k);
                    Field(d, k, t, 4, y, w - 8, 14, (p) =>
                    {
                        _ui.Label("L", p, f.Label, 2, 1, 56, 13, Ui.PaperDim);
                        _ui.Label("V", p, f.Value, 58, 1, w - 66, 13, Ui.Ink, TextAnchor.UpperLeft, true);
                    });
                    y += 15;
                }
                Field(d, "sig", t, 4, y + 1, w - 8, 16, (p) =>
                {
                    _ui.Label("L", p, "Подпись", 2, 2, 56, 13, Ui.PaperDim);
                    _ui.Image("Sig", p, "sig" + d.Sig.ToString("00"), 58, 2, 44, 12);
                });
                return;
            }
            _ui.Label("Title", t, d.Title, 6, 5, w - 12, 14, Ui.Ink, TextAnchor.UpperLeft, true);
            if (d.Subtitle != null) _ui.Label("Sub", t, d.Subtitle, 6, 17, w - 12, 14, Ui.PaperDim);
            _ui.Image("Line", t, "pixel", 5, 31, w - 10, 1, Ui.Ink);
            float yy = 34;
            foreach (var f in d.Fields)
            {
                var ff = f;
                if (f.Key == "sig")
                {
                    Field(d, "sig", t, 4, yy, w - 8, 28, (p) =>
                    {
                        _ui.Label("L", p, "Подпись", 2, 1, 80, 12, Ui.PaperDim);
                        _ui.Image("Sig", p, "sig" + d.Sig.ToString("00"), 4, 14, 44, 12);
                    });
                    yy += 28;
                    continue;
                }
                var probe = _ui.Label("Probe", t, f.Value, 0, 0, w - 16, 14, Ui.Ink, TextAnchor.UpperLeft, true);
                float vh = Mathf.Max(13, probe.preferredHeight);
                Destroy(probe.gameObject);
                float h = 12 + vh + 2;
                Field(d, f.Key, t, 4, yy, w - 8, h, (p) =>
                {
                    _ui.Label("L", p, ff.Label, 2, 1, w - 12, 12, Ui.PaperDim);
                    _ui.Label("V", p, ff.Value, 2, 12, w - 12, vh, Ui.Ink, TextAnchor.UpperLeft, true);
                });
                yy += h;
            }
        }

        private static string Game_TerminalField(Doc d, string key) => Game.TerminalFieldOf(d, key);

        /// <summary>Кликабельная строка документа с рамкой отметки лупы.</summary>
        private void Field(Doc d, string key, Transform parent, float x, float y, float w, float h, Action<Transform> content)
        {
            var hit = _ui.Image("F-" + key, parent, "pixel", x, y, w, h, new Color(1, 1, 1, 0), true);
            content(hit.transform);
            hit.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickField(d, key);
            hit.gameObject.AddComponent<Hover>();
            var mark = _ui.Image("Mark", hit.transform, "mark-ok_b2", -1, -1, w + 2, h + 2);
            Ui.Show(mark, false);
            _docMarks.Add((d, key, mark));
            _targets[Id(d) + ":" + key] = hit.rectTransform;
        }

        // ================= Мини-игры =================
        private void BuildMini()
        {
            Ui.Clear(_miniRoot);
            _miniRefresh.Clear();
            var g = Game;
            var c = g.Current;
            if (c == null || g.Mode != Mode.Mini) return;
            var r = _miniRoot;
            _ui.Image("Bg", r, "pixel", 0, 0, 360, 140, Ui.Night, true);
            Text Title(string s) => _ui.Label("Title", r, s, 0, 2, 360, 14, Ui.Gold, TextAnchor.UpperCenter, true);
            switch (g.Mini)
            {
                case Mini.CardColor:
                {
                    Title(U("cardTitle"));
                    _ui.Label("Hint", r, U("cardHint"), 0, 18, 360, 14, Ui.PhosDim, TextAnchor.UpperCenter);
                    var colors = g.CardColors;
                    for (int i = 0; i < colors.Count; i++)
                    {
                        string col = colors[i];
                        var img = _ui.Image2("Card" + i, r, "card-" + i, 14 + i * 86, 44);
                        img.raycastTarget = true;
                        img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("click"); Game.ChooseCardColor(col); };
                        img.gameObject.AddComponent<Hover>();
                        _ui.Label("N", r, col, 4 + i * 86, 92, 92, 14, Ui.Phos, TextAnchor.UpperCenter);
                        _targets["color" + i] = img.rectTransform;
                    }
                    break;
                }
                case Mini.Cash:
                {
                    Title(U("cashTitle"));
                    var den = g.Denoms;
                    for (int i = 0; i < den.Count; i++)
                    {
                        int d = den[i];
                        float x = 8 + (i % 3) * 70, y = 22 + (i / 3) * 44;
                        var img = _ui.Image2("N" + d, r, "note-" + d, x, y);
                        img.raycastTarget = true;
                        img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("coin"); Game.CashAdd(d); };
                        img.gameObject.AddComponent<Hover>();
                        _ui.Label("D", r, Txt.Money(d), x, y + 32, 64, 12, Ui.Phos, TextAnchor.UpperCenter);
                        _targets["note" + i] = img.rectTransform;
                    }
                    var need = _ui.Label("Need", r, "", 220, 24, 136, 14, Ui.Lamp, TextAnchor.UpperLeft, true);
                    var tray = _ui.Label("Tray", r, "", 220, 42, 136, 50, Ui.Phos);
                    var give = _ui.Button("Give", r, "btn-green_b3", U("cashGive"), 214, 112, 66, 20, Ui.Paper, () => Game.CashGive());
                    _ui.Button("Undo", r, "btn-blue_b3", "◂", 284, 112, 20, 20, Ui.Paper, () => Game.CashUndo());
                    _ui.Button("Reset", r, "btn-red_b3", U("cashReset"), 308, 112, 48, 20, Ui.Paper, () => Game.CashReset());
                    _targets["give"] = (RectTransform)give.transform;
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        Ui.SetText(need, Txt.Fill(U("cashNeed"), "sum", Txt.Money(cc.Payout)));
                        var groups = Game.CashTray.GroupBy(v => v).OrderByDescending(x => x.Key).Select(x => Txt.Money(x.Key) + "×" + x.Count());
                        Ui.SetText(tray, Txt.Fill(U("cashTray"), "sum", Txt.Money(Game.CashSum)) + "\n" + string.Join(", ", groups));
                        tray.color = Game.CashSum == cc.Payout ? Ui.Phos : Game.CashSum > cc.Payout ? Ui.Red : Ui.Fog;
                    });
                    break;
                }
                case Mini.Quiz:
                {
                    Title(g.QuizCity ? U("quizCity") : U("quizFlag"));
                    var country = Content.Country(c.Country);
                    _ui.Label("Q", r, "Страна получателя: " + country.Name, 0, 20, 360, 14, Ui.Phos, TextAnchor.UpperCenter);
                    for (int i = 0; i < g.QuizOptions.Count; i++)
                    {
                        int k = i;
                        var opt = Content.Country(g.QuizOptions[i]);
                        if (g.QuizCity)
                        {
                            var b = _ui.Button("O" + i, r, "btn-blue_b3", opt.Capital, 14 + (i % 2) * 170, 46 + (i / 2) * 34, 162, 26, Ui.Paper, () => Game.QuizPick(k));
                            _targets["quiz" + i] = (RectTransform)b.transform;
                        }
                        else
                        {
                            var img = _ui.Image2("F" + i, r, "flag-" + opt.Id, 22 + i * 86, 54);
                            img.raycastTarget = true;
                            img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("click"); Game.QuizPick(k); };
                            img.gameObject.AddComponent<Hover>();
                            _targets["quiz" + i] = img.rectTransform;
                        }
                    }
                    break;
                }
                case Mini.Memory:
                {
                    Title(U("memoryTitle"));
                    var left = _ui.Label("Left", r, "", 0, 124, 360, 14, Ui.PhosDim, TextAnchor.UpperCenter);
                    var imgs = new List<Image>();
                    for (int i = 0; i < g.MemoryCards.Count; i++)
                    {
                        int k = i;
                        var img = _ui.Image("M" + i, r, "mem-back", 58 + (i % 4) * 64, 20 + (i / 4) * 52, 28, 34, null, true);
                        img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("click"); Game.MemoryFlip(k); };
                        img.gameObject.AddComponent<Hover>();
                        imgs.Add(img);
                        _targets["mem" + i] = img.rectTransform;
                    }
                    _miniRefresh.Add(() =>
                    {
                        for (int i = 0; i < imgs.Count && i < Game.MemoryCards.Count; i++)
                        {
                            bool open = Game.MemoryOpen.Contains(i) || Game.MemoryDone.Contains(i);
                            _ui.SetSprite(imgs[i], open ? "mem-" + Game.MemoryCards[i] : "mem-back");
                            imgs[i].color = Game.MemoryDone.Contains(i) ? new Color(1, 1, 1, 0.5f) : Color.white;
                        }
                        Ui.SetText(left, Txt.Fill(U("memoryLeft"), "n", (Game.MemoryCards.Count - Game.MemoryDone.Count) / 2));
                    });
                    break;
                }
                case Mini.Counter:
                {
                    Title(U("counterTitle"));
                    _ui.Label("Hint", r, U("counterHint"), 8, 20, 200, 14, Ui.PhosDim);
                    var stacks = new List<Image>();
                    for (int i = 0; i < c.Stacks.Count; i++)
                    {
                        int k = i;
                        var img = _ui.Image2("S" + i, r, "stack", 8 + (i % 3) * 72, 38 + (i / 3) * 46);
                        img.raycastTarget = true;
                        img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("coin"); Game.CounterFeed(k); };
                        img.gameObject.AddComponent<Hover>();
                        stacks.Add(img);
                        _targets["stack" + i] = img.rectTransform;
                    }
                    _ui.Image2("Machine", r, "machine", 236, 24);
                    var sum = _ui.Label("Sum", r, "", 248, 32, 96, 14, Ui.Phos, TextAnchor.UpperRight, true);
                    var fake = _ui.Label("Fake", r, U("counterFake"), 216, 92, 144, 14, Ui.Red, TextAnchor.UpperCenter, true);
                    var fin = _ui.Button("Finish", r, "btn-green_b3", U("counterFinish"), 216, 112, 86, 20, Ui.Paper, () => Game.CounterFinish());
                    var refuse = _ui.Button("Refuse", r, "btn-red_b3", U("refuse"), 306, 112, 52, 20, Ui.Paper, () => Game.ToggleRefuse());
                    Ui.Place(fin.GetComponentInChildren<Text>().rectTransform, 1, 3, 84, 13);
                    Ui.Place(refuse.GetComponentInChildren<Text>().rectTransform, 1, 3, 50, 13);
                    _targets["counterFinish"] = (RectTransform)fin.transform;
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        for (int i = 0; i < stacks.Count; i++) Ui.Show(stacks[i], !cc.Stacks[i].Scanned);
                        Ui.SetText(sum, Txt.Money(Game.CounterSum));
                        Ui.Show(fake, cc.Ejected != null);
                        Ui.Show(fin, Game.CounterWaiting);
                        Ui.Show(refuse, Game.CounterWaiting);
                    });
                    break;
                }
                case Mini.Inventory:
                {
                    Title(U("safeTitle"));
                    _ui.Label("Hint", r, U("safeHint"), 0, 16, 360, 14, Ui.PhosDim, TextAnchor.UpperCenter);
                    var items = new List<(int item, Image img)>();
                    for (int i = 0; i < c.BoxItems.Count; i++)
                    {
                        int item = c.BoxItems[i];
                        var img = _ui.Image2("I" + i, r, "item" + item.ToString("00"), 6 + (i % 6) * 38, 34 + (i / 6) * 42);
                        img.raycastTarget = true;
                        img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("click"); Game.SafePick(item); };
                        img.gameObject.AddComponent<Hover>();
                        var tip = img.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = g.SafeItemName(item);
                        items.Add((item, img));
                        _targets["item" + item] = img.rectTransform;
                    }
                    _ui.Image("Tray", r, "panel_b3", 238, 30, 120, 104);
                    var list = _ui.Label("List", r, "", 243, 34, 112, 98, Ui.Phos);
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        foreach (var (item, img) in items) Ui.Show(img, !Game.SafeTray.Contains(item));
                        Ui.SetText(list, U("safeList") + "\n" + string.Join("\n", cc.Inventory.Select((it, k) => (k < Game.SafeTray.Count ? "✓ " : k == Game.SafeTray.Count ? "▸ " : "  ") + Game.SafeItemName(it))));
                    });
                    break;
                }
            }
        }

        // ================= Штамп, уведомления, лупа, подсветка =================
        private void RefreshFeedback(float dt)
        {
            var g = Game;
            if (g.StampSeq != _stampSeen)
            {
                _stampSeen = g.StampSeq;
                if (g.Stamp != Stamp.None || (g.Current != null && g.Current.Vip))
                {
                    _stampT = 1.4f;
                    _stampClient = g.Current?.Id;
                    bool ok = g.Stamp != Stamp.Refused;
                    bool vip = g.Current != null && g.Current.Vip && g.Stamp == Stamp.Done;
                    _ui.SetSprite(_stamp, vip ? "stamp-vip_b4" : ok ? "stamp-ok_b4" : "stamp-no_b4");
                    Ui.SetText(_stampText, vip ? U("stampVip") : ok ? (g.Stamp == Stamp.None ? "✓" : U("stampDone")) : U("stampRefused"));
                    _stampText.color = vip ? Ui.Gold : ok ? Ui.Green : Ui.RedDark;
                    _sfx.Play("stamp");
                }
            }
            _stampT -= dt;
            if (g.Current?.Id != _stampClient) _stampT = 0;
            Ui.Show(_stamp, _stampT > 0);

            if (g.ToastSeq != _toastSeen)
            {
                _toastSeen = g.ToastSeq;
                _toastT = 3f;
                Ui.SetText(_toastText, g.Toast);
                // Длинное уведомление растёт вверх, низ остаётся над столом
                float th = Mathf.Max(14, _toastText.preferredHeight);
                Ui.Place(_toast.rectTransform, 16, 336 - th - 4, 360, th + 4);
                Ui.Place(_toastText.rectTransform, 6, 2, 348, th);
                _ui.SetSprite(_toast, g.ToastBad ? "toast-bad_b3" : "toast_b3");
                _toastText.color = g.ToastBad ? Ui.Red : Ui.Paper;
                if (g.ToastBad) _sfx.Play("bad");
                else if (g.Toast.StartsWith("«Благодарность»")) _sfx.Play("coin");
            }
            _toastT -= dt;
            Ui.Show(_toast, _toastT > 0 && !string.IsNullOrEmpty(g.Toast));

            // Лупа следует за курсором
            bool refuse = g.Mode == Mode.Refuse;
            Ui.Show(_loupe, refuse);
            if (refuse && Mouse.current != null)
            {
                var p = ScreenToUi(Mouse.current.position.ReadValue());
                Ui.Move(_loupe, p.x + 6, p.y + 6);
                _loupe.transform.SetAsLastSibling();
            }

            // Подсветка урока
            var hl = g.Highlights;
            int n = 0;
            float blink = (Mathf.Sin(Time.time * 6) + 1) / 2;
            foreach (var id in hl)
            {
                var rt = Target(id);
                if (rt == null) continue;
                if (n >= _hl.Count) { var im = _ui.Image("HL", _hlRoot, "mark-hl_b2", 0, 0, 10, 10); _hl.Add(im); }
                var h = _hl[n++];
                var corners = new Vector3[4];
                rt.GetWorldCorners(corners);
                var tl = WorldToUi(corners[1]);
                var br = WorldToUi(corners[3]);
                Ui.Place(h.rectTransform, tl.x - 3, tl.y - 3, br.x - tl.x + 6, br.y - tl.y + 6);
                h.color = new Color(1, 1, 1, 0.5f + blink * 0.5f);
                Ui.Show(h, true);
            }
            for (int i = n; i < _hl.Count; i++) Ui.Show(_hl[i], false);
            _hlRoot.SetAsLastSibling();
            _tip.transform.SetAsLastSibling();
            _loupe.transform.SetAsLastSibling();
            _memoRoot.SetAsLastSibling();
        }

        /// <summary>Точка экрана → координаты 640×480 от левого верхнего угла.</summary>
        public Vector2 ScreenToUi(Vector2 screen)
        {
            var world = _cam.ScreenToWorldPoint(new Vector3(screen.x, screen.y, 10));
            return WorldToUi(world);
        }

        private Vector2 WorldToUi(Vector3 world)
        {
            var local = _screen.InverseTransformPoint(world);
            return new Vector2(local.x, -local.y);
        }

        public void ShowTip(string text, bool on)
        {
            if (!on) { Ui.Show(_tip, false); return; }
            Ui.SetText(_tip, text);
            if (Mouse.current != null)
            {
                var p = ScreenToUi(Mouse.current.position.ReadValue());
                float w = Mathf.Min(220, text.Length * 6 + 8);
                Ui.Place(_tip.rectTransform, Mathf.Min(p.x + 10, 636 - w), p.y + 14, w, 14);
            }
            Ui.Show(_tip, true);
        }
    }

    /// <summary>Подпись при наведении (имя клиента в очереди, предмет ячейки).</summary>
    public sealed class Tip : MonoBehaviour, UnityEngine.EventSystems.IPointerEnterHandler, UnityEngine.EventSystems.IPointerExitHandler
    {
        public GameRoot Root;
        public string Text;
        public void OnPointerEnter(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, true);
        public void OnPointerExit(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, false);
        private void OnDisable() { if (Root != null) Root.ShowTip(Text, false); }
    }
}
