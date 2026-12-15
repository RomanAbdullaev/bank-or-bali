using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>Итог сценария сверки: те же поля, что пишет tools/parity/proto_trace.js по прототипу.</summary>
    public sealed class ParityTrace
    {
        public readonly List<string> Lines = new List<string>(), Toasts = new List<string>();
        public string Result;
        public double Rep, Patience;
        public int Money, Done;
        public bool Audit;

        /// <summary>Одна строка для сравнения с эталоном.</summary>
        public override string ToString() => "{\"lines\":[" + string.Join(",", Lines.Select(J)) + "],\"toasts\":[" + string.Join(",", Toasts.Select(J)) + "],\"result\":" + (Result == null ? "null" : J(Result))
            + ",\"rep\":" + N(Rep) + ",\"money\":" + Money + ",\"patience\":" + N(Patience) + ",\"done\":" + Done + ",\"audit\":" + (Audit ? "true" : "false") + "}";

        /// <summary>Эталон прототипа из tools/parity/expected.json.</summary>
        public static ParityTrace FromExpected(JNode e) => new ParityTrace
        {
            Result = e["result"].Str, Rep = e["rep"].Raw is double r ? r : 0, Money = e["money"].Int, Patience = e["patience"].Raw is double p ? p : 0,
            Done = e["done"].Int, Audit = e["audit"].Bool,
        }.With(e["lines"].Strings(), e["toasts"].Strings());

        private ParityTrace With(IEnumerable<string> lines, IEnumerable<string> toasts) { Lines.AddRange(lines); Toasts.AddRange(toasts); return this; }
        private static string J(string s) => "\"" + s.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\"";
        private static string N(double d) => d.ToString(CultureInfo.InvariantCulture);
    }

    /// <summary>
    /// Сверка с прототипом (tools/parity/scenarios.json): день, клиент, действия игрока → реплики, сообщения и числа.
    /// Случайность — постоянное число (как Math.random в прогоне прототипа), мини-игра — заданным исходом.
    /// </summary>
    public sealed partial class Game
    {
        private JNode _miniOverride;

        public ParityTrace RunScenario(JNode sc)
        {
            var t = new ParityTrace();
            double rand = sc["rand"].Raw is double d ? d : 0;
            int day = sc["day"].Int;
            S = new State { Seed = 1, Rep = sc["rep"].Exists ? sc["rep"].Int : C.N["rep"]["start"].Int, Money = sc["money"].Int, Day = day };
            S.Hero = new Hero { Gender = sc["gender"].Str == "f" ? "f" : "m", First = "Тест", Last = "Тестов", Face = "m00" };
            _flow.Clear();
            _r = Rng.Fixed(rand);
            F = new Factory(C, _r, S);
            Rules = F.MakeRules(day);
            Results.Clear(); _later.Clear(); _queue.Clear();
            Phase = Phase.Shift; Half = 0;
            _miniOverride = sc["mini"].Exists ? sc["mini"] : JNode.Parse("{}");
            var c = F.Scripted(sc["client"]);
            c.Patience = 100;
            _queue.Add(c);
            double rep0 = S.Rep; int money0 = S.Money;
            OnSpeech = l => t.Lines.Add(l);
            OnToast = m => t.Toasts.Add(m);
            NextClient();
            if (InLesson) { _steps = null; }
            foreach (var a in sc["actions"].Strings())
            {
                int k = a.IndexOf(':');
                string verb = k < 0 ? a : a.Substring(0, k), arg = k < 0 ? null : a.Substring(k + 1);
                switch (verb)
                {
                    case "ask": Ask(); break;
                    case "bribe": BribeOpen(); BribeTier(int.Parse(arg, CultureInfo.InvariantCulture)); break;
                    case "refuse": Mode = Mode.Refuse; Select(arg, null, "test", null); ConfirmRefuse(); break;
                    case "fill": Op = c.Service; Inputs.Clear(); foreach (var kv in c.Expected) Inputs[kv.Key] = kv.Value; break;
                    case "op": Op = arg; break;
                    case "input": { var p = arg.Split('='); Inputs[p[0]] = p[1]; break; }
                    case "uv": foreach (var b in c.Bills) b.Scanned = true; break;
                    case "do": Execute(); break;
                    default: throw new ArgumentException("действие? " + a);
                }
            }
            OnSpeech = null; OnToast = null;
            _miniOverride = default;
            t.Result = Results.Count > 0 ? ResultCode(Results[Results.Count - 1].Outcome) : null;
            t.Rep = Math.Round((S.Rep - rep0) * 1000) / 1000;
            t.Money = S.Money - money0;
            t.Patience = Math.Round(c.Patience * 1000) / 1000;
            t.Done = DoneToday;
            t.Audit = S.ForceCheck;
            return t;
        }

        /// <summary>Код итога — как res в прототипе.</summary>
        public static string ResultCode(Outcome o)
        {
            switch (o)
            {
                case Outcome.Ok: return "ok";
                case Outcome.Caught: return "caught";
                case Outcome.Fooled: return "fooled";
                case Outcome.Refused: return "refused";
                case Outcome.Error: return "error";
                case Outcome.Left: return "left";
                case Outcome.Wrong: return "wrong";
                case Outcome.Offended: return "offended";
                case Outcome.Angry: return "angry";
                case Outcome.Shadow: return "shadow";
                case Outcome.Sting: return "sting";
                default: return o.ToString().ToLowerInvariant();
            }
        }

        /// <summary>Сверка подменяет мини-игру её исходом: {} — пройдена, colorWrong — не тот цвет, fail — провал.</summary>
        private bool MiniOverridden(Client c)
        {
            if (!_miniOverride.Exists) return false;
            var m = _miniOverride;
            AfterMini(c, m["fail"].Str != null, m["colorWrong"].Bool);
            return true;
        }
    }
}
