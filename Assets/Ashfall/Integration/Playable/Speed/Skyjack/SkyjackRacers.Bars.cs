#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // 0.3.1: a rival you are shooting shows a bar under its name. Empty: it spins out (ApplyHit), and the bar is full again.
    // It is there only while it matters, so a clean race stays clean.
    internal sealed partial class SkyjackRacers
    {
        const float BarWide = 1.7f, BarTall = .15f, BarDrop = .44f;

        void BarsBuild()
        {
            foreach (var r in All)
            {
                float w = BarWide * .5f, h = BarTall * .5f, e = .045f;
                Flat(-w - e, -h - e, w + e, h + e, 0xf4ecd8); Flat(-w - .012f, -h - .012f, w + .012f, h + .012f, 0x171416, -.004f);
                r.BarBack = B.Bake("Racer bar", new Vector3(0, -BarDrop, 0), r.Tag.transform);
                Flat(0, -h, 1, h, r.Colour, -.008f);
                r.BarFill = B.Bake("Racer bar fill", new Vector3(-w, 0, 0), r.BarBack);
                r.BarBack.gameObject.SetActive(false);
            }
        }

        void Flat(float x0, float y0, float x1, float y1, int colour, float z = 0) =>
            B.Quad(new Vector3(x0, y0, z), new Vector3(x0, y1, z), new Vector3(x1, y1, z), new Vector3(x1, y0, z), colour);

        void Bar(Racer r, float dt)
        {
            r.BarHold -= dt; r.Struck -= dt;
            bool show = (r.BarHold > 0 || r.Wound > 0) && r.Finish < 0;
            if (r.BarBack.gameObject.activeSelf != show) r.BarBack.gameObject.SetActive(show);
            if (!show) return;
            float left = r.Immune > 0 && r.Wound <= 0 ? 0 : 1 - Mathf.Clamp01(r.Wound / LimitOf(r)), kick = Mathf.Clamp01(r.Struck / .22f);
            r.BarFill.localScale = new Vector3(Mathf.Max(.001f, left * BarWide), 1, 1);
            r.BarBack.localScale = new Vector3(1 + .10f * kick, 1 + .9f * kick, 1);
        }

        /// <summary>How much of a rival's bar is left, 0 to 1 (smoke tests).</summary>
        internal static float BarLeft(Racer r) => 1 - Mathf.Clamp01(r.Wound / LimitOf(r));
    }
}
#endif
