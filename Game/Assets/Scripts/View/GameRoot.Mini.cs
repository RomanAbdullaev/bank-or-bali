using System.Collections.Generic;
using System.Linq;
using BankOrBali.Core;
using UnityEngine;
using UnityEngine.UI;

namespace BankOrBali.View
{
    /// <summary>Мини-игры услуг — на экране терминала (240×137): цвет карты, касса, викторина, архив, счётная машинка, опись ячейки.</summary>
    public sealed partial class GameRoot
    {
        private Image Clickable(Image img, System.Action onClick, string sound = "click")
        {
            img.raycastTarget = true;
            img.gameObject.AddComponent<ClickRelay>().OnClick = () => { if (sound != null) _sfx.Play(sound); onClick(); };
            img.gameObject.AddComponent<Hover>();
            return img;
        }

        /// <summary>Наведение на карту или флаг — приподнимается на 2 px.</summary>
        private void Lift(Image img, float x, float y)
        {
            var h = img.GetComponent<Hover>();
            _miniRefresh.Add(() => { if (img != null) Ui.Move(img, x, y - (h.In ? 2 : 0)); });
        }

        private void BuildMini()
        {
            Ui.Clear(_miniRoot);
            _miniRefresh.Clear();
            var g = Game;
            var c = g.Current;
            if (c == null || g.Mode != Mode.Mini) return;
            var r = _miniRoot;
            const float MW = 240;
            _ui.Image("Bg", r, "pixel", 0, 0, MW, 137, Ui.Night, true);
            void Title(string s) => _ui.Label("Title", r, s, 0, 2, MW, 12, Ui.Gold, TextAnchor.UpperCenter);
            switch (g.Mini)
            {
                case Mini.CardColor:
                {
                    Title(U("cardTitle"));
                    _ui.Label("Hint", r, U("cardHint"), 0, 14, MW, 12, Ui.PhosDim, TextAnchor.UpperCenter);
                    // Только карты нужного цвета — без подписей; сетка 2×2 по центру экрана терминала
                    var colors = g.CardColors;
                    var all = Content.G["cardColors"].Strings();
                    for (int i = 0; i < colors.Count; i++)
                    {
                        string col = colors[i];
                        int art = Mathf.Max(0, all.IndexOf(col));
                        var img = Clickable(_ui.Image2("Card" + i, r, "card-" + art, 0, 0), () => Game.ChooseCardColor(col));
                        var sz = img.rectTransform.sizeDelta;
                        float gap = 10, gx = (MW - sz.x * 2 - gap) / 2, gy = 30;
                        float x = gx + (i % 2) * (sz.x + gap), y = gy + (i / 2) * (sz.y + 8);
                        Ui.Move(img, x, y);
                        Lift(img, x, y);
                        _targets["color" + i] = img.rectTransform;
                    }
                    break;
                }
                case Mini.Cash:
                {
                    Title(U("cashTitle"));
                    var den = g.Denoms;
                    var badges = new List<(int d, Image img, Text t)>();
                    for (int i = 0; i < den.Count; i++)
                    {
                        int d = den[i];
                        float x = 4 + (i % 2) * 68, y = 16 + (i / 2) * 40;
                        var img = Clickable(_ui.Image2("N" + d, r, "note-" + d, x, y), () => Game.CashAdd(d), "cash");
                        _ui.Label("D", img.transform, Txt.Money(d), 24, 10, 36, 12, Ui.Ink, TextAnchor.UpperRight);
                        // Сколько таких купюр уже в лотке — ярлычок на самой купюре
                        var badge = _ui.Image("Badge", img.transform, "tag_b3", img.rectTransform.sizeDelta.x - 22, -4, 24, 14);
                        var bt = _ui.Label("N", badge.transform, "", 0, 1, 24, 12, Ui.Ink, TextAnchor.UpperCenter);
                        badges.Add((d, badge, bt));
                        _targets["note" + i] = img.rectTransform;
                    }
                    _ui.Image("TrayBg", r, "panel_b3", 142, 16, 96, 92);
                    var need = _ui.Label("Need", r, "", 147, 21, 88, 40, Ui.Lamp);
                    var tray = _ui.Label("Tray", r, "", 147, 62, 88, 40, Ui.Phos);
                    var give = _ui.Button("Give", r, "green", U("cashGive"), 142, 112, 50, 20, Ui.Paper, () => { _sfx.Play("drawer"); Game.CashGive(); });
                    _ui.Button("Undo", r, "blue", "◂", 196, 112, 18, 20, Ui.Paper, () => Game.CashUndo());
                    var reset = _ui.Button("Reset", r, "red", "×", 218, 112, 20, 20, Ui.Paper, () => Game.CashReset());
                    var tip = reset.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = U("cashReset");
                    _targets["give"] = (RectTransform)give.transform;
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        Ui.SetText(need, Txt.Fill(U("cashNeed"), "sum", "\n" + Txt.Money(cc.Payout)));
                        Ui.SetText(tray, Txt.Fill(U("cashTray"), "sum", "\n" + Txt.Money(Game.CashSum)));
                        foreach (var (d, bimg, bt) in badges)
                        {
                            int k = Game.CashTray.Count(v => v == d);
                            Ui.Show(bimg, k > 0);
                            Ui.SetText(bt, "×" + k);
                        }
                        tray.color = Game.CashSum == cc.Payout ? Ui.Phos : Game.CashSum > cc.Payout ? Ui.Red : Ui.Fog;
                    });
                    break;
                }
                case Mini.Quiz:
                {
                    // Как в прототипе: страну игрок смотрит в заявлении, здесь — только варианты
                    Title(g.QuizCity ? U("quizTitleCity") : U("quizTitleFlag"));
                    _ui.Label("Q", r, g.QuizCity ? U("quizCity") : U("quizFlag"), 0, 16, MW, 12, Ui.PhosDim, TextAnchor.UpperCenter);
                    for (int i = 0; i < g.QuizOptions.Count; i++)
                    {
                        int k = i;
                        if (g.QuizCity)
                        {
                            var b = _ui.Button("O" + i, r, "blue", g.QuizLabels[i], 6 + (i % 2) * 116, 42 + (i / 2) * 32, 112, 24, Ui.Paper, () => Game.QuizPick(k));
                            _targets["quiz" + i] = (RectTransform)b.transform;
                        }
                        else
                        {
                            float x = 8 + i * 58, y = 50;
                            var img = Clickable(_ui.Image2("F" + i, r, "flag-" + g.QuizOptions[i], x, y), () => Game.QuizPick(k));
                            Lift(img, x, y);
                            _targets["quiz" + i] = img.rectTransform;
                        }
                    }
                    break;
                }
                case Mini.Memory:
                {
                    Title(U("memoryTitle"));
                    var left = _ui.Label("Left", r, "", 0, 122, MW, 12, Ui.PhosDim, TextAnchor.UpperCenter);
                    var imgs = new List<Image>();
                    for (int i = 0; i < g.MemoryCards.Count; i++)
                    {
                        int k = i;
                        var img = Clickable(_ui.Image("M" + i, r, "mem-back", 42 + (i % 4) * 42, 18 + (i / 4) * 52, 28, 34), () => Game.MemoryFlip(k), "page");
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
                    _ui.Label("Hint", r, U("counterHint"), 4, 14, 140, 12, Ui.PhosDim);
                    var stacks = new List<Image>();
                    for (int i = 0; i < c.Stacks.Count; i++)
                    {
                        int k = i;
                        var img = Clickable(_ui.Image2("S" + i, r, "stack", 4 + (i % 2) * 68, 27 + (i / 2) * 36), () => { if (Game.CounterBusy || Game.CounterWaiting) return; _sfx.Play("count"); Game.CounterFeed(k); }, null);
                        stacks.Add(img);
                        _targets["stack" + i] = img.rectTransform;
                    }
                    _ui.Image2("Machine", r, "machine", 144, 16);
                    var sum = _ui.Label("Sum", r, "", 152, 24, 80, 12, Ui.Phos, TextAnchor.UpperRight);
                    var fake = _ui.Label("Fake", r, U("counterFake"), 142, 84, 96, 24, Ui.Red, TextAnchor.UpperCenter);
                    var fin = _ui.Button("Finish", r, "green", U("counterFinish"), 142, 112, 54, 20, Ui.Paper, () => Game.CounterFinish());
                    var refuse = _ui.Button("Refuse", r, "red", U("refuse"), 198, 112, 40, 20, Ui.Paper, () => Game.ToggleRefuse());
                    _targets["counterFinish"] = (RectTransform)fin.transform;
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        for (int i = 0; i < stacks.Count; i++)
                        {
                            Ui.Show(stacks[i], !cc.Stacks[i].Scanned);
                            stacks[i].color = Game.CounterBusy ? new Color(0.55f, 0.55f, 0.6f) : Color.white; // пока машинка считает, пачки ждут
                        }
                        Ui.SetText(sum, Txt.Money(Game.CounterShown));
                        Ui.Show(fake, cc.Ejected != null);
                        Ui.Show(fin, Game.CounterWaiting);
                        Ui.Show(refuse, Game.CounterWaiting);
                    });
                    break;
                }
                case Mini.Inventory:
                {
                    Title(U("safeTitle"));
                    _ui.Label("Hint", r, U("safeHint"), 0, 14, MW, 12, Ui.PhosDim, TextAnchor.UpperCenter);
                    var items = new List<(int item, Image img)>();
                    for (int i = 0; i < c.BoxItems.Count; i++)
                    {
                        int item = c.BoxItems[i];
                        var img = Clickable(_ui.Image2("I" + i, r, "item" + item.ToString("00"), 4 + (i % 4) * 34, 28 + (i / 4) * 35), () => Game.SafePick(item));
                        var tip = img.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = g.SafeItemName(item);
                        items.Add((item, img));
                        _targets["item" + item] = img.rectTransform;
                    }
                    var tray = _ui.Image("Tray", r, "panel_b3", 142, 28, 96, 106);
                    foreach (var (_, img) in items) img.GetComponent<Tip>().Avoid = tray.rectTransform;
                    var list = _ui.Label("List", r, "", 146, 31, 90, 100, Ui.Phos);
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
    }
}
