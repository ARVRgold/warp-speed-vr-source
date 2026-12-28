#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // 0.5.5 ("that part of the map right there with all of the super tight rings ... it's a bit confusing"): which ring is yours, and where
    // the line goes after it. A white marker turns inside your next ring and flies ahead to the one after it when you are through; where
    // the line bends there, three arrows in the ring point the way. Rings from behind the bend stay hidden until you get there.
    internal sealed partial class SkyjackWorld
    {
        const float MarkFor = 15, FlyAhead = .32f, BendFrom = 20, HideBehind = 48;
        Transform mark, bend; int guided = -1; float ahead01 = 1, markSize, markSizeWas; Vector3 markWas, markNow; Quaternion turnWas, turnNow;

        void GuideBuild()
        {
            B.Carve = 0; B.Print = SkyjackMesh.Light; // signs, not scenery: as bright in the shade as in the sun
            B.Ring(O, Quaternion.identity, 13.35f, .42f, .5f, Toner, 48); // a dark edge, so that it reads before a bright sky as well
            B.Ring(O, Quaternion.identity, 12.85f, .82f, .62f, White, 16, .42f);
            mark = B.Bake("Your ring", O);
            for (int i = 0; i < 3; i++)
                for (int s = -1; s <= 1; s += 2)
                {
                    float y = 5.4f + i * 2.5f; // up is the way to go; an arm of an arrowhead each
                    var arm = new[] { V(0, y + 1.5f, 0), V(0, y + .1f, 0), V(s * 2.5f, y - 1.7f, 0), V(s * 2.5f, y - .3f, 0) };
                    Arrow_(arm, .34f, Toner, .0f); Arrow_(arm, 0, i == 2 ? Hot : i == 1 ? 0xff6fb4 : Moon, .06f);
                }
            bend = B.Bake("The way after it", O); B.Print = SkyjackMesh.Plain;
            mark.gameObject.SetActive(false); bend.gameObject.SetActive(false);
        }

        // Both faces: you see it from behind as well when you look back.
        void Arrow_(Vector3[] p, float grow, int color, float lift)
        {
            Vector3 mid = (p[0] + p[1] + p[2] + p[3]) * .25f; var q = new Vector3[4];
            for (int i = 0; i < 4; i++) { Vector3 d = p[i] - mid; q[i] = mid + d + d.normalized * grow; }
            for (int f = -1; f <= 1; f += 2) { Vector3 z = V(0, 0, f * (.05f + lift)); if (f < 0) B.Quad(q[0] + z, q[1] + z, q[2] + z, q[3] + z, color); else B.Quad(q[3] + z, q[2] + z, q[1] + z, q[0] + z, color); }
        }

        /// <summary>Rings further on are shown as long as the line runs on; what lies behind a bend would only mix with your own.</summary>
        bool RunsOn(int next, int i)
        {
            int n = gates.Length; Vector3 way = T.Forward(T.GateS[next]);
            for (int k = 1, last = (i - next + n) % n; k <= last; k++) if (Vector3.Angle(way, T.Forward(T.GateS[(next + k) % n])) > HideBehind) return false;
            return true;
        }

        void Guide(int next)
        {
            if (mark == null) return;
            int n = gates.Length; float s = T.GateS[next], r = T.GateRadius(s);
            bool on = guided >= 0 && (guided + 1) % n == next; // from ring to ring it flies; at a start or a respawn it is simply there
            markWas = mark.localPosition; turnWas = mark.localRotation; markSizeWas = markSize; ahead01 = on ? 0 : 1;
            guided = next; markNow = T.At(s); turnNow = T.Frame(s); markSize = r / MarkFor;
            mark.gameObject.SetActive(true);
            Vector3 to = T.At(T.GateS[(next + 1) % n]) - markNow, f = T.Forward(s);
            bool turns = Vector3.Angle(to, f) > BendFrom || Vector3.Angle(T.Forward(T.GateS[(next + 1) % n]), f) > BendFrom * 1.8f;
            bend.gameObject.SetActive(turns);
            if (turns)
            {
                Vector3 side = Vector3.ProjectOnPlane(Vector3.Angle(to, f) > BendFrom * .5f ? to : T.Forward(T.GateS[(next + 1) % n]), f);
                bend.localPosition = markNow; bend.localRotation = Quaternion.LookRotation(f, side.sqrMagnitude > .01f ? side : T.Up(s));
            }
            GuideStep(0);
        }

        void GuideStep(float dt)
        {
            if (mark == null || guided < 0) return;
            if (ahead01 < 1) ahead01 = Mathf.Min(1, ahead01 + dt / FlyAhead);
            float k = ahead01 * ahead01 * (3 - 2 * ahead01);
            mark.localPosition = Vector3.Lerp(markWas, markNow, k);
            mark.localRotation = Quaternion.Slerp(turnWas, turnNow, k) * Quaternion.AngleAxis(clock * 26, Z);
            mark.localScale = Vector3.one * Mathf.Lerp(markSizeWas, markSize, k);
            if (bend.gameObject.activeSelf) bend.localScale = Vector3.one * (markSize * k * (1 + .07f * Mathf.Sin(clock * 9)));
        }
    }
}
#endif
