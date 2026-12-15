using System;
using System.Collections.Generic;
using System.Linq;

namespace BankOrBali.Core
{
    /// <summary>Клиенты учебной недели: заданные (data/week1.json → days) и из генератора; подвохи — как w1Trick в прототипе.</summary>
    public sealed class ClientFactory
    {
        private readonly GameData _data;
        private readonly Rng _rng;
        private int _ids;

        public ClientFactory(GameData data, Rng rng) { _data = data; _rng = rng; }

        public DateTime Today { get; set; }

        public string GuessGender(string name)
        {
            var words = (name ?? "").ToLowerInvariant().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            string[] femEnds = { "ова", "ева", "ёва", "ина", "ына", "ская", "цкая" };
            if (words.Any(w => femEnds.Any(w.EndsWith))) return "f";
            var maleA = _data["maleNamesOnA"].Strings();
            return words.Any(w => (w.EndsWith("а") || w.EndsWith("я")) && !maleA.Contains(w)) ? "f" : "m";
        }

        public string RandomFace(string gender) => gender + _rng.Int(_data.FaceCount(gender)).ToString("00");

        /// <summary>Другое лицо того же пола — для подвоха «чужое фото».</summary>
        public string OtherFace(string face, string gender)
        {
            int n = _data.FaceCount(gender);
            for (int k = 0; k < 20; k++)
            {
                var f = gender + _rng.Int(n).ToString("00");
                if (f != face) return f;
            }
            return face == gender + "00" ? gender + "01" : gender + "00";
        }

        private string PassportNumber() => "AB" + (1000000 + _rng.Int(8999999));

        private Doc MakePassport(string name, string gender, string face)
        {
            var p = new Doc(DocKind.Passport) { Face = face };
            int age = 18 + _rng.Int(60);
            p["name"] = name;
            p["birth"] = Txt.Date(Today.AddDays(-(age * 365 + _rng.Int(360))));
            p["sex"] = gender == "f" ? "Ж" : "М";
            p["number"] = PassportNumber();
            p["expires"] = Txt.Date(Today.AddDays(300 + _rng.Int(2500)));
            return p;
        }

        /// <summary>Клиент из генератора (genericClient без осложнений). Пока — услуга «Открыть карту».</summary>
        public Client Generic(string service, ICollection<string> takenNames = null)
        {
            var c = GenericRaw(service, takenNames);
            Genderize(c);
            return c;
        }

        private Client GenericRaw(string service, ICollection<string> takenNames)
        {
            var names = _data["names"].Strings();
            string name = _rng.Pick(names);
            for (int k = 0; k < 20 && takenNames != null && takenNames.Contains(name); k++) name = _rng.Pick(names);
            takenNames?.Add(name);
            string gender = GuessGender(name);
            var c = new Client { Id = "gen" + (++_ids), Name = name, Gender = gender, Face = RandomFace(gender), Service = service };
            var p = MakePassport(name, gender, c.Face);
            c.Docs.Add(p);
            if (service == "card")
            {
                c.CardColor = _rng.Pick(_data["cardColors"].Strings());
                var form = new Doc(DocKind.Form);
                form["service"] = "card";
                form["name"] = name;
                c.Docs.Add(form);
                c.Expected["name"] = name;
                c.Expected["passport"] = p["number"];
            }
            else throw new NotSupportedException("Услуга пока не перенесена в Unity: " + service);

            var lines = _data["lines"];
            string hello = _rng.Pick(lines["hello"][service].Strings());
            c.Lines["hello"] = Txt.Fill(hello, "color", Txt.Fill(lines["color"].Str, "color", c.CardColor)).Trim();
            c.Lines["ask"] = _rng.Pick(lines["smooth"].Strings());
            c.Lines["ok"] = _rng.Pick(lines["ok"].Strings());
            c.Lines["no"] = _rng.Pick(lines["no"].Strings());
            c.Lines["err"] = _rng.Pick(lines["err"].Strings());
            MatchSignatures(c);
            return c;
        }

