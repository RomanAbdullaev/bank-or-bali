using System;
using System.Collections.Generic;
using UnityEngine;

namespace BankOrBali.View
{
    /// <summary>
    /// Звук, синтезированный в коде (docs/tech.md «Звук»): клики, печать, штамп, колокольчик вызова, шаги, бумага, купюры, конверт, голоса;
    /// фон стойки — дождь и гул зала (громкость — по погоде); в сценах и на титуле — тихая музыкальная петля.
    /// </summary>
    public sealed class Sfx : MonoBehaviour
    {
        private bool _on = true;
        public bool On { get => _on; set { _on = value; if (!value && _amb != null) { _amb.Stop(); _music.Stop(); } } }
        private AudioSource _src, _type, _voice, _amb, _music;
        private readonly Dictionary<string, AudioClip> _clips = new Dictionary<string, AudioClip>();
        private const int Rate = 22050;
        private static readonly System.Random Rnd = new System.Random(1);

        private void Awake()
        {
            _src = gameObject.AddComponent<AudioSource>();
            _type = gameObject.AddComponent<AudioSource>();
            _voice = gameObject.AddComponent<AudioSource>();
            _amb = gameObject.AddComponent<AudioSource>();
            _music = gameObject.AddComponent<AudioSource>();
            _amb.loop = true; _amb.volume = 0;
            _music.loop = true; _music.volume = 0;

            _clips["click"] = Make(0.05f, t => (Tri(t, 1200) * 0.6f + Tri(t, 2400) * 0.2f) * Env(t, 0.05f, 0.002f) * 0.3f);
            _clips["type"] = Make(0.035f, t => Sq(t, 620) * Env(t, 0.035f, 0.001f) * 0.05f);
            _clips["stamp"] = Make(0.3f, t => (Mathf.Sin(2 * Mathf.PI * (90 - t * 120) * t) * 0.8f + Noise() * Env(t, 0.06f, 0.001f) * 0.7f) * Env(t, 0.3f, 0.002f) * 0.6f);
            // «Благодарность»: конверт скользит по стойке, короткий шорох купюр внутри и хлопок ладони — тихо, чтобы никто не слышал
            _clips["envelope"] = Make(0.62f, t =>
                (t < 0.3f ? Hp() * Mathf.Sin(Mathf.PI * t / 0.3f) * 0.16f : 0)
                + (t > 0.3f && t < 0.46f ? Hp() * Mathf.Exp(-((t - 0.3f) % 0.04f) * 110) * 0.2f : 0)
                + (t > 0.48f ? (Sine(t - 0.48f, 120) * 0.5f + Noise() * 0.15f) * Mathf.Exp(-(t - 0.48f) * 45) * 0.45f : 0));
            _clips["bad"] = Make(0.28f, t => (Sq(t, 150 - t * 80) * 0.5f + Sq(t, 153 - t * 80) * 0.5f) * Env(t, 0.28f, 0.004f) * 0.14f);
            _clips["ok"] = Make(0.3f, t => (Tri(t, t < 0.1f ? 784 : 1175) + Sine(t, t < 0.1f ? 1568 : 2350) * 0.3f) * Env(t, 0.3f, 0.003f) * 0.2f);
            _clips["uv"] = Make(0.35f, t => (Sine(t, 220 + t * 300) * 0.5f + Sine(t, 440 + t * 600) * 0.3f + Noise() * 0.05f) * Env(t, 0.35f, 0.02f) * 0.22f);
            _clips["bell"] = Make(1.1f, t => (Sine(t, 1320) + Sine(t, 1980) * 0.5f + Sine(t, 3300) * 0.25f) * Mathf.Exp(-t * 4.5f) * Mathf.Clamp01(t * 600) * 0.2f);
            _clips["steps"] = Make(0.6f, t => Step(t, 0f) + Step(t, 0.28f));
            _clips["paper"] = Make(0.22f, t => Hp() * Env(t, 0.22f, 0.03f) * (0.6f + 0.4f * Mathf.Sin(t * 90)) * 0.16f);
            _clips["cash"] = Make(0.12f, t => Hp() * Env(t, 0.12f, 0.002f) * 0.22f);
            _clips["grab"] = Make(0.1f, t => Hp() * Env(t, 0.1f, 0.01f) * 0.14f);
            _clips["drop"] = Make(0.12f, t => (Hp() * 0.6f + Sine(t, 180) * 0.4f) * Env(t, 0.12f, 0.002f) * 0.2f);
            _clips["pop"] = Make(0.09f, t => Sine(t, 500 + t * 5000) * Env(t, 0.09f, 0.002f) * 0.12f);
            _clips["page"] = Make(0.06f, t => (Tri(t, 880) * 0.5f + Hp() * 0.3f) * Env(t, 0.06f, 0.002f) * 0.12f);

            // Терминал: клавиша вкладки, строка документа ушла в поле, «Выполнить» — треск обмена и два сигнала
            _clips["key"] = Make(0.07f, t => (Hp() * Env(t, 0.02f, 0.001f) * 0.5f + Sq(t, 980) * Env(t, 0.07f, 0.004f) * 0.12f) * 0.5f);
            _clips["pick"] = Make(0.06f, t => Tri(t, t < 0.025f ? 1050 : 1400) * Env(t, 0.06f, 0.002f) * 0.16f);
            _clips["exec"] = Make(0.42f, t => t < 0.22f
                ? Sq(t, 700 + 400 * ((int)(t * 45) * 7 % 5)) * 0.06f
                : Tri(t, t < 0.32f ? 988 : 1319) * Env(t - 0.22f, 0.2f, 0.004f) * 0.18f);
            // Деньги: счётная машинка — частые шлепки купюр; касса — лязг ящика и звонок
            _clips["count"] = Make(0.75f, t => (Hp() * Mathf.Exp(-(t % 0.045f) * 90) * 0.4f + Sine(t, 130) * 0.08f) * Mathf.Clamp01((0.75f - t) * 8) * 0.6f);
            _clips["drawer"] = Make(0.6f, t => (Noise() * Mathf.Exp(-t * 45) * 0.35f + Sine(t, 110) * Mathf.Exp(-t * 25) * 0.5f
                + (t > 0.09f ? (Sine(t, 2093) + Sine(t, 2637) * 0.6f) * Mathf.Exp(-(t - 0.09f) * 8) * 0.22f : 0)) * 0.6f);

            // Голоса: слоги-гласные двух тембров, высота — своя у каждого лица
            for (int v = 0; v < Formants.Length; v++)
            {
                _clips["voice-m" + v] = MakeVowel(125, 1f, Formants[v]);
                _clips["voice-f" + v] = MakeVowel(215, 1.17f, Formants[v]);
            }

            _amb.clip = MakeAmbience();
            _music.clip = MakeMusic();
        }

