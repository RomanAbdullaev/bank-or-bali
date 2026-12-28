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
        private Image _sky, _rain, _lampHead, _lampPool, _coffee, _ficus, _jar, _memoNote;
        private Text _jarText, _waiting, _memoText;
        private Tip _jarTip;

        // Окошко и клиент
        private RectTransform _hall;
        private Image _client, _patience, _patienceBox;
        private string _clientShown;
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
        private Button _bAsk;
        private RectTransform _bribeBox;
        private Button _bBribeCancel;
        private Image _hintBox;
        private Text _hintTitle, _hintText;
        private Button _bHint;

        // Терминал
        private Text _termHeader, _termRight, _termStatus, _termEmpty, _termBoosts, _termOp;
        private readonly Dictionary<string, (Button b, Image icon)> _tabs = new Dictionary<string, (Button, Image)>();
        private readonly Dictionary<string, Text> _tabNames = new Dictionary<string, Text>();
        private RectTransform _fieldsRoot;
        private string _fieldsFor;
        private readonly List<(string f, Image box, Text val)> _fieldUi = new List<(string, Image, Text)>();
        private Button _bDo, _bRefuse, _bRefOk, _bRefBack;
        private RectTransform _miniRoot;
        private string _miniFor;
        private readonly List<Action> _miniRefresh = new List<Action>();
        private Vector2 _btnLeft, _btnRight;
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
        private Image _tipBox;
        private readonly List<Image> _hl = new List<Image>();
        private RectTransform _hlRoot, _floatRoot;
        private int _moneySeen = int.MinValue;

        // Памятка крупно
        private RectTransform _memoRoot;
        private Text _memoBig;
        private bool _memoOpen;

        private static readonly string[] DocId = { "passport", "form", "cash", "statement", "poa", "cert", "wallet", "key", "contract" };

        // Раскладка (docs/art.md «Раскладка стойки»)
        private const float MemoX = 8, MemoY = 8, MemoW = 106, MemoMaxH = 184;
        private static readonly Rect Pool = new Rect(2, 248, 112, 104);
        private const float DocsY = 198, DocW = 128, DocH = 156;
        // Документы — под окошком клиента: первые два листа справа, третий ложится левее (места не прыгают, когда лист добавился)
        private static readonly float[] DocSlots = { 376, 508, 244 };
        private const float TermX = 142, TermY = 18, TermW = 236;
        private static readonly Vector2 StampRest = new Vector2(200, 246);
        private const float BubX = 402, BubY = 12, BubW = 212, BubH = 54;
        // Клиент — портрет 128×128 ровно по центру окошка (видно x 393–640); кнопки клиента — внизу, на стойке перед столом
        private const float PatienceMax = 60, PatienceMin = 24;
        private const float BtnY = 167, BtnH = 18, HintW = 122;
        private static readonly Vector2 HintDesk = new Vector2(246, 218), HintLamp = new Vector2(4, 240); // совет: на столе левее документов; при трёх листах — у лампы
        private static readonly Vector2 ClientRest = new Vector2(76, 68); // запасное лицо 40×48 ×2, внутри окошка (x от 400)
        private static readonly Vector2 BigRest = new Vector2(52, 56);    // портрет 128×128 ×1: плечи прячет стойка (y 164)

        private void BuildCounter()
        {
            _counterRoot = Ui.Rect("Counter", _screen, 0, 0, W, H);
            var r = _counterRoot;
            // Погода — за арочными окнами зала (под фоном стойки)
            _sky = _ui.Image2("Sky", r, "sky-3", 400, 0);
            _rain = _ui.Image2("Rain", r, "rain-0", 400, 0);
            _ui.Image2("Bg", r, "counter-bg", 0, 0);
            _ui.Label("Plate", r, U("windowPlate"), 232, 176, 56, 12, Ui.Ink, TextAnchor.UpperCenter);

            // Памятка: жёлтый листок на пробковой доске во всю левую колонку; высота — по тексту
            _memoNote = _ui.Image("Memo", r, "note_b5", MemoX, MemoY, MemoW, 60, null, true);
            _memoNote.gameObject.AddComponent<ClickRelay>().OnClick = OpenMemo;
            _memoNote.gameObject.AddComponent<Hover>();
            _ui.Label("T", _memoNote.transform, U("memoNote"), 0, 6, MemoW, 12, Ui.Ink, TextAnchor.UpperCenter, true);
            _memoText = _ui.Label("Text", _memoNote.transform, "", 6, 21, MemoW - 12, 160, Ui.Ink);
            _targets["memo"] = (RectTransform)_memoNote.transform;

            BuildHall(r);
            BuildTerminal(r);
            BuildDesk(r);

            _hlRoot = Ui.Rect("Highlights", r, 0, 0, W, H);
            _floatRoot = Ui.Rect("Floats", r, 0, 0, W, H);
            // Подсказка при наведении — облачко поверх и справа от элемента
            _tipBox = _ui.Image("TipBox", r, "bubble_b4", 0, 0, 60, 18);
            _tip = _ui.Label("Tip", _tipBox.transform, "", 6, 3, 200, 12, Ui.Ink);
            _tip.horizontalOverflow = HorizontalWrapMode.Overflow;
            Ui.Show(_tipBox, false);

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
            // Клиент за стеклом: маска окошка; подходит и уходит в три кадра (силуэт вдали → силуэт → клиент)
            _hall = Ui.Rect("Hall", r, 400, 0, 240, 188);
            _hall.gameObject.AddComponent<RectMask2D>();
            _ficus = _ui.Image2("Ficus", _hall, "ficus", 4, 118);
            _client = _ui.Image("Client", _hall, null, ClientRest.x, ClientRest.y, 80, 96, null, true);
            _client.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClickClient();
            _targets["client"] = _client.rectTransform;
            _ui.Image2("Front", r, "counter-front", 394, 164);
            _hallHint = _ui.Label("HallHint", r, "", 402, 136, 236, 14, Ui.Lamp, TextAnchor.UpperCenter);
            var hs = _hallHint.gameObject.AddComponent<Shadow>(); hs.effectColor = Ui.Ink; hs.effectDistance = new Vector2(1, -1);

            // Облачко реплики — сверху. Имя — ярлычок над облачком.
            _bubble = Ui.Rect("Bubble", r, BubX, BubY, BubW, BubH + 10);
            _bubbleBg = _ui.Image("Bg", _bubble, "bubble_b4", 0, 0, BubW, BubH, null, true);
            _bubbleBg.gameObject.AddComponent<ClickRelay>().OnClick = BubbleClick;
            _ui.Image1("Tail", _bubble, "bubble-tail", 106, BubH - 2);
            _bubbleText = _ui.Label("Text", _bubble, "", 8, 7, BubW - 18, BubH - 10, Ui.Ink);
            _bubbleMore = _ui.Label("More", _bubble, "▾", BubW - 12, BubH - 14, 10, 12, Ui.RedDark);
            _nameTag = _ui.Image("NameTag", r, "tag_b3", BubX + 4, 2, 100, 15);
            _nameText = _ui.Label("Name", _nameTag.transform, "", 5, 1, 300, 12, Ui.Ink);
            // Терпение — шкала-ярлычок справа от имени, того же вида, что и имя
            _patienceBox = _ui.Image("PatienceBox", r, "tag_b3", BubX + 110, 4, PatienceMax, 11);
            _ui.Image("Slot", _patienceBox.transform, "pixel", 3, 3, PatienceMax - 6, 5, Ui.Ink);
            _patience = _ui.Image("Patience", _patienceBox.transform, "pixel", 3, 3, PatienceMax - 6, 5, Ui.Phos);
            _bNext = _ui.Button("Next", r, "amber", U("next"), 400, BtnY, 110, BtnH, Ui.Ink, () =>
            {
                if (!SpeechDone) { BubbleClick(); return; }
                Game.Next();
            });
            _targets["next"] = (RectTransform)_bNext.transform;

            // Одна кнопка вопросов: «Спросить» → «Ещё спросить» → «Благодарность»
            _bAsk = _ui.Button("Ask", r, "blue", U("ask"), 514, BtnY, 120, BtnH, Ui.Paper, () =>
            {
                var c = Game.Current;
                if (c == null) return;
                if (c.Asked >= 2 || (c.Vip && !Game.AskOn)) Game.BribeOpen(); else Game.Ask();
            });
            _targets["ask"] = (RectTransform)_bAsk.transform; _targets["bribe"] = (RectTransform)_bAsk.transform;

            _bribeBox = Ui.Rect("BribeBox", r, BubX, 14, BubW, 62);
            _ui.Image("Bg", _bribeBox, "dlg_b4", 0, 0, BubW, 62, null, true);
            _ui.Label("T", _bribeBox, U("bribeTitle"), 0, 5, BubW, 12, Ui.Gold, TextAnchor.UpperCenter);
            var tiers = Content.G["ui"]["bribeTiers"].Strings();
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                var b = _ui.Button("Tier" + i, _bribeBox, "amber", tiers[i], 7 + i * 67, 19, 64, 20, Ui.Ink, () => Game.BribeTier(k));
                _targets["tier" + i] = (RectTransform)b.transform;
            }
            _bBribeCancel = _ui.Button("Cancel", _bribeBox, "blue", G(U("bribeCancel")), 56, 40, 100, 18, Ui.Paper, () => Game.BribeCancel());

            // Подсказка — жёлтый стикер на столе; высота — по тексту
            _hintBox = _ui.Image("Hint", r, "note_b5", HintDesk.x, HintDesk.y, HintW, 60);
            _hintTitle = _ui.Label("T", _hintBox.transform, "", 6, 4, 60, 12, Ui.RedDark);
            _hintText = _ui.Label("Text", _hintBox.transform, "", 6, 20, HintW - 12, 100, Ui.Ink);
            _bHint = _ui.Button("HintNext", _hintBox.transform, "paper", "✓", HintW - 26, 3, 22, 16, Ui.Ink, () => Game.NextHint());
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
                b.onClick.AddListener(() => { _sfx.Play("key"); Game.SelectOp(s); });
                img.gameObject.AddComponent<Hover>();
                var tip = img.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = Content.Svc(s);
                var icon = _ui.Image("Icon", img.transform, "ico-" + s + "-off", 3, 2, 12, 10);
                _tabs[s] = (b, icon);
                // Гипотеза плейтеста: рядом с иконкой — короткое название услуги, пока вкладок немного
                _tabNames[s] = _ui.Label("Name", img.transform, Content.Tab(s), 17, 1, 60, 12, Ui.PhosDim);
                _targets["op:" + s] = img.rectTransform;
            }
            _termOp = _ui.Label("Op", r, "", TermX + order.Count * 20 + 4, TermY + 17, TermW - order.Count * 20 - 4, 12, Ui.Lamp);
            _fieldsRoot = Ui.Rect("Fields", r, TermX, TermY + 34, TermW, 70);
            _termStatus = _ui.Label("Status", r, "", TermX, TermY + 102, TermW, 24, Ui.Red);
            _bDo = _ui.Button("Do", r, "green", U("do"), TermX, TermY + 128, 114, 22, Ui.Paper, () => { _sfx.Play("exec"); Game.Execute(); });
            _bRefuse = _ui.Button("Refuse", r, "red", U("refuse"), TermX + 122, TermY + 128, 114, 22, Ui.Paper, () => Game.ToggleRefuse());
            _bRefOk = _ui.Button("RefuseOk", r, "red", U("refuseOk"), TermX, TermY + 128, 114, 22, Ui.Paper, () => Game.ConfirmRefuse());
            _bRefBack = _ui.Button("RefuseBack", r, "blue", U("refuseBack"), TermX + 122, TermY + 128, 114, 22, Ui.Paper, () => Game.BackFromRefuse());
            _targets["do"] = (RectTransform)_bDo.transform; _targets["refuse"] = (RectTransform)_bRefuse.transform;
            _targets["refuseOk"] = (RectTransform)_bRefOk.transform; _targets["refuseBack"] = (RectTransform)_bRefBack.transform;
            _btnLeft = Ui.Pos(_bDo); _btnRight = Ui.Pos(_bRefuse);
            _termEmpty = _ui.Label("Empty", r, "", TermX, TermY + 50, TermW, 60, Ui.PhosDim, TextAnchor.UpperCenter, true);
            _termBoosts = _ui.Label("Boosts", r, "", TermX + 6, TermY + 34, TermW - 12, 116, Ui.Phos);
            _miniRoot = Ui.Rect("Mini", r, TermX - 2, TermY + 15, TermW + 4, 137);
        }

        private void BuildDesk(Transform r)
        {
            _lampPool = _ui.Image2("LampPool", r, "lamp-pool-0", Pool.x, Pool.y);
            _lampHead = _ui.Image2("LampHead", r, "lamp-head-0", 6, 206);
            _bCall = _ui.Button("Call", r, "red", "", 118, 198, 120, 26, Ui.Phos, () => { if (Game.CanCallNext) _sfx.Play(Game.LeavePending ? "steps" : "bell"); Game.NextClient(); });
            _callText = _bCall.GetComponent<PressFx>().Label;
            _bCall.GetComponent<PressFx>().Custom = "call-";
            Ui.Place(_callText.rectTransform, 21, 7, 96, 12);
            Ui.SetText(_callText, U("nextClient"));
            _targets["call"] = (RectTransform)_bCall.transform;
            _waiting = _ui.Label("Waiting", r, "", 243, 205, 60, 12, Ui.Fog);
            _jarText = _ui.Label("JarText", r, "", 156, 230, 72, 12, Ui.Lamp);
            _jar = _ui.Image1("Jar", r, "jar-0", 120, 230, true);
            _jarTip = _jar.gameObject.AddComponent<Tip>(); _jarTip.Root = this;
            _coffee = _ui.Image2("Coffee", r, "coffee", 162, 248);
            _coffee.raycastTarget = true;
            var ct = _coffee.gameObject.AddComponent<Tip>(); ct.Root = this;
            var cu = Content.S["camp"]["summary"]["upgrades"]["coffee"]; ct.Text = cu[0].Str + ": " + cu[1].Str;
            // Подарки с обеда: кактус или кубик Рубика от Маши, кошка Зинаиды — между лотком и документами, на правила не влияют
            _gift = _ui.Image2("Gift", r, "cactus", 205, 284);
            _gift.raycastTarget = true;
            _gift.gameObject.AddComponent<Hover>();
            _gift.gameObject.AddComponent<ClickRelay>().OnClick = () => { _giftT = 3f; _giftTurn = (_giftTurn + 1) % 3; _sfx.Play("pick"); };
            _cat = _ui.Image2("Cat", r, "cat-0", 199, 330);
            _desk = Ui.Rect("Desk", r, 0, 0, W, H);
            _stamp = _ui.Image1("Stamp", r, "stamp", StampRest.x, StampRest.y);
            BuildDark(r);
            // Реплика, имя, кнопки и совет читаются и в темноте
            foreach (var x in new Component[] { _bubble, _nameTag, _patienceBox, _bNext, _bAsk, _bribeBox, _hintBox }) x.transform.SetAsLastSibling();
        }

        private Image _gift, _cat;
        private float _giftT;
        private int _giftTurn;

        private void OpenMemo() { _memoOpen = true; Ui.Show(_memoRoot, true); }
        private void CloseMemo() { _memoOpen = false; Ui.Show(_memoRoot, false); }

        /// <summary>Памятка на доске: всё, что действует сегодня; цветной ярлык — что это за правило. Листок растёт под текст.</summary>
        private string MemoCompact(Game g)
        {
            var r = g.Rules;
            if (r == null) return "";
            string Tag(string t, Color c) => "<color=#" + Ui.Hex(c) + ">" + t + "</color> ";
            var l = new List<string>();
            l.Add("<color=#" + Ui.Hex(Ui.PaperDim) + ">" + Content.Weekday(g.Day) + " " + g.Today.ToString("dd.MM") + "</color>");
            if (g.Day <= 5) l.Add(U("memoCheckShort"));
            if (r.ShowRates) l.Add(Tag(U("memoTagRates"), Ui.Green) + $"${r.Rates["USD"]} €{r.Rates["EUR"]} £{r.Rates["GBP"]}");
            if (r.ShowTransfer)
            {
                l.Add(Tag(U("memoTagStop"), Ui.RedDark) + string.Join(", ", r.Stop.Select(id => Content.Country(id).Name)));
                l.Add(Tag(U("memoTagLimit"), Ui.Blue) + Txt.Money(r.Limit));
            }
            if (r.BannedColor != null) l.Add(Tag(U("memoTagColor"), Ui.RedDark) + Txt.Fill(U("memoColorShort"), "color", r.BannedColor));
            if (r.ShowDeposit) l.Add(Tag(U("memoTagDeposit"), Ui.Blue) + Txt.Fill(U("memoDepositShort"), "sum", Txt.Money(r.CertSum)));
            if (r.ShowCrypto) l.Add(Tag(U("memoTagCrypto"), Ui.RedDark) + U("memoCryptoList") + "\n" + string.Join("\n", r.Blacklist));
            return string.Join("\n", l);
        }

        /// <summary>Для самопроверки: весь текст памятки помещается на листок.</summary>
        public bool MemoFits { get; private set; }
        public string MemoText => _memoText.text;
        public void LayoutMemoNow() { _memoKey = null; LayoutMemo(MemoCompact(Game)); }

        /// <summary>Листок памятки по размеру текста: при длинной памятке растёт вниз по доске.</summary>
        private void LayoutMemo(string text)
        {
            MemoFits = true;
            Ui.SetText(_memoText, text);
            float tw = MemoW - 12;
            _memoText.lineSpacing = 1f;
            float h = _ui.Measure(text, tw);
            if (h + 27 > MemoMaxH && text.IndexOf('\n') > 0)
            {
                // Правил много — дата не нужна: она есть в шапке терминала
                text = text.Substring(text.IndexOf('\n') + 1);
                Ui.SetText(_memoText, text);
                h = _ui.Measure(text, tw);
            }
            if (h + 27 > MemoMaxH) { _memoText.lineSpacing = 0.86f; h = _ui.Measure(text, tw, false, 0.86f); }
            // Не помещается и так: порог справки известен с дня 11 и есть в большой памятке (клик); адреса кошельков нужны целиком
            foreach (var tag in new[] { U("memoTagDeposit"), U("memoTagLimit") })
            {
                if (h + 27 <= MemoMaxH) break;
                text = string.Join("\n", text.Split('\n').Where(l => !l.Contains(">" + tag + "<")));
                Ui.SetText(_memoText, text);
                h = _ui.Measure(text, tw, false, 0.86f);
            }
            if (h + 27 > MemoMaxH)
            {
                text = text.Replace("Острова ", "о-ва ").Replace("Республика ", "Респ. ").Replace("Княжество ", "Кн. ")
                    .Replace("Republic of ", "Rep. ").Replace("Principality of ", "Pr. ").Replace(" Islands", " Is.");
                Ui.SetText(_memoText, text);
                h = _ui.Measure(text, tw, false, 0.86f);
            }
            MemoFits = h + 27 <= MemoMaxH;
            float nh = Mathf.Min(MemoMaxH, h + 27);
            Ui.Place(_memoText.rectTransform, 6, 21, tw, nh - 21);
            _memoNote.rectTransform.sizeDelta = new Vector2(MemoW, Mathf.Round(nh));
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
            // Кактус от тычка сбрасывает иголки и отращивает снова, кубик крутится
            _giftT -= dt;
            bool gift = S.Vals.TryGetValue("deskItem", out var item), rubik = item == "rubik";
            Ui.Show(_gift, gift);
            if (gift)
            {
                _ui.SetSprite(_gift, rubik ? "rubik-" + _giftTurn : _giftT > 0 ? "cactus-bare" : "cactus");
                Ui.Place(_gift.rectTransform, 205, rubik ? 294 : 284, 32, rubik ? 32 : 44);
            }
            Ui.Show(_cat, S.Cat);
            _ui.SetSprite(_cat, "cat-" + (int)(Time.time * 0.8f) % 2);
            Ui.Show(_dark, g.LightOut);
            Ui.Show(_lampPool, !g.LightOut);
            _stamp.color = g.LightOut ? new Color(0.42f, 0.42f, 0.46f) : Color.white;
            bool uv = !g.LightOut && c != null && (c.Bills.Count > 0 || c.Ejected != null) && !c.Vip;
            _ui.SetSprite(_lampHead, uv ? "lamp-head-1" : "lamp-head-0");
            _ui.SetSprite(_lampPool, uv ? "lamp-pool-1" : "lamp-pool-0");
            // Лампа чуть мерцает
            _lampPool.color = new Color(1, 1, 1, 0.85f + 0.15f * ((int)(Time.time * 6) % 3 == 0 ? 0 : 1));

            if (g.W1)
            {
                _jarTip.Text = Txt.Fill(U("wallet"), "n", Txt.Money(S.Money));
                _ui.SetSprite(_jar, S.Money > 0 ? "wallet" : "wallet-0");
                _jar.rectTransform.sizeDelta = new Vector2(36, 28);
                Ui.Move(_jar, 120, 238);
                Ui.Move(_jarText, 160, 246);
            }
            else
            {
                int price = Content.N["baliPrice"].Int;
                _ui.SetSprite(_jar, "jar-" + (S.Money <= 0 ? 0 : 1 + Mathf.Clamp(S.Money * 5 / Mathf.Max(1, price), 0, 5))); // любые деньги видны в банке
                _jarTip.Text = Txt.Money(S.Money) + " / " + Txt.Money(price);
                _jar.rectTransform.sizeDelta = new Vector2(32, 46);
                Ui.Move(_jar, 120, 230);
                Ui.Move(_jarText, 156, 232);
            }
            Ui.SetText(_jarText, Txt.Money(S.Money));
            if (_moneySeen != int.MinValue && S.Money > _moneySeen) FloatText("+" + Txt.Money(S.Money - _moneySeen), 180, 236, Ui.Lamp);
            _moneySeen = S.Money;

            string memoKey = g.Day + ":" + g.Half;
            if (memoKey != _memoKey) { _memoKey = memoKey; LayoutMemo(MemoCompact(g)); }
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
            if (_speechPage < _speechPages.Count - 1) { _speechPage++; _speech.Set(_speechPages[_speechPage]); return; }
            // Гипотеза плейтеста: клик по реплике работает как «Дальше»
            if (_bNext != null && _bNext.gameObject.activeSelf && _bNext.interactable) Game.Next();
        }

        /// <summary>Делит реплику на страницы, которые целиком влезают в облачко.</summary>
        private void Paginate(string text)
        {
            _speechPages.Clear();
            _speechPage = 0;
            float w = BubW - 18, h = BubH - 10;
            // Страница — целые предложения; по словам режем только предложение, которое само не влезает
            var sentences = System.Text.RegularExpressions.Regex.Split((text ?? "").Trim(), @"(?<=[.!?…][»""]?)\s+");
            string page = "";
            foreach (var sentence in sentences)
            {
                string probe = page.Length == 0 ? sentence : page + " " + sentence;
                if (_ui.Measure(probe, w) <= h) { page = probe; continue; }
                if (page.Length > 0) { _speechPages.Add(page); page = ""; }
                foreach (var word in sentence.Split(' '))
                {
                    probe = page.Length == 0 ? word : page + " " + word;
                    if (page.Length > 0 && _ui.Measure(probe, w) > h) { _speechPages.Add(page); page = word; }
                    else page = probe;
                }
            }
            _speechPages.Add(page);
            _speech.Set(_speechPages[0]);
            _speech.Shown = 0;
        }

        // Подход и уход клиента в три кадра: силуэт вдали (вдвое меньше) → силуэт в рост → клиент целиком
        private int _approach;          // 0 — нет, 1 — вдали, 2 — силуэт, 3 — клиент
        private bool _leaving;
        private float _approachT;
        private const float ApproachStep = 0.2f;
        private static readonly Color Silhouette = new Color(0.09f, 0.1f, 0.16f, 1f), Far = new Color(0.09f, 0.1f, 0.16f, 0.8f);

        private void StepApproach(Client c, float dt)
        {
            string id = c?.Id;
            if (!_leaving && id != _clientShown)
            {
                if (_clientShown != null) { _leaving = true; _approachT = ApproachStep; _sfx.Play("steps"); }
                else if (c != null) { _clientShown = id; _approach = 1; _approachT = ApproachStep * 1.4f; _sfx.Play("steps"); }
            }
            _approachT -= dt;
            if (_approachT <= 0)
            {
                if (_leaving)
                {
                    _approach--;
                    _approachT = ApproachStep;
                    if (_approach <= 0) { _approach = 0; _leaving = false; _clientShown = null; }
                }
                else if (_approach > 0 && _approach < 3) { _approach++; _approachT = ApproachStep; }
            }
            var face = _clientFace;
            Ui.Show(_client, _approach > 0 && face != null);
            if (_approach == 0) return;
            // Портрет 128×128 (big_<лицо>): рисунок дизайнера или свой в его манере
            bool big = _ui.Has("big_" + face);
            float bob = _approach == 3 && !_leaving ? ((int)(Time.time * 1.5f) % 2) : 0;
            // Приходит слева, уходит направо: вдали сбоку → силуэт ближе к окошку → у окошка
            float side = _leaving ? 1 : -1;
            if (_approach == 1)
            {
                // Низ силуэта — на линии стойки, как у клиента: обрез бюста прячет стойка
                _ui.SetSprite(_client, big ? "big_" + face + "_s" : face);
                if (big) Ui.Place(_client.rectTransform, BigRest.x + 32 + side * 62, BigRest.y + 64, 64, 64);
                else Ui.Place(_client.rectTransform, ClientRest.x + 20 + side * 62, ClientRest.y + 48, 40, 48);
                _client.color = big ? new Color(1, 1, 1, Far.a) : Far;
            }
            else
            {
                float dx = _approach == 2 ? side * 34 : 0;
                if (big)
                {
                    _ui.SetSprite(_client, _approach == 2 ? "big_" + face + "_s" : c != null && _clientShown == c.Id ? FaceFrame("big_" + face, !_speech.Done, c.Id.GetHashCode() % 7) : "big_" + face);
                    Ui.Place(_client.rectTransform, BigRest.x + dx, BigRest.y + bob, 128, 128);
                    _client.color = Color.white;
                    return;
                }
                else
                {
                    _ui.SetSprite(_client, _approach == 3 && c != null && _clientShown == c.Id ? FaceFrame(face, !_speech.Done, c.Id.GetHashCode() % 7) : face);
                    Ui.Place(_client.rectTransform, ClientRest.x + dx, ClientRest.y + bob, 80, 96);
                }
                _client.color = _approach == 2 ? Silhouette : Color.white;
            }
        }

        private string _clientFace;

        /// <summary>Вне смены (обед, вечер) — у окошка никого: анимация прежнего клиента не доигрывает после сцены.</summary>
        private void ResetClientView()
        {
            _approach = 0; _leaving = false; _clientShown = null; _approachT = 0;
            if (_client != null) Ui.Show(_client, false);
        }
        /// <summary>Для самопроверки (AutoShots): задержать кадр входа или ухода, чтобы снять его.</summary>
        public void HoldApproach(int stage, bool leaving) { _approach = stage; _leaving = leaving; _approachT = 1f; }
        public bool ClientArrived => _approach == 3 && !_leaving;

        /// <summary>Реплика в облачке — без кавычек-ёлочек по краям (это речь, а не цитата).</summary>
        private static string Unquote(string t)
        {
            if (string.IsNullOrEmpty(t)) return t ?? "";
            t = t.Replace("» «", " ").Replace("»«", " ");
            // «Реплика» Цвет — синий. → Реплика. Цвет — синий. (вступление клиента + цвет карты)
            var lead = System.Text.RegularExpressions.Regex.Match(t, @"^«([^«»]+)»\.?\s+(\S.*)$");
            if (lead.Success)
            {
                string q = lead.Groups[1].Value;
                t = q + (".!?…".IndexOf(q[q.Length - 1]) >= 0 ? " " : ". ") + lead.Groups[2].Value;
            }
            if (t.StartsWith("«") && t.EndsWith("»") && t.IndexOf('«', 1) < 0) t = t.Substring(1, t.Length - 2);
            else if (t.StartsWith("«") && t.EndsWith("»"))
            {
                // «…» внутри: снимаем только внешние, если они парные
                int depth = 0; bool outer = true;
                for (int i = 0; i < t.Length; i++)
                {
                    if (t[i] == '«') depth++;
                    else if (t[i] == '»') { depth--; if (depth == 0 && i < t.Length - 1) { outer = false; break; } }
                }
                if (outer) t = t.Substring(1, t.Length - 2);
            }
            int colon = t.IndexOf(": «");
            if (colon > 0 && colon < 16 && t.EndsWith("»")) t = t.Substring(0, colon + 2) + t.Substring(colon + 3, t.Length - colon - 4);
            return t;
        }

        private void RefreshClient(float dt)
        {
            var g = Game;
            var c = g.Current;
            if (c != null && !_leaving && (_clientShown == null || _clientShown == c.Id)) _clientFace = c.Face;
            StepApproach(c, dt);

            bool bar = c != null && g.PatienceOn && !g.Busy && !c.Grey && ClientArrived;
            Ui.Show(_patienceBox, bar);

            Ui.SetText(_hallHint, ""); // вместо надписи мигает сама кнопка вызова

            // Облачко: появляется, когда клиент подошёл
            if (g.SpeechSeq != _speechSeen && (ClientArrived || c == null)) { _speechSeen = g.SpeechSeq; Paginate(Unquote(g.Speech)); _bubblePop = 0.12f; }
            bool hasSpeech = !string.IsNullOrEmpty(g.Speech) && c != null && ClientArrived;
            Ui.Show(_bubble, hasSpeech && g.Mode != Mode.Bribe);
            Ui.Show(_nameTag, hasSpeech && (!c.Grey || c.Visit));
            if (c != null)
            {
                string name = c.Name + (c.Vip ? " · " + U("vipTag") : "");
                if (_nameText.text != name) { Ui.SetText(_nameText, name); Ui.Place(_nameTag.rectTransform, BubX + 4, 2, _ui.Width(name) + 10, 15); }
            }
            if (bar)
            {
                // Длинное имя — шкала короче: до края облачка
                float px = hasSpeech ? BubX + 4 + _nameTag.rectTransform.sizeDelta.x + 3 : BubX + 4;
                float pw = Mathf.Clamp(BubX + BubW - px, PatienceMin, PatienceMax);
                Ui.Place(_patienceBox.rectTransform, px, 4, pw, 11);
                ((RectTransform)_patienceBox.transform.GetChild(0)).sizeDelta = new Vector2(pw - 6, 5);
                SetBar(_patience, c.Patience, pw - 6);
            }
            Ui.SetText(_bubbleText, _speech.Step(dt, (ch, i) => Say(c?.Face, c?.Gender, ch, i, _speech.Full)));
            bool morePages = _speechPage < _speechPages.Count - 1;
            Ui.Show(_bubbleMore, _speech.Done && morePages);
            Ui.Move(_bubbleMore, BubW - 12, BubH - 14 + ((int)(Time.time * 3) % 2));
            Ui.Show(_bNext, g.CanNext && hasSpeech);
            if (g.NudgeSeq != _nudgeSeen) { _nudgeSeen = g.NudgeSeq; _nudgeT = 0.3f; _sfx.Play("bad"); }
            _nudgeT -= dt;
            _bubblePop -= dt;
            float pop = _bubblePop > 0 ? Mathf.Round(_bubblePop / 0.12f * 4) : 0;
            _bubble.anchoredPosition = new Vector2(BubX + (_nudgeT > 0 ? (Mathf.Floor(_nudgeT * 30) % 2 == 0 ? 2 : -2) : 0), -(BubY - pop));

            // Кнопка вопросов: «Спросить» → «Ещё спросить» → «Благодарность»
            bool normal = c != null && !g.Busy && g.Mode == Mode.Normal && ClientArrived;
            bool showAsk = c != null && !c.Grey && !g.Busy && ClientArrived && (g.AskOn || (c.Vip && g.BribeOn));
            Ui.Show(_bAsk, showAsk);
            if (showAsk)
            {
                bool bribeStage = c.Asked >= 2 || !g.AskOn;
                string label = bribeStage ? U("bribe") : c.Asked == 1 ? U("ask2") : U("ask");
                Ui.SetLabel(_bAsk, label);
                if (bribeStage) _ui.SetButton(_bAsk, normal && g.BribeOn && !c.Dealt, "amber");
                else _ui.SetButton(_bAsk, normal, "blue");
            }
            Ui.Show(_bribeBox, g.Mode == Mode.Bribe);
            if (g.Mode == Mode.Bribe) Ui.SetLabel(_bBribeCancel, G(U("bribeCancel"))); // пол героя известен только после анкеты

            string hint = g.Hint;
            bool showHint = hint != null && c != null && !g.Busy && ClientArrived;
            Ui.Show(_hintBox, showHint);
            if (showHint && _hintText.text != hint)
            {
                Ui.SetText(_hintTitle, Txt.Fill(U("hintTitle"), "i", g.HintIndex + 1, "n", g.Hints.Count));
                Ui.SetText(_hintText, hint);
                float h = _ui.Measure(hint, HintW - 12);
                _hintText.rectTransform.sizeDelta = new Vector2(HintW - 12, h + 2);
                _hintBox.rectTransform.sizeDelta = new Vector2(HintW, h + 28);
            }
            if (showHint)
            {
                var at = c.Docs.Count > 2 ? HintLamp : HintDesk;
                Ui.Move(_hintBox, at.x, Mathf.Min(at.y, H - 4 - _hintBox.rectTransform.sizeDelta.y));
            }
        }

        private float _bubblePop;

        private void RefreshTerminal(float dt)
        {
            var g = Game;
            var c = g.Current;
            Ui.SetText(_termHeader, Content.Weekday(g.Day).ToUpperInvariant() + " " + g.Today.ToString("dd.MM") + " · " + Txt.Fill(U("dayN"), "n", g.Day));
            var q = g.Quota;
            string right = c != null && c.Vip ? Txt.Fill(U("vipOp"), "i", c.OpIndex + 1, "n", c.Ops.Count) : q.need > 0 ? Txt.Fill(U("quota"), "n", g.DoneToday, "m", q.need) : "";
            Ui.SetText(_termRight, right);

            bool mini = g.Mode == Mode.Mini;
            bool refuse = g.Mode == Mode.Refuse;
            bool has = c != null && !c.Grey;
            var unlocked = g.Unlocked;
            int visCount = _tabs.Keys.Count(k => unlocked.Contains(k));
            bool named = visCount <= 4;
            float tx = TermX;
            foreach (var kv in _tabs)
            {
                bool vis = has && !mini && unlocked.Contains(kv.Key);
                Ui.Show(kv.Value.b, vis);
                if (!vis) continue;
                bool on = g.Op == kv.Key;
                var nameText = _tabNames[kv.Key];
                Ui.Show(nameText, named);
                float tw = named ? 21 + _ui.Width(nameText.text) : 18;
                Ui.Place(((Image)kv.Value.b.targetGraphic).rectTransform, tx, TermY + 16, tw, 14);
                tx += tw + 2;
                nameText.color = on ? Ui.Ink : Ui.Phos;
                _ui.SetSprite((Image)kv.Value.b.targetGraphic, on ? "tab-on_b2" : "tab-off_b2");
                _ui.SetSprite(kv.Value.icon, "ico-" + kv.Key + (on ? "-on" : "-off"));
                kv.Value.icon.color = refuse && !on ? new Color(1, 1, 1, 0.4f) : Color.white;
            }
            // Название операции — сразу за вкладками и в одну строку (не налезает на поля); при подписанных вкладках оно лишнее
            Ui.Show(_termOp, has && !mini && !named);
            Ui.Place(_termOp.rectTransform, tx + 4, TermY + 17, Mathf.Max(10, TermX + TermW - tx - 4), 12);
            _termOp.horizontalOverflow = HorizontalWrapMode.Overflow;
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
                        // Подпись — в одну строку: длинная сдвигает своё поле, а не переносится на статус
                        string label = Content.FieldLabel(f);
                        float lw = Mathf.Max(62, _ui.Width(label) + 4);
                        _ui.Label("L" + i, _fieldsRoot, label, 0, i * 17 + 2, lw, 12, Ui.PhosDim);
                        var box = _ui.Image("F" + i, _fieldsRoot, "field_b2", lw + 2, i * 17, TermW - lw - 2, 15, null, true);
                        box.gameObject.AddComponent<ClickRelay>().OnClick = () => Game.ClearInput(f);
                        var val = _ui.Label("V", box.transform, "", 4, 1, TermW - lw - 10, 12, Ui.Phos);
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
                else if (g.Toast.StartsWith(Content.G["msg"]["bribeGot"].Str.Split('{')[0])) _sfx.Play("envelope");
            }
            _toastT -= dt;
            string status = "";
            Color sc = Ui.Red;
            if (_toastT > 0 && !string.IsNullOrEmpty(g.Toast)) { status = "▶ " + g.Toast; sc = g.ToastBad ? Ui.Red : Ui.Lamp; }
            else if (has && refuse) { status = g.Refusal != null ? Txt.Fill(U("reason"), "reason", g.Refusal.Label) : U("refuseHint"); sc = g.Refusal != null ? Ui.Red : Ui.Lamp; }
            else if (has && c.Dealt) { status = Txt.Fill(U("deal"), "n", c.Deal); sc = Ui.Gold; }
            else if (has && !c.Vip && c.Bills.Count > 0 && g.BillsChecked < c.Bills.Count) { status = Txt.Fill(U("uvChecked"), "n", g.BillsChecked, "m", c.Bills.Count) + "\n" + U("dragBill"); sc = Ui.Lamp; }
            else if (has && g.Op == null) { status = U("pickOp"); sc = Ui.PhosDim; }
            else if (has && g.NeedField != null) status = Content.Msg("fillAll");
            else if (has && g.Op != null) { status = U("clickValues"); sc = Ui.PhosDim; }
            Ui.SetText(_termStatus, status);
            _termStatus.color = sc;
            Ui.Show(_termStatus, !mini && status != "");

            bool busy = g.Busy;
            Ui.Show(_bDo, has && !refuse && !mini && !busy);
            Ui.Show(_bRefuse, has && !refuse && !mini && !busy);
            // «Кирилл перепутал кнопки» (обед): до конца дня «Выполнить» и «Отказать» поменялись местами
            Ui.Move(_bDo, (g.SwapBtns ? _btnRight : _btnLeft).x, _btnLeft.y); Ui.Move(_bRefuse, (g.SwapBtns ? _btnLeft : _btnRight).x, _btnLeft.y);
            Ui.Show(_bRefOk, has && refuse && !busy);
            Ui.Show(_bRefBack, has && refuse && !busy);
            if (has && refuse) _ui.SetButton(_bRefOk, g.Refusal != null);
            if (has && !refuse && !mini) { _ui.SetButton(_bDo, g.Mode == Mode.Normal); _ui.SetButton(_bRefuse, g.Mode == Mode.Normal); }

            Ui.Show(_termEmpty, c == null);
            Ui.SetText(_termEmpty, c == null ? U("free") : "");
            var boosts = c == null ? g.Boosts : null;
            bool listed = boosts != null && boosts.Count > 0;
            Ui.Show(_termBoosts, listed);
            if (listed) Ui.SetText(_termBoosts, "<color=#" + Ui.Hex(Ui.Gold) + ">" + Content.S["camp"]["boosts"]["title"].Str + "</color>\n" + string.Join("\n", boosts.Select(b => "· " + b)));
            Ui.Move(_termEmpty, TermX, listed ? TermY + 17 : TermY + 50);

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
            string callLabel = g.LeavePending ? U(g.Half == 0 ? "toBreak" : "toHome") : U("nextClient");
            Ui.SetText(_callText, callLabel);
            _callText.color = can ? ((int)(Time.time * 2) % 2 == 0 ? Ui.Phos : Ui.Lamp) : Ui.PhosDim;
            Ui.SetText(_waiting, Txt.Fill(U("waiting"), "n", g.Waiting));
            // «Ждут» — справа от кнопки; третий документ занимает это место — тогда под кнопкой
            if (c != null && c.Docs.Count > 2) Ui.Move(_waiting, 192, 230); else Ui.Move(_waiting, 243, 205);

            string key = g.Robbing ? "robber" : c == null || c.Grey ? "" : c.Id + ":" + c.OpIndex + ":" + c.Docs.Count + ":" + c.Bills.Count + ":" + (c.Ejected != null) + ":" + g.S.Scanner;
            if (key != _deskKey || c != _deskClient)
            {
                _deskClient = c;
                bool sameClient = _deskKey.Split(':')[0] == key.Split(':')[0];
                _deskKey = key;
                Ui.Clear(_desk);
                _docMarks.Clear(); _billUi.Clear();
                _stampDoc = null;
                if (!sameClient) _billPos.Clear();
                foreach (var d in DocId) _targets.Remove("doc:" + d);
                _targets.Remove("bills");
                if (c != null && !c.Grey) BuildDeskFor(c, !sameClient);
                if (g.Robbing) BuildRobberNote();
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

        private Client _deskClient;

        /// <summary>Записка грабителя — мятый листок под окошком.</summary>
        private void BuildRobberNote()
        {
            var note = _ui.Image("RobberNote", _desk, "note_b5", 446, 214, 150, 62);
            _ui.Label("T", note.transform, Game.RobberNote, 8, 18, 134, 40, Ui.RedDark, TextAnchor.UpperCenter, true);
            _tw.Move(note, new Vector2(446, 186), new Vector2(446, 214), 0.25f, 0.5f);
            _sfx.Play("paper");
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
                float x = DocSlots[i];
                var paper = BuildDoc(d, x);
                if (_stampDoc == null && (d.Kind == DocKind.Form || d.Kind == DocKind.Statement)) _stampDoc = paper;
                if (animate) { _tw.Move(paper, new Vector2(x, H + 4), new Vector2(x, DocsY), 0.3f, 0.12f * i); if (i == 0) _sfx.Play("paper"); }
            }
            if (_stampDoc == null && _desk.childCount > 0) _stampDoc = _desk.GetChild(_desk.childCount - 1).GetComponent<Image>();

            var bills = c.Vip ? new List<Bill>() : c.Bills.ToList();
            if (c.Ejected != null) bills.Add(c.Ejected);
            var tray = Ui.Rect("Tray", _desk, 116, 292, 80, 64);
            _targets["bills"] = tray;
            for (int i = 0; i < bills.Count; i++)
            {
                var b = bills[i];
                var slot = new Vector2(120 + (i % 3) * 6, 296 + i * 6);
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
                    else { _sfx.Play("drop"); _tw.Move(img, pos, _billPos.TryGetValue(bb, out var back) ? back : slot, 0.2f); }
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
                else if (animate) _tw.Move(img, new Vector2(400, 190), slot, 0.3f, 0.3f + 0.06f * i, i == 0 ? () => _sfx.Play("cash") : (Action)null);
            }
        }

        private float _tipT = -1;

        /// <summary>Слово шире строки переносится с дефисом, а не рвётся посреди буквы как попало.</summary>
        private string Hyphenate(string text, float w)
        {
            var words = (text ?? "").Split(' ');
            for (int i = 0; i < words.Length; i++)
            {
                string word = words[i];
                if (_ui.Width(word) <= w) continue;
                int cut = word.Length - 2;
                while (cut > 2 && _ui.Width(word.Substring(0, cut) + "-") > w) cut--;
                words[i] = word.Substring(0, cut) + "-\n" + word.Substring(cut);
            }
            return string.Join(" ", words);
        }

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
                string pname = Hyphenate(d["name"], 74);
                float nh = Mathf.Max(24, _ui.Measure(pname, 76) + 2);
                Field(d, "name", t, 2, 19, 78, 12 + nh, p =>
                {
                    _ui.Label("L", p, d.LabelOf("name"), 2, 0, 76, 12, Ui.PaperDim);
                    _ui.Label("V", p, pname, 2, 11, 76, nh, Ui.Ink);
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
                    _ui.Label("L", p, d.LabelOf("sig"), 2, 2, 48, 12, Ui.PaperDim);
                    _ui.Image1("Sig", p, "sig" + d.Sig.ToString("00"), 52, 2);
                });
                AddScan(d, t);
                return paper;
            }
            bool blank = DocSprite(d.Kind) == "doc-blank";
            float yy;
            if (blank)
            {
                _ui.Label("Bank", t, U("bank"), 22, 5, 100, 12, Ui.Lamp, TextAnchor.UpperLeft, true);
                _ui.Label("Title", t, d.Title, 6, 26, DocW - 12, 12, Ui.Ink, TextAnchor.UpperLeft, true);
                yy = 39;
            }
            else
            {
                float ty = DocSprite(d.Kind) == "doc-receipt" ? 17 : 11;
                _ui.Label("Title", t, d.Title, 6, ty, DocW - 12, 12, Ui.Ink, TextAnchor.UpperLeft, true);
                yy = ty + 13;
            }
            if (d.Subtitle != null) { _ui.Label("Sub", t, d.Subtitle, 6, yy, DocW - 12, 12, Ui.PaperDim); yy += 13; }
            yy += 2;
            // Поля бланка — вписаны в сам бланк: подпись поля и значение «от руки» на линейке.
            // Подпись клиента — внизу слева, над ней ничего не печатается.
            bool hasSig = d.F("sig") != null;
            float bottom = hasSig ? DocH - 33 : DocH - 8;
            var rows = d.Fields.Where(f => f.Key != "sig").ToList();
            var layout = new List<(DocField f, bool two, float vh)>();
            float total = 0;
            foreach (var f in rows)
            {
                float lw = _ui.Width(f.Label + ":");
                bool two = _ui.Width(f.Value) > DocW - 14 - lw - 4;
                float vh = two ? Mathf.Max(11, _ui.Measure(f.Value, DocW - 14)) : 11;
                layout.Add((f, two, vh));
                total += two ? 10 + vh + 3 : 14;
            }
            float gap = total > bottom - yy ? Mathf.Max(-2, (bottom - yy - total) / Mathf.Max(1, rows.Count)) : 0;
            foreach (var (f, two, vh) in layout)
            {
                var ff = f;
                float lw = _ui.Width(f.Label + ":");
                float h = two ? 10 + vh + 3 : 14;
                Field(d, f.Key, t, 4, yy, DocW - 8, h, p =>
                {
                    _ui.Label("L", p, ff.Label + ":", 2, 0, DocW - 12, 11, Ui.PaperDim);
                    float vx = two ? 4 : lw + 6, vy = two ? 10 : 0;
                    _ui.Image("Line", p, "pixel", vx - 2, vy + vh, DocW - 8 - vx, 1, new Color(0.49f, 0.32f, 0.22f, 0.45f));
                    var v = _ui.Label("V", p, ff.Value, vx, vy, DocW - 10 - vx, vh, Ui.Blue);
                    if (!two) v.horizontalOverflow = HorizontalWrapMode.Overflow;
                });
                yy += h + gap;
            }
            if (hasSig)
            {
                Field(d, "sig", t, 4, DocH - 32, 86, 30, p =>
                {
                    _ui.Image1("Sig", p, "sig" + d.Sig.ToString("00"), 6, 2);
                    _ui.Label("L", p, U("sigCaption"), 4, 19, 70, 10, Ui.Mist);
                });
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
            hit.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play("pick"); Game.ClickField(d, key); };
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


            // Подсветка урока
            var hl = new List<string>(g.Highlights);
            if (g.CanCallNext && g.Current == null && !hl.Contains("call") && !hl.Contains("next")) hl.Add("call");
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
            _tipBox.transform.SetAsLastSibling();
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
            Vector2 at = doc != null ? Ui.Pos(doc) + new Vector2(58, 128) : new Vector2(250, 280);
            if (doc != null && _tw.Busy(doc)) at = new Vector2(at.x, DocsY + 128);
            var target = new Vector2(at.x + 22, at.y - 22);
            _tw.Move(_stamp, StampRest, target, 0.14f, 0, () =>
            {
                _sfx.Play("stamp");
                Shake(0.14f);
                // Бланк уже забрали — оттиск на голом столе не нужен
                if (doc != null)
                {
                    var imp = _ui.Image1("Imprint", doc.transform, "imprint-" + kind, 58, 128);
                    imp.transform.localRotation = Quaternion.identity;
                    _ui.Label("T", imp.transform, text, 0, 5, 68, 12, col, TextAnchor.UpperCenter);
                }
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

        /// <summary>Облачко-подсказка: над элементом и правее него (не закрывает сам элемент и соседние поля).</summary>
        public void ShowTip(string text, bool on, RectTransform anchor = null, RectTransform avoid = null)
        {
            if (!on || string.IsNullOrEmpty(text)) { Ui.Show(_tipBox, false); return; }
            Ui.SetText(_tip, text);
            float w = _ui.Width(text) + 12, h = 18;
            float x, y;
            if (anchor != null)
            {
                var corners = new Vector3[4];
                anchor.GetWorldCorners(corners);
                var tr = WorldToUi(corners[2]);
                x = tr.x - 4; y = tr.y - h + 4;
            }
            else
            {
                var p = Mouse.current != null ? ScreenToUi(Mouse.current.position.ReadValue()) : new Vector2(W / 2, H / 2);
                x = p.x + 10; y = p.y - h - 2;
            }
            if (avoid != null)
            {
                var edge = new Vector3[4];
                avoid.GetWorldCorners(edge);
                x = Mathf.Min(x, WorldToUi(edge[1]).x - 2 - w);
            }
            x = Mathf.Clamp(x, 2, W - 2 - w);
            y = Mathf.Clamp(y, 2, H - 2 - h);
            Ui.Place(_tipBox.rectTransform, x, y, w, h);
            Ui.Place(_tip.rectTransform, 6, 3, w - 10, 12);
            Ui.Show(_tipBox, true);
            _tipBox.transform.SetAsLastSibling();
        }
    }

    /// <summary>Подпись при наведении (вкладка услуги, предмет ячейки, кнопка скана).</summary>
    public sealed class Tip : MonoBehaviour, UnityEngine.EventSystems.IPointerEnterHandler, UnityEngine.EventSystems.IPointerExitHandler
    {
        public GameRoot Root;
        public string Text;
        /// <summary>Что подпись не должна закрывать (список справа): она останется левее.</summary>
        public RectTransform Avoid;
        public void OnPointerEnter(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, true, (RectTransform)transform, Avoid);
        public void OnPointerExit(UnityEngine.EventSystems.PointerEventData e) => Root.ShowTip(Text, false);
        private void OnDisable() { if (Root != null) Root.ShowTip(Text, false); }
    }
}
