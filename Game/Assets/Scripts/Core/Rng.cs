using System.Collections.Generic;

namespace BankOrBali.Core
{
    /// <summary>Детерминированный генератор (mulberry32, как rng32 в прототипе): одинаковое зерно — одинаковая смена. Нужен тестам.</summary>
    public sealed class Rng
    {
        private uint _a;
        private readonly double? _fixed;

        public Rng(int seed) { _a = (uint)seed; }

        /// <summary>Генератор, который всегда отвечает одним числом: сверка с прототипом (tools/parity), где Math.random задан так же.</summary>
        public static Rng Fixed(double value) => new Rng(value);
        private Rng(double value) { _fixed = value; }

        /// <summary>Число в [0, 1).</summary>
        public double Next()
        {
            if (_fixed.HasValue) return _fixed.Value;
            unchecked
            {
                _a += 0x6D2B79F5;
                uint t = _a;
                t = (t ^ (t >> 15)) * (1 | t);
                t = (t + (t ^ (t >> 7)) * (61 | t)) ^ t;
                return (t ^ (t >> 14)) / 4294967296.0;
            }
        }

        /// <summary>Целое в [0, n).</summary>
        public int Int(int n) => n <= 0 ? 0 : (int)(Next() * n);

        public bool Chance(double p) => Next() < p;

        public T Pick<T>(IReadOnlyList<T> list) => list[Int(list.Count)];

        public void Shuffle<T>(IList<T> list)
        {
            for (int i = list.Count - 1; i > 0; i--)
            {
                int j = Int(i + 1);
                (list[i], list[j]) = (list[j], list[i]);
            }
        }
    }
}
