#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- grand piano: fly under the propped lid
        internal float PianoIn, PianoOut;
        static float CurveX(float z) => z >= 240 ? 490 : 490 + 150 * (1 - Mathf.Cos(Mathf.PI / 2 * (240 - z) / 210));
        static Vector3 Lid(float x, float z)
        {
            const float A = 28 * Mathf.Deg2Rad;
            float d = 700 - x;
            return V(700 - d * Mathf.Cos(A), -52.5f + d * Mathf.Sin(A), z);
        }

        void Piano()
        {
            const float Board = -59.2f;
            const float CaseBot = -59.4f; // leaves 6.6 m clear below rim for turned legs, brass casters & pedal lyre
            const int Lacquer = 0x13151c, LacquerHi = 0x2c3040, LidUnder = 0x161822,
                LidEdgeLight = 0x9894a0, LidPin = 0xe0cca2, InnerWood = 0x9e5e2e, InnerWoodHi = 0xc27e46,
                SpruceA = 0xe5bc76, SpruceB = 0xddb26a, BridgeWood = 0x6b3a1c,
                PlateGold = 0xd2a138, PlateBright = 0xebc65c, PlateRim = 0x9a701c,
                Copper = 0xc66936, CopperHi = 0xda7e46, Steel = 0xdce3ed, SteelSoft = 0xc2ccd8,
                PinWood = 0xc49254, PinBlue = 0x3b485c, FeltRed = 0xb82236;

            // Smooth concert-grand silhouette: straight bass spine (x=700), rounded tail, curved treble bentside.
            var outline = new List<Vector2>
            {
                V2(490, 330), V2(700, 330), V2(700, 62),
                V2(694, 43), V2(680, 31), V2(660, 27), V2(640, 33), V2(624, 44)
            };
            for (float z = 54; z <= 240; z += 14) outline.Add(V2(CurveX(z), z));

            Vector2 mid = Vector2.zero;
            foreach (var p in outline) mid += p;
            mid /= outline.Count;

            B.Carve = 0; foreach (int wood in new[] { SpruceA, SpruceB, InnerWood, InnerWoodHi, BridgeWood, PinWood, 0x6c3620, 0x8a482c, 0x452012 }) B.Printed[wood] = SkyjackMesh.GrainZ;

            // 1. Spruce soundboard + dark underside belly plate.
            for (int i = 0; i < outline.Count; i++)
            {
                Vector2 a = outline[i], b = outline[(i + 1) % outline.Count];
                B.Tri(V(mid.x, Board, mid.y), V(a.x, Board, a.y), V(b.x, Board, b.y), (i & 1) == 0 ? SpruceA : SpruceB);
                B.Tri(V(mid.x, CaseBot, mid.y), V(b.x, CaseBot, b.y), V(a.x, CaseBot, a.y), 0x1c1714, .65f);
            }

            // 2. Golden cast-iron plate (harp) inset cleanly inside the wood inner rim.
            const float PlateY = Board + .8f;
            for (int i = 0; i < outline.Count; i++)
            {
                Vector2 a = outline[i], b = outline[(i + 1) % outline.Count];
                Vector2 ai = Vector2.Lerp(a, mid, .085f), bi = Vector2.Lerp(b, mid, .085f);
                B.Tri(V(mid.x, PlateY, mid.y), V(ai.x, PlateY, ai.y), V(bi.x, PlateY, bi.y), PlateGold);
                // Raised golden plate flange lip along the perimeter.
                Beam(V(ai.x, PlateY + .2f, ai.y), V(bi.x, PlateY + .2f, bi.y), 2.3f, PlateBright, .5f);
                // Perimeter plate bolts & hitch-pin bosses.
                if (i >= 2 && (i & 1) == 0)
                {
                    Vector2 bp = Vector2.Lerp(ai, bi, .5f);
                    B.Prism(V(bp.x, PlateY + .42f, bp.y), V(bp.x, PlateY + .92f, bp.y), .95f, 6, Ferrule);
                }
            }

            // Radiating cast-iron structural struts / ribs and cross-braces (positioned cleanly between portholes!).
            var struts = new[]
            {
                (V2(506, 304), V2(506, 232)),
                (V2(554, 304), V2(544, 184)),
                (V2(604, 304), V2(624, 62)),
                (V2(650, 304), V2(672, 48)),
                (V2(686, 304), V2(686, 62)),
                (V2(546, 210), V2(684, 210)),
                (V2(582, 128), V2(684, 128)),
            };
            foreach (var (sa, sb) in struts)
            {
                Beam(V(sa.x, PlateY + .52f, sa.y), V(sb.x, PlateY + .52f, sb.y), 3.5f, PlateGold, .95f);
                Beam(V(sa.x, PlateY + 1.02f, sa.y), V(sb.x, PlateY + 1.02f, sb.y), 1.9f, Ferrule, .25f);
                B.Prism(V(sa.x, PlateY + .92f, sa.y), V(sa.x, PlateY + 1.4f, sa.y), 1.35f, 6, 0x464c58);
                B.Prism(V(sb.x, PlateY + .92f, sb.y), V(sb.x, PlateY + 1.4f, sb.y), 1.35f, 6, 0x464c58);
            }

            // Six big round cast-iron portholes nestled cleanly inside the bays between struts (zero strut overlap!).
            var holes = new[]
            {
                (V2(528, 256), 11.5f), (V2(579, 256), 13.5f), (V2(631, 256), 12.0f),
                (V2(582, 168), 12.2f), (V2(638, 168), 11.2f), (V2(646, 88), 10.0f)
            };
            foreach (var (hc, hr) in holes)
            {
                PianoTriDisc(V(hc.x, PlateY + .06f, hc.y), hr, 0x382412, 12);
                PianoTriDisc(V(hc.x, PlateY + .11f, hc.y), hr * .74f, 0x624322, 12);
                B.Prism(V(hc.x, PlateY, hc.y), V(hc.x, PlateY + .62f, hc.y), hr + 2.1f, 12, PlateBright, false, hr + 1.35f);
                B.Disc(V(hc.x, PlateY + .64f, hc.y), Flat, hr - .25f, hr + 1.4f, Ferrule, 12);
                B.Prism(V(hc.x, PlateY + .06f, hc.y), V(hc.x, PlateY + .62f, hc.y), hr - .35f, 12, PlateRim, false, hr - .25f);
            }

            // Curved wooden soundboard bridges (treble/tenor bridge + elevated overstrung bass bridge).
            Vector2 prevBr = V2(510, 238);
            for (int k = 1; k <= 7; k++)
            {
                float t = k / 7f;
                Vector2 br = V2(Mathf.Lerp(510, 672, t), 238 - 172 * Mathf.Pow(t, 1.12f));
                Beam(V(prevBr.x, PlateY + .72f, prevBr.y), V(br.x, PlateY + .72f, br.y), 2.7f, BridgeWood, 1.1f);
                prevBr = br;
            }
            Beam(V(566, PlateY + 1.1f, 152), V(646, PlateY + 1.1f, 64), 3.3f, 0x5c2e16, 1.35f);
            Beam(V(566, PlateY + 1.82f, 152), V(646, PlateY + 1.82f, 64), 1.3f, Brass, .24f);

            // Capo d'astro / agraffe pressure bar across the strike line.
            Beam(V(500, PlateY + 1.05f, 303), V(690, PlateY + 1.05f, 303), 2.5f, Brass, 1.05f);
            Beam(V(500, PlateY + 1.62f, 303), V(690, PlateY + 1.62f, 303), 1.1f, Ferrule, .22f);

            // 3. Overstrung strings: bright steel treble/tenor underneath, gleaming copper bass sweeping diagonally above.
            for (int i = 0; i < 40; i++)
            {
                float t = i / 39f;
                float x0 = Mathf.Lerp(503, 642, t);
                float x1 = Mathf.Lerp(506, 686, Mathf.Pow(t, 1.06f));
                float zLim = x1 >= 635 ? 48f : (240 - 420 / Mathf.PI * Mathf.Acos(Mathf.Clamp(1 - (x1 - 490) / 150f, -1f, 1f)) + 14f);
                float z1 = Mathf.Max(zLim, Mathf.Lerp(232, 46, Mathf.Pow(t, .92f)));
                Beam(V(x0, Board + 2.15f, 304), V(x1, Board + 2.15f, z1), .36f, (i % 3 == 0) ? SteelSoft : Steel, .30f);
            }
            for (int i = 0; i < 18; i++)
            {
                float t = i / 17f;
                float x0 = Mathf.Lerp(646, 690, t);
                float x1 = Mathf.Lerp(568, 644, t);
                float z1 = Mathf.Lerp(150, 64, t);
                Beam(V(x0, Board + 2.82f, 304), V(x1, Board + 2.82f, z1), .44f, (i & 1) == 0 ? Copper : CopperHi, .36f);
            }

            // 4. Tuning-pin block (maple wrestplank) with staggered rows of blued-steel tuning pins.
            B.Box(V(595, Board + 1.15f, 316.5f), V(188, 1.5f, 13.5f), PinWood);
            B.Box(V(595, Board + 1.95f, 310.2f), V(188, .32f, 1.2f), PlateBright);
            B.Box(V(595, Board + 1.95f, 322.8f), V(188, .32f, 1.2f), PlateBright);
            for (int row = 0; row < 3; row++)
            {
                float pz = 312.8f + row * 3.8f;
                float stagger = (row & 1) * 3.2f;
                for (float px = 506 + stagger; px <= 685; px += 7.2f)
                    B.Prism(V(px, Board + 1.9f, pz), V(px, Board + 3.25f, pz), .48f, 4, PinBlue, false);
            }

            // 5. Rows of hammers (ivory felt + crimson underfelt on maple shanks) and stepped ebony dampers.
            B.Box(V(595, Board + 1.95f, 308.5f), V(186, .85f, 1.8f), 0x2c2018);
            for (float hx = 505; hx <= 685; hx += 4.8f)
            {
                B.Box(V(hx, Board + 2.35f, 307.2f), V(.85f, .5f, 2.8f), Maple);
                B.Box(V(hx, Board + 2.82f, 305.8f), V(2.5f, 1.15f, 1.6f), Ivory);
                B.Box(V(hx, Board + 2.35f, 305.8f), V(2.3f, .36f, 1.65f), FeltRed);
            }
            for (int d = 0; d < 28; d++)
            {
                float t = d / 27f;
                float dx = Mathf.Lerp(544, 686, t);
                float dz = Mathf.Lerp(298, 290, t);
                float len = Mathf.Lerp(2.8f, 5.2f, t);
                B.Box(V(dx, Board + 2.75f, dz), V(2.0f, .5f, len), Ivory);
                B.Box(V(dx, Board + 3.25f, dz), V(2.2f, .68f, len + .2f), Lacquer);
            }

            // 6. Ornate open-fretwork music desk (angled gently below the flight corridor).
            {
                Vector3 deskC = V(595, Board + 3.3f, 323.0f);
                Quaternion deskQ = Quaternion.Euler(14f, 0, 0);
                B.Box(V(595, Board + 2.55f, 328.4f), V(88, .85f, 2.6f), Lacquer);
                B.Box(V(595, Board + 3.02f, 329.3f), V(86, .35f, .45f), Brass);
                B.Box(deskC + deskQ * V(-42, 0, 0), V(3.0f, .8f, 11.5f), Lacquer, deskQ);
                B.Box(deskC + deskQ * V(42, 0, 0), V(3.0f, .8f, 11.5f), Lacquer, deskQ);
                B.Box(deskC + deskQ * V(0, 0, -5.2f), V(88, .9f, 2.2f), Lacquer, deskQ);
                B.Box(deskC + deskQ * V(0, .35f, -5.2f), V(84, .28f, .55f), Brass, deskQ);
                B.Box(deskC + deskQ * V(0, 0, 4.8f), V(88, .8f, 1.6f), Lacquer, deskQ);
                for (int k = -4; k <= 4; k++)
                {
                    if (k == 0) continue;
                    B.Box(deskC + deskQ * V(k * 8.5f, 0, 0), V(1.3f, .65f, 9.2f), (k % 2 == 0) ? Brass : InnerWoodHi, deskQ);
                }
                B.Box(deskC + deskQ * V(0, .1f, 0), V(12, .65f, 5.2f), InnerWood, deskQ);
                B.Box(deskC + deskQ * V(0, .35f, 0), V(7.5f, .45f, 7.5f), Brass, deskQ * Quaternion.Euler(0, 45, 0));
                B.Box(V(504.5f, Board + 3.3f, 322), V(2.4f, 1.0f, 16), InnerWood);
                B.Box(V(685.5f, Board + 3.3f, 322), V(2.4f, 1.0f, 16), InnerWood);
            }

            // 7. Full 88-key keyboard at the front (z=330..344.5) with fallboard, red felt, key slip & sculpted cheeks.
            {
                B.Box(V(595, Board + .25f, 337.2f), V(210, 1.55f, 15.2f), Lacquer);
                B.Box(V(595, Board - .45f, 344.8f), V(206, .35f, .35f), Brass);
                B.Box(V(595, Board + 2.35f, 330.6f), V(186, 2.9f, 1.8f), Lacquer);
                B.Box(V(595, Board + 3.15f, 331.55f), V(182, .38f, .25f), Gold);
                B.Box(V(595, Board + 1.8f, 331.7f), V(184, .62f, .75f), FeltRed);
                B.Box(V(595, Board + 1.05f, 344.3f), V(186, 1.2f, 1.1f), Lacquer);
                B.Box(V(595, Board + 1.25f, 344.9f), V(184, .28f, .22f), Brass);

                const int WhiteCount = 52;
                const float LeftX = 686.2f, RightX = 503.8f;
                float step = (LeftX - RightX) / (WhiteCount - 1);
                for (int k = 0; k < WhiteCount; k++)
                {
                    float kx = LeftX - k * step;
                    B.Box(V(kx, Board + 1.42f, 337.9f), V(step * .89f, .9f, 11.4f), Ivory);
                    int note = (k + 5) % 7;
                    if (k < WhiteCount - 1 && (note == 0 || note == 1 || note == 3 || note == 4 || note == 5))
                    {
                        float bx = kx - step * .5f;
                        B.Box(V(bx, Board + 2.25f, 335.4f), V(step * .56f, 1.1f, 6.8f), 0x1a1d28);
                    }
                }

                foreach (float cx in new[] { 496f, 694f })
                {
                    B.Box(V(cx, Board + 3.2f, 334.5f), V(12.2f, 6.8f, 9.2f), Lacquer);
                    B.Box(V(cx, Board + 2.1f, 341.8f), V(12.2f, 4.8f, 6.4f), Lacquer);
                    B.Box(V(cx, Board + 6.65f, 334.5f), V(12.4f, .5f, 9.4f), LacquerHi);
                    B.Box(V(cx, Board + 4.55f, 341.8f), V(12.4f, .42f, 6.5f), LacquerHi);
                    float outX = cx < 595 ? 489.75f : 700.25f;
                    B.Box(V(outX, Board + 3.1f, 337.5f), V(.35f, .55f, 15.2f), Gold);
                    B.Box(V(cx, Board + 2.0f, 345.15f), V(12.2f, .55f, .35f), Gold);
                }
            }

            // 8. Glossy black outer case rim with gold pinstripe + warm wood-toned inner rim.
            // Rim spans y = -52.5 down to CaseBot (-59.4), height 6.9 m, keeping 6.6 m clear for the turned legs!
            B.Carve = 6;
            for (int i = 1; i < outline.Count; i++)
            {
                Vector2 a = outline[i], b = outline[(i + 1) % outline.Count];
                Vector2 edge = (b - a).normalized;
                Vector2 nrm = V2(-edge.y, edge.x);
                if (Vector2.Dot(nrm, mid - (a + b) * .5f) > 0) nrm = -nrm;
                int pieces = Mathf.Max(1, Mathf.CeilToInt(Vector2.Distance(a, b) / 26f));
                for (int k = 0; k < pieces; k++)
                {
                    Vector2 p = Vector2.Lerp(a, b, k / (float)pieces);
                    Vector2 r = Vector2.Lerp(a, b, (k + 1f) / pieces);
                    Beam(V(p.x, -55.95f, p.y), V(r.x, -55.95f, r.y), 2.8f, Lacquer, 6.9f);
                    Beam(V(p.x, -52.35f, p.y), V(r.x, -52.35f, r.y), 3.3f, LacquerHi, .65f);
                    // Gleaming gold pinstripe along the outer case wall.
                    Vector2 po = p + nrm * 1.55f, ro = r + nrm * 1.55f;
                    Beam(V(po.x, -55.8f, po.y), V(ro.x, -55.8f, ro.y), .35f, Gold, .55f);
                    // Warm wood-toned inner rim lining the interior wall + lighter top inner fillet.
                    Vector2 pi = p - nrm * 1.65f, ri = r - nrm * 1.65f;
                    Beam(V(pi.x, -56.1f, pi.y), V(ri.x, -56.1f, ri.y), 1.4f, InnerWood, 6.2f);
                    Beam(V(pi.x, -53.05f, pi.y), V(ri.x, -53.05f, ri.y), 1.6f, InnerWoodHi, .6f);
                }
            }
            B.Carve = 0;

            // 9. Propped lid: smooth glossy black top & polished black underside (no pie-slice bands!) with crisp lighter chamfered edge.
            Vector3 lidN = V(-Mathf.Sin(28 * Mathf.Deg2Rad), Mathf.Cos(28 * Mathf.Deg2Rad), 0);
            Vector3 lidThick = -lidN * 1.25f;
            for (int i = 0; i < outline.Count; i++)
            {
                Vector2 a = outline[i], b = outline[(i + 1) % outline.Count];
                Vector2 ai = Vector2.Lerp(a, mid, .062f), bi = Vector2.Lerp(b, mid, .062f);
                Vector3 la = Lid(a.x, a.y), lb = Lid(b.x, b.y), lm = Lid(mid.x, mid.y);
                Vector3 lai = Lid(ai.x, ai.y), lbi = Lid(bi.x, bi.y);

                // Smooth glossy black top surface.
                B.Tri(lm, la, lb, Lacquer);
                // Smooth polished black underside + crisp lighter border edge & warm champagne inner pinstripe!
                B.Tri(lm + lidThick, lbi + lidThick, lai + lidThick, LidUnder);
                B.Quad(la + lidThick, lb + lidThick, lbi + lidThick, lai + lidThick, LidEdgeLight, .96f);
                Beam(lai + lidThick - lidN * .06f, lbi + lidThick - lidN * .06f, .6f, LidPin, .22f);
                // Solid beveled outer lid rim edge.
                B.Quad(la, lb, lb + lidThick, la + lidThick, LacquerHi, .9f);
            }
            // Front hinged lid-flap seam & brass seam hinges across lid top at z=264.
            Beam(Lid(491, 264) + lidN * .12f, Lid(699, 264) + lidN * .12f, .45f, LacquerHi, .22f);
            foreach (float hx in new[] { 530f, 600f, 668f })
                B.Box(Lid(hx, 264) + lidN * .2f, V(6.5f, .35f, 1.5f), Brass, Quaternion.Euler(0, 0, -28f));

            // Four large brass lid hinges along the bass spine (x=700, y=-52.5).
            foreach (float hz in new[] { 296f, 224f, 152f, 82f })
            {
                B.Prism(V(700.6f, -52.4f, hz - 5.5f), V(700.6f, -52.4f, hz + 5.5f), 1.05f, 8, Ferrule);
                B.Box(V(698.6f, -52.1f, hz), V(3.8f, .55f, 9.5f), Brass);
                B.Box(Lid(697.8f, hz) - lidN * .3f, V(4.2f, .55f, 9.5f), Brass, Quaternion.Euler(0, 0, -28f));
            }

            // Turned lid prop stick with brass mounting bracket, collars, cup socket & folded half-stick.
            {
                Vector3 stickBot = V(494.5f, -54.0f, 298f);
                Vector3 stickTop = Lid(502f, 298f) + lidThick;
                Vector3 stickDir = (stickTop - stickBot).normalized;
                B.Box(V(493.5f, -54.4f, 298f), V(3.2f, 2.4f, 5.2f), Brass);
                Vector3 sMid = Vector3.Lerp(stickBot, stickTop, .52f);
                B.Prism(stickBot, sMid, 1.55f, 8, Lacquer, false, 1.85f);
                B.Prism(sMid, stickTop, 1.85f, 8, Lacquer, false, 1.25f);
                B.Prism(stickBot + stickDir * 2.2f, stickBot + stickDir * 3.8f, 1.95f, 8, Brass, false);
                B.Prism(stickTop - stickDir * 3.0f, stickTop - stickDir * 1.0f, 1.65f, 8, Brass, false);
                B.Prism(stickTop - stickDir * 1.2f, stickTop + stickDir * .4f, 2.5f, 8, Ferrule);
                B.Prism(V(494.5f, -53.8f, 294f), V(494.5f, -53.8f, 250f), 1.05f, 6, Lacquer);
                B.Prism(V(494.5f, -53.8f, 252f), V(494.5f, -53.8f, 249.5f), 1.25f, 6, Brass);
            }

            // 10. Structural underside beams, three turned legs near the outer rim (clearly visible!) with brass casters, and pedal lyre.
            Beam(V(498, CaseBot - .35f, 324), V(692, CaseBot - .35f, 324), 4.8f, 0x1e1814, .8f);
            Beam(V(498, CaseBot - .35f, 324), V(660, CaseBot - .35f, 39), 4.8f, 0x1e1814, .8f);
            Beam(V(692, CaseBot - .35f, 324), V(660, CaseBot - .35f, 39), 4.8f, 0x1e1814, .8f);

            // Three bold turned concert-grand legs positioned right under the outer case corners & tail nose!
            foreach (var leg in new[] { V2(499, 324), V2(691, 324), V2(660, 36) })
                PianoLeg(V(leg.x, CaseBot, leg.y), Sea);

            // Central pedal lyre positioned prominently beneath the front keybed with three gleaming brass pedals.
            PianoPedalLyre(V(595, CaseBot, 333), Sea);

            B.Bake("Grand piano", O);
            LidPrint(outline, mid, lidThick - lidN * .16f);
            PianoIn = T.Nearest(V(597, -48, 330), T.ControlS[T.Keys], T.ControlS[T.PianoTail] + 80);
            PianoOut = T.Nearest(V(600, -42, 30), T.ControlS[T.Keys], T.ControlS[T.PianoTail] + 80);
        }

        void PianoTriDisc(Vector3 c, float r, int col, int sides)
        {
            for (int i = 0; i < sides; i++)
            {
                float a0 = i * Mathf.PI * 2f / sides, a1 = (i + 1) * Mathf.PI * 2f / sides;
                B.Tri(c, c + V(Mathf.Cos(a0) * r, 0, Mathf.Sin(a0) * r), c + V(Mathf.Cos(a1) * r, 0, Mathf.Sin(a1) * r), col);
            }
        }

        void PianoLeg(Vector3 top, float floorY)
        {
            const int Lacquer = 0x13151c, LacquerHi = 0x2c3040;
            float h = top.y - floorY; // 6.6 m from -59.4 to -66.0
            // Bold square ebony capital block with gold reveal.
            B.Box(top - Y * (h * .09f), V(15.0f, h * .18f, 15.0f), Lacquer);
            B.Box(top - Y * (h * .19f), V(13.6f, h * .045f, 13.6f), Gold);
            // Sculpted turned baluster shaft (8-sided, no hidden interior caps).
            Vector3 p0 = top - Y * (h * .21f);
            Vector3 p1 = top - Y * (h * .38f);
            Vector3 p2 = top - Y * (h * .65f);
            Vector3 p3 = top - Y * (h * .76f);
            B.Prism(p0, p1, 4.9f, 8, LacquerHi, false, 5.6f);
            B.Prism(p1, p2, 5.6f, 8, Lacquer, false, 3.3f);
            B.Prism(p2, p3, 3.6f, 8, Brass, true, 2.8f);
            // Gleaming brass caster fork + bold rolling brass wheel resting squarely on Sea (-66).
            float wheelR = h * .13f;
            Vector3 wheelC = V(top.x, floorY + wheelR, top.z);
            B.Box(V(top.x - 1.7f, (p3.y + wheelC.y) * .5f, top.z), V(.65f, p3.y - wheelC.y + .35f, 2.5f), BrassDark);
            B.Box(V(top.x + 1.7f, (p3.y + wheelC.y) * .5f, top.z), V(.65f, p3.y - wheelC.y + .35f, 2.5f), BrassDark);
            B.Prism(wheelC - X * 1.25f, wheelC + X * 1.25f, wheelR, 8, Ferrule);
            B.Prism(wheelC - X * 2.1f, wheelC + X * 2.1f, wheelR * .34f, 6, 0x3a3e48);
        }

        void PianoPedalLyre(Vector3 top, float floorY)
        {
            const int Lacquer = 0x13151c, LacquerHi = 0x2c3040;
            float botY = floorY + .95f;

            // Upper ebony mounting header under the keybed.
            B.Box(top - Y * .45f, V(22f, .95f, 8.0f), Lacquer);
            // Twin fluted ebony lyre side columns with brass collars + diagonal rear brace rods.
            foreach (float sx in new[] { -7.8f, 7.8f })
            {
                B.Prism(V(top.x + sx, top.y - .85f, top.z), V(top.x + sx, botY + .85f, top.z), 1.45f, 8, LacquerHi, false, 1.2f);
                B.Prism(V(top.x + sx, top.y - 1.4f, top.z), V(top.x + sx, top.y - .85f, top.z), 1.75f, 8, Brass, false);
                B.Prism(V(top.x + sx, botY + .85f, top.z), V(top.x + sx, botY + 1.4f, top.z), 1.65f, 8, Brass, false);
                B.Prism(V(top.x + sx * .9f, botY + .95f, top.z - 1.6f), V(top.x + sx * .9f, top.y - .2f, top.z - 34f), .8f, 6, Lacquer, false);
            }
            // Three gleaming vertical brass lyre rods.
            foreach (float rx in new[] { -3.0f, 0f, 3.0f })
                B.Prism(V(top.x + rx, top.y - .85f, top.z), V(top.x + rx, botY + .85f, top.z), .48f, 6, Brass, false);

            // Lower ebony pedal box with brass trim.
            B.Box(V(top.x, botY, top.z), V(21.5f, 1.55f, 6.6f), Lacquer);
            B.Box(V(top.x, botY + .82f, top.z), V(22.2f, .3f, 7.0f), Brass);

            // Three gleaming brass pedals (una corda, sostenuto, sustain) projecting forward (+Z).
            foreach (float px in new[] { -5.4f, 0f, 5.4f })
            {
                B.Box(V(top.x + px, botY - .05f, top.z + 5.2f), V(1.5f, .56f, 6.6f), Brass);
                B.Box(V(top.x + px, botY + .08f, top.z + 9.4f), V(2.7f, .46f, 3.6f), Ferrule);
            }
        }
    }
}
#endif
