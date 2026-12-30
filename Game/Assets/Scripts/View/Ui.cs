using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Сборка интерфейса в пикселях 640×360 от левого верхнего угла. Шрифт Ark Pixel: 10 px текст, 12 px заголовки.</summary>
    public sealed class Ui
    {
        private readonly ArtLibrary _art;
        public Action OnClickSound;
        public Ui(ArtLibrary art) { _art = art; }
        public ArtLibrary Art => _art;

        /// <summary>В английской версии кавычки-ёлочки показываются как “…”; в текстах они остаются «…» — по ним код отличает речь.</summary>
        public static bool English;
        public static string Quotes(string s) => English && s != null ? Thousands.Replace(s.Replace('«', '“').Replace('»', '”'), ",") : s;
        private static readonly System.Text.RegularExpressions.Regex Thousands = new System.Text.RegularExpressions.Regex(@"(?<=(?<![\w.,])\d{1,3}(?: \d{3})*) (?=\d{3}(?!\w))");

        public const int Small = 10, Big = 12;

        public static Color C(string hex) => ColorUtility.TryParseHtmlString("#" + hex, out var c) ? c : Color.magenta;

        // Те же цвета, что в tools/art/pix.py (палитра на основе цветов дизайнера, docs/art.md)
        public static readonly Color Ink = C("2a191c"), Night = C("161a26"), Paper = C("ffe5ce"), PaperDim = C("99543a"), Phos = C("8fe3a0"), PhosDim = C("5e6c37"),
            Red = C("c03a5b"), RedDark = C("9e1e26"), Gold = C("debd52"), Lamp = C("fce497"), Fog = C("b9c4d4"), Mist = C("8797b0"), White = C("ffffff"), Yellow = C("f0c43a"),
            Green = C("5e6c37"), Slate = C("415069"), Wood = C("80432e"), Blue = C("456fa6");

        public static string Hex(Color c) => ColorUtility.ToHtmlStringRGB(c);

        public static RectTransform Rect(string name, Transform parent, float x, float y, float w, float h)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 1);
            Place(rt, x, y, w, h);
            return rt;
        }

        public static void Place(RectTransform rt, float x, float y, float w, float h)
        {
            rt.anchoredPosition = new Vector2(Mathf.Round(x), -Mathf.Round(y));
            rt.sizeDelta = new Vector2(Mathf.Round(w), Mathf.Round(h));
        }

        public static void Move(Component c, float x, float y) => ((RectTransform)c.transform).anchoredPosition = new Vector2(Mathf.Round(x), -Mathf.Round(y));
        public static Vector2 Pos(Component c) { var p = ((RectTransform)c.transform).anchoredPosition; return new Vector2(p.x, -p.y); }

        public Image Image(string name, Transform parent, string sprite, float x, float y, float w, float h, Color? tint = null, bool raycast = false)
        {
            var img = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Image>();
            SetSprite(img, sprite);
            img.color = tint ?? Color.white;
            img.raycastTarget = raycast;
            return img;
        }

        public bool Has(string sprite) => sprite != null && _art.Has(sprite);

        public void SetSprite(Image img, string sprite)
        {
            var s = sprite != null ? _art.Get(sprite) : null;
            if (img.sprite == s) return;
            img.sprite = s;
            _art.Shown(img, s);
            img.type = s != null && s.border != Vector4.zero ? UnityEngine.UI.Image.Type.Sliced : UnityEngine.UI.Image.Type.Simple;
            img.pixelsPerUnitMultiplier = 1;
        }

        /// <summary>Спрайт полуразрешения: показывается ×2 (фон, лица у стойки, иллюстрации).</summary>
        public Image Image2(string name, Transform parent, string sprite, float x, float y)
        {
            var s = _art.Get(sprite);
            var w = s != null ? s.rect.width * 2 : 2;
            var h = s != null ? s.rect.height * 2 : 2;
            return Image(name, parent, sprite, x, y, w, h);
        }

        /// <summary>Спрайт 1:1 в свой размер.</summary>
        public Image Image1(string name, Transform parent, string sprite, float x, float y, bool raycast = false)
        {
            var s = _art.Get(sprite);
            return Image(name, parent, sprite, x, y, s != null ? s.rect.width : 1, s != null ? s.rect.height : 1, null, raycast);
        }

        public Text Label(string name, Transform parent, string text, float x, float y, float w, float h, Color color,
            TextAnchor align = TextAnchor.UpperLeft, bool bold = false)
        {
            var t = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Text>();
            t.font = bold ? _art.Bold : _art.Regular;
            t.fontSize = bold ? Big : Small;
            t.lineSpacing = 1f;
            t.color = color;
            t.alignment = align;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.supportRichText = true;
            t.raycastTarget = false;
            t.text = Quotes(text);
            return t;
        }

        /// <summary>Высота текста при заданной ширине (для раскладки без наложений).</summary>
        private Text _probe;
        private readonly TextGenerator _gen = new TextGenerator();

        private Text Probe(bool bold)
        {
            if (_probe == null)
            {
                var go = new GameObject("Probe", typeof(RectTransform));
                go.hideFlags = HideFlags.HideAndDontSave;
                go.SetActive(false);
                _probe = go.AddComponent<Text>();
                _probe.lineSpacing = 1f;
                _probe.supportRichText = true;
            }
            _probe.font = bold ? _art.Bold : _art.Regular;
            _probe.fontSize = bold ? Big : Small;
            return _probe;
        }

        public float Measure(string text, float w, bool bold = false, float lineSpacing = 1f)
        {
            var t = Probe(bold);
            t.lineSpacing = lineSpacing;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            var settings = t.GetGenerationSettings(new Vector2(w, 1000));
            settings.scaleFactor = 1;
            return Mathf.Ceil(_gen.GetPreferredHeight(Quotes(text) ?? "", settings));
        }

        public float Width(string text, bool bold = false)
        {
            var t = Probe(bold);
            t.lineSpacing = 1f;
            t.horizontalOverflow = HorizontalWrapMode.Overflow;
            var settings = t.GetGenerationSettings(new Vector2(2000, 100));
            settings.scaleFactor = 1;
            return Mathf.Ceil(_gen.GetPreferredWidth(Quotes(text) ?? "", settings));
        }

        /// <summary>Кнопка-клавиша: спрайт btn-цвет_b4 с «губой» снизу; при нажатии — btn-цвет-p_b4, надпись опускается на 2 px.</summary>
        public Button Button(string name, Transform parent, string color, string label, float x, float y, float w, float h, Color textColor, Action onClick)
        {
            var img = Image(name, parent, "btn-" + color + "_b4", x, y, w, h, null, true);
            var b = img.gameObject.AddComponent<Button>();
            b.transition = Selectable.Transition.None;
            b.targetGraphic = img;
            b.onClick.AddListener(() => { OnClickSound?.Invoke(); onClick(); });
            img.gameObject.AddComponent<Hover>();
            var t = Label("Text", img.transform, label, 2, Mathf.Floor((h - 2 - Small - 2) / 2f), w - 4, Small + 2, textColor, TextAnchor.UpperCenter);
            t.horizontalOverflow = HorizontalWrapMode.Overflow;
            var fx = img.gameObject.AddComponent<PressFx>();
            fx.Ui = this; fx.Color = color; fx.Label = t;
            return b;
        }

        public static void SetLabel(Button b, string text)
        {
            var t = b.GetComponentInChildren<Text>(true);
            text = Quotes(text);
            if (t != null && t.text != text) t.text = text;
        }

        /// <summary>Цвет кнопки и доступность: недоступная — серая и не кликается.</summary>
        public void SetButton(Button b, bool on, string color = null)
        {
            var fx = b.GetComponent<PressFx>();
            if (color != null) fx.Color = color;
            if (b.interactable != on) b.interactable = on;
            fx.Enabled = on;
            fx.Apply();
            var t = fx.Label;
            if (t != null) t.color = on ? (fx.Color == "amber" || fx.Color == "paper" ? Ink : Paper) : Mist;
        }

        public static void Show(Component c, bool on)
        {
            if (c != null && c.gameObject.activeSelf != on) c.gameObject.SetActive(on);
        }

        public static void Show(GameObject g, bool on)
        {
            if (g != null && g.activeSelf != on) g.SetActive(on);
        }

        public static void SetText(Text t, string s)
        {
            s = Quotes(s) ?? "";
            if (t != null && t.text != s) t.text = s;
        }

        public static void Clear(Transform t)
        {
            for (int i = t.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(t.GetChild(i).gameObject);
        }

        /// <summary>Плавное приближение (ease-out) с округлением до пикселя.</summary>
        public static float EaseOut(float t) { t = Mathf.Clamp01(t); return 1 - (1 - t) * (1 - t) * (1 - t); }
    }

    /// <summary>Нажатие кнопки: спрайт «вдавлен», надпись ниже на 2 px.</summary>
    public sealed class PressFx : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerEnterHandler, IPointerExitHandler
    {
        public Ui Ui;
        public string Color;
        /// <summary>Свой набор спрайтов вместо 9-slice кнопки: Custom + "up" / "p" / "off".</summary>
        public string Custom;
        public Text Label;
        public bool Enabled = true;
        private bool _down, _over;
        private float _labelY = float.NaN;

        public void OnPointerDown(PointerEventData e) { if (Enabled && e.button == PointerEventData.InputButton.Left) { _down = true; Apply(); } }
        public void OnPointerUp(PointerEventData e) { _down = false; Apply(); }
        public void OnPointerEnter(PointerEventData e) { _over = true; Apply(); }
        public void OnPointerExit(PointerEventData e) { _over = false; _down = false; Apply(); }
        private void OnDisable() { _down = false; _over = false; Apply(); }

        public void Apply()
        {
            if (Ui == null) return;
            var img = (Image)GetComponent<Button>().targetGraphic;
            if (Custom != null) Ui.SetSprite(img, Custom + (!Enabled ? "off" : _down ? "p" : "up"));
            else Ui.SetSprite(img, "btn-" + (Enabled ? Color : "grey") + (_down ? "-p" : "") + "_b4");
            if (Label == null) return;
            if (float.IsNaN(_labelY)) _labelY = Ui.Pos(Label).y;
            Ui.Move(Label, Ui.Pos(Label).x, _labelY + (_down ? 2 : _over && Enabled ? -1 : 0));
        }
    }

    /// <summary>Клик по элементу без кнопки (поле документа, портрет, купюра).</summary>
    public sealed class ClickRelay : MonoBehaviour, IPointerClickHandler
    {
        public Action OnClick;
        public void OnPointerClick(PointerEventData e) { if (e.button == PointerEventData.InputButton.Left && !e.dragging) OnClick?.Invoke(); }
    }

    /// <summary>Курсор над кликабельным (для подсветки строк и списков и курсора-руки).</summary>
    public sealed class Hover : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
    {
        public static int Over;
        private static readonly HashSet<Hover> Hovered = new HashSet<Hover>();
        public bool In { get; private set; }
        public void OnPointerEnter(PointerEventData e) { if (!In) { In = true; Over++; Hovered.Add(this); } }
        public void OnPointerExit(PointerEventData e) { if (In) { In = false; Over--; Hovered.Remove(this); } }
        private void OnDisable() { if (In) { In = false; Over--; Hovered.Remove(this); } }

        /// <summary>Под курсором есть то, что сейчас можно нажать (недоступная кнопка — не считается).</summary>
        public static bool AnyClickable
        {
            get
            {
                foreach (var h in Hovered)
                {
                    if (h == null) continue;
                    var b = h.GetComponent<Button>();
                    if (b == null || b.interactable) return true;
                }
                return false;
            }
        }
    }

    /// <summary>Перетаскивание мышью (купюры под лампу). Координаты — в пикселях экрана 640×360.</summary>
    public sealed class Drag : MonoBehaviour, IBeginDragHandler, IDragHandler, IEndDragHandler
    {
        public GameRoot Root;
        public Func<bool> CanDrag;
        public Action<Vector2> OnDrop;
        public bool Dragging { get; private set; }
        /// <summary>Что-то сейчас тащат (курсор-кулак).</summary>
        public static bool Active;
        private Vector2 _grab;

        public void OnBeginDrag(PointerEventData e)
        {
            if (CanDrag != null && !CanDrag()) { e.pointerDrag = null; return; }
            Dragging = true;
            Active = true;
            Root.Sound("grab");
            _grab = Root.ScreenToUi(e.position) - Ui.Pos(this);
            transform.SetAsLastSibling();
        }

        public void OnDrag(PointerEventData e)
        {
            if (!Dragging) return;
            var p = Root.ScreenToUi(e.position) - _grab;
            Ui.Move(this, p.x, p.y);
        }

        private void OnDisable() { if (Dragging) { Dragging = false; Active = false; } }

        public void OnEndDrag(PointerEventData e)
        {
            if (!Dragging) return;
            Dragging = false;
            Active = false;
            OnDrop?.Invoke(Root.ScreenToUi(e.position));
        }
    }

    /// <summary>Простые твины позиции: элемент едет из точки в точку (ease-out), потом — необязательный обратный вызов.</summary>
    public sealed class Tweens
    {
        private sealed class T { public RectTransform Rt; public Vector2 From, To; public float Time, Dur, Delay; public Action Done; }
        private readonly List<T> _list = new List<T>();

        public void Move(Component c, Vector2 from, Vector2 to, float dur, float delay = 0, Action done = null)
        {
            var rt = (RectTransform)c.transform;
            _list.RemoveAll(x => x.Rt == rt);
            _list.Add(new T { Rt = rt, From = from, To = to, Dur = dur, Delay = delay, Done = done });
            Ui.Move(c, from.x, from.y);
        }

        public bool Busy(Component c) => _list.Exists(x => x.Rt == (RectTransform)c.transform);

        public void Step(float dt)
        {
            for (int i = _list.Count - 1; i >= 0; i--)
            {
                var t = _list[i];
                if (t.Rt == null) { _list.RemoveAt(i); continue; }
                if (t.Delay > 0) { t.Delay -= dt; continue; }
                t.Time += dt;
                float k = Ui.EaseOut(t.Time / t.Dur);
                var p = Vector2.LerpUnclamped(t.From, t.To, k);
                t.Rt.anchoredPosition = new Vector2(Mathf.Round(p.x), -Mathf.Round(p.y));
                if (t.Time >= t.Dur) { _list.RemoveAt(i); t.Done?.Invoke(); }
            }
        }

        /// <summary>Доиграть всё сразу, включая твины, которые запускаются из обратных вызовов (штамп туда и обратно).</summary>
        public void Finish()
        {
            for (int guard = 0; guard < 8 && _list.Count > 0; guard++)
            {
                var now = _list.ToArray();
                _list.Clear();
                foreach (var t in now) { if (t.Rt != null) t.Rt.anchoredPosition = new Vector2(Mathf.Round(t.To.x), -Mathf.Round(t.To.y)); t.Done?.Invoke(); }
            }
        }
    }
}
