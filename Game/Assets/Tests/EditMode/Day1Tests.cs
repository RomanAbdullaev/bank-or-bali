using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;

namespace BankOrBali.Tests
{
    /// <summary>Понедельник учебной недели целиком: брифинг → уроки Палыча → клиенты → обед → клиенты → итог → вечер.</summary>
    public class Day1Tests
    {
        private Game _g;

        [SetUp]
        public void SetUp()
        {
            _g = new Game(CounterTests.LoadData(), 7);
            _g.Begin();
        }

        private void ServeHonestly()
        {
            var c = _g.Current;
            if (!c.Honest)
            {
                _g.ToggleRefuse();
                _g.ClickField(c.Passport, "sig");
                _g.ClickField(c.Form, "sig");
                _g.ConfirmRefuse();
            }
            else
            {
                _g.SelectOp("card");
                _g.ClickField(c.Passport, "name");
                _g.ClickField(c.Passport, "number");
                _g.Execute();
                _g.ChooseCardColor(c.CardColor);
            }
            Assert.That(_g.Busy, Is.True, c.Name);
            _g.Continue();
        }

        [Test]
        public void StartsWithBriefingAndMemo()
        {
            Assert.That(_g.Phase, Is.EqualTo(Phase.Briefing));
            Assert.That(_g.BriefingLines.Count, Is.EqualTo(3));
            Assert.That(_g.MemoLines[0], Is.EqualTo("Сегодня: 07.12.2026"));
            Assert.That(_g.Unlocked, Is.EqualTo(new[] { "card" }));
        }

        [Test]
        public void CardLessonStartsAutomaticallyAndGatesActions()
        {
            _g.BriefingDone();
            Assert.That(_g.Current.Lesson, Is.EqualTo("card"));
            Assert.That(_g.CanNext, Is.True);
            _g.SelectOp("card");
            Assert.That(_g.Op, Is.Null, "на шаге «Дальше» терминал не нажимается");
            Assert.That(_g.NudgeSeq, Is.EqualTo(1));
            _g.Next();
            _g.Next();
            _g.Next();
            Assert.That(_g.Speech, Does.Contain("Жми «Открыть карту»"));
            Assert.That(_g.Highlights, Does.Contain("op:card"));
            _g.Execute();
            Assert.That(_g.LastOutcome, Is.Null, "«Выполнить» на этом шаге не пускает");
            _g.SelectOp("card");
            Assert.That(_g.Speech, Does.Contain("Нажми имя и номер"));
            var c = _g.Current;
            _g.ClickField(c.Passport, "name");
            _g.ClickField(c.Passport, "number");
            Assert.That(_g.Speech, Does.Contain("Жми «Выполнить»"));
            _g.Execute();
            _g.ChooseCardColor("жёлтый");
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Ok));
            Assert.That(_g.Speech, Does.StartWith("Штамп — и человек счастлив"));
            Assert.That(_g.AwaitClick, Is.True);
            _g.Next();
            Assert.That(_g.Current.Lesson, Is.EqualTo("refuse"));
            Assert.That(_g.Results, Is.Empty, "уроки в итог дня не идут");
        }

        [Test]
        public void RefuseLessonNeedsBothSignatures()
        {
            _g.Lessons = false; // урок карты пропускаем: Палыч — обычный клиент
            _g.BriefingDone();
            _g.CallNext(0);
            ServeHonestly();
            _g.Lessons = true;
            _g.CallNext(0);
            var c = _g.Current;
            Assert.That(c.Lesson, Is.EqualTo("refuse"));
            _g.Next();
            _g.Next();
            _g.ToggleRefuse();
            Assert.That(_g.Speech, Does.StartWith("Это лупа"));
            _g.ClickField(c.Passport, "photo");
            Assert.That(c.Passport.MarkOf("photo"), Is.EqualTo(Mark.None), "на уроке лупа — только по подписи");
            _g.ClickField(c.Passport, "sig");
            _g.ClickField(c.Form, "sig");
            Assert.That(_g.Speech, Does.StartWith("Красная"));
            _g.ConfirmRefuse();
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Caught));
            _g.Next();
            Assert.That(_g.Current, Is.Null, "после уроков очередь ждёт приглашения");
            Assert.That(_g.Queue.Count, Is.EqualTo(3));
        }

        [Test]
        public void WholeMondayReachesExtraShift()
        {
            _g.Lessons = false;
            _g.BriefingDone();
            int served = 0;
            while (_g.Phase == Phase.Shift)
            {
                if (_g.Current == null) _g.CallNext(0);
                ServeHonestly();
                served++;
            }
            Assert.That(served, Is.EqualTo(5));
            Assert.That(_g.Phase, Is.EqualTo(Phase.Lunch));
            _g.LunchDone();
            while (_g.Phase == Phase.Shift)
            {
                if (_g.Current == null) _g.CallNext(0);
                ServeHonestly();
            }
            Assert.That(_g.Phase, Is.EqualTo(Phase.Summary));
            Assert.That(_g.SummaryRows.Count, Is.EqualTo(8));
            Assert.That(_g.SummaryRows.All(r => r.Good), Is.True);
            _g.SummaryDone();
            Assert.That(_g.Phase, Is.EqualTo(Phase.Evening));
            Assert.That(_g.EveningLine, Does.StartWith("Первый день"));
            _g.EveningDone();
            Assert.That(_g.Phase, Is.EqualTo(Phase.ExtraIntro));
            Assert.That(_g.Extra, Is.True);
            _g.BriefingDone();
            Assert.That(_g.Phase, Is.EqualTo(Phase.Shift));
            Assert.That(_g.Queue.Count, Is.EqualTo(3));
            Assert.That(_g.MemoLines[0], Is.EqualTo("Сегодня: 08.12.2026"));
        }
    }
}
