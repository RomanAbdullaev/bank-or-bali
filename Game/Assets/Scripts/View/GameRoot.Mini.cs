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
            img.gameObject.AddComponent<ClickRelay>().OnClick = () => { _sfx.Play(sound); onClick(); };
            img.gameObject.AddComponent<Hover>();
            return img;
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
                    var colors = g.CardColors;
                    for (int i = 0; i < colors.Count; i++)
                    {
                        string col = colors[i];
                        float x = 8 + (i % 2) * 116, y = 30 + (i / 2) * 54;
                        var img = Clickable(_ui.Image2("Card" + i, r, "card-" + i, x, y), () => Game.ChooseCardColor(col));
                        _ui.Label("N", r, col, x + 74, y + 16, 40, 12, Ui.Phos);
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
                        float x = 4 + (i % 2) * 68, y = 16 + (i / 2) * 40;
                        var img = Clickable(_ui.Image2("N" + d, r, "note-" + d, x, y), () => Game.CashAdd(d), "coin");
                        _ui.Label("D", img.transform, Txt.Money(d), 24, 10, 36, 12, Ui.Ink, TextAnchor.UpperRight);
                        _targets["note" + i] = img.rectTransform;
                    }
                    _ui.Image("TrayBg", r, "panel_b3", 142, 16, 96, 92);
                    var need = _ui.Label("Need", r, "", 146, 19, 90, 24, Ui.Lamp);
                    var tray = _ui.Label("Tray", r, "", 146, 44, 90, 62, Ui.Phos);
                    var give = _ui.Button("Give", r, "green", U("cashGive"), 142, 112, 50, 20, Ui.Paper, () => Game.CashGive());
                    _ui.Button("Undo", r, "blue", "◂", 196, 112, 18, 20, Ui.Paper, () => Game.CashUndo());
                    var reset = _ui.Button("Reset", r, "red", "×", 218, 112, 20, 20, Ui.Paper, () => Game.CashReset());
                    var tip = reset.gameObject.AddComponent<Tip>(); tip.Root = this; tip.Text = U("cashReset");
                    _targets["give"] = (RectTransform)give.transform;
                    var cc = c;
                    _miniRefresh.Add(() =>
                    {
                        Ui.SetText(need, Txt.Fill(U("cashNeed"), "sum", Txt.Money(cc.Payout)));
                        var groups = Game.CashTray.GroupBy(v => v).OrderByDescending(x => x.Key).Select(x => Txt.Money(x.Key) + "×" + x.Count());
                        Ui.SetText(tray, Txt.Fill(U("cashTray"), "sum", Txt.Money(Game.CashSum)) + "\n" + string.Join("\n", groups.Take(4)));
                        tray.color = Game.CashSum == cc.Payout ? Ui.Phos : Game.CashSum > cc.Payout ? Ui.Red : Ui.Fog;
                    });
                    break;
                }
                case Mini.Quiz:
                {
                    Title(g.QuizCity ? U("quizCity") : U("quizFlag"));
                    var country = Content.Country(c.Country);
                    _ui.Label("Q", r, country.Name, 0, 16, MW, 12, Ui.Phos, TextAnchor.UpperCenter);
                    for (int i = 0; i < g.QuizOptions.Count; i++)
                    {
                        int k = i;
                        var opt = Content.Country(g.QuizOptions[i]);
                        if (g.QuizCity)
                        {
                            var b = _ui.Button("O" + i, r, "blue", opt.Capital, 6 + (i % 2) * 116, 40 + (i / 2) * 30, 112, 22, Ui.Paper, () => Game.QuizPick(k));
                            _targets["quiz" + i] = (RectTransform)b.transform;
                        }
                        else
                        {
                            var img = Clickable(_ui.Image2("F" + i, r, "flag-" + opt.Id, 6 + i * 58, 52), () => Game.QuizPick(k));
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
                        var img = Clickable(_ui.Image("M" + i, r, "mem-back", 42 + (i % 4) * 42, 18 + (i / 4) * 52, 28, 34), () => Game.MemoryFlip(k));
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
                        var img = Clickable(_ui.Image2("S" + i, r, "stack", 4 + (i % 2) * 68, 27 + (i / 2) * 36), () => Game.CounterFeed(k), "coin");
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
                    _ui.Image("Tray", r, "panel_b3", 142, 28, 96, 106);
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
