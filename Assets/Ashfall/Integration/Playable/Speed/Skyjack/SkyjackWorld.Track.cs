#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Landmarks for the v0.2.6 track features (track package): giant tuning forks standing on the inside of each chicane
    // bend like slalom pylons, and three tall bass pipes around the organ console in the middle of the helter-skelter loop.
    // Static and outside the corridor (checked with T.Intrudes); not collidable. Called at the end of Organ().
    internal sealed partial class SkyjackWorld
    {
        const int TrackSteel = 0xc9d2de, TrackSteelLight = 0xeef3fa, TrackSteelDark = 0x8b97a8;
        internal int TrackLandmarks { get; private set; }

        void TrackFeatures()
        {
            B.Carve = 0;
            int fork = 0;
            int[] knobs = { Orange, Teal, Orange };
            foreach (var b in T.TrackBends)
            {
                if (b.Feature != "chicane") continue;
                Vector3 inward = b.Centre - b.Apex; inward.y = 0; inward.Normalize();
                Vector3 at = b.Apex + inward * 29; at.y = Sea;
                // Face the fork's prongs across the view of a pilot arriving at the bend.
                float sApex = T.Nearest(b.Apex, T.ControlS[T.Chicane] - 10, T.ControlS[T.ChicaneEnd] + 10);
                Vector3 face = T.Forward(sApex - 40); face.y = 0; face.Normalize();
                if (TrackTuningFork(at, face, b.Apex.y + 78, knobs[fork % knobs.Length])) TrackLandmarks++;
                fork++;
            }
            B.Bake("Chicane tuning forks", O);

            // Helter-skelter: three bass pedal pipes standing round the loop's centre, clear of the console box.
            Vector3 c = Vector3.zero; int n = 0;
            for (int i = T.Corkscrew + 1; i <= T.CorkscrewEnd; i++) { c += T.At(T.ControlS[i]); n++; }
            c /= n;
            float topY = T.At(T.ControlS[T.CorkscrewEnd]).y;
            int[] bodies = { 0xdbe2ec, 0xe4b53b, 0xc86b38 };
            int[] bands = { 0xf2f6ff, 0xfae18e, 0xe8925e };
            // The organ console (Organ.cs: OrganTo + 34, 46 m left) stands near the centre: keep the pipes off its footprint.
            float cs = OrganTo + 34;
            Vector3 cBase = T.At(cs) - T.Right(cs) * 46; cBase.y = 0;
            Vector3 cBack = -T.Forward(cs); cBack.y = 0; cBack.Normalize();
            Vector3 cIn = T.Right(cs); cIn.y = 0; cIn.Normalize();
            Quaternion cInv = Quaternion.Inverse(Quaternion.LookRotation((cBack * .78f + cIn * .62f).normalized));
            int placed = 0; float lastAng = -999;
            for (int a = 0; a < 360 && placed < 3; a += 10)
            {
                if (a - lastAng < 80) continue;
                float ang = a * Mathf.Deg2Rad, r = 3.4f - placed * .3f;
                Vector3 pc = c + V(Mathf.Cos(ang), 0, Mathf.Sin(ang)) * 22.5f; pc.y = 0;
                Vector3 l = cInv * (pc - cBase);
                if (Mathf.Abs(l.x) < 16 + r * 1.2f + 1 && Mathf.Abs(l.z) < 14 + r * 1.2f + 1) continue;
                pc.y = Sea;
                if (!TrackPedalPipe(pc, r, topY + 58 - placed * 14, bodies[placed], bands[placed], c)) continue;
                TrackLandmarks++; placed++; lastAng = a;
            }
            B.Bake("Helter-skelter pipes", O);
        }

        // Exact test for a vertical column (axis through seaAt from the sea to topY, radius r): true when any flight-line
        // sample comes within clearance of it. T.Intrudes grows an oriented box, which is too coarse for tall round things.
        static bool TrackColumnNear(Vector3 seaAt, float topY, float r, float clearance, float fromY = Sea)
        {
            float reach = r + clearance;
            for (int i = 0; i < T.Pos.Length; i += 2)
            {
                Vector3 p = T.Pos[i];
                float dx = p.x - seaAt.x, dz = p.z - seaAt.z;
                if (Mathf.Abs(dx) > reach || Mathf.Abs(dz) > reach) continue;
                float h = Mathf.Max(0, Mathf.Sqrt(dx * dx + dz * dz) - r);
                float v = p.y > topY ? p.y - topY : p.y < fromY ? fromY - p.y : 0;
                if (h * h + v * v < clearance * clearance) return true;
            }
            return false;
        }

        // Tuning fork rising out of the sea on a banded float: stem, ball, U-yoke and two tall square prongs with rounded tips.
        bool TrackTuningFork(Vector3 seaAt, Vector3 face, float topY, int knob)
        {
            Vector3 side = Vector3.Cross(Y, face).normalized;
            Quaternion q = Quaternion.LookRotation(face, Y);
            float yokeY = seaAt.y + 30, prongW = 2.6f, gap = 6.4f, yokeR = gap * .5f + prongW * .5f;
            if (TrackColumnNear(seaAt, topY + 2, 9, 16)) return false;

            // Banded float and brass collar.
            B.Prism(seaAt - Y * 1.5f, seaAt + Y * 2.2f, 8.5f, 14, Ink);
            B.Prism(seaAt + Y * 2.2f, seaAt + Y * 3.6f, 8.8f, 14, knob);
            B.Prism(seaAt + Y * 3.6f, seaAt + Y * 5.2f, 7.6f, 14, White, true, 6.4f);
            B.Prism(seaAt + Y * 5.2f, seaAt + Y * 6.4f, 3.2f, 12, BrassDark, true, 2.6f);
            // Stem and ball.
            float ballY = yokeY - yokeR - 4.5f;
            B.Prism(seaAt + Y * 6.4f, V(seaAt.x, ballY - 2.6f, seaAt.z), 1.5f, 10, TrackSteelDark, false);
            B.Prism(V(seaAt.x, ballY - 3.2f, seaAt.z), V(seaAt.x, ballY - 1.2f, seaAt.z), 1.6f, 12, Brass, false, 3.4f);
            B.Prism(V(seaAt.x, ballY - 1.2f, seaAt.z), V(seaAt.x, ballY + 1.6f, seaAt.z), 3.4f, 12, knob, false);
            B.Prism(V(seaAt.x, ballY + 1.6f, seaAt.z), V(seaAt.x, ballY + 3.0f, seaAt.z), 3.4f, 12, Brass, true, 1.8f);
            B.Prism(V(seaAt.x, ballY + 3.0f, seaAt.z), V(seaAt.x, yokeY - yokeR + 1, seaAt.z), 1.8f, 10, TrackSteel, false);
            // U-yoke: a half ring of short segments in the fork's plane.
            Vector3 yc = V(seaAt.x, yokeY, seaAt.z);
            const int segs = 7;
            for (int i = 0; i < segs; i++)
            {
                float a0 = Mathf.PI * i / segs, a1 = Mathf.PI * (i + 1) / segs;
                Vector3 p0 = yc + side * (Mathf.Cos(a0) * yokeR) - Y * (Mathf.Sin(a0) * yokeR);
                Vector3 p1 = yc + side * (Mathf.Cos(a1) * yokeR) - Y * (Mathf.Sin(a1) * yokeR);
                Vector3 d = p1 - p0;
                B.Box((p0 + p1) * .5f, V(prongW, prongW, d.magnitude + .5f), i % 2 == 0 ? TrackSteel : TrackSteelLight, Quaternion.LookRotation(d, face));
            }
            // Prongs: two-tone steel (lit face strip), a brass band, rounded tips.
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 b0 = yc + side * (s * yokeR), b1 = V(b0.x, topY - 2, b0.z);
                B.Box((b0 + b1) * .5f, V(prongW, b1.y - b0.y, prongW), TrackSteel, q);
                B.Box((b0 + b1) * .5f + face * (prongW * .5f + .05f), V(prongW * .45f, b1.y - b0.y - 4, .1f), TrackSteelLight, q);
                B.Box((b0 + b1) * .5f - face * (prongW * .5f + .05f), V(prongW * .45f, b1.y - b0.y - 4, .1f), TrackSteelLight, q);
                float bandY = b0.y + (b1.y - b0.y) * .62f;
                B.Box(V(b0.x, bandY, b0.z), V(prongW + .5f, 2.2f, prongW + .5f), Gold, q);
                B.Prism(b1, b1 + Y * 1.4f, prongW * .62f, 8, TrackSteelLight, true, prongW * .3f);
            }
            return true;
        }

        // Tall cathedral bass pipe from an oak plinth in the sea: conical foot, mouth facing the loop centre, collars, crown, bore.
        bool TrackPedalPipe(Vector3 seaAt, float r, float topY, int body, int band, Vector3 centre)
        {
            if (TrackColumnNear(seaAt, Sea + 16, r * 1.7f, 15) || TrackColumnNear(seaAt, topY + 1, r * 1.2f, 17, Sea + 16)) return false;
            Vector3 dir = centre - seaAt; dir.y = 0; dir.Normalize();
            Quaternion q = Quaternion.LookRotation(dir);
            float chestY = Sea + 16, mouthY = chestY + 18;
            B.Box(V(seaAt.x, Sea + 7, seaAt.z), V(r * 2.4f, 14, r * 2.4f), 0x3e2214, q);
            B.Box(V(seaAt.x, Sea + 14.6f, seaAt.z), V(r * 2.7f, 1.2f, r * 2.7f), BrassDark, q);
            B.Box(V(seaAt.x, Sea + 15.6f, seaAt.z), V(r * 2.2f, .8f, r * 2.2f), 0x59341e, q);
            B.Prism(V(seaAt.x, chestY, seaAt.z), V(seaAt.x, chestY + 1.4f, seaAt.z), r * .45f, 10, Brass, false, r * .38f);
            B.Prism(V(seaAt.x, chestY + 1.3f, seaAt.z), V(seaAt.x, mouthY, seaAt.z), r * .3f, 10, body, false, r);
            B.Prism(V(seaAt.x, mouthY, seaAt.z), V(seaAt.x, topY, seaAt.z), r, 10, body, false);
            for (int i = 1; i <= 3; i++)
            {
                float by = mouthY + (topY - mouthY) * i / 4f;
                B.Prism(V(seaAt.x, by - .9f, seaAt.z), V(seaAt.x, by + .9f, seaAt.z), r * 1.07f, 10, band, false);
            }
            B.Prism(V(seaAt.x, topY - 1.8f, seaAt.z), V(seaAt.x, topY + .2f, seaAt.z), r * 1.03f, 10, band, false, r * 1.18f);
            OrganPipeTopBore(V(seaAt.x, topY + .1f, seaAt.z), r * .9f, 0x101218, 10);
            OrganPipeMouth(V(seaAt.x, mouthY + 3, seaAt.z), dir, r, body, BrassDark, 0xfae18e, 0x101218);
            return true;
        }
    }
}
#endif
