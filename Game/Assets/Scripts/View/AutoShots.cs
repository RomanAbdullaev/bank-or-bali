using System;
using System.Collections;
using System.IO;
using System.Linq;
using BankOrBali.Core;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

namespace BankOrBali.View
{
    /// <summary>
    /// Самопроверка собранной игры: с аргументом -bob-shots &lt;папка&gt; игра проходит ключевые состояния понедельника
    /// через Core и снимает экран в PNG, затем закрывается. Без аргумента ничего не делает.
    /// </summary>
    public sealed class AutoShots : MonoBehaviour
    {
        private string _dir;

        private void Start()
        {
            var args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args, "-bob-shots");
            if (i < 0 || i + 1 >= args.Length) { enabled = false; return; }
            _dir = args[i + 1];
            Directory.CreateDirectory(_dir);
            StartCoroutine(Run());
        }

        private IEnumerator Shot(string name)
        {
            yield return null;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, name + ".png"));
            yield return null;
        }

        /// <summary>Луч в центр элемента там, где его видит игрок: попадает ли клик в этот элемент.</summary>
        private static string Hit(GameRoot root, string id)
        {
            var rt = root.Target(id);
            if (rt == null) return $"FAIL {id}: нет элемента";
            var world = rt.TransformPoint(rt.rect.center);
            Vector2 screen = root.Camera.WorldToScreenPoint(world);
            var hits = new List<RaycastResult>();
            EventSystem.current.RaycastAll(new PointerEventData(EventSystem.current) { position = screen }, hits);
            if (hits.Count == 0) return $"FAIL {id}: луч в {screen} ни во что не попал";
            var top = hits[0].gameObject.transform;
            bool ok = top == rt || top.IsChildOf(rt);
            return $"{(ok ? "OK" : "FAIL")} {id}: экран {screen}, попал в {top.name}";
        }

        private IEnumerator Run()
        {
            var root = FindAnyObjectByType<GameRoot>();
            yield return new WaitForSeconds(0.5f);
            var g = root.Game;
            yield return Shot("01-title");
            g.Begin();
            yield return Shot("02-briefing");
            g.BriefingDone();
            yield return Shot("03-lesson-card");
            yield return null;
            var report = new List<string>();
            foreach (var id in new[] { "op:card", "do", "refuse", "passport", "passport:name", "passport:number", "passport:sig", "form:sig" })
                report.Add(Hit(root, id));
            File.WriteAllLines(Path.Combine(_dir, "raycast.txt"), report);
            foreach (var line in report) Debug.Log("[BankOrBali] " + line);
            g.Next(); g.Next(); g.Next();
            g.SelectOp("card");
            var c = g.Current;
            g.ClickField(c.Passport, "name");
            g.ClickField(c.Passport, "number");
            yield return Shot("04-lesson-filled");
            g.Execute();
            yield return Shot("05-card-color");
            g.ChooseCardColor("чёрный");
            yield return Shot("06-stamp");
            g.Next();
            g.Next(); g.Next();
            g.ToggleRefuse();
            c = g.Current;
            g.ClickField(c.Passport, "sig");
            g.ClickField(c.Form, "sig");
            yield return Shot("07-refuse-loupe");
            g.ConfirmRefuse();
            g.Next();
            yield return Shot("08-queue");
            g.CallNext(0);
            g.SelectOp("card");
            g.Execute();
            yield return Shot("09-empty-fields");
            while (g.Phase == Phase.Shift)
            {
                if (g.Current == null) g.CallNext(0);
                c = g.Current;
                g.SelectOp("card");
                g.ClickField(c.Passport, "name");
                g.ClickField(c.Passport, "number");
                g.Execute();
                g.ChooseCardColor(c.CardColor);
                g.Continue();
            }
            yield return Shot("10-lunch");
            g.LunchDone();
            while (g.Phase == Phase.Shift)
            {
                if (g.Current == null) g.CallNext(0);
                c = g.Current;
                g.ToggleRefuse();
                g.ClickField(c.Passport, "photo");
                g.ConfirmRefuse();
                g.Continue();
            }
            yield return Shot("11-summary");
            yield return new WaitForSeconds(0.3f);
            Application.Quit();
        }
    }
}
