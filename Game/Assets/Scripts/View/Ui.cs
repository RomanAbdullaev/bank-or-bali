using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Сборка интерфейса в пикселях 640×480 от левого верхнего угла.</summary>
    public sealed class Ui
    {
        private readonly ArtLibrary _art;
        public Action OnClickSound;
        public Ui(ArtLibrary art) { _art = art; }
        public ArtLibrary Art => _art;

        public static Color C(string hex) => ColorUtility.TryParseHtmlString("#" + hex, out var c) ? c : Color.magenta;

        public static readonly Color Ink = C("0b0b12"), Night = C("161a26"), Paper = C("ebe0c8"), PaperDim = C("7d5238"), Phos = C("8fe3a0"), PhosDim = C("3f7a55"),
            Red = C("d0675a"), RedDark = C("a8433f"), Gold = C("d9a84e"), Lamp = C("f4d68a"), Fog = C("b9c4d4"), Mist = C("8797b0"), White = C("f7f3ea"), Yellow = C("f0c43a"),
            Green = C("3f7a55"), Slate = C("415069"), Wood = C("5a3a2c");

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

        public Image Image(string name, Transform parent, string sprite, float x, float y, float w, float h, Color? tint = null, bool raycast = false)
        {
            var img = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Image>();
            SetSprite(img, sprite);
            img.color = tint ?? Color.white;
            img.raycastTarget = raycast;
            return img;
        }

        public void SetSprite(Image img, string sprite)
        {
            var s = sprite != null ? _art.Get(sprite) : null;
            if (img.sprite == s) return;
            img.sprite = s;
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

        public Text Label(string name, Transform parent, string text, float x, float y, float w, float h, Color color,
            TextAnchor align = TextAnchor.UpperLeft, bool bold = false)
        {
            var t = Rect(name, parent, x, y, w, h).gameObject.AddComponent<Text>();
            t.font = bold ? _art.Bold : _art.Regular;
            t.fontSize = 12;
            t.lineSpacing = 1f;
            t.color = color;
            t.alignment = align;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.supportRichText = true;
            t.raycastTarget = false;
            t.text = text;
            return t;
        }

        public Button Button(string name, Transform parent, string sprite, string label, float x, float y, float w, float h, Color textColor, Action onClick)
        {
            var img = Image(name, parent, sprite, x, y, w, h, null, true);
            var b = img.gameObject.AddComponent<Button>();
            b.transition = Selectable.Transition.None;
            b.targetGraphic = img;
            b.onClick.AddListener(() => { OnClickSound?.Invoke(); onClick(); });
            img.gameObject.AddComponent<Hover>();
            Label("Text", img.transform, label, 3, Mathf.Floor((h - 13) / 2f), w - 6, 13, textColor, TextAnchor.UpperCenter, true);
            return b;
        }

        public static void SetLabel(Button b, string text)
        {
            var t = b.GetComponentInChildren<Text>(true);
            if (t != null && t.text != text) t.text = text;
        }

        /// <summary>Кнопка доступна/недоступна: недоступная — серая и не кликается.</summary>
        public void SetEnabled(Button b, bool on, string sprite)
        {
            if (b.interactable != on) b.interactable = on;
            SetSprite((Image)b.targetGraphic, on ? sprite : "btn-grey_b3");
            var t = b.GetComponentInChildren<Text>(true);
            if (t != null) t.color = on ? (sprite == "btn-amber_b3" || sprite == "btn-paper_b3" ? Ink : Paper) : Mist;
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
            if (t != null && t.text != s) t.text = s ?? "";
        }

        public static void Clear(Transform t)
        {
            for (int i = t.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(t.GetChild(i).gameObject);
        }
    }

    /// <summary>Клик по элементу без кнопки (поле документа, портрет, купюра).</summary>
    public sealed class ClickRelay : MonoBehaviour, IPointerClickHandler
    {
        public Action OnClick;
        public void OnPointerClick(PointerEventData e) { if (e.button == PointerEventData.InputButton.Left) OnClick?.Invoke(); }
    }

    /// <summary>Курсор-рука над кликабельным: подсветка на 1 px вверх без смены размера.</summary>
    public sealed class Hover : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
    {
        public static int Over;
        private bool _in;
        public void OnPointerEnter(PointerEventData e) { if (!_in) { _in = true; Over++; } }
        public void OnPointerExit(PointerEventData e) { if (_in) { _in = false; Over--; } }
        private void OnDisable() { if (_in) { _in = false; Over--; } }
    }
}
