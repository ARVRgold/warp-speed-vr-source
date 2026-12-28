#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- arena: sunset concert at sea
        readonly List<Transform> notes = new List<Transform>();
        readonly List<Vector3> noteBase = new List<Vector3>();

        void Arena()
        {
            B.Carve = 0;
            var rng = new System.Random(2027);

            // 1. Perimeter concert PA speaker stacks (redesigned: crisp detail, fewer vertices).
            ArenaSpeakerPerimeter(rng);

            // 2. Floating concert stage barges with lighting trusses and coloured lamps (solid shapes only).
            ArenaStageBarges();

            // 3. Rocky coastal islet crowned with a lighthouse-style brass speaker horn.
            ArenaLighthouseIslet(V(385, Sea, 455));

            // 4. Giant floating five-line musical staff with treble clef & melody notes over the central lagoon.
            ArenaFloatingStaff(V(255, 68, 435), Quaternion.Euler(0, 18, 0));

            // 5. Varied bobbing music-symbol sculptures (clefs, sharps, flats, rests, beamed 16ths, 8ths).
            ArenaFloatingSymbols(rng);

            // 6. The kraken that drums along (SkyjackWorld.Kraken.cs).
            Kraken();

            // 7. Low sea decorations: channel buoys and festive floating audience rafts.
            ArenaSeaProps(rng);
        }

        // Minimum squared distance from point p to the flight line (sampled every 4 m).
        static float ArenaMinTrackDistSq(Vector3 p)
        {
            float near = float.MaxValue;
            for (int k = 0; k < T.Pos.Length; k += 4)
            {
                float d = (T.Pos[k] - p).sqrMagnitude;
                if (d < near) near = d;
            }
            return near;
        }

        static float ArenaShade(Vector3 normal)
        {
            if (normal.sqrMagnitude < 1e-8f) return 0.8f;
            return 0.52f + 0.48f * Mathf.Clamp01(Vector3.Dot(normal.normalized, new Vector3(.35f, .85f, -.4f).normalized) * .5f + .5f);
        }

        // ---------------------------------------------------------------- 1. Redesigned Speaker Stacks
        void ArenaSpeakerPerimeter(System.Random rng)
        {
            Vector3 centre = V(310, Sea, 445);
            float x0 = -300, x1 = 920, z0 = -490, z1 = 1370;
            var spots = new List<Vector3>();
            for (float x = x0; x <= x1 + 1; x += 205) { spots.Add(V(x, Sea, z0)); spots.Add(V(x, Sea, z1)); }
            for (float z = z0 + 210; z < z1 - 60; z += 210) { spots.Add(V(x0, Sea, z)); spots.Add(V(x1, Sea, z)); }
            int count = 0;
            foreach (var p in spots)
            {
                Vector3 jitter = V(rng.Next(-28, 28), 0, rng.Next(-28, 28));
                Vector3 at = p + jitter;
                if (ArenaMinTrackDistSq(at + Y * 45) < 105 * 105) continue;
                Quaternion face = Quaternion.LookRotation(Vector3.ProjectOnPlane(centre - at, Y));
                Stack(at, face, 3 + rng.Next(0, 3), count % 2 == 0, rng);
                if (++count % 8 == 0) B.Bake("Speaker stacks " + count / 8, O);
            }
            if (B.VertexCount > 0) B.Bake("Speaker stacks last", O);
            Stuck("Speaker faces", O);
        }

        // Concert touring PA speaker tower on a pontoon base: protruding non-overlapping woofers with
        // dust caps, acoustic grille cloth panels, corner protectors, side carry handles, and top lamp bar.
        void Stack(Vector3 at, Quaternion face, int tiers, bool lights, System.Random rng)
        {
            const int Cab = 0x181c24, Baffle = 0x101319, ConeSlate = 0x2f3542, ConeBronze = 0x5c4632,
                Rim = 0x0b0d12, Dust = 0x565e70, Grille = 0x262b38, GrilleRib = 0x161a22,
                Metal = 0x9fa6b4, HandleHole = 0x090b0f, Pontoon = 0x1b2638;
            Vector3 f = face * Z, r = face * X;
            float w = 54, h = 28, d = 26;
            bool warmCones = rng.Next(0, 3) == 0; string[] cones = { "cone_a", "cone_b", "cone_c" };
            int coneCol = warmCones ? ConeBronze : ConeSlate;
            int dustCol = warmCones ? BrassDark : Dust;
            float frontShade = ArenaShade(f), sideLShade = ArenaShade(-r), sideRShade = ArenaShade(r);

            // Floating pontoon barge foundation with safety bumper stripe.
            B.Box(at + Y * 2.0f, V(w + 10, 4.0f, d + 10), Pontoon, face);
            B.Box(at + Y * 3.6f, V(w + 10.6f, 0.9f, d + 10.6f), warmCones ? Gold : Orange, face);

            float baseY = 4.0f;
            for (int t = 0; t < tiers; t++)
            {
                Vector3 c = at + Y * (baseY + h * .5f + t * h);
                // Main dark-tolex cabinet body with crisp shadow seam between tiers.
                B.Box(c, V(w, h - 1.1f, d), Cab, face);
                // Horizontal steel divider trim on front.
                B.Box(c + f * (d * .5f + 0.12f) + Y * (h * .5f - 1.0f), V(w - 1.6f, 1.1f, 0.45f), Metal, face);

                // Recessed side carry handles: dark recessed quad pocket + bright chrome bar on exposed dark-tolex flanks!
                for (int sx = -1; sx <= 1; sx += 2)
                {
                    Vector3 sPos = c + r * (sx * (w * .5f + 0.14f));
                    Vector3 up = Y * 3.2f, fwd = f * 4.6f;
                    B.Quad(sPos - up - fwd, sPos - up + fwd, sPos + up + fwd, sPos + up - fwd, HandleHole, sx < 0 ? sideLShade : sideRShade);
                    B.Box(sPos + r * (sx * 0.42f), V(0.75f, 1.35f, 7.6f), Chrome, face);
                }

                bool tweeterTier = t == tiers - 1 && t > 0;
                bool grilleTier = !tweeterTier && (t == 0 || (tiers == 5 && t == 2)); // a mouth under every pair of eyes
                Vector3 front = c + f * (d * .5f);

                if (grilleTier)
                {
                    // Acoustic woven grille cloth panel with crisp recessed frame and low-vert horizontal louver stripes.
                    B.Box(front + f * 0.28f, V(w - 5.2f, h - 4.8f, 0.55f), Grille, face);
                    float gx = (w - 6.8f) * 0.5f;
                    for (int g = -2; g <= 2; g++)
                    {
                        Vector3 gp = front + f * 0.62f + Y * (g * 3.8f);
                        B.Quad(gp - r * gx - Y * 0.45f, gp + r * gx - Y * 0.45f, gp + r * gx + Y * 0.45f, gp - r * gx + Y * 0.45f, GrilleRib, frontShade);
                    }
                    // Subtle metallic trim bar across lower grille edge (pure geometric accent, no text/logos).
                    B.Box(front + f * 0.66f - Y * (h * .5f - 4.0f), V(10f, 1.2f, 0.35f), warmCones ? Gold : Metal, face);
                    Flat2("grin", front + f * 1.15f, -r, Y, 48, 21);
                }
                else if (tweeterTier)
                {
                    // Top high-frequency horn array: dark baffle + 3 crisp 6-sided waveguide horns with bullet phase plugs.
                    Vector3 bf = front + f * 0.15f;
                    float bx = (w - 5.0f) * 0.5f, by = (h - 4.4f) * 0.5f;
                    B.Quad(bf - r * bx - Y * by, bf + r * bx - Y * by, bf + r * bx + Y * by, bf - r * bx + Y * by, Baffle, frontShade);
                    for (int i = -1; i <= 1; i++)
                    {
                        Vector3 p = front + r * (i * 15.8f) + Y * 0.8f;
                        B.Disc(p + f * 1.55f, face, 5.6f, 6.7f, Rim, 6);
                        B.Cone(p + f * 1.55f, face, 5.6f, 2.2f, -1.15f, warmCones ? 0x7a623c : 0x3b4354, 6);
                        B.Cone(p + f * 0.40f, face, 2.2f, 0.7f, 1.15f, warmCones ? Gold : Chrome, 6);
                        ArenaCapPoly(p + f * 1.55f, face, 0.7f, warmCones ? Ferrule : White, 6);
                    }
                    Vector3 vp = front + f * 0.28f - Y * (h * .5f - 3.6f);
                    float vx = (w - 10f) * 0.5f;
                    B.Quad(vp - r * vx - Y * 0.9f, vp + r * vx - Y * 0.9f, vp + r * vx + Y * 0.9f, vp - r * vx + Y * 0.9f, HandleHole, frontShade);
                }
                else
                {
                    // Dual-woofer bass cabinet: 2 large non-overlapping 18" cones with protruding dust caps + twin bass ports.
                    Vector3 bf = front + f * 0.15f;
                    float bx = (w - 5.0f) * 0.5f, by = (h - 4.4f) * 0.5f;
                    B.Quad(bf - r * bx - Y * by, bf + r * bx - Y * by, bf + r * bx + Y * by, bf - r * bx + Y * by, Baffle, frontShade);
                    for (int i = -1; i <= 1; i += 2)
                    {
                        Vector3 p = front + r * (i * 12.6f) + Y * 1.6f;
                        B.Disc(p + f * 1.65f, face, 8.9f, 10.2f, Rim, 8);
                        B.Cone(p + f * 1.65f, face, 8.9f, 3.3f, -1.25f, coneCol, 8);
                        B.Cone(p + f * 0.40f, face, 3.3f, 1.2f, 1.15f, dustCol, 6);
                        Flat2(cones[(int)(Mathf.Abs(at.x * 7 + at.z * 3) + t) % 3], p + f * 1.95f, -r, Y, 22, 22);
                    }
                    for (int i = -1; i <= 1; i += 2)
                    {
                        Vector3 vp = front + f * 0.28f + r * (i * 12.6f) - Y * (h * .5f - 3.3f);
                        B.Quad(vp - r * 6.8f - Y * 1.1f, vp + r * 6.8f - Y * 1.1f, vp + r * 6.8f + Y * 1.1f, vp - r * 6.8f + Y * 1.1f, HandleHole, frontShade);
                    }
                }
            }

            // Slender front & rear vertical chrome edge rails (leaving the dark tolex sides & carry handles clearly visible!)
            // plus heavy touring steel corner protectors at stack top, bottom, and tier junctions.
            float stackH = tiers * h;
            for (int sx = -1; sx <= 1; sx += 2)
            {
                for (int sz = -1; sz <= 1; sz += 2)
                    B.Box(at + r * (sx * (w * .5f - 0.1f)) + f * (sz * (d * .5f - 0.6f)) + Y * (baseY + stackH * .5f),
                        V(1.6f, stackH, 2.2f), Metal, face);
                // Heavy steel road-case corner bumper caps at stack bottom, middle, and top front corners.
                for (int k = 0; k <= tiers; k += Mathf.Max(1, tiers / 2))
                {
                    float cy = baseY + Mathf.Clamp(k * h, 1.6f, stackH - 1.6f);
                    B.Box(at + r * (sx * (w * .5f - 0.8f)) + f * (d * .5f - 0.8f) + Y * cy, V(3.4f, 3.4f, 3.4f), Chrome, face);
                }
            }

            if (lights)
            {
                // Concert top lighting truss bar with solid coloured par-can lamps (no light beams).
                float topY = baseY + stackH;
                Vector3 top = at + Y * (topY + 5.2f);
                for (int s = -1; s <= 1; s += 2)
                    B.Box(at + r * (s * (w * .42f)) + Y * (topY + 2.6f), V(1.6f, 5.2f, 1.6f), Chrome, face);
                B.Box(top, V(w + 6, 1.4f, 2.2f), Chrome, face);
                B.Box(top - Y * 2.2f, V(w + 4, 1.0f, 1.8f), Metal, face);
                int[] lamp = { 0xff3d7f, 0x22f0ff, 0xffc229, 0xb44dff, Orange };
                for (int i = 0; i < 4; i++)
                {
                    Vector3 p = top + r * ((i - 1.5f) * 13.5f) - Y * 1.2f;
                    Vector3 aim = (f * 1.2f - Y * 0.45f).normalized;
                    B.Prism(p, p + aim * 5.2f, 2.3f, 6, 0x222630, false);
                    ArenaCapPoly(p + aim * 5.26f, Quaternion.LookRotation(aim, Y), 2.1f, lamp[(i + rng.Next(0, lamp.Length)) % lamp.Length], 6);
                }
            }
        }

        // ---------------------------------------------------------------- 2. Floating Concert Stage Barges
        void ArenaStageBarges()
        {
            // Four floating concert stages across the central lagoon and outer bays (all >= 170 m from track).
            ArenaStageBarge(V(245, Sea, 195), -48f, 82f, 52f, 48f, true, 0xd8462c, 0xff3d7f);   // Lagoon South Main Stage
            ArenaStageBarge(V(215, Sea, 670), 145f, 74f, 48f, 44f, false, 0x169fb2, 0x22f0ff);  // Lagoon North Pavilion Stage
            ArenaStageBarge(V(-180, Sea, 125), 82f, 62f, 38f, 36f, true, 0xe87b22, 0xffc229);   // West Start-Harbor Stage
            ArenaStageBarge(V(775, Sea, 310), -95f, 62f, 38f, 36f, false, 0x8e42d8, 0x2ee59d);  // East Sunset Bay Stage
            B.Bake("Stage barges", O);
        }

        void ArenaStageBarge(Vector3 at, float yawDeg, float width, float depth, float rigH, bool proscenium, int stripeCol, int accentCol)
        {
            if (ArenaMinTrackDistSq(at + Y * 20) < 95 * 95) return;
            const int HullDark = 0x182232, Deck = 0x283040, StageFloor = 0x352c28, Truss = 0xc6cdd8,
                CabDark = 0x14171f, BackdropDark = 0x1c182a;
            Quaternion q = Quaternion.Euler(0, yawDeg, 0);
            Vector3 f = q * Z, r = q * X;

            // Bevelled marine pontoon hull + waterline concert stripe + deck railing bollards.
            B.Box(at + Y * 2.5f, V(width, 5.0f, depth), HullDark, q);
            B.Box(at + Y * 5.3f, V(width + 2.4f, 1.2f, depth + 2.4f), stripeCol, q);
            B.Box(at + Y * 6.3f, V(width - 2.0f, 1.0f, depth - 2.0f), Deck, q);
            // Rubber dock bumpers along the hull waterline.
            for (int i = -2; i <= 2; i++)
                for (int s = -1; s <= 1; s += 2)
                    B.Box(at + Y * 2.5f + r * (i * width * 0.2f) + f * (s * (depth * 0.5f + 0.6f)), V(3.2f, 3.6f, 1.4f), 0x101318, q);
            // Corner mooring bollards.
            for (int sx = -1; sx <= 1; sx += 2)
                for (int sz = -1; sz <= 1; sz += 2)
                    B.Prism(at + Y * 6.8f + r * (sx * (width * 0.46f)) + f * (sz * (depth * 0.44f)),
                            at + Y * 9.6f + r * (sx * (width * 0.46f)) + f * (sz * (depth * 0.44f)), 1.2f, 6, Gold);

            // Stepped wooden concert stage platform + front apron accent light strip.
            float stW = width * 0.78f, stD = depth * 0.68f;
            Vector3 stageC = at + Y * 8.2f - f * (depth * 0.05f);
            B.Box(stageC, V(stW, 2.8f, stD), StageFloor, q);
            B.Box(stageC + f * (stD * 0.5f + 0.2f) + Y * 1.1f, V(stW, 0.7f, 0.6f), accentCol, q);

            // Front-of-stage angled floor monitor wedges.
            for (int m = -2; m <= 2; m++)
                B.Box(stageC + Y * 2.1f + f * (stD * 0.42f) + r * (m * stW * 0.16f), V(4.2f, 1.8f, 2.6f), CabDark, q * Quaternion.Euler(-28, 0, 0));

            // Back-stage raised drum / synth riser with warm backlit geometric wall (no text/logos).
            B.Box(stageC + Y * 2.2f - f * (stD * 0.22f), V(stW * 0.44f, 1.8f, stD * 0.30f), HullDark, q);
            B.Box(stageC + Y * 3.2f - f * (stD * 0.22f), V(stW * 0.44f, 0.4f, stD * 0.30f), Gold, q);

            // Overhead concert lighting truss rig.
            float tx = stW * 0.48f, tz = stD * 0.44f;
            float baseRigY = 9.4f, topRigY = baseRigY + rigH;
            if (proscenium)
            {
                // Classic festival proscenium arch: 4 heavy corner truss towers + front/rear overhead spans + roof slats.
                for (int sx = -1; sx <= 1; sx += 2)
                    for (int sz = -1; sz <= 1; sz += 2)
                        ArenaTrussTower(at + r * (sx * tx) + f * (sz * tz - depth * 0.05f) + Y * baseRigY, rigH, 3.2f, Truss, q);
                ArenaTrussSpan(at - r * tx + f * (tz - depth * 0.05f) + Y * topRigY, at + r * tx + f * (tz - depth * 0.05f) + Y * topRigY, 2.8f, Truss);
                ArenaTrussSpan(at - r * tx - f * (tz + depth * 0.05f) + Y * topRigY, at + r * tx - f * (tz + depth * 0.05f) + Y * topRigY, 2.8f, Truss);
                for (int sx = -1; sx <= 1; sx += 2)
                    ArenaTrussSpan(at + r * (sx * tx) - f * (tz + depth * 0.05f) + Y * topRigY,
                              at + r * (sx * tx) + f * (tz - depth * 0.05f) + Y * topRigY, 2.4f, Truss);

                // Double-sided sunset-striped canopy valance across the front top truss (pure geometric colour blocking).
                B.Box(at + f * (tz - depth * 0.05f + 1.5f) + Y * (topRigY + 2.6f), V(stW + 6, 4.4f, 1.2f), BackdropDark, q);
                for (int fs = -1; fs <= 1; fs += 2)
                {
                    B.Box(at + f * (tz - depth * 0.05f + 1.5f + fs * 0.72f) + Y * (topRigY + 3.4f), V(stW + 2, 1.3f, 0.35f), Gold, q);
                    B.Box(at + f * (tz - depth * 0.05f + 1.5f + fs * 0.72f) + Y * (topRigY + 1.8f), V(stW + 2, 1.3f, 0.35f), accentCol, q);
                }

                // Geometric sunset acoustic backdrop panels behind the riser.
                int[] stripe = { 0xff3d7f, Orange, Gold, 0x22f0ff, 0xb44dff };
                for (int b = 0; b < 5; b++)
                {
                    float bw = stW * 0.16f;
                    float bh = rigH * (0.48f + (b == 2 ? 0.18f : (b == 1 || b == 3 ? 0.09f : 0f)));
                    Vector3 bp = stageC - f * (stD * 0.43f) + r * ((b - 2) * (bw + 1.6f)) + Y * (1.5f + bh * 0.5f);
                    B.Box(bp, V(bw, bh, 1.4f), BackdropDark, q);
                    B.Box(bp + f * 0.8f, V(bw - 1.6f, bh - 2.4f, 0.4f), stripe[b], q);
                }

                // Suspended twin line-array speaker hangs flanking the proscenium arch.
                for (int sx = -1; sx <= 1; sx += 2)
                    for (int k = 0; k < 4; k++)
                    {
                        Vector3 sp = at + r * (sx * (tx + 4.5f)) + f * (tz - depth * 0.05f) + Y * (topRigY - 5.5f - k * 4.4f);
                        B.Box(sp, V(6.5f, 3.6f, 4.6f), CabDark, q * Quaternion.Euler(k * 6, sx * -12, 0));
                        B.Box(sp + f * 2.4f, V(5.4f, 2.4f, 0.4f), 0x2e3442, q * Quaternion.Euler(k * 6, sx * -12, 0));
                    }
            }
            else
            {
                // Open festival pavilion barge: 4 corner truss towers + crossed X-truss crown + central lamp ring.
                for (int sx = -1; sx <= 1; sx += 2)
                    for (int sz = -1; sz <= 1; sz += 2)
                        ArenaTrussTower(at + r * (sx * tx) + f * (sz * tz - depth * 0.05f) + Y * baseRigY, rigH, 3.0f, Truss, q);
                // Perimeter top ring beams + diagonal crossed overhead trusses.
                Vector3 cFL = at - r * tx + f * (tz - depth * 0.05f) + Y * topRigY;
                Vector3 cFR = at + r * tx + f * (tz - depth * 0.05f) + Y * topRigY;
                Vector3 cBL = at - r * tx - f * (tz + depth * 0.05f) + Y * topRigY;
                Vector3 cBR = at + r * tx - f * (tz + depth * 0.05f) + Y * topRigY;
                ArenaTrussSpan(cFL, cFR, 2.4f, Truss);
                ArenaTrussSpan(cBL, cBR, 2.4f, Truss);
                ArenaTrussSpan(cFL, cBR, 2.0f, Gold);
                ArenaTrussSpan(cFR, cBL, 2.0f, Gold);
                // Side speaker cabinets seated on the wing decks.
                for (int sx = -1; sx <= 1; sx += 2)
                {
                    Vector3 wing = stageC + r * (sx * (stW * 0.46f)) + Y * 6.5f;
                    B.Box(wing, V(7.5f, 11.0f, 6.5f), CabDark, q);
                    B.Box(wing + f * 3.4f + Y * 2.5f, V(5.5f, 3.8f, 0.4f), 0x353c4c, q);
                    B.Box(wing + f * 3.4f - Y * 2.6f, V(5.5f, 3.8f, 0.4f), 0x353c4c, q);
                }
            }

            // Coloured concert par-can lamps mounted prominently along front & rear trusses (solid shapes only, NO light beams).
            int[] lampCols = { 0xff3d7f, 0x22f0ff, Gold, Orange, 0xb44dff, 0x2ee59d };
            int lamps = 6;
            for (int i = 0; i < lamps; i++)
            {
                float u = (i / (float)(lamps - 1) - 0.5f) * (stW * 0.88f);
                Vector3 lp = at + r * u + f * (tz - depth * 0.05f + 1.2f) + Y * (topRigY - 2.6f);
                Vector3 aim = (f * 0.78f - Y * 0.62f).normalized;
                B.Prism(lp, lp + aim * 4.5f, 2.3f, 6, 0x1e222b, false);
                ArenaCapPoly(lp + aim * 4.56f, Quaternion.LookRotation(aim, Y), 2.1f, lampCols[i % lampCols.Length], 6);
                // Bright coloured lamp collar visible from side/oblique angles.
                B.Prism(lp + aim * 3.4f, lp + aim * 4.52f, 2.45f, 6, lampCols[i % lampCols.Length], false);
            }
            // Rear truss accent lamp pods visible from behind/lagoon approaches.
            for (int i = 0; i < 4; i++)
            {
                float u = (i / 3f - 0.5f) * (stW * 0.76f);
                Vector3 rp = at + r * u - f * (tz + depth * 0.05f + 0.8f) + Y * (topRigY - 2.2f);
                Vector3 rAim = (-f * 0.78f - Y * 0.62f).normalized;
                B.Prism(rp, rp + rAim * 4.0f, 2.0f, 6, 0x1e222b, false);
                B.Prism(rp + rAim * 2.9f, rp + rAim * 4.02f, 2.15f, 6, lampCols[(i + 2) % lampCols.Length], false);
                ArenaCapPoly(rp + rAim * 4.08f, Quaternion.LookRotation(rAim, Y), 1.85f, lampCols[(i + 2) % lampCols.Length], 6);
            }
        }

        // Open-frame vertical truss tower (4 corner chords + diagonal cross-bracing).
        void ArenaTrussTower(Vector3 bot, float height, float size, int col, Quaternion q)
        {
            Vector3 r = q * X * (size * 0.5f), f = q * Z * (size * 0.5f);
            for (int sx = -1; sx <= 1; sx += 2)
                for (int sz = -1; sz <= 1; sz += 2)
                {
                    Vector3 off = r * sx + f * sz;
                    Beam(bot + off, bot + off + Y * height, 0.55f, col);
                }
            int bays = Mathf.Max(3, Mathf.RoundToInt(height / 10f));
            float step = height / bays;
            for (int b = 0; b < bays; b++)
            {
                float y0 = b * step, y1 = (b + 1) * step;
                // Alternating diagonal braces on front/back faces for crisp truss silhouette.
                Beam(bot - r + f + Y * y0, bot + r + f + Y * y1, 0.42f, col);
                Beam(bot + r - f + Y * y0, bot - r - f + Y * y1, 0.42f, col);
                B.Box(bot + Y * y1, V(size + 0.3f, 0.45f, size + 0.3f), col, q);
            }
        }

        // Horizontal open box-truss span between a and b.
        void ArenaTrussSpan(Vector3 a, Vector3 b, float size, int col)
        {
            Vector3 d = b - a;
            float len = d.magnitude;
            if (len < 1f) return;
            Quaternion q = Quaternion.LookRotation(d / len, Y);
            Vector3 r = q * X * (size * 0.5f), u = Y * (size * 0.5f);
            Beam(a - r + u, b - r + u, 0.55f, col);
            Beam(a + r + u, b + r + u, 0.55f, col);
            Beam(a - r - u, b - r - u, 0.55f, col);
            Beam(a + r - u, b + r - u, 0.55f, col);
            int bays = Mathf.Max(4, Mathf.RoundToInt(len / 9f));
            for (int k = 0; k < bays; k++)
            {
                Vector3 p0 = Vector3.Lerp(a, b, k / (float)bays);
                Vector3 p1 = Vector3.Lerp(a, b, (k + 1) / (float)bays);
                if (k % 2 == 0) Beam(p0 - r - u, p1 - r + u, 0.4f, col);
                else Beam(p0 - r + u, p1 - r - u, 0.4f, col);
            }
        }

        // ---------------------------------------------------------------- 3. Rocky Islet + Lighthouse Speaker Horn
        void ArenaLighthouseIslet(Vector3 at)
        {
            if (ArenaMinTrackDistSq(at + Y * 30) < 95 * 95) return;
            const int BasaltDark = 0x383e4c, BasaltMid = 0x4c5262, BasaltLight = 0x626778,
                Sand = 0xe0b97c, PineDark = 0x266346, PineBright = 0x388256,
                LighthouseRed = 0xdc2f3e, LighthouseDark = 0x222a38, Timber = 0x8a522a;

            // Multi-tiered faceted coastal volcanic rock islet rising out of the sea.
            B.Prism(at - Y * 1.0f, at + Y * 6.5f, 44f, 9, BasaltDark, true, 36f);
            B.Prism(at + Y * 5.0f, at + Y * 12.5f, 31f, 8, BasaltMid, true, 22f);
            B.Prism(at + Y * 11.5f, at + Y * 17.5f, 18.5f, 8, BasaltLight, true, 13.5f);

            // Craggy side boulder outcrops & warm sandy cove ledge.
            B.Prism(at + V(-26, -0.5f, -14), at + V(-22, 9.5f, -11), 17f, 7, BasaltMid, true, 9f);
            B.Prism(at + V(24, -0.5f, 16), at + V(20, 8.5f, 12), 15f, 7, BasaltDark, true, 8f);
            B.Prism(at + V(12, -0.5f, -26), at + V(10, 6.0f, -22), 14f, 6, BasaltMid, true, 7f);
            // Warm sandy beach spit on the lagoon-facing cove + little timber dock.
            B.Prism(at + V(-28, -0.3f, 16), at + V(-28, 2.2f, 16), 19f, 8, Sand, true, 15f);
            Quaternion dockQ = Quaternion.Euler(0, -130, 0);
            B.Box(at + V(-39, 2.4f, 24), V(7.0f, 1.2f, 22f), Timber, dockQ);
            for (int k = -1; k <= 1; k += 2)
                for (int p = -1; p <= 1; p++)
                    B.Prism(at + V(-39, 0, 24) + (dockQ * X) * (k * 3.0f) + (dockQ * Z) * (p * 8.5f),
                            at + V(-39, 4.4f, 24) + (dockQ * X) * (k * 3.0f) + (dockQ * Z) * (p * 8.5f), 0.7f, 6, 0x5c341a);

            // Stylized low-poly coastal pines tucked on the rocky shelves.
            Vector3[] trees = { V(-18, 8.5f, -8), V(-13, 11.5f, 10), V(16, 8.5f, 9), V(10, 11.5f, -12), V(-24, 2.0f, 10) };
            for (int i = 0; i < trees.Length; i++)
            {
                Vector3 tp = at + trees[i];
                float sc = 0.85f + (i % 3) * 0.25f;
                B.Prism(tp, tp + Y * (4.0f * sc), 1.0f * sc, 6, Timber);
                B.Prism(tp + Y * (3.2f * sc), tp + Y * (11.0f * sc), 5.2f * sc, 6, PineDark, true, 0.8f);
                B.Prism(tp + Y * (7.5f * sc), tp + Y * (15.5f * sc), 4.0f * sc, 6, PineBright, true, 0.3f);
            }

            // Classic red-and-white striped conical lighthouse tower atop the summit.
            float lhBase = 17.0f;
            B.Prism(at + Y * lhBase, at + Y * (lhBase + 5.0f), 11.2f, 10, 0x767c8a, true, 10.2f);
            float[] bandH = { 0, 10, 20, 30, 40, 48 };
            float[] bandR = { 9.8f, 8.9f, 8.0f, 7.2f, 6.4f, 5.8f };
            for (int b = 0; b < 5; b++)
            {
                int col = (b % 2 == 0) ? White : LighthouseRed;
                B.Prism(at + Y * (lhBase + 5.0f + bandH[b]), at + Y * (lhBase + 5.0f + bandH[b + 1]), bandR[b], 10, col, true, bandR[b + 1]);
            }

            // Flared gallery deck + railing posts + lantern turret.
            float galY = lhBase + 53.0f;
            B.Prism(at + Y * galY, at + Y * (galY + 2.4f), 6.2f, 10, LighthouseDark, true, 9.2f);
            B.Prism(at + Y * (galY + 2.4f), at + Y * (galY + 3.4f), 9.4f, 10, White);
            for (int k = 0; k < 10; k++)
            {
                float a = k * 36f * Mathf.Deg2Rad;
                Vector3 rp = at + V(Mathf.Cos(a) * 8.6f, galY + 3.4f, Mathf.Sin(a) * 8.6f);
                B.Prism(rp, rp + Y * 3.0f, 0.35f, 5, LighthouseDark);
            }
            B.Ring(at + Y * (galY + 6.4f), Flat, 8.6f, 0.6f, 0.6f, LighthouseDark, 10);

            // Lantern room with warm solid golden glazing + tall domed red roof & lightning finial.
            B.Prism(at + Y * (galY + 3.4f), at + Y * (galY + 13.5f), 5.6f, 8, Gold);
            for (int k = 0; k < 8; k++)
            {
                float a = k * 45f * Mathf.Deg2Rad;
                Vector3 mp = at + V(Mathf.Cos(a) * 5.75f, galY + 3.4f, Mathf.Sin(a) * 5.75f);
                B.Prism(mp, mp + Y * 10.2f, 0.45f, 5, LighthouseDark, false);
            }
            B.Prism(at + Y * (galY + 13.5f), at + Y * (galY + 19.5f), 7.2f, 10, LighthouseRed, true, 1.5f);
            B.Prism(at + Y * (galY + 19.5f), at + Y * (galY + 25.0f), 1.2f, 6, Gold, true, 0.25f);

            // GIANT BRASS LIGHTHOUSE SPEAKER HORN aimed in heroic 3/4 profile across the central lagoon!
            Vector3 hornAim = V(-0.84f, 0.14f, 0.34f).normalized;
            Vector3 hornOrig = at + Y * (galY + 7.4f) + hornAim * 4.4f;
            Quaternion hornQ = Quaternion.LookRotation(hornAim, Y);
            // Flaring gramophone / acoustic megaphone horn in 4 stepped brass frustums.
            B.Prism(hornOrig, hornOrig + hornAim * 6.5f, 2.2f, 10, BrassDark, true, 4.0f);
            B.Prism(hornOrig + hornAim * 6.5f, hornOrig + hornAim * 13.5f, 4.0f, 12, Brass, false, 7.8f);
            B.Prism(hornOrig + hornAim * 13.5f, hornOrig + hornAim * 19.5f, 7.8f, 12, Gold, false, 13.4f);
            // Gleaming flared rim ring + recessed dark acoustic throat (strictly narrower than outer bell -> zero clipping!) + phase plug.
            B.Disc(hornOrig + hornAim * 19.55f, hornQ, 11.4f, 14.3f, Ferrule, 12);
            B.Cone(hornOrig + hornAim * 19.45f, hornQ, 11.4f, 2.5f, -10.5f, 0x20150b, 12);
            B.Prism(hornOrig + hornAim * 8.8f, hornOrig + hornAim * 17.2f, 2.6f, 8, Gold, true, 0.45f);
            // Support strut bracing the giant horn onto the gallery deck.
            Beam(at + Y * (galY + 3.2f) + hornAim * 8.5f, hornOrig + hornAim * 11.5f - Y * 3.8f, 1.1f, LighthouseDark);

            B.Bake("Lighthouse islet", O);
        }

        // ---------------------------------------------------------------- 4. Giant Floating 5-Line Musical Staff
        void ArenaFloatingStaff(Vector3 centre, Quaternion rot)
        {
            if (ArenaMinTrackDistSq(centre) < 110 * 110) return;
            const int StaffLineCol = Ferrule, BarCol = Gold;
            float span = 144f, lineGap = 7.5f;
            const int Segs = 16;

            // Gentle musical wave helper along the staff (u in [-span/2, +span/2], lineOffset in [-2, +2]).
            Vector3 StaffPt(float u, float lineOffset)
            {
                float waveY = Mathf.Sin(u * 0.042f) * 5.0f;
                float waveZ = Mathf.Cos(u * 0.032f) * 8.0f;
                return centre + rot * V(u, lineOffset * lineGap + waveY, waveZ);
            }

            // Five crisp golden/ivory stave lines sweeping gracefully through the sky.
            for (int line = -2; line <= 2; line++)
            {
                Vector3 prev = StaffPt(-span * 0.5f, line);
                for (int k = 1; k <= Segs; k++)
                {
                    float u = Mathf.Lerp(-span * 0.5f, span * 0.5f, k / (float)Segs);
                    Vector3 cur = StaffPt(u, line);
                    Beam(prev, cur, 1.15f, line % 2 == 0 ? StaffLineCol : Gold);
                    prev = cur;
                }
            }

            // Opening barline on left and double final barline on right.
            Beam(StaffPt(-span * 0.5f, -2.2f), StaffPt(-span * 0.5f, 2.2f), 1.9f, BarCol);
            Beam(StaffPt(span * 0.5f - 4.0f, -2.2f), StaffPt(span * 0.5f - 4.0f, 2.2f), 1.4f, BarCol);
            Beam(StaffPt(span * 0.5f, -2.2f), StaffPt(span * 0.5f, 2.2f), 3.0f, Ink);

            // Sculptural Treble Clef perched on the left end of the giant staff.
            ArenaPlaceSymbolAt(ArenaSymbolKind.TrebleClef, StaffPt(-54f, 0f), rot, 0.92f, 0xff3d7f);

            // Joyful rising melody of colourful notes + sharp sign sitting right on the lines & spaces!
            ArenaPlaceSymbolAt(ArenaSymbolKind.EighthSingle, StaffPt(-28f, -1.0f), rot, 0.55f, 0x22f0ff);
            ArenaPlaceSymbolAt(ArenaSymbolKind.BeamedEighth, StaffPt(-6f, -0.2f), rot, 0.52f, Orange);
            ArenaPlaceSymbolAt(ArenaSymbolKind.Sharp, StaffPt(19f, 0.8f), rot, 0.48f, Gold);
            ArenaPlaceSymbolAt(ArenaSymbolKind.BeamedSixteenth, StaffPt(35f, 0.8f), rot, 0.52f, 0x2ee59d);
            ArenaPlaceSymbolAt(ArenaSymbolKind.EighthSingle, StaffPt(57f, 1.5f), rot, 0.55f, 0xff3d7f);

            B.Bake("Floating staff", O);
        }

        // ---------------------------------------------------------------- 5. Varied Bobbing Music-Symbol Sculptures
        enum ArenaSymbolKind { TrebleClef, BassClef, Sharp, Flat, QuarterRest, BeamedSixteenth, BeamedEighth, EighthSingle }

        void ArenaFloatingSymbols(System.Random rng)
        {
            int[] tones = { 0xff3d7f, 0x22f0ff, Gold, 0x2ee59d, Orange, 0xb44dff };
            ArenaSymbolKind[] kinds =
            {
                ArenaSymbolKind.TrebleClef, ArenaSymbolKind.BeamedSixteenth, ArenaSymbolKind.BassClef, ArenaSymbolKind.Sharp,
                ArenaSymbolKind.QuarterRest, ArenaSymbolKind.Flat, ArenaSymbolKind.BeamedEighth, ArenaSymbolKind.EighthSingle
            };

            // Curated hero sculptures framing key sightlines (Start/Harp sky, lagoon sky, Drums/Horn sky).
            var curated = new (Vector3 pos, ArenaSymbolKind kind, int tone, float scale)[]
            {
                (V(85, 86, 175), ArenaSymbolKind.TrebleClef, 0xff3d7f, 1.05f),
                (V(340, 118, 560), ArenaSymbolKind.BassClef, 0x22f0ff, 1.0f),
                (V(165, 110, 520), ArenaSymbolKind.BeamedSixteenth, Gold, 0.95f),
                (V(380, 96, 290), ArenaSymbolKind.Sharp, Orange, 0.95f),
                (V(110, 118, 490), ArenaSymbolKind.QuarterRest, 0x2ee59d, 0.85f),
                (V(290, 128, 760), ArenaSymbolKind.Flat, 0xb44dff, 1.0f),
            };

            int idx = 0;
            foreach (var h in curated)
            {
                if (ArenaMinTrackDistSq(h.pos) < 75 * 75) continue;
                ArenaBuildSymbol(h.kind, h.tone);
                var t = B.Bake("Note " + idx, h.pos);
                t.localRotation = Quaternion.Euler(0, idx * 52, 0);
                t.localScale = Vector3.one * h.scale;
                notes.Add(t); noteBase.Add(h.pos);
                idx++;
            }

            // Additional varied music-symbol sculptures scattered across the sunset sky (strictly >= 75 m from track).
            Vector3 notesCam = V(150, 90, 300), staffCenter = V(255, 68, 435), harpHalo = V(-65, 30, -70);
            for (int attempt = 0; attempt < 42 && idx < 24; attempt++)
            {
                Vector3 p = V(rng.Next(-190, 810), rng.Next(45, 155), rng.Next(-380, 1260));
                if (ArenaMinTrackDistSq(p) < 75 * 75) continue;
                if ((p - notesCam).sqrMagnitude < 65 * 65) continue;     // keep arena-notes camera view clear
                if ((p - staffCenter).sqrMagnitude < 85 * 85) continue;  // give the giant floating staff breathing room
                if ((p - harpHalo).sqrMagnitude < 165 * 165) continue;   // keep harp orbit views unobstructed
                bool tooClose = false;
                for (int j = 0; j < noteBase.Count; j++)
                    if ((p - noteBase[j]).sqrMagnitude < 65 * 65) { tooClose = true; break; }
                if (tooClose) continue;

                ArenaSymbolKind kind = kinds[idx % kinds.Length];
                int tone = tones[idx % tones.Length];
                ArenaBuildSymbol(kind, tone);
                var t = B.Bake("Note " + idx, p);
                t.localRotation = Quaternion.Euler(0, rng.Next(0, 360), 0);
                t.localScale = Vector3.one * (0.78f + (float)rng.NextDouble() * 0.55f);
                notes.Add(t); noteBase.Add(p);
                idx++;
            }
        }

        // Helper to place a symbol directly into the current mesh at a world-local transform (used by ArenaFloatingStaff).
        void ArenaPlaceSymbolAt(ArenaSymbolKind kind, Vector3 pos, Quaternion rot, float scale, int tone)
        {
            ArenaBuildSymbolTransformed(kind, tone, pos, rot, scale);
        }

        void ArenaBuildSymbol(ArenaSymbolKind kind, int tone) => ArenaBuildSymbolTransformed(kind, tone, O, Quaternion.identity, 1f);

        void ArenaBuildSymbolTransformed(ArenaSymbolKind kind, int tone, Vector3 origin, Quaternion rot, float s)
        {
            Vector3 P(float x, float y, float z = 0) => origin + rot * (V(x, y, z) * s);
            void Ribbon(Vector2[] pts, float thick, float depth, int col)
            {
                for (int i = 0; i < pts.Length - 1; i++)
                {
                    Vector3 a = P(pts[i].x, pts[i].y), b = P(pts[i + 1].x, pts[i + 1].y);
                    Vector3 d = b - a;
                    if (d.sqrMagnitude < 1e-4f) continue;
                    Vector3 n = rot * Z;
                    Quaternion q = Quaternion.LookRotation(d.normalized, n);
                    B.Box((a + b) * 0.5f, V(thick * s, depth * s, d.magnitude + thick * 0.45f * s), col, q);
                }
            }
            void NoteHead(float cx, float cy)
            {
                Vector3 c = P(cx, cy), n = rot * Z;
                B.Prism(c - n * (2.4f * s), c + n * (2.4f * s), 8.2f * s, 10, Ink);
                // Crisp bevelled coloured rim sleeve (10-sided prism without caps = 40 verts vs 336 for Ring!).
                B.Prism(c - n * (2.8f * s), c + n * (2.8f * s), 9.4f * s, 10, tone, false);
                B.Disc(c + n * (2.82f * s), rot, 7.6f * s, 9.4f * s, tone, 10);
                B.Disc(c - n * (2.82f * s), rot, 7.6f * s, 9.4f * s, tone, 10);
            }

            switch (kind)
            {
                case ArenaSymbolKind.EighthSingle:
                {
                    NoteHead(0, 0);
                    B.Box(P(7.8f, 20f), V(2.4f, 40f, 2.4f) * s, Ink, rot);
                    B.Box(P(14.5f, 35.5f), V(14.5f, 4.2f, 2.6f) * s, tone, rot * Quaternion.Euler(0, 0, -36));
                    B.Box(P(15.5f, 27.0f), V(12.5f, 3.4f, 2.6f) * s, tone, rot * Quaternion.Euler(0, 0, -36));
                    break;
                }
                case ArenaSymbolKind.BeamedEighth:
                {
                    for (int h = 0; h < 2; h++)
                    {
                        NoteHead(h * 25f - 12.5f, h * 5f - 2.5f);
                        B.Box(P(h * 25f - 12.5f + 7.8f, h * 5f - 2.5f + 20f), V(2.4f, 40f, 2.4f) * s, Ink, rot);
                    }
                    B.Box(P(7.8f, 40f), V(29f, 5.2f, 2.8f) * s, tone, rot * Quaternion.Euler(0, 0, 11));
                    break;
                }
                case ArenaSymbolKind.BeamedSixteenth:
                {
                    for (int h = 0; h < 2; h++)
                    {
                        NoteHead(h * 26f - 13f, h * 6f - 3f);
                        B.Box(P(h * 26f - 13f + 7.8f, h * 6f - 3f + 21f), V(2.4f, 42f, 2.4f) * s, Ink, rot);
                    }
                    // Iconic DOUBLE parallel slanted beams of beamed sixteenths!
                    B.Box(P(7.8f, 41.5f), V(30f, 4.4f, 2.8f) * s, tone, rot * Quaternion.Euler(0, 0, 13));
                    B.Box(P(7.8f, 33.5f), V(30f, 4.4f, 2.8f) * s, tone, rot * Quaternion.Euler(0, 0, 13));
                    break;
                }
                case ArenaSymbolKind.TrebleClef:
                {
                    // Iconic G-clef: smooth lower spiral belly -> tall top loop -> vertical spine -> bottom hook & ball.
                    Vector2[] spiral =
                    {
                        V2(0, -1), V2(5.5f, -0.5f), V2(8.5f, -5.5f), V2(5.5f, -11), V2(-1, -13), V2(-8, -10.5f),
                        V2(-11.5f, -3.5f), V2(-10, 5), V2(-3.5f, 13.5f), V2(4, 21.5f), V2(6, 30.5f), V2(1, 37.5f),
                        V2(-4, 32), V2(-3, 21), V2(-1, 5), V2(0, -14), V2(-2, -23), V2(-8, -25)
                    };
                    Ribbon(spiral, 3.6f, 3.2f, tone);
                    // Contrasting dark ink spine cleanly proud of ribbon thickness -> zero z-fighting.
                    Ribbon(new[] { V2(1, 35), V2(-3, 22), V2(-1, 5), V2(0, -14), V2(-2, -22) }, 1.6f, 4.1f, Ink);
                    Vector3 dot = P(-8.5f, -24.5f), n = rot * Z;
                    B.Prism(dot - n * (2.2f * s), dot + n * (2.2f * s), 3.6f * s, 8, Gold);
                    break;
                }
                case ArenaSymbolKind.BassClef:
                {
                    // F-clef: round head dot + bold sweeping comma curve + two iconic right-hand dots.
                    Vector3 head = P(-9, 10), n = rot * Z;
                    B.Prism(head - n * (2.4f * s), head + n * (2.4f * s), 5.2f * s, 8, Ink);
                    B.Prism(head - n * (2.6f * s), head + n * (2.6f * s), 6.0f * s, 8, tone, false);
                    Vector2[] curve =
                    {
                        V2(-9, 10), V2(-6, 17), V2(2, 20), V2(10, 16), V2(13, 7),
                        V2(10, -4), V2(2, -13), V2(-8, -20), V2(-14, -23)
                    };
                    Ribbon(curve, 4.4f, 3.2f, tone);
                    Ribbon(new[] { V2(2, 20), V2(10, 16), V2(13, 7), V2(10, -4), V2(2, -13) }, 2.0f, 4.2f, Ink);
                    // Two colon dots on the right.
                    for (int d = -1; d <= 1; d += 2)
                    {
                        Vector3 dp = P(21, 10 + d * 6.5f);
                        B.Prism(dp - n * (2.2f * s), dp + n * (2.2f * s), 3.4f * s, 8, tone);
                    }
                    break;
                }
                case ArenaSymbolKind.Sharp:
                {
                    // Musical sharp (♯): two vertical bars + two thicker upward-slanted crossbars.
                    for (int sx = -1; sx <= 1; sx += 2)
                        B.Box(P(sx * 7.5f, sx * 2.2f), V(3.0f, 42f, 3.0f) * s, Ink, rot);
                    for (int sy = -1; sy <= 1; sy += 2)
                        B.Box(P(0, sy * 9.5f), V(30f, 5.2f, 3.8f) * s, tone, rot * Quaternion.Euler(0, 0, 15));
                    break;
                }
                case ArenaSymbolKind.Flat:
                {
                    // Musical flat (♭): tall upright stem + sculpted pointed teardrop belly loop.
                    B.Box(P(-7f, 6f), V(3.4f, 48f, 3.4f) * s, Ink, rot);
                    Vector2[] loop =
                    {
                        V2(-7, -18), V2(3, -12), V2(11, -4), V2(11, 4), V2(4, 9), V2(-7, 5)
                    };
                    Ribbon(loop, 4.0f, 3.6f, tone);
                    break;
                }
                case ArenaSymbolKind.QuarterRest:
                {
                    // Quarter rest (𝄼): crisp lightning-bolt upper zig-zag + rounded lower C-hook.
                    Vector2[] rest =
                    {
                        V2(-5, 22), V2(6, 12), V2(-5, 2), V2(7, -8), V2(-2, -14), V2(-6, -21), V2(3, -26)
                    };
                    Ribbon(rest, 4.6f, 3.2f, tone);
                    Ribbon(new[] { V2(6, 12), V2(-5, 2), V2(7, -8) }, 2.2f, 4.4f, Ink);
                    break;
                }
            }
        }

        // ---------------------------------------------------------------- 7. Low Sea Decorations: Buoys & Small Rafts
        void ArenaSeaProps(System.Random rng)
        {
            // Small festive audience rafts clustered around the concert stage barges & lighthouse islet cove.
            var raftZones = new (Vector3 center, Vector3 faceTarget, int count, float rMin, float rMax)[]
            {
                (V(245, Sea, 195), V(245, Sea, 195), 5, 65, 130),   // around Lagoon South Main Stage
                (V(215, Sea, 670), V(215, Sea, 670), 4, 62, 125),   // around Lagoon North Stage
                (V(385, Sea, 455), V(385, Sea, 455), 3, 62, 115),   // around Lighthouse Islet
                (V(-180, Sea, 125), V(-180, Sea, 125), 3, 55, 105), // around West Harbor Stage
            };

            int[] sailCols = { Orange, 0xff3d7f, Gold, 0x18a6b8, 0xb44dff, 0x2ee59d };
            int rIdx = 0;
            foreach (var z in raftZones)
            {
                for (int k = 0; k < z.count; k++)
                {
                    float ang = (k / (float)z.count) * Mathf.PI * 2f + (float)rng.NextDouble() * 0.7f;
                    float rad = Mathf.Lerp(z.rMin, z.rMax, (float)rng.NextDouble());
                    Vector3 p = z.center + V(Mathf.Cos(ang) * rad, 0, Mathf.Sin(ang) * rad);
                    if (ArenaMinTrackDistSq(p + Y * 6) < 42 * 42) continue;
                    Quaternion fq = Quaternion.LookRotation(Vector3.ProjectOnPlane(z.faceTarget - p, Y));
                    ArenaSmallRaft(p, fq, 14f + rng.Next(0, 7), sailCols[rIdx++ % sailCols.Length]);
                }
            }

            // Channel & concert marker buoys across the sea waterways (including Start/Harp bay & central lagoon).
            var buoySpots = new Vector3[]
            {
                // Flanking the central lagoon channel
                V(135, Sea, 85), V(160, Sea, 260), V(145, Sea, 440), V(135, Sea, 580),
                V(320, Sea, 65), V(345, Sea, 285), V(310, Sea, 570), V(360, Sea, 770),
                V(255, Sea, 360), V(270, Sea, 520), V(200, Sea, 850), V(440, Sea, 230),
                // Start / Harp / Guitar outer harbor buoys
                V(-95, Sea, 95), V(-125, Sea, 250), V(-130, Sea, 430), V(-125, Sea, 640),
                V(90, Sea, -55), V(190, Sea, -65), V(460, Sea, -45),
                // East bay buoys
                V(705, Sea, 165), V(715, Sea, 470), V(730, Sea, 690),
                // North drum bay buoys
                V(140, Sea, 1210), V(360, Sea, 1240), V(540, Sea, 1180),
                // South organ bay buoys
                V(60, Sea, -370), V(290, Sea, -380), V(490, Sea, -340),
            };
            int[] beaconCols = { Gold, 0x22f0ff, 0xff3d7f, Orange };
            for (int i = 0; i < buoySpots.Length; i++)
            {
                Vector3 p = buoySpots[i];
                if (ArenaMinTrackDistSq(p + Y * 5) < 35 * 35) continue;
                ArenaConcertBuoy(p, i % 2 == 0 ? Orange : 0x169fb2, beaconCols[i % beaconCols.Length]);
            }

            B.Bake("Sea buoys and rafts", O);
        }

        // Small floating audience raft: twin pontoons, warm slatted timber deck, colourful canopy awning & lantern posts.
        void ArenaSmallRaft(Vector3 at, Quaternion q, float len, int canopyCol)
        {
            const int FloatDark = 0x243042, Wood = 0x9b5d30, WoodLight = 0xb5723c, Post = 0xd6d2c8;
            Vector3 r = q * X, f = q * Z;
            float w = len * 0.62f;

            // Twin pontoon logs + cross-timber deck.
            for (int s = -1; s <= 1; s += 2)
                B.Prism(at + Y * 0.9f + r * (s * w * 0.44f) - f * (len * 0.5f),
                        at + Y * 0.9f + r * (s * w * 0.44f) + f * (len * 0.5f), 1.35f, 6, FloatDark);
            B.Box(at + Y * 2.1f, V(w, 0.9f, len * 0.92f), Wood, q);
            B.Box(at + Y * 2.65f, V(w * 0.86f, 0.3f, len * 0.82f), WoodLight, q);

            // Four corner awning posts + pitched colourful festival shade sail.
            float px = w * 0.38f, pz = len * 0.34f, postH = 6.2f;
            for (int sx = -1; sx <= 1; sx += 2)
                for (int sz = -1; sz <= 1; sz += 2)
                    B.Box(at + Y * (2.5f + postH * 0.5f) + r * (sx * px) + f * (sz * pz), V(0.45f, postH, 0.45f), Post, q);
            // Pitched two-slope canopy roof.
            B.Box(at + Y * (2.5f + postH + 0.5f) - r * (px * 0.52f), V(w * 0.54f, 0.45f, len * 0.78f), canopyCol, q * Quaternion.Euler(0, 0, 14));
            B.Box(at + Y * (2.5f + postH + 0.5f) + r * (px * 0.52f), V(w * 0.54f, 0.45f, len * 0.78f), canopyCol, q * Quaternion.Euler(0, 0, -14));

            // Mini concert cooler/bench & warm solid lantern orb on the bow.
            B.Box(at + Y * 3.4f - f * (pz * 0.3f), V(w * 0.46f, 1.5f, 2.2f), 0x202632, q);
            B.Box(at + Y * (2.5f + postH + 0.9f) + f * pz, V(1.1f, 1.1f, 1.1f), Gold, q);
        }

        // Nautical concert marker buoy: striped float body, tripod mast, and bright solid beacon top.
        void ArenaConcertBuoy(Vector3 at, int hullCol, int beaconCol)
        {
            B.Prism(at - Y * 0.5f, at + Y * 2.4f, 3.2f, 5, hullCol, false, 2.7f);
            B.Prism(at + Y * 2.4f, at + Y * 3.8f, 2.6f, 5, White, true, 1.9f);
            // Three slender lattice mast struts meeting at the beacon head.
            for (int k = 0; k < 3; k++)
            {
                float a = k * 120f * Mathf.Deg2Rad;
                Vector3 foot = at + V(Mathf.Cos(a) * 1.6f, 3.6f, Mathf.Sin(a) * 1.6f);
                Beam(foot, at + Y * 9.2f, 0.35f, Chrome);
            }
            B.Prism(at + Y * 8.6f, at + Y * 10.6f, 1.15f, 5, beaconCol, false);
            B.Prism(at + Y * 10.6f, at + Y * 11.4f, 1.35f, 5, hullCol, true, 0.25f);
        }

        // Compact flat polygon cap (3 * sides vertices) for speaker dust caps and lamp lenses.
        void ArenaCapPoly(Vector3 centre, Quaternion q, float r, int col, int sides)
        {
            float shade = ArenaShade(q * Z);
            for (int i = 0; i < sides; i++)
            {
                float a0 = i * Mathf.PI * 2f / sides, a1 = (i + 1) * Mathf.PI * 2f / sides;
                Vector3 p0 = centre + q * V(Mathf.Cos(a0) * r, Mathf.Sin(a0) * r, 0);
                Vector3 p1 = centre + q * V(Mathf.Cos(a1) * r, Mathf.Sin(a1) * r, 0);
                B.Tri(centre, p0, p1, col, shade);
            }
        }
    }
}
#endif
