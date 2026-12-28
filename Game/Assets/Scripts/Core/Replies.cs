using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>
    /// Ответы клиентов на решения игрока (docs/stoika.md «Ответы клиентов»). Сначала — своя фраза персонажа, иначе — из колоды
    /// data/game.json → replies. Фраза из колоды не повторяется, пока колода не кончится; использованные хранит сохранение.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>Исход → своя реплика персонажа: первая непустая. Общие «ok» и «no» годятся и для хулигана.</summary>
        private static readonly Dictionary<string, string[]> OwnReply = new Dictionary<string, string[]>
        {
            { "ok", new[] { "ok" } }, { "fooled", new[] { "ok" } }, { "paid", new[] { "paid", "ok" } },
            { "no", new[] { "no" } }, { "caught", new[] { "no" } }, { "wrong", new[] { "wrong" } },
            { "err", new[] { "err" } }, { "left", new[] { "left" } },
            { "dealSoft", new[] { "deal" } }, { "dealFraud", new[] { "deal" } },
            { "angry", new[] { "bribeNo" } }, { "offended", new[] { "bribeNo" } },
        };

        /// <summary>Последняя фраза каждой колоды: после перемешивания она не выпадет сразу.</summary>
        private readonly Dictionary<string, int> _lastLine = new Dictionary<string, int>();

        private string Reply(Client c, string kind)
        {
            if (OwnReply.TryGetValue(kind, out var keys))
                foreach (var k in keys) if (c.Line(k).Length > 0) return c.Line(k);
            var node = C.G["replies"][kind];
            string key = kind;
            if (kind == "ok") { node = node[c.Service]; key += "." + c.Service; }
            return Txt.Fill(Deck(key, node.Strings()), "color", c.CardColor ?? "");
        }

        /// <summary>Фраза, которой ещё не было. Все прозвучали — колода начинается заново.</summary>
        private string Deck(string key, IReadOnlyList<string> lines)
        {
            if (lines.Count == 0) return "";
            string Id(int i) => key + "#" + i;
            var free = Enumerable.Range(0, lines.Count).Where(i => !S.UsedLines.Contains(Id(i))).ToList();
            if (free.Count == 0)
            {
                free = Enumerable.Range(0, lines.Count).ToList();
                foreach (var i in free) S.UsedLines.Remove(Id(i));
                if (free.Count > 1 && _lastLine.TryGetValue(key, out int last)) free.Remove(last);
            }
            int n = _r.Pick(free);
            S.UsedLines.Add(Id(n));
            _lastLine[key] = n;
            return lines[n];
        }
    }
}
