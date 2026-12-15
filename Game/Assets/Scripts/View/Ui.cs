using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Сборка интерфейса в пикселях 640×480 от левого верхнего угла (как координаты в docs/art.md).</summary>
    public sealed class Ui
    {
        private readonly ArtLibrary _art;
        public Ui(ArtLibrary art) { _art = art; }

        public static Color C(string hex) => ColorUtility.TryParseHtmlString("#" + hex, out var c) ? c : Color.magenta;

        public static readonly Color Ink = C("080707"), Paper = C("e9d8c0"), PaperShade = C("b59d83"), Phosphor = C("95d999"), PhosphorDim = C("92b39f"),
            Green = C("416b49"), Rose = C("b55f54"), Amber = C("e9be72"), Lamp = C("f7d274"), Gold = C("cb9e48"), Brown = C("744837"), Blue = C("384355");

        public static RectTransform Rect(string name, Transform parent, int x, int y, int w, int h)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 1);
            Place(rt, x, y, w, h);
            return rt;
        }

        public static void Place(RectTransform rt, int x, int y, int w, int h)
        {
            rt.anchoredPosition = new Vector2(x, -y);
            rt.sizeDelta = new Vector2(w, h);
        }

        public static void Stretch(RectTransform rt, int pad = 0)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(-pad, -pad);
            rt.offsetMax = new Vector2(pad, pad);
        }

        public Image Image(string name, Transform parent, string sprite, int x, int y, int w, int h, Color? tint = null, bool raycast = false)
        {
            var img = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Image>();
            img.sprite = sprite != null ? _art.Get(sprite) : null;
            if (img.sprite != null && img.sprite.border != Vector4.zero) img.type = UnityEngine.UI.Image.Type.Sliced;
            img.pixelsPerUnitMultiplier = 1;
            img.color = tint ?? Color.white;
            img.raycastTarget = raycast;
            return img;
        }

        public Text Label(string name, Transform parent, string text, int x, int y, int w, int h, Color color,
            TextAnchor align = TextAnchor.UpperLeft, bool bold = false, int size = 12)
        {
            var t = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Text>();
            t.font = bold ? _art.Bold : _art.Regular;
            t.fontSize = size;
            t.lineSpacing = 1.05f;
            t.color = color;
            t.alignment = align;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.supportRichText = true;
            t.raycastTarget = false;
            t.text = text;
            return t;
        }

        public Button Button(string name, Transform parent, string sprite, string label, int x, int y, int w, int h, Color textColor, Action onClick)
        {
            var img = Image(name, parent, sprite, x, y, w, h, null, true);
            var b = img.gameObject.AddComponent<Button>();
            b.transition = Selectable.Transition.None;
            b.targetGraphic = img;
            b.onClick.AddListener(() => onClick());
            Label("Text", img.transform, label, 2, 1, w - 4, h - 2, textColor, TextAnchor.MiddleCenter, true);
            return b;
        }

        public static void SetLabel(Button b, string text)
        {
            var t = b.GetComponentInChildren<Text>();
            if (t != null && t.text != text) t.text = text;
        }

        public static void Show(Component c, bool on)
        {
            if (c != null && c.gameObject.activeSelf != on) c.gameObject.SetActive(on);
        }
    }

    /// <summary>Клик по элементу (поле документа, портрет) без кнопки.</summary>
    public sealed class ClickRelay : MonoBehaviour, IPointerClickHandler
    {
        public Action OnClick;
        public void OnPointerClick(PointerEventData e) { if (e.button == PointerEventData.InputButton.Left) OnClick?.Invoke(); }
    }

    /// <summary>Документ на столе: перетаскивается мышью по экрану, при нажатии ложится сверху.</summary>
    public sealed class Draggable : MonoBehaviour, IPointerDownHandler, IBeginDragHandler, IDragHandler
    {
        public RectTransform Area;
        private RectTransform _rt;
        private Vector2 _grab;

        private void Awake() { _rt = (RectTransform)transform; }

        public void OnPointerDown(PointerEventData e) { _rt.SetAsLastSibling(); }

        public void OnBeginDrag(PointerEventData e)
        {
            RectTransformUtility.ScreenPointToLocalPointInRectangle(Area, e.position, e.pressEventCamera, out var p);
            _grab = _rt.anchoredPosition - ToTopLeft(p);
        }

        public void OnDrag(PointerEventData e)
        {
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(Area, e.position, e.pressEventCamera, out var p)) return;
            var pos = ToTopLeft(p) + _grab;
            var size = _rt.sizeDelta;
            var r = Area.rect;
            pos.x = Mathf.Clamp(Mathf.Round(pos.x), 0, r.width - size.x);
            pos.y = Mathf.Clamp(Mathf.Round(pos.y), -(r.height - size.y), 0);
            _rt.anchoredPosition = pos;
        }

        /// <summary>Точка внутри Area → координаты якоря «левый верхний угол» (y вниз отрицательный).</summary>
        private Vector2 ToTopLeft(Vector2 local)
        {
            var r = Area.rect;
            return new Vector2(local.x - r.xMin, local.y - r.yMax);
        }
    }
}
