using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace BankOrBali.Core
{
    /// <summary>
    /// Небольшой разбор JSON без зависимостей: объект → Dictionary&lt;string, object&gt;, массив → List&lt;object&gt;,
    /// число → double, строка, bool, null. Хватает для data/*.json.
    /// </summary>
    public static class Json
    {
        public static object Parse(string text)
        {
            var p = new Parser(text);
            p.SkipWs();
            var v = p.Value();
            p.SkipWs();
            if (!p.End) throw p.Error("лишние символы после JSON");
            return v;
        }

        private sealed class Parser
        {
            private readonly string _s;
            private int _i;

            public Parser(string s) { _s = s ?? throw new ArgumentNullException(nameof(s)); }
            public bool End => _i >= _s.Length;

            public FormatException Error(string what)
            {
                int line = 1;
                for (int k = 0; k < _i && k < _s.Length; k++) if (_s[k] == '\n') line++;
                return new FormatException($"JSON, строка {line}: {what}");
            }

            public void SkipWs()
            {
                while (_i < _s.Length && char.IsWhiteSpace(_s[_i])) _i++;
            }

            public object Value()
            {
                if (End) throw Error("неожиданный конец");
                char c = _s[_i];
                switch (c)
                {
                    case '{': return Obj();
                    case '[': return Arr();
                    case '"': return Str();
                    case 't': Lit("true"); return true;
                    case 'f': Lit("false"); return false;
                    case 'n': Lit("null"); return null;
                    default:
                        if (c == '-' || (c >= '0' && c <= '9')) return Num();
                        throw Error($"неожиданный символ '{c}'");
                }
            }

            private void Lit(string word)
            {
                if (string.CompareOrdinal(_s, _i, word, 0, word.Length) != 0) throw Error("ожидалось " + word);
                _i += word.Length;
            }

            private Dictionary<string, object> Obj()
            {
                var d = new Dictionary<string, object>();
                _i++;
                SkipWs();
                if (_s[_i] == '}') { _i++; return d; }
                while (true)
                {
                    SkipWs();
                    if (End || _s[_i] != '"') throw Error("ожидался ключ");
                    string k = Str();
                    SkipWs();
                    if (End || _s[_i] != ':') throw Error("ожидалось ':'");
                    _i++;
                    SkipWs();
                    d[k] = Value();
                    SkipWs();
                    if (End) throw Error("незакрытый объект");
                    if (_s[_i] == ',') { _i++; continue; }
                    if (_s[_i] == '}') { _i++; return d; }
                    throw Error("ожидалось ',' или '}'");
                }
            }

            private List<object> Arr()
            {
                var a = new List<object>();
                _i++;
                SkipWs();
                if (_s[_i] == ']') { _i++; return a; }
                while (true)
                {
                    SkipWs();
                    a.Add(Value());
                    SkipWs();
                    if (End) throw Error("незакрытый массив");
                    if (_s[_i] == ',') { _i++; continue; }
                    if (_s[_i] == ']') { _i++; return a; }
                    throw Error("ожидалось ',' или ']'");
                }
            }

            private string Str()
            {
                var sb = new StringBuilder();
                _i++;
                while (true)
                {
                    if (End) throw Error("незакрытая строка");
                    char c = _s[_i++];
                    if (c == '"') return sb.ToString();
                    if (c != '\\') { sb.Append(c); continue; }
                    if (End) throw Error("незакрытая строка");
                    char e = _s[_i++];
                    switch (e)
                    {
                        case '"': sb.Append('"'); break;
                        case '\\': sb.Append('\\'); break;
                        case '/': sb.Append('/'); break;
                        case 'b': sb.Append('\b'); break;
                        case 'f': sb.Append('\f'); break;
                        case 'n': sb.Append('\n'); break;
                        case 'r': sb.Append('\r'); break;
                        case 't': sb.Append('\t'); break;
                        case 'u':
                            if (_i + 4 > _s.Length) throw Error("обрывок \\u");
                            sb.Append((char)int.Parse(_s.Substring(_i, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                            _i += 4;
                            break;
                        default: throw Error($"неизвестная escape-последовательность \\{e}");
                    }
                }
            }

            private double Num()
            {
                int start = _i;
                if (_s[_i] == '-') _i++;
                while (_i < _s.Length && "0123456789.eE+-".IndexOf(_s[_i]) >= 0) _i++;
                return double.Parse(_s.Substring(start, _i - start), NumberStyles.Float, CultureInfo.InvariantCulture);
            }
        }
    }

    /// <summary>Удобный доступ к разобранному JSON: node["a"]["b"].Str, .Int, .List.</summary>
    public readonly struct JNode
    {
        public readonly object Raw;
        public JNode(object raw) { Raw = raw; }

        public static JNode Parse(string text) => new JNode(Json.Parse(text));

        public bool Exists => Raw != null;
        public JNode this[string key] => Raw is Dictionary<string, object> d && d.TryGetValue(key, out var v) ? new JNode(v) : default;
        public JNode this[int index] => Raw is List<object> a && index >= 0 && index < a.Count ? new JNode(a[index]) : default;

        public string Str => Raw as string;
        public int Int => Raw is double d ? (int)Math.Round(d) : 0;
        public bool Bool => Raw is bool b && b;
        public int Count => Raw is List<object> a ? a.Count : Raw is Dictionary<string, object> d ? d.Count : 0;

        public IEnumerable<JNode> Items
        {
            get
            {
                if (Raw is List<object> a) foreach (var x in a) yield return new JNode(x);
            }
        }

        public IEnumerable<KeyValuePair<string, JNode>> Fields
        {
            get
            {
                if (Raw is Dictionary<string, object> d) foreach (var kv in d) yield return new KeyValuePair<string, JNode>(kv.Key, new JNode(kv.Value));
            }
        }

        public List<string> Strings()
        {
            var r = new List<string>();
            foreach (var x in Items) if (x.Str != null) r.Add(x.Str);
            return r;
        }
    }
}