        // ---------- Синтез ----------
        private static float Noise() => (float)(Rnd.NextDouble() * 2 - 1);
        private static float _hpPrev, _hpOut;
        /// <summary>«Бумажный» шум: белый шум через простой фильтр высоких частот.</summary>
        private static float Hp() { float x = Noise(); _hpOut = 0.7f * (_hpOut + x - _hpPrev); _hpPrev = x; return _hpOut; }
        private static float Sine(float t, float f) => Mathf.Sin(2 * Mathf.PI * f * t);
        private static float Sq(float t, float f) => Mathf.Sin(2 * Mathf.PI * f * t) >= 0 ? 1 : -1;
        private static float Tri(float t, float f) { float p = t * f % 1f; return 4 * Mathf.Abs(p - 0.5f) - 1; }
        private static float Env(float t, float len, float attack) => Mathf.Clamp01(1 - t / len) * Mathf.Clamp01(t / Mathf.Max(0.0005f, attack));
        private static float Step(float t, float at)
        {
            float u = t - at;
            if (u < 0 || u > 0.12f) return 0;
            return (Sine(u, 70 - u * 200) * 0.7f + Noise() * 0.25f) * Mathf.Exp(-u * 40) * 0.35f;
        }

        // Первые две форманты гласных: а, э, и, о, у
        private static readonly (float f1, float f2)[] Formants = { (750, 1250), (530, 1800), (300, 2250), (480, 880), (330, 700) };
        private const string Vowels = "аяэеиыйоёуюaeiyou";
        private static readonly int[] VowelOf = { 0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 0, 1, 2, 2, 3, 4 };

