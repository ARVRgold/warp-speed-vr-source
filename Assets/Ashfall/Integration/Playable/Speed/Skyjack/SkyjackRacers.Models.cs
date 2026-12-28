#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // The sour note (aimed notes and mines), built once at race load with the shared vertex-colour builder B.
    internal sealed partial class SkyjackRacers
    {
        static readonly Vector3 ModelSun = new Vector3(.35f, .85f, -.4f).normalized;

        static float ModelShadeN(Vector3 n)
        {
            if (n.sqrMagnitude < 1e-8f) return .8f;
            return .52f + .48f * Mathf.Clamp01(Vector3.Dot(n.normalized, ModelSun) * .5f + .5f);
        }

        void ModelQuadN(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 outwardHint, int col)
        {
            Vector3 n = Vector3.Cross(b - a, c - a);
            if (Vector3.Dot(n, outwardHint) < 0) n = -n;
            B.Quad(a, b, c, d, col, ModelShadeN(n));
        }

        void ModelTriN(Vector3 a, Vector3 b, Vector3 c, Vector3 outwardHint, int col)
        {
            Vector3 n = Vector3.Cross(b - a, c - a);
            if (Vector3.Dot(n, outwardHint) < 0) n = -n;
            B.Tri(a, b, c, col, ModelShadeN(n));
        }

        void ModelSpike(Vector3 baseCenter, Vector3 tip, float radius, int sides, int col)
        {
            Vector3 axis = tip - baseCenter;
            if (axis.sqrMagnitude < 1e-6f) return;
            Vector3 fwd = axis.normalized;
            Vector3 refV = Mathf.Abs(Vector3.Dot(fwd, Vector3.up)) > 0.9f ? Vector3.right : Vector3.up;
            Vector3 r = Vector3.Cross(refV, fwd).normalized;
            Vector3 u = Vector3.Cross(fwd, r).normalized;

            for (int i = 0; i < sides; i++)
            {
                float a0 = 2f * Mathf.PI * i / sides, a1 = 2f * Mathf.PI * (i + 1) / sides;
                Vector3 p0 = baseCenter + (r * Mathf.Cos(a0) + u * Mathf.Sin(a0)) * radius;
                Vector3 p1 = baseCenter + (r * Mathf.Cos(a1) + u * Mathf.Sin(a1)) * radius;
                Vector3 hint = ((p0 + p1) * 0.5f - baseCenter).normalized + fwd * 0.35f;
                ModelTriN(p0, p1, tip, hint, col);
            }
        }

        // -----------------------------------------------------------------------------------------
        // SOUR NOTE — Menacing 360-degree spiky "wrong note" projectile & hovering mine (~1.4 m across, <= 600 verts)
        // Reads sharply from front/back (flying at 95 m/s, spinning about Z) AND from every side (mine spinning about Y).
        // -----------------------------------------------------------------------------------------
        void SourNote()
        {
            const int hotMagenta = 0xff1a6b;
            const int crimson = 0xd90b2c;
            const int darkArmour = 0x160c24;
            const int neonPink = 0xffd6ea;

            // 1. Chunky 3D faceted crystal notehead core + deep armored octagonal rim (144 verts)
            const int sides = 8;
            float rx = 0.44f, ry = 0.39f, rimRx = 0.56f, rimRy = 0.50f;
            float zCore = 0.22f, zPeak = 0.38f, zRim = 0.27f;
            Quaternion tilt = Quaternion.Euler(0f, 0f, 18f);

            Vector3[] cF = new Vector3[sides];
            Vector3[] cB = new Vector3[sides];
            Vector3[] rF = new Vector3[sides];
            Vector3[] rB = new Vector3[sides];
            for (int i = 0; i < sides; i++)
            {
                float ang = 2f * Mathf.PI * i / sides;
                float cs = Mathf.Cos(ang), sn = Mathf.Sin(ang);
                Vector3 pIn = tilt * new Vector3(cs * rx, sn * ry, 0f);
                Vector3 pOut = tilt * new Vector3(cs * rimRx, sn * rimRy, 0f);
                cF[i] = pIn + Vector3.forward * zCore;
                cB[i] = pIn - Vector3.forward * zCore;
                rF[i] = pOut + Vector3.forward * zRim;
                rB[i] = pOut - Vector3.forward * zRim;
            }

            Vector3 peakF = Vector3.forward * zPeak;
            Vector3 peakB = -Vector3.forward * zPeak;
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                int coreCol = i % 2 == 0 ? hotMagenta : crimson;
                ModelTriN(peakF, cF[i], cF[j], Vector3.forward, coreCol);
                ModelTriN(peakB, cB[j], cB[i], -Vector3.forward, coreCol);
                Vector3 midOut = (rF[i] + rF[j]) * 0.5f;
                midOut.z = 0f;
                ModelQuadN(cF[i], rF[i], rF[j], cF[j], Vector3.forward + midOut.normalized * 0.3f, darkArmour);
                ModelQuadN(rB[i], cB[i], cB[j], rB[j], -Vector3.forward + midOut.normalized * 0.3f, darkArmour);
                ModelQuadN(rF[i], rB[i], rB[j], rF[j], midOut, darkArmour);
            }

            // 2. Bold glowing "WRONG / X" dissonance slash sitting cleanly proud of BOTH faces (96 verts)
            for (int s = -1; s <= 1; s += 2)
            {
                B.Box(new Vector3(0f, 0f, s * 0.35f), new Vector3(0.60f, 0.095f, 0.075f), neonPink, Quaternion.Euler(0f, 0f, 45f));
                B.Box(new Vector3(0f, 0f, s * 0.35f), new Vector3(0.60f, 0.095f, 0.075f), neonPink, Quaternion.Euler(0f, 0f, -45f));
            }

            // 3. Seven alternating razor-crimson & hot-magenta radial rim spikes in XY plane (84 verts)
            float[] spikeDeg = { 10f, -38f, -88f, -136f, 178f, 132f, 88f };
            for (int i = 0; i < spikeDeg.Length; i++)
            {
                float rad = spikeDeg[i] * Mathf.Deg2Rad;
                Vector3 dir = new Vector3(Mathf.Cos(rad), Mathf.Sin(rad), 0f);
                float tipDist = i % 2 == 0 ? 0.94f : 0.78f;
                ModelSpike(dir * 0.45f, dir * tipDist, 0.14f, 4, i % 2 == 0 ? crimson : hotMagenta);
            }

            // 4. Long bold axial ±Z spikes + 6 oblique 3D naval-mine spikes for full 360-degree Y-spin menace! (96 verts)
            ModelSpike(Vector3.forward * 0.30f, Vector3.forward * 0.86f, 0.145f, 4, crimson);
            ModelSpike(-Vector3.forward * 0.30f, -Vector3.forward * 0.86f, 0.145f, 4, crimson);
            for (int i = 0; i < 6; i++)
            {
                float ang = (i * 60f + 25f) * Mathf.Deg2Rad;
                float zSign = i % 2 == 0 ? 1f : -1f;
                Vector3 dir = new Vector3(Mathf.Cos(ang) * 0.70f, Mathf.Sin(ang) * 0.70f, zSign * 0.72f).normalized;
                ModelSpike(dir * 0.34f, dir * 0.82f, 0.125f, 4, i % 2 == 0 ? hotMagenta : crimson);
            }

            // 5. Chunky 3D crooked musical note stem + elbow barb + splayed 3D torn flags (84 verts -> total 504 verts <= 600!)
            B.Box(new Vector3(0.42f, 0.50f, 0f), new Vector3(0.15f, 0.62f, 0.24f), darkArmour, Quaternion.Euler(0f, 0f, -14f));
            B.Box(new Vector3(0.41f, 0.94f, 0f), new Vector3(0.14f, 0.46f, 0.22f), darkArmour, Quaternion.Euler(0f, 0f, 18f));
            ModelSpike(new Vector3(0.49f, 0.72f, 0f), new Vector3(0.76f, 0.84f, 0f), 0.085f, 4, crimson);
            // Slightly splayed along ±Z so flags also read dramatically when the mine rotates edge-on around Y
            ModelSpike(new Vector3(0.36f, 1.08f, 0f), new Vector3(0.98f, 0.72f,  0.22f), 0.14f, 4, hotMagenta);
            ModelSpike(new Vector3(0.42f, 0.80f, 0f), new Vector3(0.96f, 0.44f, -0.22f), 0.13f, 4, crimson);
        }
    }
}
#endif
