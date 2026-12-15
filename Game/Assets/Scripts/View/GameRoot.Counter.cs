using System;
using System.Collections.Generic;
using System.Linq;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>
    /// Экран стойки 640×360 (раскладка — docs/art.md): окно с погодой и памятка слева сверху, ЭЛТ-терминал в центре,
    /// окошко с клиентом справа (облачко реплики сверху), внизу стол: лампа, документы, кнопка «Следующий клиент», лоток, банка, штамп.
    /// </summary>
    public sealed partial class GameRoot
    {
        private RectTransform _counterRoot;
        private Image _sky, _rain, _lampHead, _lampPool, _coffee, _ficus, _jar;
        private Text _jarText, _waiting, _memoText;

        // Окошко и клиент
        private RectTransform _hall;
        private Image _client, _patience;
        private string _clientShown;
        private bool _clientMoving;
        private Text _hallHint;
        private RectTransform _bubble;
        private Image _bubbleBg, _nameTag;
        private Text _bubbleText, _bubbleMore, _nameText;
        private Button _bNext;
        private readonly Typer _speech = new Typer();
        private readonly List<string> _speechPages = new List<string>();
        private int _speechSeen = -1, _speechPage, _nudgeSeen;
        private float _nudgeT;

        // Кнопки клиента, «благодарность», подсказка
        private Button _bAsk, _bAsk2, _bBribe;
        private RectTransform _bribeBox;
        private Image _hintBox;
        private Text _hintTitle, _hintText;
        private Button _bHint;

        // Терминал
        private Text _termHeader, _termRight, _termStatus, _termEmpty, _termOp;
        private readonly Dictionary<string, (Button b, Image icon)> _tabs = new Dictionary<string, (Button, Image)>();
        private RectTransform _fieldsRoot;
        private string _fieldsFor;
        private readonly List<(string f, Image box, Text val)> _fieldUi = new List<(string, Image, Text)>();
        private Button _bDo, _bRefuse, _bRefOk, _bRefBack;
        private RectTransform _miniRoot;
        private string _miniFor;
        private readonly List<Action> _miniRefresh = new List<Action>();
        private Text _tip;
        private float _toastT;
        private int _toastSeen;

        // Стол
        private RectTransform _desk;
        private Button _bCall;
        private Text _callText;
        private string _deskKey = "";
        private readonly List<(Doc d, string key, Image mark)> _docMarks = new List<(Doc, string, Image)>();
        private readonly List<(Bill b, Image img, Image dot, Image mark)> _billUi = new List<(Bill, Image, Image, Image)>();
        private readonly Dictionary<Bill, Vector2> _billPos = new Dictionary<Bill, Vector2>();
        private Image _stamp, _stampDoc;
        private int _stampSeen;
        private Image _loupe;
        private readonly List<Image> _hl = new List<Image>();
        private RectTransform _hlRoot, _floatRoot;
        private int _moneySeen = int.MinValue;

        // Памятка крупно
        private RectTransform _memoRoot;
        private Text _memoBig;
        private bool _memoOpen;

        private static readonly string[] DocId = { "passport", "form", "cash", "statement", "proxy", "cert", "wallet", "key", "contract" };

        // Раскладка (docs/art.md «Раскладка стойки»)
        private static readonly Rect Pool = new Rect(2, 248, 112, 104);
        private const float DocsX = 120, DocsY = 198, DocW = 128, DocH = 156, DocGap = 4;
        private const float TermX = 142, TermY = 18, TermW = 236;
        private static readonly Vector2 StampRest = new Vector2(600, 246);
        private const float BubX = 402, BubY = 12, BubW = 212, BubH = 54;
        private static readonly Vector2 ClientRest = new Vector2(80, 68); // внутри окошка (x от 400)

        private void BuildCounter()
        {
            _counterRoot = Ui.Rect("Counter", _screen, 0, 0, W, H);
            var r = _counterRoot;
            _sky = _ui.Image2("Sky", r, "sky-3", 8, 8);
            _rain = _ui.Image2("Rain", r, "rain-0", 8, 8);
            _ui.Image2("Bg", r, "counter-bg", 0, 0);
            _coffee = _ui.Image2("Coffee", r, "coffee", 14, 40);
            _ficus = _ui.Image2("Ficus", r, "ficus", 80, 32);
            _ui.Label("Plate", r, "ОКНО №3", 232, 179, 56, 12, Ui.Ink, TextAnchor.UpperCenter);

            // Памятка: жёлтый листок на пробковой доске
            var memo = _ui.Image("Memo", r, "note_b5", 12, 96, 102, 90, null, true);
            memo.gameObject.AddComponent<ClickRelay>().OnClick = OpenMemo;
            memo.gameObject.AddComponent<Hover>();
            _ui.Label("T", memo.transform, "ПАМЯТКА", 0, 5, 102, 12, Ui.Ink, TextAnchor.UpperCenter);
            _memoText = _ui.Label("Text", memo.transform, "", 5, 17, 94, 72, Ui.Ink);
            _memoText.lineSpacing = 0.95f;
            _targets["memo"] = (RectTransform)memo.transform;

            BuildHall(r);
            BuildTerminal(r);
            BuildDesk(r);

            _hlRoot = Ui.Rect("Highlights", r, 0, 0, W, H);
            _floatRoot = Ui.Rect("Floats", r, 0, 0, W, H);
            _tip = _ui.Label("Tip", r, "", 0, 0, 200, 12, Ui.Lamp);
            var outline = _tip.gameObject.AddComponent<Outline>();
            outline.effectColor = Ui.Ink; outline.effectDistance = new Vector2(1, -1);
            Ui.Show(_tip, false);
            _loupe = _ui.Image("Loupe", r, "loupe", 0, 0, 16, 16);
            Ui.Show(_loupe, false);

            // Памятка крупно — лист бумаги
            _memoRoot = Ui.Rect("MemoBig", r, 0, 0, W, H);
            _ui.Image("Dim", _memoRoot, "pixel", 0, 0, W, H, new Color(0.03f, 0.03f, 0.06f, 0.75f), true).gameObject.AddComponent<ClickRelay>().OnClick = CloseMemo;
            var big = _ui.Image("Paper", _memoRoot, "note_b5", 180, 30, 280, 300, null, true);
            _ui.Label("T", big.transform, U("memoTitle"), 0, 10, 280, 14, Ui.Ink, TextAnchor.UpperCenter, true);
            _ui.Image("L", big.transform, "pixel", 12, 27, 256, 1, Ui.Ink);
            _memoBig = _ui.Label("Text", big.transform, "", 14, 32, 252, 230, Ui.Ink);
            _ui.Button("Close", big.transform, "blue", U("memoClose"), 90, 270, 100, 20, Ui.Paper, CloseMemo);
            Ui.Show(_memoRoot, false);
        }

        private void BuildHall(Transform r)
        {
            // Клиент за стеклом: маска, чтобы при входе и уходе он «поднимался» из-за стойки
            _hall = Ui.Rect("Hall", r, 400, 0, 240, 188);
            _hall.gameObject.AddComponent<RectMask2D>();
            _client = _ui.Image("Client", _hall, null, ClientRest.x, ClientRest.y, 80, 96, null, true);
            _client.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickClient();
            _targets["client"] = _client.rectTransform;
            _ui.Image2("Front", r, "counter-front", 394, 164);
            _patience = _ui.Image("Patience", r, "pixel", 486, 178, 114, 4, Ui.Phos);
            _hallHint = _ui.Label("HallHint", r, "", 402, 92, 236, 30, Ui.Lamp, TextAnchor.UpperCenter);

            // Облачко реплики — сверху, вместо очереди. Имя — ярлычок над облачком.
            _bubble = Ui.Rect("Bubble", r, BubX, BubY, BubW, BubH + 10);
            _bubbleBg = _ui.Image("Bg", _bubble, "bubble_b4", 0, 0, BubW, BubH, null, true);
            _bubbleBg.gameObject.AddComponent<ClickRelay>().OnClick = BubbleClick;
            _ui.Image1("Tail", _bubble, "bubble-tail", 112, BubH - 2);
            _bubbleText = _ui.Label("Text", _bubble, "", 8, 7, BubW - 18, BubH - 10, Ui.Ink);
            _bubbleMore = _ui.Label("More", _bubble, "▾", BubW - 12, BubH - 14, 10, 12, Ui.RedDark);
            _nameTag = _ui.Image("NameTag", r, "tag_b3", BubX + 4, 2, 100, 15);
            _nameText = _ui.Label("Name", _nameTag.transform, "", 5, 1, 300, 12, Ui.Ink);
            _bNext = _ui.Button("Next", r, "amber", U("next"), 554, 70, 84, 20, Ui.Ink, () =>
            {
                if (!SpeechDone) { BubbleClick(); return; }
                Game.Next();
            });
            _targets["next"] = (RectTransform)_bNext.transform;

            _bAsk = _ui.Button("Ask", r, "blue", U("ask"), 554, 94, 84, 20, Ui.Paper, () => Game.Ask());
            _bAsk2 = _ui.Button("Ask2", r, "blue", U("ask2"), 554, 116, 84, 20, Ui.Paper, () => Game.Ask());
            _bBribe = _ui.Button("Bribe", r, "amber", U("bribe"), 554, 138, 84, 20, Ui.Ink, () => Game.BribeOpen());
            _targets["ask"] = (RectTransform)_bAsk.transform; _targets["ask2"] = (RectTransform)_bAsk2.transform; _targets["bribe"] = (RectTransform)_bBribe.transform;

            _bribeBox = Ui.Rect("BribeBox", r, BubX, 4, BubW, 62);
            _ui.Image("Bg", _bribeBox, "dlg_b4", 0, 0, BubW, 62, null, true);
            _ui.Label("T", _bribeBox, U("bribeTitle"), 0, 5, BubW, 12, Ui.Gold, TextAnchor.UpperCenter);
            var tiers = Content.G["ui"]["bribeTiers"].Strings();
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                var b = _ui.Button("Tier" + i, _bribeBox, "amber", tiers[i], 7 + i * 67, 19, 64, 20, Ui.Ink, () => Game.BribeTier(k));
                _targets["tier" + i] = (RectTransform)b.transform;
            }
            _ui.Button("Cancel", _bribeBox, "blue", G(U("bribeCancel")), 56, 40, 100, 18, Ui.Paper, () => Game.BribeCancel());

            // Подсказка — жёлтый стикер слева от клиента
            _hintBox = _ui.Image("Hint", r, "note_b5", 400, 70, 84, 94);
            _hintTitle = _ui.Label("T", _hintBox.transform, "", 5, 3, 50, 12, Ui.RedDark);
            _hintText = _ui.Label("Text", _hintBox.transform, "", 5, 16, 75, 76, Ui.Ink);
            _bHint = _ui.Button("HintNext", _hintBox.transform, "paper", "✓", 58, 2, 22, 16, Ui.Ink, () => Game.NextHint());
        }

        private void BuildTerminal(Transform r)
        {
            _termHeader = _ui.Label("Header", r, "", TermX, TermY + 1, 118, 12, Ui.Phos);
            _termRight = _ui.Label("Right", r, "", TermX + 120, TermY + 1, TermW - 120, 12, Ui.Gold, TextAnchor.UpperRight);
            _ui.Image("Line", r, "pixel", TermX, TermY + 13, TermW, 1, Ui.PhosDim);
            var order = Content.ServiceOrder;
            for (int i = 0; i < order.Count; i++)
            {
                string s = order[i];
                var img = _ui.Image("Tab-" + s, r, "tab-off_b2", TermX + i * 20, TermY + 16, 18, 14, null, true);
                var b = img.gameObject.AddComponent<Button>();
                b.transition = Selectable.Transition.None;
                b.targetGraphic = img;
                b.onClick.AddListener(() => { _sfx.Play("click"); Game.SelectOp(s); });
                img.gameObject.AddComponent<Hover>();
                var tip = img.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = Content.Svc(s);
                var icon = _ui.Image("Icon", img.transform, "ico-" + s + "-off", 3, 2, 12, 10);
                _tabs[s] = (b, icon);
                _targets["op:" + s] = img.rectTransform;
            }
            _termOp = _ui.Label("Op", r, "", TermX + order.Count * 20 + 4, TermY + 17, TermW - order.Count * 20 - 4, 12, Ui.Lamp);
            _fieldsRoot = Ui.Rect("Fields", r, TermX, TermY + 34, TermW, 70);
            _termStatus = _ui.Label("Status", r, "", TermX, TermY + 102, TermW, 24, Ui.Red);
            _bDo = _ui.Button("Do", r, "green", U("do"), TermX, TermY + 128, 114, 22, Ui.Paper, () => Game.Execute());
            _bRefuse = _ui.Button("Refuse", r, "red", U("refuse"), TermX + 122, TermY + 128, 114, 22, Ui.Paper, () => Game.ToggleRefuse());
            _bRefOk = _ui.Button("RefuseOk", r, "red", U("refuseOk"), TermX, TermY + 128, 114, 22, Ui.Paper, () => Game.ConfirmRefuse());
            _bRefBack = _ui.Button("RefuseBack", r, "blue", U("refuseBack"), TermX + 122, TermY + 128, 114, 22, Ui.Paper, () => Game.BackFromRefuse());
            _targets["do"] = (RectTransform)_bDo.transform; _targets["refuse"] = (RectTransform)_bRefuse.transform;
            _targets["refuseOk"] = (RectTransform)_bRefOk.transform; _targets["refuseBack"] = (RectTransform)_bRefBack.transform;
            _termEmpty = _ui.Label("Empty", r, "", TermX, TermY + 50, TermW, 60, Ui.PhosDim, TextAnchor.UpperCenter, true);
            _miniRoot = Ui.Rect("Mini", r, TermX - 2, TermY + 15, TermW + 4, 137);
        }

        private void BuildDesk(Transform r)
        {
            _lampPool = _ui.Image2("LampPool", r, "lamp-pool-0", Pool.x, Pool.y);
            _lampHead = _ui.Image2("LampHead", r, "lamp-head-0", 6, 206);
            _bCall = _ui.Button("Call", r, "red", "", 518, 198, 120, 26, Ui.Phos, () => Game.NextClient());
            _callText = _bCall.GetComponent<PressFx>().Label;
            _bCall.GetComponent<PressFx>().Custom = "call-";
            Ui.Place(_callText.rectTransform, 21, 7, 96, 12);
            Ui.SetText(_callText, U("nextClient"));
            _targets["call"] = (RectTransform)_bCall.transform;
            _waiting = _ui.Label("Waiting", r, "", 520, 227, 60, 12, Ui.Fog);
            _jarText = _ui.Label("JarText", r, "", 566, 227, 72, 12, Ui.Lamp, TextAnchor.UpperRight);
            _jar = _ui.Image2("Jar", r, "jar-0", 524, 240);
            _desk = Ui.Rect("Desk", r, 0, 0, W, H);
            _stamp = _ui.Image1("Stamp", r, "stamp", StampRest.x, StampRest.y);
        }

        private void OpenMemo() { _memoOpen = true; Ui.Show(_memoRoot, true); }
        private void CloseMemo() { _memoOpen = false; Ui.Show(_memoRoot, false); }

        /// <summary>Памятка на доске: коротко, по строке на правило; цветной ярлык — что это за правило.</summary>
        private string MemoCompact(Game g)
        {
            var r = g.Rules;
            if (r == null) return "";
            string Tag(string t, Color c) => "<color=#" + Ui.Hex(c) + ">" + t + "</color> ";
            var l = new List<string>();
            if (g.Day <= 5) l.Add(U("memoCheckShort"));
            if (r.ShowRates) l.Add(Tag("КУРС", Ui.Green) + $"${r.Rates["USD"]} €{r.Rates["EUR"]} £{r.Rates["GBP"]}");
            if (r.ShowTransfer)
            {
                l.Add(Tag("СТОП", Ui.RedDark) + string.Join(", ", r.Stop.Select(id => Content.Country(id).Name)));
                l.Add(Tag("ЛИМИТ", Ui.Blue) + Txt.Money(r.Limit));
            }
            if (r.BannedColor != null) l.Add(Tag("НЕТ", Ui.RedDark) + "карт: " + r.BannedColor);
            if (r.ShowDeposit) l.Add(Tag("ВКЛАД", Ui.Blue) + Txt.Fill(U("memoDepositShort"), "sum", Txt.Money(r.CertSum)));
            if (r.ShowCrypto) l.Add(Tag("КРИПТО", Ui.RedDark) + Txt.Fill(U("memoCryptoShort"), "n", r.Blacklist.Count));
            // Не влезает — последняя строка «клик — вся памятка»
            const float w = 94, h = 70;
            string text = string.Join("\n", l);
            if (_ui.Measure(text, w) <= h) return text;
            while (l.Count > 1 && _ui.Measure(string.Join("\n", l) + "\n" + U("memoClick"), w) > h) l.RemoveAt(l.Count - 1);
            return string.Join("\n", l) + "\n" + U("memoClick");
        }

        // ================= Обновление =================
        private string _memoKey;

        private void RefreshCounter(float dt)
        {
            var g = Game;
            var c = g.Current;
            var S = g.S;

            _ui.SetSprite(_sky, "sky-" + g.Weather);
            Ui.Show(_rain, g.Weather >= 3);
            if (g.Weather >= 3) _ui.SetSprite(_rain, (g.Weather == 4 ? "rainh-" : "rain-") + ((int)(Time.time * 8) % 3));
            Ui.Show(_coffee, S.Coffee);
            Ui.Show(_ficus, S.Ficus);
            bool uv = c != null && (c.Bills.Count > 0 || c.Ejected != null) && !c.Vip;
            _ui.SetSprite(_lampHead, uv ? "lamp-head-1" : "lamp-head-0");
            _ui.SetSprite(_lampPool, uv ? "lamp-pool-1" : "lamp-pool-0");
            // Лампа чуть мерцает
            _lampPool.color = new Color(1, 1, 1, 0.85f + 0.15f * ((int)(Time.time * 6) % 3 == 0 ? 0 : 1));

            if (g.W1)
            {
                Ui.SetText(_jarText, Txt.Fill(U("wallet"), "n", Txt.Money(S.Money)));
                _ui.SetSprite(_jar, "wallet");
                _jar.rectTransform.sizeDelta = new Vector2(36, 28);
                Ui.Move(_jar, 524, 256);
            }
            else
            {
                int price = Content.N["baliPrice"].Int;
                _ui.SetSprite(_jar, "jar-" + Mathf.Clamp(S.Money * 4 / Mathf.Max(1, price), 0, 3));
                _jar.rectTransform.sizeDelta = new Vector2(36, 48);
                Ui.Move(_jar, 524, 240);
                Ui.SetText(_jarText, Txt.Money(S.Money));
            }
            if (_moneySeen != int.MinValue && S.Money > _moneySeen) FloatText("+" + Txt.Money(S.Money - _moneySeen), 560, 236, Ui.Lamp);
            _moneySeen = S.Money;

            string memoKey = g.Day + ":" + g.Half;
            if (memoKey != _memoKey) { _memoKey = memoKey; Ui.SetText(_memoText, MemoCompact(g)); }
            if (_memoOpen) Ui.SetText(_memoBig, string.Join("\n\n", g.MemoLines.Select(l => (l.tag != "" ? "<b>" + l.tag + "</b>: " : "") + l.text)));

            RefreshClient(dt);
            RefreshTerminal(dt);
            RefreshDesk(dt);
            RefreshFeedback(dt);
        }

        private void FloatText(string text, float x, float y, Color color)
        {
            var t = _ui.Label("Float", _floatRoot, text, x - 40, y, 80, 12, color, TextAnchor.UpperCenter);
            var sh = t.gameObject.AddComponent<Shadow>();
            sh.effectColor = Ui.Ink; sh.effectDistance = new Vector2(1, -1);
            _tw.Move(t, new Vector2(x - 40, y), new Vector2(x - 40, y - 22), 1.1f, 0, () => Destroy(t.gameObject));
        }

        private static void SetBar(Image bar, double p, float w)
        {
            float v = Mathf.Clamp01((float)p / 100f);
            bar.rectTransform.sizeDelta = new Vector2(Mathf.Max(1, Mathf.Round(w * v)), bar.rectTransform.sizeDelta.y);
            bar.color = v > 0.5f ? Ui.Phos : v > 0.25f ? Ui.Gold : Ui.Red;
        }

        private bool SpeechDone => _speech.Done && _speechPage >= _speechPages.Count - 1;

        private void BubbleClick()
        {
            if (!_speech.Done) { _speech.Finish(); return; }
            if (_speechPage < _speechPages.Count - 1) { _speechPage++; _speech.Set(_speechPages[_speechPage]); }
        }

        /// <summary>Делит реплику на страницы, которые целиком влезают в облачко.</summary>
        private void Paginate(string text)
        {
            _speechPages.Clear();
            _speechPage = 0;
            float w = BubW - 18, h = BubH - 10;
            var words = (text ?? "").Split(' ');
            string page = "";
            foreach (var word in words)
            {
                string probe = page.Length == 0 ? word : page + " " + word;
                if (page.Length > 0 && _ui.Measure(probe, w) > h) { _speechPages.Add(page); page = word; }
                else page = probe;
            }
            _speechPages.Add(page);
            _speech.Set(_speechPages[0]);
            _speech.Shown = 0;
        }

        private void RefreshClient(float dt)
        {
            var g = Game;
            var c = g.Current;

            // Вход и уход: лицо уезжает вниз за стойку, новое поднимается
            string id = c?.Id;
            if (id != _clientShown && !_clientMoving)
            {
                var down = new Vector2(ClientRest.x, 190);
                if (_clientShown != null)
                {
                    _clientMoving = true;
                    _tw.Move(_client, Ui.Pos(_client), down, 0.25f, 0, () => { _clientMoving = false; _clientShown = null; });
                }
                else if (c != null)
                {
                    _clientShown = id;
                    _ui.SetSprite(_client, c.Face);
                    _tw.Move(_client, down, ClientRest, 0.35f);
                    _sfx.Play("click");
                }
            }
            Ui.Show(_client, _clientShown != null || _clientMoving);
            if (c != null && _clientShown == c.Id) _ui.SetSprite(_client, FaceFrame(c.Face, !_speech.Done, c.Id.GetHashCode() % 7));
            // Лёгкое «дыхание»
            if (c != null && !_tw.Busy(_client)) Ui.Move(_client, ClientRest.x, ClientRest.y + ((int)(Time.time * 1.5f) % 2));

            bool bar = c != null && g.PatienceOn && !g.Busy && !c.Grey;
            Ui.Show(_patience, bar);
            if (bar) SetBar(_patience, c.Patience, 114);

            Ui.SetText(_hallHint, c == null && !g.Busy && g.Waiting > 0 ? U("invite") + " ▾" : "");

            // Облачко
            if (g.SpeechSeq != _speechSeen) { _speechSeen = g.SpeechSeq; Paginate(g.Speech); }
            bool hasSpeech = !string.IsNullOrEmpty(g.Speech) && c != null;
            Ui.Show(_bubble, hasSpeech && g.Mode != Mode.Bribe);
            Ui.Show(_nameTag, hasSpeech && g.Mode != Mode.Bribe && !c.Grey);
            if (c != null)
            {
                string name = c.Name + (c.Vip ? " · VIP" : "");
                if (_nameText.text != name) { Ui.SetText(_nameText, name); Ui.Place(_nameTag.rectTransform, BubX + 4, 2, _ui.Width(name) + 10, 15); }
            }
            Ui.SetText(_bubbleText, _speech.Step(dt, () => _sfx.Play("type")));
            bool morePages = _speechPage < _speechPages.Count - 1;
            Ui.Show(_bubbleMore, _speech.Done && morePages);
            Ui.Move(_bubbleMore, BubW - 12, BubH - 14 + ((int)(Time.time * 3) % 2));
            Ui.Show(_bNext, g.CanNext && hasSpeech);
            if (g.NudgeSeq != _nudgeSeen) { _nudgeSeen = g.NudgeSeq; _nudgeT = 0.3f; _sfx.Play("bad"); }
            _nudgeT -= dt;
            _bubble.anchoredPosition = new Vector2(BubX + (_nudgeT > 0 ? (Mathf.Floor(_nudgeT * 30) % 2 == 0 ? 2 : -2) : 0), -BubY);

            bool normal = c != null && !g.Busy && g.Mode == Mode.Normal;
            Ui.Show(_bAsk, g.AskOn && c != null && !g.Busy);
            Ui.Show(_bAsk2, g.AskOn && c != null && !g.Busy);
            Ui.Show(_bBribe, g.BribeOn && c != null && !g.Busy);
            if (c != null)
            {
                _ui.SetButton(_bAsk, normal && c.Asked == 0);
                _ui.SetButton(_bAsk2, normal && c.Asked == 1);
                _ui.SetButton(_bBribe, normal && c.Deal == 0);
            }
            Ui.Show(_bribeBox, g.Mode == Mode.Bribe);

            string hint = g.Hint;
            bool showHint = hint != null && c != null && !g.Busy;
            Ui.Show(_hintBox, showHint);
            if (showHint)
            {
                Ui.SetText(_hintTitle, Txt.Fill(U("hintTitle"), "i", g.HintIndex + 1, "n", g.Hints.Count));
                Ui.SetText(_hintText, hint);
            }
        }

        private void RefreshTerminal(float dt)
        {
            var g = Game;
            var c = g.Current;
            Ui.SetText(_termHeader, Content.Weekday(g.Day).ToUpperInvariant() + " " + g.Today.ToString("dd.MM") + " · ДЕНЬ " + g.Day);
            var q = g.Quota;
            string right = c != null && c.Vip ? Txt.Fill(U("vipOp"), "i", c.OpIndex + 1, "n", c.Ops.Count) : q.need > 0 ? Txt.Fill(U("quota"), "n", g.DoneToday, "m", q.need) : "";
            Ui.SetText(_termRight, right);

            bool mini = g.Mode == Mode.Mini;
            bool refuse = g.Mode == Mode.Refuse;
            bool has = c != null && !c.Grey;
            var unlocked = g.Unlocked;
            foreach (var kv in _tabs)
            {
                bool vis = has && !mini && unlocked.Contains(kv.Key);
                Ui.Show(kv.Value.b, vis);
                if (!vis) continue;
                bool on = g.Op == kv.Key;
                _ui.SetSprite((Image)kv.Value.b.targetGraphic, on ? "tab-on_b2" : "tab-off_b2");
                _ui.SetSprite(kv.Value.icon, "ico-" + kv.Key + (on ? "-on" : "-off"));
                kv.Value.icon.color = refuse && !on ? new Color(1, 1, 1, 0.4f) : Color.white;
            }
            Ui.Show(_termOp, has && !mini);
            Ui.SetText(_termOp, g.Op != null ? Content.Svc(g.Op) : "");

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
                        _ui.Label("L" + i, _fieldsRoot, Content.FieldLabel(f), 0, i * 17 + 2, 62, 12, Ui.PhosDim);
                        var box = _ui.Image("F" + i, _fieldsRoot, "field_b2", 64, i * 17, TermW - 64, 15, null, true);
                        box.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClearInput(f);
                        var val = _ui.Label("V", box.transform, "", 4, 1, TermW - 72, 12, Ui.Phos);
                        val.horizontalOverflow = HorizontalWrapMode.Overflow;
                        _fieldUi.Add((f, box, val));
                        _targets["field:" + f] = box.rectTransform;
                    }
                }
            }
            bool caret = (int)(Time.time * 2) % 2 == 0;
            foreach (var (f, box, val) in _fieldUi)
            {
                g.Inputs.TryGetValue(f, out var v);
                bool need = g.NeedField == f;
                Ui.SetText(val, (v ?? "") + (need && caret ? "_" : ""));
                _ui.SetSprite(box, need ? "field-need_b2" : "field_b2");
            }
            Ui.Show(_fieldsRoot, has && !mini);

            // Строка состояния: сначала свежее сообщение (3 с), потом — что делать сейчас
            if (g.ToastSeq != _toastSeen)
            {
                _toastSeen = g.ToastSeq;
                _toastT = 3f;
                if (g.ToastBad) _sfx.Play("bad");
                else if (g.Toast.StartsWith("«Благодарность»")) _sfx.Play("coin");
            }
            _toastT -= dt;
            string status = "";
            Color sc = Ui.Red;
            if (_toastT > 0 && !string.IsNullOrEmpty(g.Toast)) { status = "▶ " + g.Toast; sc = g.ToastBad ? Ui.Red : Ui.Lamp; }
            else if (has && refuse) { status = g.Refusal != null ? Txt.Fill(U("reason"), "reason", g.Refusal.Label) : U("refuseHint"); sc = g.Refusal != null ? Ui.Red : Ui.Lamp; }
            else if (has && c.Deal > 0) { status = Txt.Fill(U("deal"), "n", c.Deal); sc = Ui.Gold; }
            else if (has && !c.Vip && c.Bills.Count > 0 && g.BillsChecked < c.Bills.Count) { status = Txt.Fill(U("uvChecked"), "n", g.BillsChecked, "m", c.Bills.Count) + "\n" + U("dragBill"); sc = Ui.Lamp; }
            else if (has && g.Op == null) { status = "Выберите операцию на вкладке."; sc = Ui.PhosDim; }
            else if (has && g.NeedField != null) status = Content.Msg("fillAll");
            else if (has && g.Op != null) { status = "Кликайте значения в документах — они перенесутся сюда."; sc = Ui.PhosDim; }
            Ui.SetText(_termStatus, status);
            _termStatus.color = sc;
            Ui.Show(_termStatus, !mini && status != "");

            bool busy = g.Busy;
            Ui.Show(_bDo, has && !refuse && !mini && !busy);
            Ui.Show(_bRefuse, has && !refuse && !mini && !busy);
            Ui.Show(_bRefOk, has && refuse && !busy);
            Ui.Show(_bRefBack, has && refuse && !busy);
            if (has && refuse) _ui.SetButton(_bRefOk, g.Refusal != null);
            if (has && !refuse && !mini) { _ui.SetButton(_bDo, g.Mode == Mode.Normal); _ui.SetButton(_bRefuse, g.Mode == Mode.Normal); }

            Ui.Show(_termEmpty, c == null);
            Ui.SetText(_termEmpty, c == null ? U("free") : "");

            string mf = mini ? g.Mini + ":" + c?.Id : null;
            if (mf != _miniFor) { _miniFor = mf; BuildMini(); }
            Ui.Show(_miniRoot, mini);
            if (mini) foreach (var a in _miniRefresh) a();
        }

        // ================= Документы и купюры =================
        private void RefreshDesk(float dt)
        {
            var g = Game;
            var c = g.Current;
            // Кнопка вызова: горит, когда можно позвать следующего
            bool can = g.CanCallNext;
            _ui.SetButton(_bCall, can);
            _callText.color = can ? ((int)(Time.time * 2) % 2 == 0 ? Ui.Phos : Ui.Lamp) : Ui.PhosDim;
            Ui.SetText(_waiting, Txt.Fill(U("waiting"), "n", g.Waiting));

            string key = c == null || c.Grey ? "" : c.Id + ":" + c.OpIndex + ":" + c.Docs.Count + ":" + c.Bills.Count + ":" + (c.Ejected != null) + ":" + g.S.Scanner;
            if (key != _deskKey)
            {
                bool sameClient = _deskKey.Split(':')[0] == key.Split(':')[0];
                _deskKey = key;
                Ui.Clear(_desk);
                _docMarks.Clear(); _billUi.Clear();
                _stampDoc = null;
                if (!sameClient) _billPos.Clear();
                foreach (var d in DocId) _targets.Remove("doc:" + d);
                _targets.Remove("bills");
                if (c != null && !c.Grey) BuildDeskFor(c, !sameClient);
            }
            foreach (var (d, k, mark) in _docMarks)
            {
                var m = d.MarkOf(k);
                Ui.Show(mark, m != Mark.None);
                if (m != Mark.None) _ui.SetSprite(mark, m == Mark.Ok ? "mark-ok_b2" : m == Mark.Bad ? "mark-bad_b2" : "mark-pick_b2");
            }
            bool blink = (int)(Time.time * 4) % 2 == 0;
            foreach (var (b, img, dot, mark) in _billUi)
            {
                Ui.Show(dot, b.Scanned && (!b.Fake || blink));
                if (b.Scanned) _ui.SetSprite(dot, b.Fake ? "uv-bad" : "uv-ok");
                Ui.Show(mark, b.Mark != Mark.None);
                if (b.Mark != Mark.None) _ui.SetSprite(mark, b.Mark == Mark.Ok ? "mark-ok_b2" : "mark-bad_b2");
            }
        }

        private static string DocSprite(DocKind k)
        {
            switch (k)
            {
                case DocKind.Passport: return "doc-passport";
                case DocKind.Form: case DocKind.Statement: case DocKind.Cash: return "doc-blank";
                case DocKind.Wallet: case DocKind.Key: return "doc-receipt";
                default: return "doc-paper";
            }
        }

        private void BuildDeskFor(Client c, bool animate)
        {
            for (int i = 0; i < c.Docs.Count && i < 3; i++)
            {
                var d = c.Docs[i];
                float x = DocsX + i * (DocW + DocGap);
                var paper = BuildDoc(d, x);
                if (_stampDoc == null && (d.Kind == DocKind.Form || d.Kind == DocKind.Statement)) _stampDoc = paper;
                if (animate) _tw.Move(paper, new Vector2(x, H + 4), new Vector2(x, DocsY), 0.3f, 0.08f * i);
            }
            if (_stampDoc == null && _desk.childCount > 0) _stampDoc = _desk.GetChild(_desk.childCount - 1).GetComponent<Image>();

            var bills = c.Vip ? new List<Bill>() : c.Bills.ToList();
            if (c.Ejected != null) bills.Add(c.Ejected);
            var tray = Ui.Rect("Tray", _desk, 516, 292, 80, 64);
            _targets["bills"] = tray;
            for (int i = 0; i < bills.Count; i++)
            {
                var b = bills[i];
                var slot = new Vector2(520 + (i % 3) * 6, 296 + i * 6);
                var img = _ui.Image2("Bill" + i, _desk, b.Currency != null ? "bill-" + b.Currency : "note-1000", slot.x, slot.y);
                img.raycastTarget = true;
                img.gameObject.AddComponent<Hover>();
                var drag = img.gameObject.AddComponent<Drag>();
                drag.Root = this;
                drag.CanDrag = () => Game.Mode == Mode.Normal && !Game.Busy;
                var bb = b;
                drag.OnDrop = p =>
                {
                    var pos = Ui.Pos(img);
                    var center = pos + img.rectTransform.sizeDelta / 2;
                    if (Pool.Contains(center))
                    {
                        _billPos[bb] = pos;
                        if (!bb.Scanned) _sfx.Play("uv");
                        Game.ClickBill(bb);
                    }
                    else _tw.Move(img, pos, _billPos.TryGetValue(bb, out var back) ? back : slot, 0.2f);
                };
                img.gameObject.AddComponent<ClickRelay>().OnClick = () =>
                {
                    if (Game.Mode == Mode.Refuse) Game.ClickBill(bb);
                    else if (!bb.Scanned) { ShowTip(U("dragBill"), true); _tipT = 1.5f; }
                };
                var dot = _ui.Image("Dot", img.transform, "uv-ok", 42, 9, 9, 9);
                var mark = _ui.Image("Mark", img.transform, "mark-ok_b2", -2, -2, 60, 32);
                _billUi.Add((b, img, dot, mark));
                if (_billPos.TryGetValue(b, out var kept)) Ui.Move(img, kept.x, kept.y);
                else if (animate) _tw.Move(img, new Vector2(W + 10, slot.y), slot, 0.3f, 0.3f + 0.06f * i);
            }
        }

        private float _tipT = -1;

        private string Id(Doc d) => DocId[(int)d.Kind];

        /// <summary>Документ на столе: картинка бланка 128×156 и кликабельные строки поверх.</summary>
        private Image BuildDoc(Doc d, float x)
        {
            string id = Id(d);
            var paper = _ui.Image("Doc-" + id, _desk, DocSprite(d.Kind), x, DocsY, DocW, DocH, null, true);
            _targets["doc:" + id] = paper.rectTransform;
            var t = paper.transform;
            if (d.Kind == DocKind.Passport)
            {
                _ui.Label("Title", t, d.Title, 20, 4, 100, 12, Ui.Gold);
                Field(d, "photo", t, 81, 19, 44, 54, p => _ui.Image("Face", p, d.Face, 2, 3, 40, 48));
                float nh = Mathf.Max(24, _ui.Measure(d["name"], 76) + 2);
                Field(d, "name", t, 2, 19, 78, 12 + nh, p =>
                {
                    _ui.Label("L", p, "ФИО", 2, 0, 76, 12, Ui.PaperDim);
                    _ui.Label("V", p, d["name"], 2, 11, 76, nh, Ui.Ink);
                });
                float y = 76;
                foreach (var k in new[] { "number", "birth", "expires" })
                {
                    var f = d.F(k);
                    Field(d, k, t, 3, y, DocW - 6, 13, p =>
                    {
                        _ui.Label("L", p, f.Label, 2, 0, 48, 12, Ui.PaperDim);
                        _ui.Label("V", p, f.Value, 50, 0, DocW - 58, 12, Ui.Ink);
                    });
                    y += 13;
                }
                Field(d, "sig", t, 3, y + 1, DocW - 6, 16, p =>
                {
                    _ui.Label("L", p, "Подпись", 2, 2, 48, 12, Ui.PaperDim);
                    _ui.Image1("Sig", p, "sig" + d.Sig.ToString("00"), 52, 2);
                });
                AddScan(d, t);
                return paper;
            }
            bool blank = DocSprite(d.Kind) == "doc-blank";
            float yy;
            if (blank)
            {
                _ui.Label("Bank", t, "ЧЕСТНОБАНК", 22, 5, 100, 12, Ui.Lamp);
                _ui.Label("Title", t, d.Title, 6, 25, DocW - 12, 12, Ui.Ink);
                yy = 36;
            }
            else
            {
                float ty = DocSprite(d.Kind) == "doc-receipt" ? 17 : 10;
                _ui.Label("Title", t, d.Title, 6, ty, DocW - 12, 12, Ui.Ink);
                yy = ty + 12;
            }
            if (d.Subtitle != null) { _ui.Label("Sub", t, d.Subtitle, 6, yy, DocW - 12, 12, Ui.PaperDim); yy += 12; }
            yy += 1;
            foreach (var f in d.Fields)
            {
                var ff = f;
                if (f.Key == "sig")
                {
                    float sy = blank ? DocH - 28 : yy;
                    Field(d, "sig", t, 4, sy, 76, 26, p =>
                    {
                        _ui.Image1("Sig", p, "sig" + d.Sig.ToString("00"), 6, 1);
                        _ui.Label("L", p, "подпись", 2, 15, 70, 10, Ui.Mist);
                    });
                    if (!blank) yy += 24;
                    continue;
                }
                float vh = Mathf.Max(11, _ui.Measure(f.Value, DocW - 16));
                float h = 9 + vh + 2;
                Field(d, f.Key, t, 4, yy, DocW - 8, h, p =>
                {
                    _ui.Label("L", p, ff.Label, 2, -2, DocW - 12, 11, Ui.PaperDim);
                    _ui.Image("Box", p, "box_b2", 0, 9, DocW - 8, vh + 2);
                    _ui.Label("V", p, ff.Value, 4, 9, DocW - 14, vh, Ui.Ink);
                });
                yy += h;
            }
            AddScan(d, t);
            return paper;
        }

        private void AddScan(Doc d, Transform t)
        {
            if (!Game.S.Scanner || !d.Fields.Any(f => Game.TerminalFieldOf(d, f.Key) != null)) return;
            var sb = _ui.Button("Scan", t, "blue", U("scan"), DocW - 36, 2, 33, 16, Ui.Paper, () => { _sfx.Play("uv"); Game.ScanDoc(d); });
            var tip = sb.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = U("scanHint");
        }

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

        // ================= Штамп, лупа, подсветка =================
        private void RefreshFeedback(float dt)
        {
            var g = Game;
            if (g.StampSeq != _stampSeen)
            {
                _stampSeen = g.StampSeq;
                if (g.Current != null && !g.Current.Grey && _stampDoc != null && ((g.Stamp != Stamp.None && g.Busy) || g.Current.Vip)) StampHit(g);
            }

            // Подсказка «тащите купюру» гаснет сама
            if (_tipT > 0) { _tipT -= dt; if (_tipT <= 0) { ShowTip("", false); _tipT = -1; } }

            bool refuse = g.Mode == Mode.Refuse;
            Ui.Show(_loupe, refuse);
            if (refuse && Mouse.current != null)
            {
                var p = ScreenToUi(Mouse.current.position.ReadValue());
                Ui.Move(_loupe, p.x + 6, p.y + 6);
            }

            // Подсветка урока
            var hl = g.Highlights;
            int n = 0;
            float blink = (Mathf.Sin(Time.time * 6) + 1) / 2;
            foreach (var id in hl)
            {
                var rt = Target(id == "next" && Target("next") == null ? "call" : id);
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
            _floatRoot.SetAsLastSibling();
            _stamp.transform.SetAsLastSibling();
            _tip.transform.SetAsLastSibling();
            _loupe.transform.SetAsLastSibling();
            _memoRoot.SetAsLastSibling();
        }

        /// <summary>Штамп: летит к бланку, удар с тряской экрана, на бланке остаётся оттиск; штамп возвращается.</summary>
        private void StampHit(Game g)
        {
            bool ok = g.Stamp != Stamp.Refused;
            bool vip = g.Current != null && g.Current.Vip && g.Stamp == Stamp.Done;
            string kind = vip ? "vip" : ok ? "ok" : "no";
            string text = vip ? U("stampVip") : ok ? (g.Stamp == Stamp.None ? "✓" : U("stampDone")) : U("stampRefused");
            Color col = vip ? Ui.Gold : ok ? Ui.Green : Ui.RedDark;
            var doc = _stampDoc;
            Vector2 at = doc != null ? Ui.Pos(doc) + new Vector2(54, 126) : new Vector2(250, 280);
            if (doc != null && _tw.Busy(doc)) at = new Vector2(at.x, DocsY + 126);
            var target = new Vector2(at.x + 22, at.y - 22);
            _tw.Move(_stamp, StampRest, target, 0.14f, 0, () =>
            {
                _sfx.Play("stamp");
                Shake(0.14f);
                var parent = doc != null ? doc.transform : (Transform)_desk;
                var local = doc != null ? new Vector2(54, 126) : at;
                var imp = _ui.Image1("Imprint", parent, "imprint-" + kind, local.x, local.y);
                imp.transform.localRotation = Quaternion.identity;
                _ui.Label("T", imp.transform, text, 0, 5, 68, 12, col, TextAnchor.UpperCenter);
                _tw.Move(_stamp, target, StampRest, 0.25f, 0.12f);
            });
        }

        /// <summary>Точка экрана → координаты 640×360 от левого верхнего угла.</summary>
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
            if (!on || string.IsNullOrEmpty(text)) { Ui.Show(_tip, false); return; }
            Ui.SetText(_tip, text);
            if (Mouse.current != null)
            {
                var p = ScreenToUi(Mouse.current.position.ReadValue());
                float w = _ui.Width(text) + 2;
                Ui.Place(_tip.rectTransform, Mathf.Clamp(p.x + 10, 2, W - 2 - w), Mathf.Min(p.y + 14, H - 14), w, 12);
            }
            Ui.Show(_tip, true);
        }
    }

    /// <summary>Подпись при наведении (вкладка услуги, предмет ячейки, кнопка скана).</summary>
    public sealed class Tip : MonoBehaviour, UnityEngine.EventSystems.IPointerEnterHandler, UnityEngine.EventSystems.IPointerExitHandler
    {
        public GameRoot Root;
        public string Text;
        public void OnPointerEnter(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, true);
        public void OnPointerExit(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, false);
        private void OnDisable() { if (Root != null) Root.ShowTip(Text, false); }
    }
}