        /// <summary>Короткий слог: гармоники голоса, усиленные вблизи двух формант гласной.</summary>
        private static AudioClip MakeVowel(float pitch, float tract, (float f1, float f2) v)
        {
            const float len = 0.1f;
            var amp = new List<(float f, float a)>();
            float sum = 0;
            for (int h = 1; h * pitch < 4000; h++)
            {
                float f = h * pitch;
                float Peak(float at, float w) { float d = (f - at * tract) / w; return 1f / (1f + d * d); }
                float a = (Peak(v.f1, 110) + 0.55f * Peak(v.f2, 160) + 0.04f) / Mathf.Sqrt(h);
                amp.Add((f, a)); sum += a * a;
            }
            float norm = 0.12f / Mathf.Sqrt(sum / 2); // у всех гласных одна громкость
            return Make(len, t =>
            {
                float s = 0;
                foreach (var (f, a) in amp) s += Sine(t, f) * a;
                return s * norm * Mathf.Clamp01(t / 0.012f) * Mathf.Clamp01((len - t) / 0.045f);
            });
        }

        private static AudioClip Make(float len, Func<float, float> f, string name = "sfx")
        {
            int n = Mathf.CeilToInt(len * Rate);
            var data = new float[n];
            for (int i = 0; i < n; i++) data[i] = f(i / (float)Rate);
            var clip = AudioClip.Create(name, n, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }

        /// <summary>Дождь по стеклу и гул зала: 4 с, петля без щелчка (края сведены).</summary>
        private static AudioClip MakeAmbience()
        {
            const float len = 4f;
            int n = (int)(len * Rate);
            var d = new float[n];
            float lp = 0, rumble = 0;
            var r = new System.Random(7);
            for (int i = 0; i < n; i++)
            {
                float x = (float)(r.NextDouble() * 2 - 1);
                lp += (x - lp) * 0.08f;                          // мягкий шум дождя
                rumble += (x - rumble) * 0.004f;                 // низкий гул зала
                float drop = r.NextDouble() < 0.0009 ? 0.6f : 0; // отдельные капли
                d[i] = lp * 0.5f + rumble * 2.2f + drop * (float)(r.NextDouble() - 0.5);
            }
            int fade = Rate / 4;
            for (int i = 0; i < fade; i++) { float k = i / (float)fade; d[i] = d[i] * k + d[n - fade + i] * (1 - k); }
            var cut = new float[n - fade];
            Array.Copy(d, cut, n - fade);
            var clip = AudioClip.Create("ambience", n - fade, 1, Rate, false);
            clip.SetData(cut, 0);
            return clip;
        }

        /// <summary>Тихая петля для сцен и титула: Am–F–C–G, мягкий пэд, арпеджио и бас, 84 удара в минуту.</summary>
        private static AudioClip MakeMusic()
        {
            const float bpm = 84;
            float beat = 60f / bpm;
            const int bars = 8;
            float len = bars * 4 * beat;
            int n = (int)(len * Rate);
            var d = new float[n];
            float[][] chords =
            {
                new[] { 220f, 261.63f, 329.63f }, new[] { 174.61f, 220f, 261.63f },
                new[] { 261.63f, 329.63f, 392f }, new[] { 196f, 246.94f, 293.66f },
            };
            float[] bass = { 110f, 87.31f, 130.81f, 98f };
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)Rate;
                int bar = (int)(t / (4 * beat)) % bars;
                int ch = (bar / 2) % 4;
                float inBar = t % (4 * beat);
                float pad = 0;
                foreach (var f in chords[ch]) pad += Tri(t, f) * 0.18f + Sine(t, f * 2) * 0.05f;
                float barEnv = Mathf.Clamp01(inBar / 0.4f) * Mathf.Clamp01((4 * beat - inBar) / 0.3f);
                pad *= 0.5f + 0.5f * barEnv;
                int eighth = (int)(t / (beat / 2));
                float et = t % (beat / 2);
                var cn = chords[ch];
                float arpF = cn[eighth % 3] * (eighth % 6 < 3 ? 2 : 4);
                float arp = Sine(t, arpF) * Mathf.Exp(-et * 9) * 0.22f;
                float bs = Sine(t, bass[ch]) * (0.5f + 0.5f * Mathf.Exp(-(t % beat) * 3)) * 0.35f;
                d[i] = (pad * 0.6f + arp + bs) * 0.5f;
            }
            var clip = AudioClip.Create("music", n, 1, Rate, false);
            clip.SetData(d, 0);
            return clip;
        }

