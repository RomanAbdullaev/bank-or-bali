using BankOrBali.View;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    public class PixelScreenTests
    {
        [Test]
        public void ScreenIs16By9()
        {
            Assert.That(PixelScreen.Width * 9, Is.EqualTo(PixelScreen.Height * 16));
        }

        [Test]
        public void WholeScreenIsCenteredAtOrigin()
        {
            Assert.That(PixelScreen.CenterOf(0, 0, 640, 360), Is.EqualTo(Vector3.zero));
        }

        [Test]
        public void TopLeftCornerIsUpAndLeft()
        {
            Assert.That(PixelScreen.TopLeftOf(0, 0), Is.EqualTo(new Vector3(-320, 180, 0)));
        }

        [Test]
        public void MonitorCenterMatchesArtLayout()
        {
            // Экран терминала: 138–382 × 16–170 (docs/art.md)
            Assert.That(PixelScreen.CenterOf(138, 16, 382, 170), Is.EqualTo(new Vector3(-60, 87, 0)));
        }
    }
}
