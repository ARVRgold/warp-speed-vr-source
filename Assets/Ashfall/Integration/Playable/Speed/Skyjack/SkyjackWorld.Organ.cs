#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- cathedral organ-pipe slalom
        internal float OrganFrom, OrganTo; internal const float PipeStep = 24;

        void Organ()
        {
            const int Oak = 0x3e2214, OakPanel = 0x59341e, OakDark = 0x25130a,
                Tin = 0xdbe2ec, TinBright = 0xf2f6ff,
                ZincGold = 0xe4b53b, ZincBright = 0xfae18e,
                Copper = 0xc86b38, CopperBright = 0xe8925e,
                Pewter = 0xb2bcc8, SlitDark = 0x101218;

            OrganFrom = T.ControlS[T.Organ] - 40; OrganTo = T.ControlS[T.OrganEnd] + 20;
            float gS = OrganFrom, best = 0;
            for (float s = OrganFrom + 60; s < OrganTo - 60; s += 4)
            {
                float t = Mathf.Abs(T.Turn(s));
                if (t > best) { best = t; gS = s; }
            }
            gS = T.MidGate(gS);
            float side = Mathf.Sign(T.Turn(gS)); if (side == 0) side = 1;
            Vector3 gC = T.At(gS) + T.Right(gS) * side * 20;
            GoldAt(gS, gC, false);

            var rng = new System.Random(88);
            int built = 0, pipeIdx = 0;
            var outerLeft = new List<(Vector3 basePos, float chestY, float topY, float r)>();
            var outerRight = new List<(Vector3 basePos, float chestY, float topY, float r)>();

            B.Carve = 0; foreach (int wood in new[] { Oak, OakPanel, OakDark }) B.Printed[wood] = SkyjackMesh.GrainY;
            for (float s = OrganFrom; s <= OrganTo; s += PipeStep)
                for (int sd = -1; sd <= 1; sd += 2)
                    for (int row = 0; row < 2; row++)
                    {
                        // Preserve exact baseline RNG sequence, slalom pipe positions, and 13 m clearance.
                        float lateral = sd * (row == 0 ? 22 + rng.Next(0, 17) : 52 + rng.Next(0, 31));
                        float along = s + rng.Next(-6, 7);
                        Vector3 trackP = T.At(along);
                        Vector3 b = trackP + T.Right(along) * lateral; b.y = Sea;
                        float r = row == 0 ? 4.5f + (float)rng.NextDouble() * 4 : 6 + (float)rng.NextDouble() * 5;
                        float top = trackP.y + (row == 0 ? 25 + rng.Next(0, 111) : 60 + rng.Next(0, 111));
                        int colRoll = rng.Next(0, 3);
                        Vector3 g = gC - b; g.y = 0;
                        if (g.magnitude < 24) continue;
                        Vector3 mid = (b + V(b.x, top, b.z)) * .5f;
                        if (T.Intrudes(mid, Quaternion.identity, V(r, (top - Sea) * .5f, r), 13)) continue;

                        // Harmonious mixed cathedral organ metals: tin silver, zinc gold, hammered copper, spotted pewter.
                        int bodyCol, bandCol, lipCol, lipHi;
                        int metalKind = colRoll == 0 ? 1 : (pipeIdx % 5 == 0 ? 2 : (pipeIdx % 5 == 3 ? 3 : 0));
                        if (metalKind == 1) { bodyCol = ZincGold; bandCol = ZincBright; lipCol = BrassDark; lipHi = ZincBright; }
                        else if (metalKind == 2) { bodyCol = Copper; bandCol = CopperBright; lipCol = 0x9c4822; lipHi = Ferrule; }
                        else if (metalKind == 3) { bodyCol = Pewter; bandCol = Brass; lipCol = 0x8d97a6; lipHi = TinBright; }
                        else { bodyCol = Tin; bandCol = TinBright; lipCol = Brass; lipHi = Ferrule; }

                        // Carved oak windchest plinth rising from the sea (non-overlapping cornice cap -> zero z-fighting!).
                        float chestY = Mathf.Clamp(trackP.y - 26f - r * .6f, Sea + 7f, Sea + 26f);
                        float footH = Mathf.Clamp(11f + r * 1.45f, 14f, 25f);
                        float mouthY = Mathf.Min(chestY + footH, top - 16f);
                        Vector3 dir = trackP - b; dir.y = 0; dir.Normalize();

                        float capH = 1.1f;
                        float pedH = Mathf.Max(2f, chestY - capH - Sea);
                        Quaternion pedQ = Quaternion.LookRotation(dir);
                        B.Box(V(b.x, Sea + pedH * .5f, b.z), V(r * 1.62f, pedH, r * 1.62f), Oak, pedQ);
                        B.Box(V(b.x, chestY - capH * .5f, b.z), V(r * 1.82f, capH, r * 1.82f), BrassDark, pedQ);

                        // Pipe toe collar + conical pipe foot tapering smoothly up to the mouth.
                        float toeR = r * .28f;
                        int detSides = row == 0 ? 8 : 6;
                        B.Prism(V(b.x, chestY, b.z), V(b.x, chestY + 1.35f, b.z), toeR * 1.38f, detSides, Brass, false, toeR * 1.05f);
                        B.Prism(V(b.x, chestY + 1.2f, b.z), V(b.x, mouthY, b.z), toeR, 8, bodyCol, false, r);

                        // Cylindrical resonator body rising from mouth to top.
                        B.Prism(V(b.x, mouthY, b.z), V(b.x, top, b.z), r, 8, bodyCol, false);

                        // Flared top crown rim + dark hollow bore.
                        B.Prism(V(b.x, top - 1.6f, b.z), V(b.x, top + .15f, b.z), r * 1.02f, 8, bandCol, false, r * 1.15f);
                        OrganPipeTopBore(V(b.x, top + .06f, b.z), r * .88f, SlitDark, 8);

                        // Metallic pipe collar band(s) along the resonator (always 8 sides to match 8-sided pipe body cleanly).
                        float bodyLen = top - mouthY;
                        // The face it sings with, at the height you fly at, turned toward whoever is coming.
                        float face = Mathf.Clamp(trackP.y + (pipeIdx * 7 % 5 - 1.2f) * 2.6f, mouthY + r * 2.9f, top - r * 1.7f), tall = r * 2.7f;
                        bool sings = top - mouthY > r * 5.2f && (row == 0 || pipeIdx % 3 != 0);
                        if (sings) Singer(pipeIdx, V(b.x, face, b.z), r, tall, (dir - T.Forward(along) * (Course.Reversed ? -.9f : .9f)));
                        if (bodyLen > 24f && !(sings && Mathf.Abs(mouthY + bodyLen * .52f - face) < tall * .58f))
                        {
                            float bandY = mouthY + bodyLen * .52f;
                            B.Prism(V(b.x, bandY - .95f, b.z), V(b.x, bandY + .95f, b.z), r * 1.07f, 8, bandCol, false);
                        }
                        if (row == 0 && bodyLen > 52f && !(sings && Mathf.Abs(mouthY + bodyLen * .24f - face) < tall * .58f))
                        {
                            float bandY2 = mouthY + bodyLen * .24f;
                            B.Prism(V(b.x, bandY2 - .7f, b.z), V(b.x, bandY2 + .7f, b.z), r * 1.06f, 8, lipHi, false);
                        }

                        // Sculpted cathedral pipe mouth (proud of cylinder radius -> zero body clipping!).
                        OrganPipeMouth(V(b.x, mouthY, b.z), dir, r, bodyCol, lipCol, lipHi, SlitDark);

                        if (row == 1)
                        {
                            if (sd < 0) outerLeft.Add((b, chestY, top, r));
                            else outerRight.Add((b, chestY, top, r));
                        }

                        pipeIdx++;
                        if (++built % 24 == 0) B.Bake("Organ pipes " + built / 24, O);
                    }
            B.Bake("Organ pipes last", O); Stuck("Organ choir", O);

            // Carved oak windchest tie-beams & gilded pipe-stay rails linking outer-row pipes into cohesive pipe flats.
            B.Carve = 0;
            OrganPipeFlatTies(outerLeft, Oak, OakPanel, Brass, 14f);
            OrganPipeFlatTies(outerRight, Oak, OakPanel, Brass, 14f);
            B.Bake("Organ casework rails", O);

            // 10 Monumental double-sided Cathedral Organ Casework Towers framing the slalom (cornices, gilded pipe-shades, crowns & finials).
            int towerNum = 0;
            // Grand twin entrance portal towers framing OrganFrom.
            for (int sd = -1; sd <= 1; sd += 2)
            {
                float ts = OrganFrom + 16f;
                OrganCaseTower(ts, sd * 48f, 34f, 16f, T.At(ts).y + 92f, gC, Oak, OakPanel, OakDark, Tin, ZincGold, Copper, SlitDark, towerNum++);
            }
            // 8 rhythmic double-sided cathedral towers along the sweeping S-curve (kept clear of orbit cameras!).
            for (int k = 0; k < 4; k++)
            {
                float ts = Mathf.Lerp(OrganFrom + 110f, OrganTo - 45f, k / 3f);
                for (int sd = -1; sd <= 1; sd += 2)
                {
                    float stagger = (sd > 0) ? 28f : -18f;
                    float sUse = Mathf.Clamp(ts + stagger, OrganFrom + 70f, OrganTo - 16f);
                    float lat = sd * (62f + ((k + (sd > 0 ? 1 : 0)) % 2) * 6f);
                    float h = T.At(sUse).y + 96f + ((k % 3) * 14f);
                    OrganCaseTower(sUse, lat, 35f, 17f, h, gC, Oak, OakPanel, OakDark, Tin, ZincGold, Copper, SlitDark, towerNum++);
                }
                if (k == 1) B.Bake("Organ towers 1", O);
            }
            B.Bake("Organ towers 2", O);

            // Grand Cathedral Organ Console on a carved oak choir loft at the organ exit (front-and-center in organ-pov-4!).
            OrganConsole(OrganTo + 34f, -46f, Oak, OakPanel, OakDark, TinBright);
            B.Bake("Organ console", O);
            // Track package (v0.2.6): chicane tuning forks and the bass pipes round the console inside the helter-skelter loop.
            TrackFeatures();
        }

        // Low-vertex 8-triangle hollow top bore for organ pipes (24 verts).
        void OrganPipeTopBore(Vector3 c, float r, int col, int sides)
        {
            for (int i = 0; i < sides; i++)
            {
                float a0 = i * Mathf.PI * 2f / sides, a1 = (i + 1) * Mathf.PI * 2f / sides;
                B.Tri(c, c + V(Mathf.Cos(a0) * r, 0, Mathf.Sin(a0) * r), c + V(Mathf.Cos(a1) * r, 0, Mathf.Sin(a1) * r), col, .85f);
            }
        }

        // Authentic cathedral organ pipe mouth (labium): recessed dark slit, bright languid, lower lip, bay-leaf upper lip & neat ears.
        // Positioned cleanly outside radius r so the octagonal pipe body never pokes through the lips.
        void OrganPipeMouth(Vector3 centre, Vector3 dir, float r, int bodyCol, int lipCol, int lipHi, int slitCol)
        {
            Vector3 right = Vector3.Cross(Y, dir).normalized;
            Quaternion q = Quaternion.LookRotation(dir);
            float w = r * .78f;
            float slitH = r * .46f;
            Vector3 front = centre + dir * (r * .98f);

            // Dark recessed mouth windway slit.
            B.Box(front, V(w, slitH, .65f), slitCol, q);

            // Crisp bright languid bar directly under the dark slit.
            Vector3 langP = front - Y * (slitH * .54f) + dir * .38f;
            B.Quad(
                langP - right * (w * .52f) - Y * (.15f * r),
                langP + right * (w * .52f) - Y * (.15f * r),
                langP + right * (w * .52f) + Y * (.06f * r),
                langP - right * (w * .52f) + Y * (.06f * r), lipHi, 1f);

            // Lower lip sloping cleanly down onto the conical foot.
            Vector3 loTopL = langP - right * (w * .52f) - Y * (.14f * r);
            Vector3 loTopR = langP + right * (w * .52f) - Y * (.14f * r);
            Vector3 loBotL = centre + dir * (r * .97f) - right * (w * .34f) - Y * (r * .88f);
            Vector3 loBotR = centre + dir * (r * .97f) + right * (w * .34f) - Y * (r * .88f);
            B.Quad(loBotL, loBotR, loTopR, loTopL, lipCol, .88f);

            // Upper lip: sculpted bay-leaf arch sitting cleanly proud of the cylinder wall (r * 1.03..1.05).
            Vector3 upBotL = centre + dir * (r * 1.045f) - right * (w * .52f) + Y * (slitH * .5f);
            Vector3 upBotR = centre + dir * (r * 1.045f) + right * (w * .52f) + Y * (slitH * .5f);
            Vector3 upMidL = centre + dir * (r * 1.035f) - right * (w * .44f) + Y * (slitH * .5f + r * .62f);
            Vector3 upMidR = centre + dir * (r * 1.035f) + right * (w * .44f) + Y * (slitH * .5f + r * .62f);
            Vector3 upPeak = centre + dir * (r * 1.025f) + Y * (slitH * .5f + r * 1.18f);
            B.Quad(upBotL, upBotR, upMidR, upMidL, lipHi, .96f);
            B.Tri(upMidL, upMidR, upPeak, lipCol, .92f);

            // Compact, crisp flanking vertical pipe ears hugging the sides of the mouth slit.
            float earH = slitH * 1.35f;
            foreach (float sx in new[] { -1f, 1f })
            {
                Vector3 eBase = front + right * (sx * (w * .52f));
                B.Quad(
                    eBase - Y * (earH * .45f) - dir * .12f,
                    eBase - Y * (earH * .45f) + dir * (.20f * r),
                    eBase + Y * (earH * .62f) + dir * (.14f * r),
                    eBase + Y * (earH * .62f) - dir * .12f, bodyCol, .92f);
            }
        }

        void OrganPipeFlatTies(List<(Vector3 basePos, float chestY, float topY, float r)> pipes, int oak, int oakPanel, int goldTrim, float clear)
        {
            for (int i = 0; i < pipes.Count - 1; i++)
            {
                var a = pipes[i];
                var b = pipes[i + 1];
                float d = Vector3.Distance(a.basePos, b.basePos);
                if (d < 10f || d > 56f) continue;

                float yLo = Mathf.Min(a.chestY, b.chestY) - 2.4f;
                Vector3 pa = V(a.basePos.x, yLo, a.basePos.z), pb = V(b.basePos.x, yLo, b.basePos.z);
                Vector3 dir = pb - pa;
                Quaternion q = Quaternion.LookRotation(dir.normalized, Y);
                if (!T.Intrudes((pa + pb) * .5f, q, V(2.4f, 3.0f, d * .5f), clear))
                {
                    Beam(pa, pb, 3.6f, oak, 4.8f);
                    Beam(pa + Y * 2.65f, pb + Y * 2.65f, 4.0f, goldTrim, .55f);
                }
                if ((i & 1) == 0)
                {
                    float yHi = Mathf.Min(a.topY, b.topY) - 16f;
                    if (yHi > yLo + 28f)
                    {
                        Vector3 ua = V(a.basePos.x, yHi, a.basePos.z), ub = V(b.basePos.x, yHi, b.basePos.z);
                        if (!T.Intrudes((ua + ub) * .5f, q, V(1.6f, 2.0f, d * .5f), clear))
                            Beam(ua, ub, 2.2f, oakPanel, 2.6f);
                    }
                }
            }
        }

        // Monumental double-sided cathedral organ casework tower: detailed Gothic paneling on BOTH front and exterior back!
        void OrganCaseTower(float s, float lateral, float width, float depth, float topY, Vector3 goldRingPos,
            int oak, int oakPanel, int oakDark, int tin, int zincGold, int copper, int slitDark, int seed)
        {
            Vector3 trackP = T.At(s);
            Vector3 pos = trackP + T.Right(s) * lateral; pos.y = Sea;
            Vector3 toTrack = trackP - pos; toTrack.y = 0;
            if (toTrack.sqrMagnitude < 1e-4f) return;
            Vector3 fwd = toTrack.normalized;
            Vector3 right = Vector3.Cross(Y, fwd).normalized;
            Quaternion q = Quaternion.LookRotation(fwd);

            Vector3 g = goldRingPos - pos; g.y = 0;
            if (g.magnitude < 30f) return;
            float totalH = topY - Sea;
            if (totalH < 50f) return;
            if (T.Intrudes(V(pos.x, Sea + totalH * .5f, pos.z), q, V(width * .55f, totalH * .5f, depth * .6f), 17f)) return;

            float baseTop = Mathf.Clamp(trackP.y - 18f, Sea + 16f, Sea + 44f);
            float baseH = baseTop - Sea;
            float corniceY = topY - 12f;
            float bayH = corniceY - baseTop;
            if (bayH < 24f) return;

            // 1. Lower carved oak wainscot base with recessed panels on front & back + gilded impost cornice.
            B.Box(V(pos.x, Sea + baseH * .5f, pos.z), V(width, baseH, depth), oak, q);
            for (int p = -1; p <= 1; p++)
            {
                Vector3 pcF = V(pos.x, Sea + baseH * .52f, pos.z) + right * (p * width * .29f) + fwd * (depth * .5f + .25f);
                B.Box(pcF, V(width * .22f, baseH * .66f, .6f), oakPanel, q);
            }
            B.Box(V(pos.x, baseTop + .9f, pos.z), V(width + 4.4f, 2.2f, depth + 3.4f), oakDark, q);
            B.Box(V(pos.x, baseTop + 2.3f, pos.z), V(width + 5.2f, .8f, depth + 4.0f), Gold, q);

            // 2. Dark oak core wall + Gothic exterior back paneling (so orbit shots show ornate cathedral architecture!).
            B.Box(V(pos.x, baseTop + bayH * .5f, pos.z) - fwd * (depth * .30f), V(width - 4f, bayH, depth * .38f), oakDark, q);
            // Exterior back Gothic vertical recessed oak panels & gilded frieze band!
            for (int p = -1; p <= 1; p++)
            {
                Vector3 pcB = V(pos.x, baseTop + bayH * .5f, pos.z) + right * (p * width * .26f) - fwd * (depth * .50f);
                B.Box(pcB, V(width * .19f, bayH * .82f, .8f), oakPanel, q);
                B.Box(pcB + Y * (bayH * .41f), V(width * .21f, 1.4f, 1.1f), Brass, q);
            }
            B.Box(V(pos.x, baseTop + bayH * .5f, pos.z) - fwd * (depth * .52f), V(width - 3f, 2.2f, .9f), Gold, q);

            // Flanking fluted cathedral pilasters (visible from both front and back!).
            foreach (float sx in new[] { -1f, 1f })
            {
                Vector3 pil = V(pos.x, baseTop + bayH * .5f, pos.z) + right * (sx * (width * .45f));
                B.Box(pil, V(5.2f, bayH, depth * .96f), oak, q);
                B.Box(pil + fwd * (depth * .49f), V(1.4f, bayH - 4f, .5f), Brass, q);
                B.Box(pil - fwd * (depth * .49f), V(1.4f, bayH - 4f, .5f), Brass, q);
                B.Box(pil + Y * (bayH * .5f - 2.0f), V(6.6f, 3.0f, depth * 1.06f), Gold, q);
            }

            // 3. Graduated facade prospect pipes (5 symmetrical mitred pipes standing inside the front bay!).
            int pMetal = (seed % 3 == 0) ? tin : (seed % 3 == 1 ? zincGold : copper);
            int pBand = (seed % 3 == 0) ? Gold : (seed % 3 == 1 ? 0xf2f6ff : Ferrule);
            for (int k = -2; k <= 2; k++)
            {
                int dist = Mathf.Abs(k);
                float pr = Mathf.Lerp(3.3f, 2.1f, dist / 2f);
                float px = k * (width * .155f);
                float pBot = baseTop + 2.7f;
                float pFoot = pBot + 7.5f + (2 - dist) * 2.2f;
                float pTop = corniceY - 2.5f - dist * 5.2f;
                Vector3 pb = V(pos.x, pBot, pos.z) + right * px + fwd * (depth * .18f + (2 - dist) * .8f);
                B.Prism(pb, V(pb.x, pFoot, pb.z), pr * .28f, 6, pMetal, false, pr);
                B.Prism(V(pb.x, pFoot, pb.z), V(pb.x, pTop, pb.z), pr, 6, pMetal, false);
                Vector3 mp = V(pb.x, pFoot, pb.z) + fwd * (pr * .98f);
                B.Box(mp, V(pr * .86f, pr * .5f, .5f), slitDark, q);
                B.Box(mp + Y * (pr * .62f), V(pr * .92f, pr * .7f, .5f), pBand, q);
            }

            // 4. Gilded Gothic pipe-shade carvings curving across the upper bay under the cornice!
            {
                float shadeY = corniceY - 3.6f;
                Vector3 sf = V(pos.x, shadeY, pos.z) + fwd * (depth * .46f);
                B.Box(sf, V(width - 6f, 2.2f, 1.2f), Gold, q);
                for (int k = -2; k <= 2; k++)
                {
                    float frac = Mathf.Abs(k) / 2f;
                    float drop = 4.8f + frac * 10.5f;
                    Vector3 fin = sf + right * (k * (width * .16f)) - Y * (drop * .5f);
                    B.Box(fin, V(1.6f, drop, 1.1f), (k % 2 == 0) ? Ferrule : Gold, q);
                }
                B.Box(sf - Y * 3.8f + fwd * .4f, V(5.2f, 5.2f, 1.1f), Ferrule, q * Quaternion.Euler(0, 0, 45f));
                foreach (float sx in new[] { -1f, 1f })
                    Beam(sf + right * (sx * width * .38f) - Y * 13f, sf - Y * 2.5f, 1.7f, Gold, 1.5f);
            }

            // 5. Stepped overhanging cathedral cornice & entablature.
            B.Box(V(pos.x, corniceY + 1.2f, pos.z), V(width + 5.6f, 2.5f, depth + 4.4f), oak, q);
            B.Box(V(pos.x, corniceY + 3.2f, pos.z), V(width + 8.6f, 2.1f, depth + 6.0f), oakDark, q);
            B.Box(V(pos.x, corniceY + 4.6f, pos.z), V(width + 9.4f, .95f, depth + 6.6f), Gold, q);

            // 6. Ornate Gothic crown / pediment cresting & soaring spire finials!
            float crownBase = corniceY + 5.1f;
            B.Box(V(pos.x, crownBase + 2.4f, pos.z), V(width * .68f, 4.6f, depth * .68f), oakPanel, q);
            B.Box(V(pos.x, crownBase + 6.2f, pos.z), V(width * .42f, 3.6f, depth * .54f), Gold, q);
            Vector3 spireA = V(pos.x, crownBase + 8.0f, pos.z);
            B.Prism(spireA, spireA + Y * 22f, 3.8f, 6, Gold, true, .45f);
            B.Prism(spireA + Y * 21.5f, spireA + Y * 25.5f, 1.9f, 6, Ferrule);
            foreach (float sx in new[] { -1f, 1f })
            {
                Vector3 pinA = V(pos.x, crownBase + .5f, pos.z) + right * (sx * (width * .44f));
                B.Box(pinA + Y * 2.4f, V(4.2f, 4.8f, 4.2f), oak, q);
                B.Prism(pinA + Y * 4.8f, pinA + Y * 18.5f, 2.4f, 6, Brass, true, .35f);
                B.Prism(pinA + Y * 18.0f, pinA + Y * 20.5f, 1.3f, 6, Ferrule);
            }
        }

        // Grand Cathedral Organ Console on a carved oak choir loft: 4 stacked manuals, coloured drawstop knobs, swell shoes, pedalboard & bench.
        void OrganConsole(float s, float lateral, int oak, int oakPanel, int oakDark, int tinBright)
        {
            Vector3 trackP = T.At(s);
            Vector3 baseP = trackP + T.Right(s) * lateral;
            float deckY = trackP.y - 11.5f;
            baseP.y = deckY;

            // Face back at ~38 deg toward the exiting player so all 4 manuals, stop knobs & pedalboard shine in organ-pov-4!
            Vector3 backDir = -T.Forward(s); backDir.y = 0; backDir.Normalize();
            Vector3 inDir = -T.Right(s) * Mathf.Sign(lateral); inDir.y = 0; inDir.Normalize();
            Vector3 fwd = (backDir * .78f + inDir * .62f).normalized;
            Vector3 right = Vector3.Cross(Y, fwd).normalized;
            Quaternion q = Quaternion.LookRotation(fwd);

            // Safety check against flight corridor (console sits at ~46 m lateral distance, well outside the 15 m gate!).
            if (T.Intrudes(V(baseP.x, deckY + 4f, baseP.z), q, V(15f, 14f, 13f), 15f)) return;

            // 1. Carved oak organ-loft pedestal rising from the sea to deckY + cantilevered balcony gallery & corbels.
            float pierH = deckY - Sea;
            B.Box(V(baseP.x, Sea + pierH * .5f, baseP.z), V(26f, pierH, 24f), oak, q);
            for (int p = -1; p <= 1; p++)
            {
                B.Box(V(baseP.x, Sea + pierH * .55f, baseP.z) + right * (p * 7.5f) + fwd * 12.2f, V(5.5f, pierH * .72f, .7f), oakPanel, q);
                B.Box(V(baseP.x, Sea + pierH * .55f, baseP.z) + right * (p * 7.5f) - fwd * 12.2f, V(5.5f, pierH * .72f, .7f), oakPanel, q);
            }
            // Mid-pier gilded belt course & angled oak corbel brackets supporting the cantilevered balcony.
            B.Box(V(baseP.x, Sea + pierH * .55f, baseP.z), V(27.6f, 1.4f, 25.6f), Gold, q);
            foreach (float sx in new[] { -11f, 11f })
            {
                Beam(V(baseP.x, deckY - 12f, baseP.z) + right * sx + fwd * 11.5f, baseP + right * (sx * 1.55f) + fwd * 15.5f - Y * 2.2f, 2.6f, oakDark, 2.6f);
                Beam(V(baseP.x, deckY - 12f, baseP.z) + right * sx - fwd * 11.5f, baseP + right * (sx * 1.55f) - fwd * 15.5f - Y * 2.2f, 2.6f, oakDark, 2.6f);
            }
            // Overhanging choir loft balcony floor & gilded balustrade trim (non-overlapping top rail).
            B.Box(baseP - Y * 1.4f, V(42f, 2.2f, 34f), oakDark, q);
            B.Box(baseP + Y * .05f, V(43f, .7f, 35f), Gold, q);
            foreach (float sx in new[] { -19.5f, 19.5f })
                B.Box(baseP + right * sx + Y * 2.3f, V(1.6f, 3.8f, 33f), oakPanel, q);

            // 2. Main Cathedral Organ Console Cabinet (30 m wide, 18 m tall, 11 m deep).
            Vector3 cabC = baseP - fwd * 4.2f;
            B.Box(cabC + Y * 9.4f, V(30f, 18f, 11f), oak, q);
            // Ornate paneled upper hood, carved cornice & golden Gothic finial.
            B.Box(cabC + Y * 19.4f + fwd * 1.4f, V(32.5f, 2.0f, 14.5f), oakDark, q);
            B.Box(cabC + Y * 20.8f + fwd * 1.8f, V(33.2f, .8f, 15.2f), Gold, q);
            B.Box(cabC + Y * 22.5f + fwd * 1.0f, V(18f, 2.6f, 3.0f), Brass, q);
            B.Prism(cabC + Y * 23.8f + fwd * 1.0f, cabC + Y * 30.5f + fwd * 1.0f, 2.2f, 6, Gold, true, .3f);
            // Flanking sculpted console side cheeks (curved armrests).
            foreach (float sx in new[] { -14.8f, 14.8f })
            {
                B.Box(cabC + right * sx + Y * 6.9f + fwd * 6.2f, V(2.4f, 13f, 8.8f), oakPanel, q);
                B.Box(cabC + right * sx + Y * 13.75f + fwd * 6.2f, V(2.6f, .7f, 9.2f), Gold, q);
                B.Box(cabC + right * sx + Y * 4.4f + fwd * 10.6f, V(2.4f, 8.0f, 4.2f), oak, q);
            }

            // 3. Recessed Music Desk above the top manual (warm wood frame + brass ledge + open cream score).
            Quaternion deskQ = q * Quaternion.Euler(-18f, 0, 0);
            Vector3 deskP = cabC + Y * 15.2f + fwd * 5.6f;
            B.Box(deskP, V(14.5f, 4.4f, .8f), oakDark, deskQ);
            B.Box(deskP - Y * 2.1f + fwd * .65f, V(15.2f, .55f, 1.4f), Brass, q);
            B.Box(deskP - right * 2.9f + fwd * .48f, V(5.2f, 3.6f, .25f), Ivory, deskQ);
            B.Box(deskP + right * 2.9f + fwd * .48f, V(5.2f, 3.6f, .25f), Ivory, deskQ);

            // 4. Four Stacked Manuals (Choir, Great, Swell, Solo) with ivory/ebony keys & thumb pistons!
            for (int m = 0; m < 4; m++)
            {
                float my = 7.0f + m * 1.5f;
                float mz = 10.6f - m * 1.3f;
                Vector3 mc = cabC + Y * my + fwd * mz;
                B.Box(mc - Y * .42f, V(16.8f, .55f, 3.2f), oakDark, q);
                B.Box(mc + Y * .18f - fwd * 1.25f, V(16.0f, .35f, .35f), 0xb81e30, q);
                for (int p = -2; p <= 2; p++)
                    B.Box(mc - Y * .45f + right * (p * 2.6f) + fwd * 1.68f, V(.65f, .3f, .32f), Ivory, q);

                const int WK = 16;
                float kw = 15.4f / WK;
                for (int k = 0; k < WK; k++)
                {
                    float kx = (k - (WK - 1) * .5f) * kw;
                    B.Box(mc + right * kx + Y * .05f + fwd * .2f, V(kw * .88f, .38f, 2.5f), Ivory, q);
                    int d = k % 7;
                    if (k < WK - 1 && (d == 0 || d == 1 || d == 3 || d == 4 || d == 5))
                        B.Box(mc + right * (kx + kw * .5f) + Y * .38f - fwd * .35f, V(kw * .56f, .44f, 1.45f), Ebony, q);
                }
            }

            // 5. Angled Terraced Stop Jambs on BOTH left and right with gleaming COLOURED STOP KNOBS!
            int[] stopCols = { 0xe0283c, Ivory, 0x2878e0, Gold, 0x24b468, Ivory, 0xf06228, 0xe0283c };
            foreach (float sx in new[] { -1f, 1f })
            {
                Quaternion jambQ = q * Quaternion.Euler(0, -sx * 24f, 0);
                Vector3 jambC = cabC + right * (sx * 11.4f) + Y * 11.0f + fwd * 7.8f;
                Vector3 jRight = jambQ * X, jFwd = jambQ * Z;
                B.Box(jambC, V(5.8f, 8.8f, 1.1f), oakDark, jambQ);
                B.Box(jambC + Y * 4.6f, V(6.0f, .4f, 1.3f), Brass, jambQ);
                for (int r = 0; r < 4; r++)
                    for (int c = 0; c < 4; c++)
                    {
                        Vector3 kp = jambC + jRight * ((c - 1.5f) * 1.28f) + Y * ((r - 1.5f) * 1.9f) + jFwd * .75f;
                        int sc = stopCols[(r * 2 + c + (sx > 0 ? 1 : 0)) % stopCols.Length];
                        B.Box(kp, V(.46f, .46f, .85f), Ebony, jambQ);
                        B.Box(kp + jFwd * .48f, V(.92f, .92f, .38f), sc, jambQ);
                    }
            }

            // 6. Three Brass Expression / Swell Pedals above the pedalboard.
            for (int e = -1; e <= 1; e++)
                B.Box(cabC + right * (e * 2.6f) + Y * 3.5f + fwd * 7.2f, V(1.6f, 1.9f, 1.2f), (e == 0) ? Brass : 0x2a2e38, q * Quaternion.Euler(-22f, 0, 0));

            // 7. Wide Concave Wooden Pedalboard (18 maple naturals + 12 raised dark-walnut sharps).
            Vector3 pedBase = cabC + Y * 1.25f + fwd * 11.2f;
            B.Box(pedBase - Y * .35f, V(19.5f, .7f, 7.6f), oakDark, q);
            const int PK = 18;
            float pw = 17.4f / PK;
            for (int k = 0; k < PK; k++)
            {
                float px = (k - (PK - 1) * .5f) * pw;
                float dish = Mathf.Pow((k - (PK - 1) * .5f) / 9f, 2f) * .55f;
                B.Box(pedBase + right * px + Y * (.18f + dish), V(pw * .76f, .52f, 6.4f), Maple, q);
                int d = k % 7;
                if (k < PK - 1 && (d == 0 || d == 1 || d == 3 || d == 4 || d == 5))
                    B.Box(pedBase + right * (px + pw * .5f) + Y * (.68f + dish) - fwd * 1.8f, V(pw * .55f, .68f, 2.2f), 0x261a14, q);
            }

            // 8. Organist's Carved Oak Bench with crimson velvet cushion standing in front of the pedalboard.
            Vector3 benchC = cabC + fwd * 15.8f;
            B.Box(benchC + Y * 4.5f, V(18.5f, .95f, 4.4f), oakPanel, q);
            B.Box(benchC + Y * 5.25f, V(17.8f, .55f, 3.8f), 0xa81c30, q);
            foreach (float sx in new[] { -8.2f, 8.2f })
            {
                B.Box(benchC + right * sx + Y * 2.4f, V(1.3f, 4.2f, 3.8f), oak, q);
                B.Box(benchC + right * sx + Y * .55f, V(1.8f, .5f, 4.6f), oakDark, q);
            }
            B.Box(benchC + Y * 1.7f, V(16.4f, .65f, .9f), oakDark, q);

            // Gleaming miniature choir-pipe crest rising behind the console cabinet.
            for (int k = -3; k <= 3; k++)
            {
                int dist = Mathf.Abs(k);
                float pr = Mathf.Lerp(1.65f, 1.05f, dist / 3f);
                float ph = 18f + (3 - dist) * 4.8f;
                Vector3 pp = cabC - fwd * 5.8f + right * (k * 3.6f) + Y * 19.2f;
                B.Prism(pp, pp + Y * ph, pr, 6, (dist % 2 == 0) ? tinBright : Gold, true);
            }
        }
    }
}
#endif