        // ---------- Воспроизведение ----------
        public void Play(string name)
        {
            if (!_on || !_clips.TryGetValue(name, out var c)) return;
            if (name == "type")
            {
                _type.pitch = 0.9f + (float)Rnd.NextDouble() * 0.25f;
                _type.PlayOneShot(c);
                return;
            }
            _src.PlayOneShot(c);
        }

        // Высота голоса главных лиц; остальным — по имени лица
        private static readonly Dictionary<string, float> CastPitch = new Dictionary<string, float>
        { { "palych", 0.78f }, { "valya", 0.84f }, { "npc_tolik", 0.84f }, { "ilya", 1.12f }, { "granny", 1.2f }, { "c_granny", 1.2f } };
        private static readonly HashSet<string> FemaleFaces = new HashSet<string>
        { "valya", "granny", "c_granny", "npc_rimma", "npc_masha", "npc_mom", "npc_zina", "npc_neigh", "npc_friend2", "vip2" };
        private float _voiceNext;

        /// <summary>
        /// «Бормотание» говорящего: слог на гласную реплики. Тембр — по полу, высота — по лицу:
        /// у персонажа один голос везде. Честность клиента на голос не влияет — это не подсказка.
        /// </summary>
        public void Voice(string face, string gender, char ch, bool asking)
        {
            if (!_on) return;
            int v = Vowels.IndexOf(char.ToLowerInvariant(ch));
            if (v < 0 || Time.unscaledTime < _voiceNext) return;
            _voiceNext = Time.unscaledTime + 0.095f;
            bool female = gender != null ? gender == "f" : FemaleFaces.Contains(face) || (face.Length == 3 && face[0] == 'f');
            if (!CastPitch.TryGetValue(face, out float pitch))
            {
                int h = 17;
                foreach (char c in face) h = unchecked(h * 31 + c);
                pitch = 0.86f + (h & 1023) / 1023f * 0.32f;
            }
            _voice.Stop();
            _voice.clip = _clips[(female ? "voice-f" : "voice-m") + VowelOf[v]];
            _voice.pitch = pitch * (0.96f + (float)Rnd.NextDouble() * 0.08f) * (asking ? 1.15f : 1f);
            _voice.Play();
        }

        /// <summary>Фон стойки: дождь и гул; громче в непогоду (weather 0–4).</summary>
        public void Ambience(bool play, int weather = 3)
        {
            play &= _on;
            float target = play ? 0.04f + 0.03f * Mathf.Clamp(weather, 0, 4) : 0;
            _amb.volume = Mathf.MoveTowards(_amb.volume, target, Time.unscaledDeltaTime * 0.2f);
            if (play && !_amb.isPlaying) _amb.Play();
            if (!play && _amb.isPlaying && _amb.volume <= 0.001f) _amb.Stop();
        }

        /// <summary>Музыка — в сценах и на титуле; на стойке плавно уходит.</summary>
        public void Music(bool play)
        {
            play &= _on;
            float target = play ? 0.22f : 0;
            _music.volume = Mathf.MoveTowards(_music.volume, target, Time.unscaledDeltaTime * 0.25f);
            if (play && !_music.isPlaying) _music.Play();
            if (!play && _music.isPlaying && _music.volume <= 0.001f) _music.Pause();
        }
    }
}
