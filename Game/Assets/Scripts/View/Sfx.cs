using System;
using System.Collections.Generic;
using UnityEngine;

namespace BankOrBali.View
{
    /// <summary>Временные звуки, синтезированные в коде (docs/tech.md «Звук»): клик, штамп, печать, монеты, ошибка, гул очереди.</summary>
    public sealed class Sfx : MonoBehaviour
    {
        public bool On = true;
        private AudioSource _src, _amb;
        private readonly Dictionary<string, AudioClip> _clips = new Dictionary<string, AudioClip>();
        private const int Rate = 22050;

        private void Awake()
        {
            _src = gameObject.AddComponent<AudioSource>();
            _amb = gameObject.AddComponent<AudioSource>();
            _amb.loop = true;
            _amb.volume = 0.06f;
            _clips["click"] = Make(0.04f, t => Sq(t, 900) * Env(t, 0.04f) * 0.25f);
            _clips["type"] = Make(0.02f, t => Noise() * Env(t, 0.02f) * 0.08f);
            _clips["stamp"] = Make(0.22f, t => (Noise() * 0.6f + Sq(t, 70) * 0.4f) * Env(t, 0.22f) * 0.5f);
            _clips["coin"] = Make(0.25f, t => Sq(t, t < 0.08f ? 1320 : 1760) * Env(t, 0.25f) * 0.18f);
            _clips["bad"] = Make(0.25f, t => Sq(t, 140 - t * 120) * Env(t, 0.25f) * 0.22f);
            _clips["ok"] = Make(0.18f, t => Sq(t, t < 0.09f ? 660 : 990) * Env(t, 0.18f) * 0.15f);
            _clips["uv"] = Make(0.15f, t => Mathf.Sin(2 * Mathf.PI * (300 + t * 1200) * t) * Env(t, 0.15f) * 0.2f);
            _amb.clip = Make(3f, t => (Noise() * 0.5f + Mathf.Sin(2 * Mathf.PI * 55 * t) * 0.5f) * 0.3f);
        }

        private static readonly System.Random Rnd = new System.Random(1);
        private static float Noise() => (float)(Rnd.NextDouble() * 2 - 1);
        private static float Sq(float t, float f) => Mathf.Sin(2 * Mathf.PI * f * t) >= 0 ? 1 : -1;
        private static float Env(float t, float len) => Mathf.Clamp01(1 - t / len) * Mathf.Clamp01(t * 400);

        private static AudioClip Make(float len, Func<float, float> f)
        {
            int n = Mathf.CeilToInt(len * Rate);
            var data = new float[n];
            for (int i = 0; i < n; i++) data[i] = f(i / (float)Rate);
            var clip = AudioClip.Create("sfx", n, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }

        public void Play(string name)
        {
            if (!On || !_clips.TryGetValue(name, out var c)) return;
            _src.PlayOneShot(c);
        }

        public void Ambience(bool play)
        {
            play &= On;
            if (play && !_amb.isPlaying) _amb.Play();
            if (!play && _amb.isPlaying) _amb.Stop();
        }
    }
}
