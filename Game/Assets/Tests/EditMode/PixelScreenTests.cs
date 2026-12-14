using BankOrBali.View;
using NUnit.Framework;
using UnityEngine;

namespace BankOrBali.Tests
{
    public class PixelScreenTests
    {
        [Test]
        public void WholeScreenIsCenteredAtOrigin()
        {
            Assert.That(PixelScreen.CenterOf(0, 0, 640, 480), Is.EqualTo(Vector3.zero));
        }

        [Test]
        public void TopLeftCornerIsUpAndLeft()
        {
            Assert.That(PixelScreen.TopLeftOf(0, 0), Is.EqualTo(new Vector3(-320, 240, 0)));
        }

        [Test]
        public void MemoCenterMatchesArtLayout()
        {
            // Памятка дня: 225–451 × 4–126 (docs/art.md)
            Assert.That(PixelScreen.CenterOf(225, 4, 451, 126), Is.EqualTo(new Vector3(18, 175, 0)));
        }
    }
}
