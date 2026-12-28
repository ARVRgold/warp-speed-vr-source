#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- harp: concert grand pedal harp; strings part for the racing line
        internal float HarpS; Vector3 harpO, harpN, harpU;
        readonly List<(Vector3 a, Vector3 b)> harpStrings = new List<(Vector3, Vector3)>();

        void Harp()
        {
            const int Mahogany = 0x6e2d16, MahoganyDark = 0x4c1d0e, MahoganyWarm = 0x8a3d1f,
                Spruce = 0xf0c988, SpruceGrain = 0xe3b872, Crimson = 0x7c1f22,
                RedC = 0xdc2238, BlueF = 0x2046bf, GutCream = 0xfff0d2, Cavity = 0x120a08;

            foreach (int wood in new[] { Mahogany, MahoganyDark, MahoganyWarm, Spruce, SpruceGrain }) B.Printed[wood] = SkyjackMesh.GrainY;
            HarpS = T.ControlS[T.Harp] - 70;
            harpO = T.At(HarpS); harpN = T.Forward(HarpS); harpN.y = 0; harpN.Normalize(); harpU = Vector3.Cross(Y, harpN);
            float v0 = Sea - harpO.y + 4;
            Quaternion face = Quaternion.LookRotation(harpN, Y);
            B.Carve = 0;

            // --- 1. Sculpted pedestal base with four gilded claw feet and seven concert pedals ---
            float seaV = v0 - 4;
            // Stepped mahogany plinth straddling the column (-80) and soundbox foot (-62).
            B.Box(HP(-71, seaV + 2.2f), V(44, 4.4f, 26), MahoganyDark, face);
            B.Box(HP(-71, seaV + 5.6f), V(38, 2.8f, 22), Mahogany, face);
            B.Box(HP(-71, seaV + 7.4f), V(35, 1.0f, 20), Gold, face);
            // Gold-leaf trim moulding around the lower skirt.
            B.Box(HP(-71, seaV + 4.3f), V(44.8f, 0.8f, 26.8f), Ferrule, face);
            B.Box(HP(-71, seaV + 0.5f), V(45.2f, 1.0f, 27.2f), BrassDark, face);
            // Rounded front nose under the column.
            B.Prism(HP(-91, seaV), HP(-91, seaV + 4.4f), 11.5f, 10, MahoganyDark);
            B.Prism(HP(-91, seaV + 4.4f), HP(-91, seaV + 7.2f), 9.5f, 10, Mahogany);
            B.Prism(HP(-91, seaV + 7.2f), HP(-91, seaV + 8.0f), 9.9f, 10, Gold);

            // Four carved gilded claw feet gripping the sea surface.
            float[] footU = { -94f, -54f };
            for (int i = 0; i < 2; i++)
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 fBase = HarpP(footU[i], seaV + 2.2f, s * 13.5f);
                    Vector3 fOut = (harpU * (i == 0 ? -0.6f : 0.6f) + harpN * s).normalized;
                    Quaternion fq = Quaternion.LookRotation(fOut, Y);
                    B.Box(fBase + fOut * 1.5f, V(5.2f, 3.8f, 5.5f), BrassDark, fq);
                    B.Box(fBase + fOut * 4.2f - Y * 0.9f, V(6.4f, 2.4f, 4.6f), Gold, fq);
                    // Three sculpted claw toes per foot.
                    for (int toe = -1; toe <= 1; toe++)
                        B.Box(fBase + fOut * 6.8f + (fq * X) * (toe * 1.9f) - Y * 1.4f, V(1.3f, 1.4f, 3.0f), Ferrule, fq);
                }

            // Seven concert harp pedals (3 on approach -harpN side: D,C,B; 4 on exit +harpN side: E,F,G,A).
            for (int side = -1; side <= 1; side += 2)
            {
                int count = side < 0 ? 3 : 4;
                for (int p = 0; p < count; p++)
                {
                    float frac = count == 1 ? 0.5f : p / (float)(count - 1);
                    float pu = Mathf.Lerp(-86f, -58f, frac);
                    float yaw = Mathf.Lerp(-22f, 22f, frac) * side;
                    Vector3 pDir = Quaternion.AngleAxis(yaw, Y) * (harpN * side);
                    Quaternion pq = Quaternion.LookRotation(pDir, Y);
                    Vector3 slotAt = HarpP(pu, seaV + 2.6f, side * 13.1f);
                    // Dark recessed pedal gate slot + brass bezel.
                    B.Box(slotAt, V(3.0f, 3.2f, 0.7f), Cavity, face);
                    B.Box(slotAt + harpN * (side * 0.1f) + Y * 1.7f, V(3.4f, 0.45f, 0.8f), Brass, face);
                    // Brass lever arm + ribbed gilded footpad (compact concert pedal proportions).
                    float pedalY = seaV + 1.8f + (p % 2) * 0.55f;
                    Vector3 armStart = HarpP(pu, pedalY, side * 12.6f);
                    B.Prism(armStart, armStart + pDir * 3.6f, 0.65f, 6, Brass);
                    Vector3 padPos = armStart + pDir * 4.8f;
                    B.Box(padPos, V(2.2f, 0.85f, 3.2f), Gold, pq * Quaternion.Euler(10, 0, 0));
                    B.Box(padPos + Y * 0.48f, V(1.8f, 0.28f, 2.7f), Ferrule, pq * Quaternion.Euler(10, 0, 0));
                }
            }

            // --- 2. Fluted tapered column with gilded ornamental collars ---
            float colBot = seaV + 8.0f, colTop = 124f;
            // Column plinth collar & torus mouldings.
            B.Prism(HP(-80, colBot), HP(-80, colBot + 2.5f), 8.2f, 12, BrassDark);
            B.Prism(HP(-80, colBot + 2.5f), HP(-80, colBot + 4.8f), 7.4f, 12, Gold, true, 6.2f);
            B.Prism(HP(-80, colBot + 4.8f), HP(-80, colBot + 6.0f), 6.7f, 12, Ferrule);

            // Three fluted shaft tiers separated by gilded & crimson ornamental rings.
            float[] tierV = { colBot + 6.0f, 12f, 70f, colTop };
            float[] tierR = { 5.9f, 5.5f, 5.1f, 4.7f };
            for (int t = 0; t < 3; t++)
            {
                HarpFlutedShaft(HP(-80, tierV[t]), HP(-80, tierV[t + 1]), tierR[t], tierR[t + 1], 12, Gold, BrassDark, Ferrule);
                if (t < 2)
                {
                    float mv = tierV[t + 1], mr = tierR[t + 1];
                    B.Prism(HP(-80, mv - 1.4f), HP(-80, mv + 1.4f), mr + 0.9f, 12, Ferrule);
                    B.Prism(HP(-80, mv - 0.7f), HP(-80, mv + 0.7f), mr + 1.25f, 12, Crimson);
                    B.Prism(HP(-80, mv - 0.25f), HP(-80, mv + 0.25f), mr + 1.45f, 12, Gold);
                }
            }

            // --- 3. Carved Corinthian-style capital & ornate crown ---
            // Astragal neck ring at top of column.
            B.Prism(HP(-80, colTop), HP(-80, colTop + 2.0f), 5.8f, 12, Ferrule);
            // Flaring fluted capital bell with crimson recesses and gilded acanthus volute ribs.
            B.Prism(HP(-80, colTop + 2.0f), HP(-80, colTop + 13.5f), 5.0f, 12, Crimson, true, 8.8f);
            for (int k = 0; k < 8; k++)
            {
                float ang = k * 45f * Mathf.Deg2Rad;
                Vector3 rad = harpU * Mathf.Cos(ang) + harpN * Mathf.Sin(ang);
                Quaternion rq = Quaternion.LookRotation(rad, Y);
                // Layered acanthus leaf rising & curling outward.
                B.Box(HP(-80, colTop + 5.5f) + rad * 5.8f, V(2.4f, 6.2f, 2.0f), Gold, rq * Quaternion.Euler(-16, 0, 0));
                B.Box(HP(-80, colTop + 10.2f) + rad * 7.8f, V(2.8f, 5.2f, 2.4f), Ferrule, rq * Quaternion.Euler(-28, 0, 0));
                // Volute scroll curl under the abacus corner.
                B.Prism(HP(-80, colTop + 12.6f) + rad * 9.0f - (rq * X) * 1.4f,
                        HP(-80, colTop + 12.6f) + rad * 9.0f + (rq * X) * 1.4f, 1.6f, 6, Gold);
            }
            // Stepped abacus cornice.
            B.Box(HP(-80, colTop + 14.5f), V(17.5f, 2.0f, 17.5f), Gold, face);
            B.Box(HP(-80, colTop + 16.4f), V(15.5f, 2.2f, 15.5f), MahoganyDark, face);
            B.Box(HP(-80, colTop + 18.2f), V(18.8f, 1.8f, 18.8f), Ferrule, face);

            // Royal harp crown atop the abacus: arched gilded tiara + crimson velvet dome + spire finial.
            B.Prism(HP(-80, colTop + 19.1f), HP(-80, colTop + 23.5f), 7.6f, 10, Crimson, true, 5.6f);
            B.Prism(HP(-80, colTop + 23.5f), HP(-80, colTop + 26.2f), 5.6f, 10, Crimson, true, 1.8f);
            for (int k = 0; k < 8; k++)
            {
                float ang = (k * 45f + 22.5f) * Mathf.Deg2Rad;
                Vector3 rad = harpU * Mathf.Cos(ang) + harpN * Mathf.Sin(ang);
                Quaternion rq = Quaternion.LookRotation(rad, Y);
                B.Box(HP(-80, colTop + 22.0f) + rad * 7.4f, V(2.3f, 6.2f, 1.6f), Gold, rq * Quaternion.Euler(-14, 0, 0));
                B.Box(HP(-80, colTop + 25.4f) + rad * 8.1f, V(1.6f, 2.2f, 1.6f), Ferrule, rq);
            }
            // Crown finial orb & tapered spire.
            B.Prism(HP(-80, colTop + 26.0f), HP(-80, colTop + 28.4f), 2.5f, 8, Gold, true, 2.5f);
            B.Prism(HP(-80, colTop + 28.4f), HP(-80, colTop + 34.5f), 2.2f, 8, Ferrule, true, 0.35f);

            // Ornamental golden scroll bracket joining column capital to neck underside.
            B.Box(HP(-73, 121f), V(12f, 4.0f, 5.6f), Gold, face * Quaternion.Euler(0, 0, -28));
            B.Prism(HarpP(-70, 117.5f, -3.2f), HarpP(-70, 117.5f, 3.2f), 2.8f, 8, Ferrule);

            // --- 4. Continuous smooth S-curve harmonic neck + carved knee + gold-leaf bands + brass action plate ---
            const int NeckSegs = 28;
            const int KneeSegs = 6;
            int totalPts = NeckSegs + KneeSegs + 1;
            var neckU = new float[totalPts];
            var neckV = new float[totalPts];
            var neckH = new float[totalPts];
            var neckW = new float[totalPts];

            for (int k = 0; k <= NeckSegs; k++)
            {
                float t = k / (float)NeckSegs;
                neckU[k] = -80f + 158f * t;
                neckV[k] = NeckV(t);
                neckH[k] = Mathf.Lerp(11.6f, 7.2f, t);
                neckW[k] = Mathf.Lerp(7.4f, 5.4f, t);
            }
            // Curved knee sweeping gracefully from neck tip (78, 38) down to soundbox top (78, 20).
            for (int k = 1; k <= KneeSegs; k++)
            {
                float a = k / (float)KneeSegs;
                float ang = a * Mathf.PI;
                neckU[NeckSegs + k] = 78f + Mathf.Sin(ang) * 7.0f;
                neckV[NeckSegs + k] = Mathf.Lerp(38f, 20f, a);
                neckH[NeckSegs + k] = Mathf.Lerp(7.2f, 6.2f, a);
                neckW[NeckSegs + k] = Mathf.Lerp(5.4f, 6.4f, a);
            }

            // Compute smooth 2D normals in (harpU, Y) plane pointing upward/outward.
            var normU = new float[totalPts];
            var normV = new float[totalPts];
            for (int k = 0; k < totalPts; k++)
            {
                int k0 = Mathf.Max(0, k - 1), k1 = Mathf.Min(totalPts - 1, k + 1);
                float du = neckU[k1] - neckU[k0], dv = neckV[k1] - neckV[k0];
                float len = Mathf.Sqrt(du * du + dv * dv);
                if (len < 1e-4f) { normU[k] = 0; normV[k] = 1; }
                else { normU[k] = -dv / len; normV[k] = du / len; }
            }

            // Sweep mahogany neck core, gilded top crest moulding, and dual-sided brass action plates.
            for (int k = 0; k < totalPts - 1; k++)
            {
                Vector3 c0 = HP(neckU[k], neckV[k]), c1 = HP(neckU[k + 1], neckV[k + 1]);
                Vector3 n0 = harpU * normU[k] + Y * normV[k], n1 = harpU * normU[k + 1] + Y * normV[k + 1];
                float hh0 = neckH[k] * 0.5f, hh1 = neckH[k + 1] * 0.5f;
                float hw0 = neckW[k] * 0.5f, hw1 = neckW[k + 1] * 0.5f;

                Vector3 t0L = c0 + n0 * hh0 - harpN * hw0, t0R = c0 + n0 * hh0 + harpN * hw0;
                Vector3 b0L = c0 - n0 * hh0 - harpN * hw0, b0R = c0 - n0 * hh0 + harpN * hw0;
                Vector3 t1L = c1 + n1 * hh1 - harpN * hw1, t1R = c1 + n1 * hh1 + harpN * hw1;
                Vector3 b1L = c1 - n1 * hh1 - harpN * hw1, b1R = c1 - n1 * hh1 + harpN * hw1;

                int woodCol = (k % 2 == 0) ? MahoganyWarm : Mahogany;
                HarpQuad(t0L, t1L, b1L, b0L, woodCol, -harpN);     // approach cheek (-harpN)
                HarpQuad(t0R, b0R, b1R, t1R, woodCol, harpN);      // exit cheek (+harpN)
                HarpQuad(b0L, b1L, b1R, b0R, MahoganyDark, -n0);   // underside facing strings
                HarpQuad(t0L, t0R, t1R, t1L, Gold, n0);            // top face gold-leaf cap

                // Raised gold-leaf crest ridge along the very top of the harmonic curve.
                float cr0 = hh0 + 1.35f, cr1 = hh1 + 1.35f;
                float cw0 = hw0 * 0.72f, cw1 = hw1 * 0.72f;
                Vector3 ct0L = c0 + n0 * cr0 - harpN * cw0, ct0R = c0 + n0 * cr0 + harpN * cw0;
                Vector3 ct1L = c1 + n1 * cr1 - harpN * cw1, ct1R = c1 + n1 * cr1 + harpN * cw1;
                HarpQuad(ct0L, ct0R, ct1R, ct1L, Ferrule, n0);
                HarpQuad(t0L, t1L, ct1L, ct0L, Gold, n0 - harpN);
                HarpQuad(t0R, ct0R, ct1R, t1R, Gold, n0 + harpN);

                // Dual-sided brass action plate & upper gold-leaf fillet along the main harmonic curve (k < NeckSegs).
                if (k < NeckSegs)
                {
                    for (int s = -1; s <= 1; s += 2)
                    {
                        float off0 = s * (hw0 + 0.35f), off1 = s * (hw1 + 0.35f);
                        // Polished brass action plate spanning lower 55% of the neck cheek.
                        Vector3 p0Top = c0 + n0 * (hh0 * 0.12f) + harpN * off0;
                        Vector3 p0Bot = c0 - n0 * (hh0 * 0.88f) + harpN * off0;
                        Vector3 p1Top = c1 + n1 * (hh1 * 0.12f) + harpN * off1;
                        Vector3 p1Bot = c1 - n1 * (hh1 * 0.88f) + harpN * off1;
                        HarpQuad(p0Top, p1Top, p1Bot, p0Bot, Brass, harpN * s);

                        // Crisp gold-leaf decorative inlay band above the brass plate.
                        Vector3 g0Top = c0 + n0 * (hh0 * 0.78f) + harpN * (off0 + s * 0.08f);
                        Vector3 g0Bot = c0 + n0 * (hh0 * 0.50f) + harpN * (off0 + s * 0.08f);
                        Vector3 g1Top = c1 + n1 * (hh1 * 0.78f) + harpN * (off1 + s * 0.08f);
                        Vector3 g1Bot = c1 + n1 * (hh1 * 0.50f) + harpN * (off1 + s * 0.08f);
                        HarpQuad(g0Top, g1Top, g1Bot, g0Bot, Ferrule, harpN * s);
                    }
                }
            }
            // Gold-leaf ornamental collars accenting the harmonic curve and knee scroll.
            for (int k = 4; k < NeckSegs; k += 6)
            {
                Vector3 c = HP(neckU[k], neckV[k]);
                Vector3 nrm = harpU * normU[k] + Y * normV[k];
                Vector3 tan = Vector3.Cross(harpN, nrm).normalized;
                Quaternion q = Quaternion.LookRotation(harpN, nrm);
                B.Box(c + nrm * (neckH[k] * 0.42f), V(1.8f, 2.2f, neckW[k] + 0.9f), Gold, q);
            }
            // Carved gilded scroll medallion on the outer knee bend.
            B.Prism(HarpP(84.5f, 29f, -3.5f), HarpP(84.5f, 29f, 3.5f), 3.6f, 8, Gold);
            B.Prism(HarpP(84.5f, 29f, -4.0f), HarpP(84.5f, 29f, 4.0f), 2.1f, 8, Ferrule);

            // --- 5. Faceted stave-rib soundbox, flat spruce soundboard, gold-leaf bands & 5 back sound holes ---
            Vector3 sbA = HP(-72, v0 + 1), sbB = HP(78, 20);
            Vector3 sbAxis = sbB - sbA;
            float sbLen = sbAxis.magnitude;
            Vector3 sbDir = sbAxis / sbLen;
            // sbUp points upward-left toward the strings in the (harpU, Y) plane.
            Vector3 sbUp = Vector3.Cross(harpN, sbDir).normalized;
            if (Vector3.Dot(sbUp, Y) < 0) sbUp = -sbUp;

            const int SbSegs = 12;
            const int Staves = 5; // 5-stave mahogany back: central stave (72..108 deg) forms a true flat spine for the 5 sound holes!
            for (int k = 0; k < SbSegs; k++)
            {
                float t0 = k / (float)SbSegs, t1 = (k + 1) / (float)SbSegs;
                Vector3 p0 = Vector3.Lerp(sbA, sbB, t0), p1 = Vector3.Lerp(sbA, sbB, t1);
                // Half-width of flat soundboard (along harpN), height above axis (along sbUp), and rounded back depth.
                float hw0 = Mathf.Lerp(13.2f, 5.2f, t0), hw1 = Mathf.Lerp(13.2f, 5.2f, t1);
                float hTop0 = Mathf.Lerp(5.8f, 3.2f, t0), hTop1 = Mathf.Lerp(5.8f, 3.2f, t1);
                float dBack0 = Mathf.Lerp(12.2f, 5.2f, t0), dBack1 = Mathf.Lerp(12.2f, 5.2f, t1);

                // Flat Sitka spruce soundboard broken into 5 bands: gold border | spruce | dark centre rib | spruce | gold border.
                float[] uFrac = { -1.0f, -0.84f, -0.15f, 0.15f, 0.84f, 1.0f };
                int[] uCol = { Gold, (k % 2 == 0) ? Spruce : SpruceGrain, MahoganyDark, (k % 2 == 0) ? Spruce : SpruceGrain, Gold };
                for (int b = 0; b < 5; b++)
                {
                    float lift = (b == 2) ? 0.55f : (b == 0 || b == 4 ? 0.25f : 0f);
                    Vector3 a0 = p0 + sbUp * (hTop0 + lift) + harpN * (hw0 * uFrac[b]);
                    Vector3 b0 = p0 + sbUp * (hTop0 + lift) + harpN * (hw0 * uFrac[b + 1]);
                    Vector3 a1 = p1 + sbUp * (hTop1 + lift) + harpN * (hw1 * uFrac[b]);
                    Vector3 b1 = p1 + sbUp * (hTop1 + lift) + harpN * (hw1 * uFrac[b + 1]);
                    HarpQuad(a0, a1, b1, b0, uCol[b], sbUp);
                }

                // Soundboard overhang edge bevels (gold-leaf edge trim).
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 e0Top = p0 + sbUp * (hTop0 + 0.25f) + harpN * (s * hw0);
                    Vector3 e0Bot = p0 + sbUp * (hTop0 - 1.4f) + harpN * (s * hw0 * 0.94f);
                    Vector3 e1Top = p1 + sbUp * (hTop1 + 0.25f) + harpN * (s * hw1);
                    Vector3 e1Bot = p1 + sbUp * (hTop1 - 1.4f) + harpN * (s * hw1 * 0.94f);
                    HarpQuad(e0Top, e1Top, e1Bot, e0Bot, Ferrule, harpN * s);
                }

                // Curved multi-stave mahogany back sweeping underneath from -hw to +hw.
                for (int st = 0; st < Staves; st++)
                {
                    float a0 = Mathf.PI * st / Staves, a1 = Mathf.PI * (st + 1) / Staves;
                    float am = (a0 + a1) * 0.5f;
                    Vector3 stNorm = harpN * (-Mathf.Cos(am)) - sbUp * Mathf.Sin(am);
                    Vector3 r0a = harpN * (-Mathf.Cos(a0) * hw0 * 0.94f) + sbUp * (hTop0 - 1.4f - Mathf.Sin(a0) * dBack0);
                    Vector3 r0b = harpN * (-Mathf.Cos(a1) * hw0 * 0.94f) + sbUp * (hTop0 - 1.4f - Mathf.Sin(a1) * dBack0);
                    Vector3 r1a = harpN * (-Mathf.Cos(a0) * hw1 * 0.94f) + sbUp * (hTop1 - 1.4f - Mathf.Sin(a0) * dBack1);
                    Vector3 r1b = harpN * (-Mathf.Cos(a1) * hw1 * 0.94f) + sbUp * (hTop1 - 1.4f - Mathf.Sin(a1) * dBack1);
                    int stCol = (st == 2) ? MahoganyDark : (st % 2 == 0 ? Mahogany : MahoganyWarm);
                    HarpQuad(p0 + r0a, p0 + r0b, p1 + r1b, p1 + r1a, stCol, stNorm);
                }
            }
            // End-caps closing both ends of the soundbox + gold-leaf collar bands at base and knee.
            B.Box(sbA + sbDir * 1.5f - sbUp * 1.5f, V(3.0f, 15.0f, 24.0f), MahoganyDark, Quaternion.LookRotation(harpN, sbUp));
            B.Box(sbA + sbDir * 4.5f - sbUp * 1.0f, V(2.4f, 15.4f, 25.4f), Gold, Quaternion.LookRotation(harpN, sbUp));
            B.Box(sbB - sbDir * 1.5f - sbUp * 0.6f, V(3.2f, 8.2f, 11.4f), Gold, Quaternion.LookRotation(harpN, sbUp));
            B.Box(sbB - sbDir * 5.0f - sbUp * 0.6f, V(1.6f, 8.6f, 12.2f), Ferrule, Quaternion.LookRotation(harpN, sbUp));

            // Five graduated recessed sound holes sitting 100% flush on the flat central back spine (sin(72 deg) = 0.951).
            float[] holeT = { 0.14f, 0.30f, 0.46f, 0.62f, 0.78f };
            Quaternion backQ = Quaternion.LookRotation(-sbUp, sbDir); // Z points out the back; Y points along soundbox
            float spineSin = Mathf.Sin(Mathf.PI * 2f / 5f); // 0.95106
            float spineCos = Mathf.Cos(Mathf.PI * 2f / 5f); // 0.30902
            for (int h = 0; h < holeT.Length; h++)
            {
                float t = holeT[h];
                Vector3 p = Vector3.Lerp(sbA, sbB, t);
                float hTop = Mathf.Lerp(5.8f, 3.2f, t);
                float dBack = Mathf.Lerp(12.2f, 5.2f, t);
                float hw = Mathf.Lerp(13.2f, 5.2f, t);
                float spineHalfW = hw * 0.94f * spineCos;
                float rx = spineHalfW * 0.68f;
                float ry = Mathf.Lerp(6.2f, 3.2f, t);
                Vector3 backSurf = p + sbUp * (hTop - 1.4f - spineSin * dBack);
                HarpOval(backSurf - sbUp * 0.14f, backQ, rx + 0.55f, ry + 0.65f, Gold, 8);
                HarpOval(backSurf - sbUp * 0.24f, backQ, rx, ry, Cavity, 8);
            }

            // Exact top line of the soundboard centre string rib for flush string & eyelet attachment.
            Vector3 sbTopA = sbA + sbUp * (5.8f + 0.55f);
            Vector3 sbTopB = sbB + sbUp * (3.2f + 0.55f);
            float uTopA = Vector3.Dot(sbTopA - harpO, harpU), uTopB = Vector3.Dot(sbTopB - harpO, harpU);

            // --- 6. Tuning pins, sharping discs, string eyelets & concert-coloured playable strings ---
            int idx = 0;
            for (float uu = -72; uu <= 72; uu += 4.5f, idx++)
            {
                float tNeck = (uu + 80f) / 158f;
                float vNeck = NeckV(tNeck);
                float hNeck = Mathf.Lerp(11.6f, 7.2f, tNeck);
                float wNeck = Mathf.Lerp(7.4f, 5.4f, tNeck);

                // Tuning pin (steel peg passing through upper brass action plate on both sides).
                Vector3 pinC = HP(uu, vNeck - hNeck * 0.05f);
                B.Box(pinC, V(1.05f, 1.05f, wNeck + 4.2f), Chrome, face);

                // Double row of brass sharping discs (fourchettes) on both cheeks of the action plate.
                for (int s = -1; s <= 1; s += 2)
                {
                    float dn = s * (wNeck * 0.5f + 0.65f);
                    HarpHexDisc(HarpP(uu, vNeck - hNeck * 0.28f, dn), Quaternion.LookRotation(harpN * s, Y), 1.05f, Ferrule);
                    HarpHexDisc(HarpP(uu, vNeck - hNeck * 0.48f, dn), Quaternion.LookRotation(harpN * s, Y), 0.95f, Gold);
                }

                // String bottom anchor directly on top of the soundboard centre rib.
                float tTop = Mathf.Clamp01((uu - uTopA) / (uTopB - uTopA));
                float vb = Mathf.Lerp(sbTopA.y, sbTopB.y, tTop) - harpO.y;
                float vt = vNeck - hNeck * 0.48f;
                if (vt - vb < 10) continue;

                // Small gold string eyelet flush on the soundboard centre rib.
                HarpHexDisc(HP(uu, vb + 0.15f), Quaternion.LookRotation(sbUp, harpN), 1.1f, Ferrule);

                Vector3 a = HP(uu, vb), b = HP(uu, vt);
                Vector3 d = b - a;
                if (T.Intrudes((a + b) * .5f, Quaternion.LookRotation(d, harpN), V(.3f, .3f, d.magnitude * .5f), 10)) continue;

                // Concert harp string colours: Red C, Blue F, Gut-Cream for D, E, G, A, B.
                int strCol = idx % 7 == 0 ? RedC : idx % 7 == 3 ? BlueF : GutCream;
                float thick = Mathf.Lerp(0.72f, 0.42f, tNeck);
                Beam(a, b, thick, strCol);
                harpStrings.Add((a, b));
            }
            B.Bake("Harp", O);
            for (int side = -1; side <= 1; side += 2) { Quaternion look = Quaternion.LookRotation(harpN * side, Y); Flat2("siren", HarpP(-80, 50f, -side * 9.6f), look * X, Y, 46, 92); }
            Stuck("Harp figurehead", O);
        }

        // Fluted vertical column shaft: alternating protruding ridges and recessed grooves with directional shading.
        void HarpFlutedShaft(Vector3 a, Vector3 b, float rBot, float rTop, int flutes, int ridgeCol, int grooveCol, int rimCol)
        {
            int segs = flutes * 2;
            for (int i = 0; i < segs; i++)
            {
                float a0 = i * Mathf.PI * 2f / segs, a1 = (i + 1) * Mathf.PI * 2f / segs;
                float f0 = (i % 2 == 0) ? 1f : 0.83f, f1 = ((i + 1) % 2 == 0) ? 1f : 0.83f;
                Vector3 u0 = harpU * Mathf.Cos(a0) + harpN * Mathf.Sin(a0);
                Vector3 u1 = harpU * Mathf.Cos(a1) + harpN * Mathf.Sin(a1);
                int col = (i % 2 == 0) ? ridgeCol : grooveCol;
                HarpQuad(a + u0 * (rBot * f0), a + u1 * (rBot * f1), b + u1 * (rTop * f1), b + u0 * (rTop * f0), col, u0 + u1);
            }
            // Subtle gilded cap ring at top of tier.
            B.Prism(b - Y * 0.5f, b + Y * 0.5f, rTop + 0.35f, 12, rimCol, false);
        }

        // Directional flat-shaded quad matching SkyjackMesh's fake sun lighting.
        void HarpQuad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, int col, Vector3 normal)
        {
            float shade = normal.sqrMagnitude < 1e-8f ? 0.8f : 0.52f + 0.48f * Mathf.Clamp01(Vector3.Dot(normal.normalized, new Vector3(.35f, .85f, -.4f).normalized) * .5f + .5f);
            B.Quad(a, b, c, d, col, shade);
        }

        // Low-vertex 6-sided disc (18 verts) for sharping discs and eyelets.
        void HarpHexDisc(Vector3 centre, Quaternion q, float r, int col)
        {
            Vector3 n = q * Z;
            float shade = 0.52f + 0.48f * Mathf.Clamp01(Vector3.Dot(n, new Vector3(.35f, .85f, -.4f).normalized) * .5f + .5f);
            for (int i = 0; i < 6; i++)
            {
                float a0 = i * 60f * Mathf.Deg2Rad, a1 = (i + 1) * 60f * Mathf.Deg2Rad;
                Vector3 p0 = centre + q * V(Mathf.Cos(a0) * r, Mathf.Sin(a0) * r, 0);
                Vector3 p1 = centre + q * V(Mathf.Cos(a1) * r, Mathf.Sin(a1) * r, 0);
                B.Tri(centre, p0, p1, col, shade);
            }
        }

        // Low-vertex elliptical plate (3 * sides verts) for sound holes on the soundbox back.
        void HarpOval(Vector3 centre, Quaternion q, float rx, float ry, int col, int sides)
        {
            Vector3 n = q * Z;
            float shade = 0.52f + 0.48f * Mathf.Clamp01(Vector3.Dot(n, new Vector3(.35f, .85f, -.4f).normalized) * .5f + .5f);
            for (int i = 0; i < sides; i++)
            {
                float a0 = i * Mathf.PI * 2f / sides, a1 = (i + 1) * Mathf.PI * 2f / sides;
                Vector3 p0 = centre + q * V(Mathf.Cos(a0) * rx, Mathf.Sin(a0) * ry, 0);
                Vector3 p1 = centre + q * V(Mathf.Cos(a1) * rx, Mathf.Sin(a1) * ry, 0);
                B.Tri(centre, p0, p1, col, shade);
            }
        }

        static float NeckV(float t) => 128 - 90 * t + 20 * Mathf.Sin(2 * Mathf.PI * t);
        Vector3 HP(float uu, float vv) => harpO + harpU * uu + Y * vv;
        Vector3 HarpP(float uu, float vv, float nn) => harpO + harpU * uu + Y * vv + harpN * nn;
    }
}
#endif
