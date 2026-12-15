using System;
using System.Collections.Generic;

namespace BankOrBali.Core
{
    /// <summary>Данные учебной недели из data/week1.json.</summary>
    public sealed class GameData
    {
        public readonly JNode Root;

        public GameData(string json) { Root = JNode.Parse(json); }

        public JNode this[string key] => Root[key];

        public DateTime DateOfDay(int day)
        {
            var c = Root["calendar"];
            return new DateTime(c["year"].Int, c["month"].Int, 1).AddDays(c["day0"].Int - 1 + day);
        }

        public int FaceCount(string gender) => Root["faces"][gender].Int;
        public int SignatureCount => Math.Max(2, Root["signatures"].Int);

        public string ServiceName(string svc) => Root["services"][svc].Str ?? svc;
        public string FieldLabel(string field) => Root["fieldLabels"][field].Str ?? field;
        public List<string> ServiceFields(string svc) => Root["serviceFields"][svc].Strings();

        public List<string> Unlocked(int day)
        {
            var u = Root["unlocked"][Math.Max(1, Math.Min(5, day)).ToString()];
            return u.Exists ? u.Strings() : new List<string> { "card" };
        }

        public string Msg(string key) => Root["messages"][key].Str ?? key;
        public string ResultText(Outcome o) => Root["results"][OutcomeKey(o)].Str ?? OutcomeKey(o);
        public string FraudText(string fraud) => Root["frauds"][fraud ?? "other"].Str ?? Root["frauds"]["other"].Str;
        public string ReasonText(string reason) => Root["reasons"][reason].Str ?? reason;

        public static string OutcomeKey(Outcome o)
        {
            switch (o)
            {
                case Outcome.Ok: return "ok";
                case Outcome.Caught: return "caught";
                case Outcome.Fooled: return "fooled";
                case Outcome.Refused: return "refused";
                case Outcome.Error: return "error";
                case Outcome.Wrong: return "wrong";
                default: return "left";
            }
        }
    }
}
