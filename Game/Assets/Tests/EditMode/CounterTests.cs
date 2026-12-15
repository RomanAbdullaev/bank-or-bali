using System.IO;
using System.Linq;
using BankOrBali.Core;
using NUnit.Framework;

namespace BankOrBali.Tests
{
    /// <summary>Исходы у стойки для услуги «Открыть карту» — те же сценарии, что в tools/qa_week1.js.</summary>
    public class CounterTests
    {
        public static GameData LoadData() => new GameData(File.ReadAllText(Path.Combine("..", "data", "week1.json")));

        private Game _g;

        [SetUp]
        public void SetUp()
        {
            _g = new Game(LoadData(), 12345);
            _g.StartTestShift(3);
        }

        private Client Inject(string trick = null)
        {
            var c = _g.Factory.Generic("card");
            if (trick != null) _g.Factory.ApplyTrick(c, trick);
            _g.Queue.Insert(0, c);
            _g.CallNext(0);
            Assert.That(_g.Current, Is.SameAs(c));
            return c;
        }

        private void Fill(Client c)
        {
            _g.ClickField(c.Passport, "name");
            _g.ClickField(c.Passport, "number");
        }

        private void Refuse(params (Doc d, string key)[] clicks)
        {
            _g.ToggleRefuse();
            foreach (var (d, key) in clicks) _g.ClickField(d, key);
            _g.ConfirmRefuse();
        }

        [Test]
        public void HonestCardOk()
        {
            var c = Inject();
            _g.SelectOp("card");
            Fill(c);
            _g.Execute();
            Assert.That(_g.Mode, Is.EqualTo(Mode.CardColor));
            _g.ChooseCardColor(c.CardColor);
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Ok));
            Assert.That(_g.Stamp, Is.EqualTo(Stamp.Done));
            Assert.That(_g.Busy, Is.True);
        }

        [Test]
        public void WrongColorStillOk()
        {
            var c = Inject();
            _g.SelectOp("card");
            Fill(c);
            _g.Execute();
            _g.ChooseCardColor(_g.CardColors.First(x => x != c.CardColor));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Ok));
            Assert.That(_g.Speech, Does.StartWith("Я же просил"));
        }

        [Test]
        public void WrongFieldIsErrorWithoutStamp()
        {
            var c = Inject();
            _g.SelectOp("card");
            Fill(c);
            _g.Inputs["name"] = "Иван Иванов";
            _g.Execute();
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Error));
            Assert.That(_g.Stamp, Is.EqualTo(Stamp.None));
        }

        [Test]
        public void EmptyFieldsDoNotExecute()
        {
            var c = Inject();
            _g.SelectOp("card");
            _g.Execute();
            Assert.That(_g.Current, Is.SameAs(c));
            Assert.That(_g.NeedField, Is.EqualTo("name"));
            Assert.That(_g.TerminalHint, Does.Contain("заполните все поля"));
            Assert.That(_g.LastOutcome, Is.Null);
            Fill(c);
            _g.Execute();
            _g.ChooseCardColor(c.CardColor);
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Ok));
        }

        [Test]
        public void NoOperationChosen()
        {
            Inject();
            _g.Execute();
            Assert.That(_g.LastOutcome, Is.Null);
            Assert.That(_g.Toast, Is.EqualTo("Сначала выберите операцию."));
        }

        [Test]
        public void SignatureFraudExecutedIsFooled()
        {
            var c = Inject("signature");
            _g.SelectOp("card");
            Fill(c);
            _g.Execute();
            _g.ChooseCardColor(c.CardColor);
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Fooled));
            Assert.That(_g.Stamp, Is.EqualTo(Stamp.Done));
        }

        [Test]
        public void SignatureFraudRefusedBySignature()
        {
            var c = Inject("signature");
            Refuse((c.Passport, "sig"), (c.Form, "sig"));
            Assert.That(c.Passport.MarkOf("sig"), Is.EqualTo(Mark.Bad));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Caught));
            Assert.That(_g.Stamp, Is.EqualTo(Stamp.Refused));
        }

        [Test]
        public void PhotoFraudRefusedBySignatureIsWrong()
        {
            var c = Inject("photo");
            Refuse((c.Passport, "sig"), (c.Form, "sig"));
            Assert.That(c.Form.MarkOf("sig"), Is.EqualTo(Mark.Ok));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Wrong));
        }

        [Test]
        public void PhotoFraudRefusedByPhoto()
        {
            var c = Inject("photo");
            Refuse((c.Passport, "photo"));
            Assert.That(c.Passport.MarkOf("photo"), Is.EqualTo(Mark.Bad));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Caught));
        }

        [Test]
        public void ExpiredRefusedByDate()
        {
            var c = Inject("expired");
            Refuse((c.Passport, "expires"));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Caught));
        }

        [Test]
        public void HonestRefusedIsRefused()
        {
            var c = Inject();
            Refuse((c.Passport, "photo"));
            Assert.That(c.Passport.MarkOf("photo"), Is.EqualTo(Mark.Ok));
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Refused));
            Assert.That(_g.Stamp, Is.EqualTo(Stamp.Refused));
        }

        [Test]
        public void SuspiciousClientIsWrongReason()
        {
            Inject("signature");
            _g.ToggleRefuse();
            _g.ClickClient();
            _g.ConfirmRefuse();
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Wrong));
        }

        [Test]
        public void ConfirmWithoutReasonDoesNothing()
        {
            var c = Inject("signature");
            _g.ToggleRefuse();
            _g.ConfirmRefuse();
            Assert.That(_g.LastOutcome, Is.Null);
            Assert.That(_g.Current, Is.SameAs(c));
        }

        [Test]
        public void BackFromRefuseKeepsClient()
        {
            var c = Inject();
            _g.ToggleRefuse();
            _g.BackFromRefuse();
            Assert.That(_g.Mode, Is.EqualTo(Mode.Normal));
            Assert.That(_g.Current, Is.SameAs(c));
            _g.SelectOp("card");
            Fill(c);
            _g.Execute();
            _g.ChooseCardColor(c.CardColor);
            Assert.That(_g.LastOutcome, Is.EqualTo(Outcome.Ok));
        }

        [Test]
        public void SummaryLinesNameTheFraud()
        {
            var c = Inject("photo");
            Refuse((c.Passport, "sig"), (c.Form, "sig"));
            _g.Continue();
            var row = _g.SummaryRows.Single();
            Assert.That(row.Good, Is.False);
            Assert.That(row.Text, Is.EqualTo("отказ не по той причине — хулиган ушёл — чужое фото в паспорте"));
        }

        [Test]
        public void GeneratorDayHasExactTrickCount()
        {
            var list = _g.Factory.GenList(6, 2, new[] { "card" }, 4);
            Assert.That(list.Count, Is.EqualTo(6));
            Assert.That(list.Count(x => !x.Honest), Is.EqualTo(2));
            Assert.That(list.Select(x => x.Name).Distinct().Count(), Is.EqualTo(6));
        }
    }
}