        /// <summary>Заданный клиент недели (w1c): имя на стойке, имя в паспорте (pass), лицо, реплики, подвох, урок.</summary>
        public Client Scripted(JNode o)
        {
            string svc = o["svc"].Str ?? "card";
            var c = GenericRaw(svc, null);
            c.Id = "w1_" + (++_ids);
            string pname = o["pass"].Str ?? o["name"].Str;
            c.Name = o["name"].Str;
            c.Gender = o["g"].Str ?? GuessGender(pname);
            c.Face = o["face"].Str ?? RandomFace(c.Gender);
            var p = c.Passport;
            p["name"] = pname;
            p.Face = c.Face;
            p["sex"] = c.Gender == "f" ? "Ж" : "М";
            var f = c.Form;
            if (f != null) f["name"] = pname;
            if (c.Expected.ContainsKey("name")) c.Expected["name"] = pname;
            if (svc == "card" && o["color"].Str != null) c.CardColor = o["color"].Str;

            string lesson = o["lesson"].Str;
            string hello = o["hello"].Str ?? "";
            if (svc == "card" && lesson == null) hello += " " + Txt.Fill(_data["lines"]["color"].Str, "color", c.CardColor);
            c.Lines["hello"] = hello;
            c.Lines["ask"] = o["ask"].Str ?? _rng.Pick(_data["lines"]["smooth"].Strings());
            if (o["q2"].Str != null) c.Lines["q2"] = o["q2"].Str;
            if (o["trick"].Str != null) ApplyTrick(c, o["trick"].Str);
            if (lesson != null)
            {
                c.Lesson = lesson;
                c.AnyColor = true;
                var end = _data["lessons"][lesson]["end"].Strings();
                if (end.Count > 0) c.Lines["ok"] = c.Lines["no"] = end[0];
            }
            Genderize(c);
            return c;
        }

        /// <summary>Подвох (w1Trick): клиент становится хулиганом с поддельной подписью, чужим фото или просроченным паспортом.</summary>
        public void ApplyTrick(Client c, string trick)
        {
            var p = c.Passport;
            var f = c.Form;
            c.Honest = false;
            c.Fraud = trick;
            switch (trick)
            {
                case "signature":
                    if (f != null)
                    {
                        int n = _data.SignatureCount;
                        f.Sig = (p.Sig + 1 + _rng.Int(n - 1)) % n;
                    }
                    break;
                case "photo":
                    p.Face = OtherFace(c.Face, c.Gender);
                    break;
                case "expired":
                    p["expires"] = Txt.Date(Today.AddDays(-(30 + _rng.Int(300))));
                    break;
                default:
                    throw new NotSupportedException("Подвох пока не перенесён в Unity: " + trick);
            }
        }

        private void MatchSignatures(Client c)
        {
            int sig = _rng.Int(_data.SignatureCount);
            foreach (var d in c.Docs) d.Sig = sig;
        }

        private static void Genderize(Client c)
        {
            foreach (var k in c.Lines.Keys.ToList()) c.Lines[k] = Txt.Genderize(c.Lines[k], c.Gender);
        }

        /// <summary>Генератор дня (w1GenList): n клиентов по кругу услуг, из них nTricks с подвохами, пройденными к этому дню.</summary>
        public List<Client> GenList(int n, int nTricks, IReadOnlyList<string> services, int trickDay)
        {
            var pool = _data["tricks"][trickDay.ToString()];
            var order = Enumerable.Range(0, n).Select(i => i < nTricks).ToList();
            _rng.Shuffle(order);
            var taken = new HashSet<string>();
            var list = new List<Client>();
            for (int i = 0; i < n; i++)
            {
                string svc = services[i % services.Count];
                var c = Generic(svc, taken);
                var tricks = pool[svc].Strings();
                if (order[i] && tricks.Count > 0) ApplyTrick(c, _rng.Pick(tricks));
                list.Add(c);
            }
            _rng.Shuffle(list);
            return list;
        }
    }
}
