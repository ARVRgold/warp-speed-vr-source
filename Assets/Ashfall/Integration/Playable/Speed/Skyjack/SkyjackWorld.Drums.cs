#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- drum kit: fly through the kick drum, hi-hat gold gap
        Transform kick, hatTop;
        Vector3 kickAt, hatAt;
        internal float KickS, CymbalS;
        struct Cym { public Transform T; public Vector3 C; public float R, Wobble; public Vector3 Axis; }
        readonly List<Cym> cymbals = new List<Cym>();

        // Palette (Drums* prefix avoids partial-class collisions with other instrument files).
        const int DrumsWrapMain = 0xb91b36, DrumsWrapDeep = 0x7a0f24, DrumsWrapSparkle = 0xdc324f, DrumsPearlBand = 0xf4ead4, DrumsPinstripe = 0x1e1622;
        const int DrumsMapleIn = 0xd9a15d, DrumsMapleGrain = 0xc2853e, DrumsWalnutHoop = 0x4b2817, DrumsWalnutLight = 0x6d3d24;
        const int DrumsHeadTop = 0xf4ece0, DrumsHeadRim = 0xe3d8c6, DrumsHeadDot = 0xebe0cd, DrumsHeadRes = 0xd9d2c4, DrumsPortGold = 0xe5ad36;
        const int DrumsRubber = 0x1e222b, DrumsFeltRed = 0x8f1a2c, DrumsChromeHi = 0xe8edf5, DrumsChromeMid = 0xcfd6e2, DrumsChromeDark = 0x9aa4b5;
        const int DrumsBrassAccent = 0xdcb04a, DrumsCowbellMetal = 0x262b36, DrumsPillowVelvet = 0x4b1a2d, DrumsPillowPuff = 0x67263f;
        const int DrumsCymBellTop = 0xf8de84, DrumsCymBell = 0xeec352, DrumsCymWarm = 0xe4b23c, DrumsCymGroove1 = 0xd6a12c;
        const int DrumsCymMid = 0xe8b843, DrumsCymGroove2 = 0xd9a530, DrumsCymOuter = 0xedc150, DrumsCymEdge = 0xf4cf6a;
        const int DrumsStageDeck = 0x232732, DrumsStageSkirt = 0x191d26, DrumsStageTrim = 0xc4cbd8, DrumsStageGold = 0xe5a230;
        const int DrumsTrussSteel = 0x7b889c, DrumsTrussBright = 0x9aa6ba;
        const int DrumsRugBase = 0x1d2d4a, DrumsRugBorder = 0x8b1e34, DrumsRugGold = 0xd99b34, DrumsRugFringe = 0xebdec6;
        const int DrumsThroneLeather = 0x281e24, DrumsThroneTop = 0x362932, DrumsThronePiping = 0xb91b36;

        void Drums()
        {
            KickS = T.ControlS[T.Kick]; CymbalS = T.ControlS[T.Cymbals];
            Vector3 c = T.At(KickS); Quaternion q = T.Frame(KickS);
            kickAt = c;

            // Horizontal orientation for stage riser, rug, pedal, throne and stand bases.
            Vector3 fwdH = Vector3.ProjectOnPlane(q * Z, Y).normalized;
            if (fwdH.sqrMagnitude < 1e-4f) fwdH = Z;
            Vector3 rightH = Vector3.Cross(Y, fwdH).normalized;
            Quaternion qH = Quaternion.LookRotation(fwdH, Y);
            float riserY = c.y - 29.4f;
            float rugTopY = riserY + 0.46f;

            // ------------------------------------------------------------ 1. Animated Kick Drum (separate baked object, local to c)
            B.Carve = 0;
            DrumsKick(c, q, rugTopY);
            kick = B.Bake("Kick drum", c);
            KickPrints(q);

            // ------------------------------------------------------------ 2. Static Drum Kit (toms, snare, stands, kick pedal, throne)
            B.Carve = 14f;
            Vector3 lean = (Y * .9f - (q * Z) * .42f).normalized;
            Quaternion tomQ = Quaternion.LookRotation(lean, q * Z);
            Vector3 tomPostBase = c + q * Y * 27.6f + q * Z * 3f;
            Vector3 tomHub = tomPostBase + q * Y * 10.5f;

            // Double-tom vertical receiver post + memory lock + twin ball-joint L-arm mount.
            B.Prism(tomPostBase, tomHub + q * Y * 1.6f, 1.35f, 10, DrumsChromeMid, false);
            B.Prism(tomPostBase + q * Y * 4.2f, tomPostBase + q * Y * 5.8f, 1.85f, 10, DrumsRubber);
            B.Box(tomHub, V(7.5f, 3.2f, 3.4f), DrumsChromeDark, q);
            B.Box(tomHub + q * Y * 0.2f, V(5.2f, 2.2f, 3.9f), DrumsRubber, q);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 tom = c + q * V(s * 22, 46, 4);
                DrumsShell(tom, tomQ, 13f, 15f, DrumsWrapMain, 6, false, true);

                // Ball-joint clamp + angled chrome L-arm into shell mounting bracket.
                Vector3 ball = tomHub + q * X * (s * 4.4f);
                B.Prism(ball - q * X * 1.1f, ball + q * X * 1.1f, 1.8f, 8, DrumsRubber);
                Vector3 elbow = tom - q * X * (s * 12.8f) - q * Y * 4.2f;
                Vector3 mountOnShell = tom - q * X * (s * 13.3f);
                B.Prism(ball, elbow, 0.9f, 8, DrumsChromeHi, false);
                B.Prism(elbow, mountOnShell + lean * 2.2f, 0.85f, 8, DrumsChromeHi);
                B.Prism(elbow - Y * 0.8f, elbow + Y * 0.8f, 1.3f, 8, DrumsRubber);
                // Shell bracket plate on inner side of tom.
                B.Box(mountOnShell, V(1.6f, 3.4f, 4.2f), DrumsChromeMid, tomQ);
                B.Box(mountOnShell + q * X * (s * 0.5f), V(0.7f, 4.0f, 4.8f), DrumsRubber, tomQ);
            }

            // Floor tom (right side) with 3 chrome leg brackets + bent legs landing on the riser rug.
            Vector3 floor = c + q * X * 62 + Y * -6;
            DrumsShell(floor, Flat, 18f, 22f, DrumsWrapMain, 8, false, true);
            for (int k = 0; k < 3; k++)
            {
                float ang = k * 120 + 30;
                Vector3 dir = Quaternion.AngleAxis(ang, Y) * X;
                Vector3 bracket = floor + dir * 18.6f - Y * 4.5f;
                Quaternion bq = Quaternion.LookRotation(dir, Y);
                B.Box(bracket, V(2.4f, 4.0f, 1.8f), DrumsChromeHi, bq);
                B.Box(bracket - dir * 0.5f, V(2.8f, 4.6f, 0.6f), DrumsRubber, bq);
                // Wing screw on bracket.
                B.Box(bracket + dir * 1.3f, V(1.6f, 0.5f, 0.8f), DrumsChromeHi, bq);
                // Bent chrome leg + rubber top cap + flared bottom rubber foot on rug.
                Vector3 legTop = floor + dir * 19.8f + Y * 1.5f;
                Vector3 legKnee = floor + dir * 19.8f - Y * 11f;
                Vector3 legFoot = V(floor.x + dir.x * 23.2f, rugTopY, floor.z + dir.z * 23.2f);
                B.Prism(legTop, legKnee, 0.85f, 8, DrumsChromeHi, false);
                B.Prism(legKnee, legFoot + Y * 1.4f, 0.85f, 8, DrumsChromeMid, false);
                B.Prism(legTop, legTop + Y * 0.9f, 1.05f, 8, DrumsRubber);
                B.Prism(legFoot, legFoot + Y * 1.6f, 1.55f, 8, DrumsRubber, true, 1.1f);
            }

            // Snare drum (left side): chrome beaded shell, throw-off strainer, butt plate, snare wires, 3-arm basket stand.
            Vector3 snare = c + q * X * -56 + q * Z * -18 + Y * 4;
            DrumsShell(snare, Flat, 15f, 8f, DrumsChromeMid, 10, true, false);
            DrumsSnareStand(snare, rugTopY, qH);

            // Cymbal plates (animated separate objects) + static heavy-duty boom stands on the riser.
            Vector3 crashAt = c + q * X * -50 + Y * 38 + q * Z * 22;
            Vector3 crashN = (Y + q * X * .45f - q * Z * .3f).normalized;
            Vector3 rideAt = c + q * X * 64 + Y * 30 - q * Z * 14;
            Vector3 rideN = (Y - q * X * .4f - q * Z * .3f).normalized;
            Vector3 highAt = c + Y * 66 + q * Z * 34;
            Vector3 highN = (Y - q * Z * .5f).normalized;
            // Accent splash cymbal perched off the left crash stand above the left rack tom (well above corridor).
            Vector3 splashAt = c + q * X * -37 + Y * 55 + q * Z * 14;
            Vector3 splashN = (Y + q * X * .32f - q * Z * .35f).normalized;

            var plates = new List<(Vector3 at, Vector3 n, float r)>
            {
                (crashAt, crashN, 34f),
                (rideAt, rideN, 40f),
                (highAt, highN, 22f),
                (splashAt, splashN, 12.5f),
            };

            // Boom stand bases strictly on the riser and clear of the flight corridor.
            Vector3 crashBase = V(c.x, rugTopY, c.z) + rightH * -66f + fwdH * 26f;
            Vector3 rideBase = V(c.x, rugTopY, c.z) + rightH * 78f + fwdH * -20f;
            // High crash is directly above the flight line: support it via a tall cantilevered boom stand 44 m to the left!
            Vector3 highBase = V(c.x, rugTopY, c.z) + rightH * -44f + fwdH * 38f;

            Vector3 crashClamp = DrumsBoomStand(crashAt, crashN, crashBase, rugTopY, 52f, 11f, qH);
            DrumsBoomStand(rideAt, rideN, rideBase, rugTopY, 46f, 12f, qH);
            DrumsBoomStand(highAt, highN, highBase, rugTopY, 64f, 14f, qH);
            // Mini clamp-on splash boom arm branching from the left crash stand!
            DrumsMiniBoom(crashClamp + Y * 10f, splashAt, splashN);

            // Kick drum pedal on the riser behind the rear batter head (beater stays at -20.5 m below flight line).
            DrumsKickPedal(c, q, fwdH, rightH, qH, rugTopY);

            // Plush drum throne on the riser clear of the exit corridor.
            Vector3 throneBase = V(c.x, rugTopY, c.z) + rightH * -18f + fwdH * 46f;
            DrumsThrone(throneBase, rugTopY, qH);

            B.Bake("Drum kit", O); Stuck("Drum prints", O);

            // ------------------------------------------------------------ 3. Concert Drum Riser & Woven Rug (far below corridor)
            B.Carve = 0;
            DrumsRiser(c, fwdH, rightH, qH, riserY);
            B.Bake("Drum riser", O);

            // ------------------------------------------------------------ 4. Hi-Hat Stand, Footboard, Mini-Plinth & Bottom Plate
            float hatS = T.MidGate(CymbalS);
            float side = Mathf.Sign(T.Turn(hatS)); if (side == 0) side = 1;
            hatAt = T.At(hatS) + T.Right(hatS) * side * 22;
            Vector3 hatFwd = Vector3.ProjectOnPlane(T.Forward(hatS), Y).normalized;
            if (hatFwd.sqrMagnitude < 1e-4f) hatFwd = Z;
            Vector3 hatRight = Vector3.Cross(Y, hatFwd).normalized;
            Quaternion hatQ = Quaternion.LookRotation(hatFwd, Y);
            float hatFloorY = hatAt.y - 36f;

            B.Carve = 0;
            DrumsHiHatStand(hatAt, hatFwd, hatRight, hatQ, side, hatFloorY);
            B.Bake("Hi-hat stand", O);

            // ------------------------------------------------------------ 5. Animated Hi-Hat Top Plate (with clutch & upper pull rod)
            // Keep everything strictly above the gold ring gap (outer rim at -0.05*16 = -0.8 m, matching baseline).
            DrumsCymbal(O, Vector3.up, 16f, false);
            DrumsHiHatClutch();
            hatTop = B.Bake("Hi-hat top", hatAt + Y * 8);

            // ------------------------------------------------------------ 6. Animated Cymbals (each wobbles around its own centre)
            foreach (var p in plates)
            {
                DrumsCymbal(O, p.n, p.r, true);
                var t = B.Bake("Cymbal", p.at);
                cymbals.Add(new Cym
                {
                    T = t,
                    C = p.at,
                    R = p.r,
                    Axis = Vector3.Cross(p.n, Y).sqrMagnitude > .01f ? Vector3.Cross(p.n, Y).normalized : X
                });
            }

            // Gold boost ring between the hi-hat plates (untouched).
            GoldAt(hatS, hatAt, true);
        }

        // ================================================================ KICK DRUM
        void DrumsKick(Vector3 c, Quaternion q, float rugTopY)
        {
            Vector3 n = q * Z;
            const float R = 27.3f;
            const float HalfL = 17.6f;

            // Outer ruby-crimson shell (Prism without caps saves vertices and reads smoothly).
            B.Prism(-n * HalfL, n * HalfL, R, 28, DrumsWrapMain, false);
            // Vintage oyster-pearl & ruby-sparkle wrap bands with dark pinstripes.
            B.Prism(-n * 1.9f, n * 1.9f, R + 0.22f, 28, DrumsPearlBand, false);
            for (int s = -1; s <= 1; s += 2)
            {
                B.Prism(n * (s * 1.9f), n * (s * 2.45f), R + 0.26f, 28, DrumsPinstripe, false);
                B.Prism(n * (s * 2.45f), n * (s * 5.2f), R + 0.16f, 28, DrumsWrapSparkle, false);
                B.Prism(n * (s * 5.2f), n * (s * 5.65f), R + 0.22f, 28, DrumsPinstripe, false);
                B.Prism(n * (s * 13.8f), n * (s * 16.4f), R + 0.14f, 28, DrumsWrapDeep, false);
            }

            // Warm natural maple wood interior visible as the player flies through the kick port!
            B.Prism(-n * (HalfL - 0.1f), n * (HalfL - 0.1f), 26.2f, 28, DrumsMapleIn, false);
            for (int g = -1; g <= 1; g++)
                B.Prism(n * (g * 7.5f - 1.4f), n * (g * 7.5f + 1.4f), 26.12f, 28, DrumsMapleGrain, false);
            // Maple inner reinforcement hoops at both ends (Prism + lip Disc saves >1,000 verts vs full Ring).
            for (int e = -1; e <= 1; e += 2)
            {
                B.Prism(n * (e * 14.2f), n * (e * 17.3f), 25.55f, 28, DrumsMapleGrain, false);
                B.Disc(n * (e * 14.2f), q, 25.55f, 26.2f, DrumsMapleIn, 28, 0.85f);
            }

            // Quilted burgundy-velvet dampening muffler pillow resting on bottom inner wall (safely below 15.5 m port).
            Vector3 pillowC = -(q * Y) * 23.8f;
            B.Box(pillowC, V(15.5f, 3.2f, 17.5f), DrumsPillowVelvet, q);
            for (int p = -1; p <= 1; p++)
            {
                B.Box(pillowC + q * Z * (p * 5.2f) + q * Y * 1.55f, V(13.8f, 0.95f, 4.2f), DrumsPillowPuff, q);
                B.Box(pillowC + q * Z * (p * 5.2f) + q * Y * 0.45f, V(15.8f, 0.35f, 0.4f), DrumsRugGold, q);
            }

            // Brass air vent grommet on upper-right side of outer shell.
            Quaternion ventQ = q * Quaternion.AngleAxis(42f, Z);
            Vector3 ventAt = ventQ * Y * (R + 0.15f) - n * 3.5f;
            B.Prism(ventAt - ventQ * Y * 0.4f, ventAt + ventQ * Y * 0.5f, 1.35f, 10, DrumsBrassAccent);
            B.Prism(ventAt + ventQ * Y * 0.1f, ventAt + ventQ * Y * 0.56f, 0.75f, 10, DrumsRubber);

            // Front (-1 resonant) and rear (+1 batter) wooden hoops, heads, port O-rings, lugs, claws & T-rods.
            for (int e = -1; e <= 1; e += 2)
            {
                // Thick walnut counter-hoop with lighter wood outer bevel and flush 28-segment pearl wrap inlay strip.
                B.Ring(n * (18.2f * e), q, 27.85f, 2.2f, 3.2f, DrumsWalnutHoop, 28);
                B.Ring(n * (19.65f * e), q, 27.9f, 1.85f, 0.45f, DrumsWalnutLight, 28);
                B.Ring(n * (18.2f * e), q, 29.04f, 0.24f, 1.32f, DrumsPearlBand, 28);

                // Coated drum head (non-overlapping annuli around the 15.5 m flight port, gold port accent integrated cleanly).
                if (e < 0)
                {
                    // Front resonant head: non-overlapping vintage concert rings (no text/logos).
                    float hz = -17.6f;
                    B.Disc(n * hz, q, 15.5f, 16.55f, DrumsPortGold, 28, 0.98f);
                    B.Disc(n * hz, q, 16.55f, 18.6f, DrumsHeadTop, 28, 0.96f);
                    B.Disc(n * hz, q, 18.6f, 19.2f, Ink, 28, 0.92f);
                    B.Disc(n * hz, q, 19.2f, 21.8f, DrumsWrapMain, 28, 0.96f);
                    B.Disc(n * hz, q, 21.8f, 22.5f, DrumsHeadTop, 28, 0.96f);
                    B.Disc(n * hz, q, 22.5f, 23.3f, DrumsPortGold, 28, 0.98f);
                    B.Disc(n * hz, q, 23.3f, 24.4f, Ink, 28, 0.92f);
                    B.Disc(n * hz, q, 24.4f, 25.7f, DrumsHeadTop, 28, 0.95f);
                    B.Disc(n * hz, q, 25.7f, 27.1f, DrumsHeadRim, 28, 0.90f);
                }
                else
                {
                    // Rear batter head: warm coated cream + subtle tonal ring + beater impact patch at bottom.
                    float hz = 17.6f;
                    B.Disc(n * hz, q, 15.5f, 16.55f, DrumsPortGold, 28, 0.92f);
                    B.Disc(n * hz, q, 16.55f, 18.4f, DrumsHeadRim, 28, 0.88f);
                    B.Disc(n * hz, q, 18.4f, 24.4f, DrumsHeadTop, 28, 0.90f);
                    B.Disc(n * hz, q, 24.4f, 27.1f, DrumsHeadRim, 28, 0.86f);
                    // Kevlar/gold beater impact patch on the lower head band (below the 15.5 m port).
                    Vector3 patchAt = n * 17.75f - q * Y * 20.8f;
                    B.Box(patchAt, V(5.6f, 5.6f, 0.25f), DrumsPortGold, q);
                    B.Box(patchAt + n * 0.08f, V(4.4f, 4.4f, 0.22f), DrumsRubber, q);
                }

                // Reinforced port O-ring: gleaming chrome rim, smooth dark rubber inner grommet liner + 12 rivets.
                B.Ring(n * (17.6f * e), q, 15.55f, 1.05f, 1.45f, DrumsChromeHi, 24);
                B.Prism(n * (17.6f * e - 0.86f), n * (17.6f * e + 0.86f), 14.96f, 24, DrumsRubber, false);
                for (int r = 0; r < 12; r++)
                {
                    Quaternion rq = q * Quaternion.AngleAxis(r * 30f, Z);
                    B.Box(rq * Y * 15.6f + n * (18.35f * e), V(0.55f, 0.55f, 0.35f), DrumsChromeDark, rq);
                }

                // 10 sculpted chrome lugs + rubber gaskets + die-cast hoop claws + T-handle tension rods per side.
                for (int j = 0; j < 10; j++)
                {
                    Quaternion a = q * Quaternion.AngleAxis(j * 36 + 18, Z);
                    Vector3 radial = a * Y;
                    // Gasket + stepped chrome lug casing.
                    B.Box(radial * 27.55f + n * (e * 11.4f), V(2.2f, 0.55f, 5.4f), DrumsRubber, a);
                    B.Box(radial * 28.25f + n * (e * 11.4f), V(1.65f, 1.25f, 4.5f), DrumsChromeHi, a);
                    B.Box(radial * 28.45f + n * (e * 13.4f), V(1.1f, 1.35f, 1.8f), DrumsChromeMid, a);
                    // Tension rod threading from lug into claw hook + T-handle at end.
                    Vector3 rodA = radial * 29.05f + n * (e * 13.8f);
                    Vector3 rodB = radial * 29.05f + n * (e * 20.6f);
                    B.Prism(rodA, rodB, 0.28f, 6, DrumsChromeHi, false);
                    B.Box(rodB + n * (e * 0.25f), V(1.8f, 0.42f, 0.42f), DrumsChromeHi, a);
                    // Die-cast claw hook wrapping cleanly over the wooden counter-hoop & pearl inlay.
                    B.Box(radial * 29.52f + n * (e * 18.6f), V(2.0f, 0.65f, 3.0f), DrumsChromeMid, a);
                    B.Box(radial * 28.6f + n * (e * 19.95f), V(2.0f, 2.2f, 0.68f), DrumsChromeHi, a);
                }
            }

            // Telescoping kick drum spurs (left & right) flared wide so they brace visibly on approach, landing flush on rug.
            float localRugY = rugTopY - c.y;
            for (int s = -1; s <= 1; s += 2)
            {
                Quaternion sq = q * Quaternion.AngleAxis(120 * s, Z);
                Vector3 mount = sq * Y * 27.5f - n * 6.5f;
                // Shell spur bracket + rubber gasket + wing screw.
                B.Box(mount, V(3.4f, 1.4f, 4.4f), DrumsRubber, sq);
                B.Box(mount + sq * Y * 1.1f, V(2.8f, 1.6f, 3.4f), DrumsChromeHi, sq);
                B.Box(mount + sq * Y * 2.1f, V(2.4f, 0.55f, 0.8f), DrumsChromeMid, sq);

                Vector3 foot = mount + q * X * (s * 16.5f) - n * 8.5f;
                foot.y = localRugY;
                Vector3 mid = Vector3.Lerp(mount, foot, 0.52f);
                B.Prism(mount + sq * Y * 0.8f, mid, 1.25f, 8, DrumsChromeMid, false);
                B.Prism(mid - (foot - mount).normalized * 1.1f, mid + (foot - mount).normalized * 1.1f, 1.75f, 8, DrumsRubber);
                B.Prism(mid, foot + Y * 1.3f, 0.85f, 8, DrumsChromeHi, false);
                // Wide rubber spur foot sitting flush on the rug.
                B.Prism(foot, foot + Y * 1.6f, 2.1f, 8, DrumsRubber, true, 1.2f);
            }

            // Double-tom mount rosette receiver plate on top of the kick drum.
            Vector3 tomPlate = q * Y * 27.6f + n * 3f;
            B.Box(tomPlate, V(7.2f, 0.8f, 7.2f), DrumsRubber, q);
            B.Box(tomPlate + q * Y * 0.65f, V(5.8f, 1.1f, 5.8f), DrumsChromeHi, q);
            B.Prism(tomPlate + q * Y * 0.6f, tomPlate + q * Y * 3.4f, 2.0f, 10, DrumsChromeMid);
            B.Box(tomPlate + q * Y * 2.4f + q * X * 2.4f, V(1.6f, 0.6f, 1.4f), DrumsRubber, q);

            // Hoop-mounted rock cowbell on the upper-front wooden hoop (offset slightly left, tilted toward drummer).
            Vector3 cbClamp = q * Y * 29.2f - n * 18.2f - q * X * 7.5f;
            B.Box(cbClamp, V(2.8f, 2.4f, 3.8f), DrumsChromeMid, q);
            B.Prism(cbClamp, cbClamp + q * Y * 4.8f, 0.55f, 6, DrumsChromeHi);
            Vector3 cbBase = cbClamp + q * Y * 4.8f;
            Quaternion cbQ = q * Quaternion.Euler(14f, 12f, 8f);
            // Tapered trapezoidal cowbell body + chrome eye-bolt + bright open mouth rim.
            B.Box(cbBase + cbQ * Z * 1.4f, V(3.4f, 2.2f, 2.8f), DrumsCowbellMetal, cbQ);
            B.Box(cbBase + cbQ * Z * 4.0f, V(4.6f, 2.7f, 2.8f), DrumsCowbellMetal, cbQ);
            B.Box(cbBase + cbQ * Z * 6.4f, V(5.8f, 3.2f, 2.6f), DrumsCowbellMetal, cbQ);
            B.Box(cbBase + cbQ * Z * 7.75f, V(6.0f, 3.4f, 0.35f), DrumsChromeDark, cbQ);
            B.Box(cbBase + cbQ * Z * 7.85f, V(5.1f, 2.5f, 0.35f), DrumsRubber, cbQ);
            B.Box(cbBase + cbQ * Y * 1.6f + cbQ * Z * 1.0f, V(2.2f, 0.7f, 0.7f), DrumsChromeHi, cbQ);
        }

        // ================================================================ DETAILED DRUM (TOMS & SNARE)
        void DrumsShell(Vector3 centre, Quaternion axis, float r, float depth, int wrap, int lugCount, bool isSnare, bool wrapBands)
        {
            Vector3 n = axis * Z;
            float half = depth * 0.5f;

            // Cylindrical drum shell.
            B.Prism(centre - n * (half - 0.1f), centre + n * (half - 0.1f), r, 24, wrap, false);

            if (wrapBands) Around("flames", centre - n * (half - .9f), axis, r + .22f, depth * .70f, 2, r > 15 ? .3f : 0);
            else if (isSnare)
            {
                // Classic chrome beaded snare shell with center ridge & subtle shadow lines.
                B.Prism(centre - n * (depth * 0.08f), centre + n * (depth * 0.08f), r + 0.42f, 24, DrumsChromeHi, false);
                for (int s = -1; s <= 1; s += 2)
                    B.Prism(centre + n * (s * depth * 0.08f), centre + n * (s * depth * 0.12f), r + 0.22f, 24, DrumsChromeDark, false);
            }

            // Brass/gold vent grommet badge on front face of shell.
            Vector3 badgeDir = axis * (Quaternion.AngleAxis(35f, Z) * Y);
            B.Prism(centre + badgeDir * (r - 0.1f), centre + badgeDir * (r + 0.45f), 1.0f, 8, DrumsBrassAccent);

            // Triple-flanged chrome counter-hoops (top & bottom).
            for (int e = -1; e <= 1; e += 2)
            {
                B.Ring(centre + n * (half * e), axis, r + 0.55f, 1.15f, 1.35f, DrumsChromeHi, 24);
                B.Prism(centre + n * (half * e - 0.3f * e), centre + n * (half * e + 0.3f * e), r + 1.18f, 24, DrumsChromeMid, false);
            }

            // Coated off-white batter head (uniform 24 segments across all concentric discs -> watertight, zero seam!).
            Vector3 topAt = centre + n * (half - 0.12f);
            B.Disc(topAt, axis, 0, r * 0.26f, DrumsHeadDot, 24, 0.98f);
            B.Disc(topAt, axis, r * 0.26f, r * 0.85f, DrumsHeadTop, 24, 1.0f);
            B.Disc(topAt, axis, r * 0.85f, r, DrumsHeadRim, 24, 0.94f);

            // Resonant underside head.
            B.Disc(centre - n * (half - 0.12f), axis, 0, r, DrumsHeadRes, 24, 0.68f);

            // Chrome lugs & tension rods around the shell.
            for (int i = 0; i < lugCount; i++)
            {
                Quaternion a = axis * Quaternion.AngleAxis(360f * i / lugCount + 15f, Z);
                Vector3 rad = a * Y;
                if (isSnare)
                {
                    // Double-ended chrome tube lug spanning the snare shell + top & bottom tension rods.
                    B.Box(centre + rad * (r + 0.2f), V(1.25f, 0.45f, depth * 0.58f), DrumsRubber, a);
                    B.Prism(centre + rad * (r + 0.85f) - n * (depth * 0.28f), centre + rad * (r + 0.85f) + n * (depth * 0.28f), 0.48f, 6, DrumsChromeHi);
                    for (int e = -1; e <= 1; e += 2)
                    {
                        B.Box(centre + rad * (r + 0.72f) + n * (e * depth * 0.24f), V(1.3f, 1.05f, 1.0f), DrumsBrassAccent, a);
                        B.Prism(centre + rad * (r + 0.95f) + n * (e * depth * 0.28f), centre + rad * (r + 0.95f) + n * (e * (half + 0.75f)), 0.22f, 6, DrumsChromeHi, false);
                        B.Box(centre + rad * (r + 1.05f) + n * (e * half), V(1.2f, 0.75f, 0.85f), DrumsChromeHi, a);
                    }
                }
                else
                {
                    // Individual top & bottom bullet lugs with gaskets & tension rods on toms.
                    for (int e = -1; e <= 1; e += 2)
                    {
                        float lz = e * (half - 3.3f);
                        B.Box(centre + rad * (r + 0.2f) + n * lz, V(1.6f, 0.45f, 3.0f), DrumsRubber, a);
                        B.Box(centre + rad * (r + 0.75f) + n * lz, V(1.25f, 0.95f, 2.5f), DrumsChromeHi, a);
                        B.Prism(centre + rad * (r + 0.95f) + n * (lz + e * 1.1f), centre + rad * (r + 0.95f) + n * (e * (half + 0.8f)), 0.24f, 6, DrumsChromeHi, false);
                        B.Box(centre + rad * (r + 1.05f) + n * (e * half), V(1.25f, 0.75f, 0.85f), DrumsChromeHi, a);
                    }
                }
            }

            if (isSnare)
            {
                // Snare throw-off strainer (lever + tension dial), opposite butt plate, and underside snare wires!
                Quaternion strQ = axis * Quaternion.AngleAxis(110f, Z);
                Vector3 strDir = strQ * Y;
                Vector3 strAt = centre + strDir * (r + 1.2f);
                // Main strainer body.
                B.Box(strAt, V(2.6f, 1.8f, 5.8f), DrumsChromeDark, strQ);
                B.Box(strAt + strDir * 0.6f, V(2.0f, 1.0f, 4.6f), DrumsChromeHi, strQ);
                // Tension dial knob on top of strainer.
                B.Prism(strAt + n * 2.8f + strDir * 0.4f, strAt + n * 4.4f + strDir * 0.4f, 0.9f, 8, DrumsChromeHi);
                // Throw-off lever arm angling out with black rubber grip handle.
                Vector3 leverBase = strAt + strDir * 1.0f - n * 0.6f;
                Vector3 leverTip = leverBase + strDir * 2.8f + n * 4.8f;
                B.Prism(leverBase, leverTip, 0.42f, 6, DrumsChromeHi);
                B.Prism(leverTip - (leverTip - leverBase).normalized * 1.4f, leverTip + (leverTip - leverBase).normalized * 0.6f, 0.75f, 6, DrumsRubber);

                // Opposite butt plate.
                Quaternion buttQ = axis * Quaternion.AngleAxis(290f, Z);
                Vector3 buttDir = buttQ * Y;
                B.Box(centre + buttDir * (r + 0.95f), V(3.0f, 1.3f, 3.6f), DrumsChromeHi, buttQ);

                // Snare wires (7 shiny strands + end plates + dark mylar straps) across the resonant underside!
                Vector3 wireCenter = centre - n * (half + 0.18f);
                Vector3 wireSpan = strDir;
                Vector3 wireSide = Vector3.Cross(n, wireSpan).normalized;
                for (int w = -3; w <= 3; w++)
                    B.Box(wireCenter + wireSide * (w * 0.62f), V(0.24f, r * 1.56f, 0.16f), DrumsChromeHi, strQ);
                // Brass wire end clips & dark mounting straps.
                for (int e = -1; e <= 1; e += 2)
                {
                    B.Box(wireCenter + wireSpan * (e * r * 0.78f), V(4.6f, 1.1f, 0.28f), DrumsBrassAccent, strQ);
                    B.Box(wireCenter + wireSpan * (e * r * 0.91f), V(3.2f, r * 0.24f, 0.2f), DrumsRubber, strQ);
                }
            }
        }

        // ================================================================ SNARE STAND
        void DrumsSnareStand(Vector3 snare, float rugTopY, Quaternion qH)
        {
            Vector3 hub = snare - Y * 9.5f;
            // 3-arm basket cradle gripping the bottom hoop of the snare with black rubber claw tips.
            B.Prism(hub - Y * 2.0f, hub + Y * 1.8f, 2.2f, 10, DrumsChromeDark);
            B.Prism(hub - Y * 4.2f, hub - Y * 2.0f, 2.6f, 10, DrumsRubber); // basket adjustment wheel
            for (int k = 0; k < 3; k++)
            {
                float ang = k * 120f + 20f;
                Vector3 dir = qH * (Quaternion.AngleAxis(ang, Y) * X);
                Vector3 clawBase = snare + dir * 15.8f - Y * 4.6f;
                Vector3 clawTip = snare + dir * 16.0f - Y * 2.2f;
                B.Prism(hub + Y * 0.6f, clawBase, 0.72f, 6, DrumsChromeHi, false);
                B.Prism(clawBase, clawTip, 0.78f, 6, DrumsRubber);
            }
            // Two-tier chrome vertical column with black memory lock & wing-screw collar.
            float midY = Mathf.Lerp(rugTopY + 9f, hub.y - 4f, 0.5f);
            Vector3 baseP = V(snare.x, rugTopY, snare.z);
            B.Prism(V(snare.x, midY, snare.z), hub - Y * 4.0f, 0.95f, 8, DrumsChromeHi, false);
            B.Prism(baseP + Y * 2.5f, V(snare.x, midY, snare.z), 1.35f, 8, DrumsChromeMid, false);
            DrumsStandCollar(V(snare.x, midY, snare.z), 1.85f, qH);
            DrumsDoubleTripod(baseP, rugTopY, 13.5f, 12.5f, qH, 15f);
        }

        // ================================================================ BOOM CYMBAL STANDS
        Vector3 DrumsBoomStand(Vector3 cymbalAt, Vector3 cymbalN, Vector3 baseAt, float rugTopY, float postHeight, float tailLen, Quaternion qH)
        {
            // Base double-braced tripod on the riser rug.
            DrumsDoubleTripod(baseAt, rugTopY, 15.5f, 15f, qH, 30f);

            // 3 telescoping vertical chrome tiers with black memory locks & chrome wing bolts.
            float y0 = rugTopY + 2.5f;
            float y1 = rugTopY + postHeight * 0.42f;
            float y2 = rugTopY + postHeight * 0.76f;
            float y3 = rugTopY + postHeight;
            Vector3 p0 = V(baseAt.x, y0, baseAt.z);
            Vector3 p1 = V(baseAt.x, y1, baseAt.z);
            Vector3 p2 = V(baseAt.x, y2, baseAt.z);
            Vector3 clampAt = V(baseAt.x, y3, baseAt.z);

            B.Prism(p0, p1, 1.45f, 8, DrumsChromeDark, false);
            B.Prism(p1, p2, 1.15f, 8, DrumsChromeMid, false);
            B.Prism(p2, clampAt, 0.88f, 8, DrumsChromeHi, false);
            DrumsStandCollar(p1, 2.0f, qH);
            DrumsStandCollar(p2, 1.65f, qH);

            // Boom clamp & geared tilter head at top of vertical post.
            Vector3 tilterAt = cymbalAt - cymbalN * 2.2f;
            Vector3 boomDir = (tilterAt - clampAt).normalized;
            Quaternion boomQ = Quaternion.LookRotation(boomDir, Y);
            B.Box(clampAt, V(2.8f, 3.6f, 3.2f), DrumsRubber, boomQ);
            B.Box(clampAt + boomQ * X * 1.8f, V(1.6f, 2.6f, 0.7f), DrumsChromeHi, boomQ);

            // Boom arm extending from rear counterweight through the clamp to the cymbal tilter.
            Vector3 tailEnd = clampAt - boomDir * tailLen;
            B.Prism(tailEnd, tilterAt, 0.68f, 8, DrumsChromeHi);
            // Heavy knurled chrome counterweight on the rear end of the boom arm!
            B.Prism(tailEnd, tailEnd + boomDir * 4.4f, 1.7f, 10, DrumsChromeDark);
            B.Prism(tailEnd + boomDir * 0.9f, tailEnd + boomDir * 3.5f, 1.82f, 10, DrumsChromeMid);
            B.Prism(tailEnd - boomDir * 0.6f, tailEnd + boomDir * 0.2f, 1.55f, 10, DrumsRubber);

            // Geared cymbal tilter + sleeve + lower red felt seat tucked neatly under the cymbal bell.
            B.Box(tilterAt, V(2.2f, 2.2f, 2.6f), DrumsChromeDark, boomQ);
            B.Prism(tilterAt, cymbalAt - cymbalN * 0.45f, 0.55f, 8, DrumsChromeHi, false);
            B.Prism(cymbalAt - cymbalN * 1.4f, cymbalAt - cymbalN * 0.4f, 1.75f, 10, DrumsRubber);
            B.Prism(cymbalAt - cymbalN * 0.4f, cymbalAt + cymbalN * 0.05f, 2.05f, 10, DrumsFeltRed);

            return p2;
        }

        void DrumsMiniBoom(Vector3 attachAt, Vector3 cymbalAt, Vector3 cymbalN)
        {
            Vector3 tilterAt = cymbalAt - cymbalN * 1.6f;
            Vector3 dir = (tilterAt - attachAt).normalized;
            Quaternion bq = Quaternion.LookRotation(dir, Y);
            // Multi-clamp gripping the main stand post.
            B.Box(attachAt, V(3.0f, 2.8f, 3.2f), DrumsRubber, bq);
            B.Box(attachAt + bq * X * 1.7f, V(1.4f, 1.8f, 0.65f), DrumsChromeHi, bq);
            // Short chrome boom arm with rubber end cap and cymbal tilter.
            B.Prism(attachAt - dir * 3.5f, tilterAt, 0.55f, 8, DrumsChromeHi);
            B.Prism(attachAt - dir * 4.3f, attachAt - dir * 3.3f, 0.95f, 8, DrumsRubber);
            B.Box(tilterAt, V(1.6f, 1.6f, 2.0f), DrumsChromeDark, bq);
            B.Prism(tilterAt, cymbalAt - cymbalN * 0.3f, 0.45f, 8, DrumsChromeHi, false);
            B.Prism(cymbalAt - cymbalN * 0.95f, cymbalAt - cymbalN * 0.25f, 1.25f, 8, DrumsRubber);
        }

        void DrumsStandCollar(Vector3 at, float r, Quaternion qH)
        {
            B.Prism(at - Y * 1.15f, at + Y * 1.15f, r, 10, DrumsRubber);
            B.Prism(at + Y * 0.65f, at + Y * 1.4f, r * 0.88f, 10, DrumsChromeHi);
            B.Box(at + qH * X * (r + 0.9f), V(1.8f, 1.2f, 0.55f), DrumsChromeHi, qH);
        }

        void DrumsDoubleTripod(Vector3 baseAt, float floorY, float spread, float collarH, Quaternion qH, float yawOffset)
        {
            Vector3 topCollar = V(baseAt.x, floorY + collarH, baseAt.z);
            Vector3 lowCollar = V(baseAt.x, floorY + 3.2f, baseAt.z);
            B.Prism(topCollar - Y * 1.3f, topCollar + Y * 1.3f, 2.1f, 10, DrumsRubber);
            B.Prism(lowCollar - Y * 1.1f, lowCollar + Y * 1.1f, 1.95f, 10, DrumsChromeDark);
            for (int k = 0; k < 3; k++)
            {
                Vector3 dir = qH * (Quaternion.AngleAxis(k * 120f + yawOffset, Y) * X);
                Vector3 side = Vector3.Cross(Y, dir);
                Vector3 foot = V(baseAt.x + dir.x * spread, floorY, baseAt.z + dir.z * spread);
                Vector3 knee = Vector3.Lerp(topCollar, foot + Y * 1.4f, 0.58f);
                // Double-braced twin upper struts!
                B.Prism(topCollar + side * 0.65f, foot + Y * 1.4f + side * 0.55f, 0.48f, 6, DrumsChromeHi, false);
                B.Prism(topCollar - side * 0.65f, foot + Y * 1.4f - side * 0.55f, 0.48f, 6, DrumsChromeHi, false);
                // Lower horizontal brace strut from lower sliding collar to leg midpoint.
                B.Prism(lowCollar, knee, 0.52f, 6, DrumsChromeMid, false);
                // Chunky sculpted rubber tripod foot sitting flush on floorY.
                Quaternion fq = Quaternion.LookRotation(dir, Y);
                B.Box(foot + Y * 0.95f + dir * 0.4f, V(2.4f, 1.9f, 3.6f), DrumsRubber, fq);
            }
        }

        // ================================================================ KICK PEDAL & DRUM THRONE
        void DrumsKickPedal(Vector3 c, Quaternion q, Vector3 fwdH, Vector3 rightH, Quaternion qH, float rugTopY)
        {
            // Positioned right behind the bottom of the kick drum's rear batter hoop (completely below the flight corridor).
            Vector3 pedalOrigin = V(c.x, rugTopY, c.z) + fwdH * 19.5f;

            // Heavy steel baseplate + rubber grip pad.
            B.Box(pedalOrigin + fwdH * 7.5f + Y * 0.35f, V(8.6f, 0.7f, 15.8f), DrumsRubber, qH);
            B.Box(pedalOrigin + fwdH * 7.5f + Y * 0.72f, V(7.6f, 0.25f, 14.8f), DrumsChromeDark, qH);

            // Hoop clamp gripping the rear wooden hoop + side wing-screw.
            B.Box(pedalOrigin - fwdH * 0.4f + Y * 1.4f, V(4.2f, 1.8f, 3.4f), DrumsChromeMid, qH);
            B.Box(pedalOrigin + rightH * 3.0f + fwdH * 1.0f + Y * 2.2f, V(2.0f, 0.6f, 0.9f), DrumsChromeHi, qH);

            // Twin vertical drive posts + top crossbar axle.
            Vector3 postL = pedalOrigin + fwdH * 2.4f - rightH * 3.3f;
            Vector3 postR = pedalOrigin + fwdH * 2.4f + rightH * 3.3f;
            B.Prism(postL + Y * 0.6f, postL + Y * 8.4f, 0.72f, 8, DrumsChromeMid);
            B.Prism(postR + Y * 0.6f, postR + Y * 8.4f, 0.72f, 8, DrumsChromeMid);
            Vector3 axleC = pedalOrigin + fwdH * 2.4f + Y * 7.9f;
            B.Prism(postL + Y * 7.9f - rightH * 0.9f, postR + Y * 7.9f + rightH * 1.2f, 0.55f, 8, DrumsChromeHi);

            // Spring tension tower on right post (coiled rings + adjustment nut).
            Vector3 sprBot = postR + rightH * 1.35f + Y * 1.6f;
            Vector3 sprTop = postR + rightH * 1.35f + Y * 7.4f;
            B.Prism(sprBot, sprTop, 0.42f, 6, DrumsChromeDark, false);
            for (int k = 0; k < 5; k++)
                B.Prism(Vector3.Lerp(sprBot, sprTop, 0.18f + k * 0.14f), Vector3.Lerp(sprBot, sprTop, 0.25f + k * 0.14f), 0.92f, 8, DrumsChromeHi);

            // Drive cam wheel + double chain down to the angled footboard.
            B.Prism(axleC - rightH * 1.1f, axleC + rightH * 1.1f, 1.55f, 10, DrumsRubber);
            Vector3 heelAt = pedalOrigin + fwdH * 13.8f + Y * 1.1f;
            Vector3 toeAt = pedalOrigin + fwdH * 3.4f + Y * 4.8f;
            // Heel plate + crimson hinge accent.
            B.Box(heelAt + fwdH * 0.4f, V(5.4f, 1.2f, 3.6f), DrumsChromeDark, qH);
            B.Box(heelAt - fwdH * 1.2f + Y * 0.4f, V(5.6f, 0.7f, 0.9f), DrumsWrapMain, qH);
            // Angled sculpted aluminum footboard with rubber grip ribs.
            Vector3 boardMid = (heelAt + toeAt) * 0.5f;
            Quaternion boardQ = Quaternion.LookRotation((toeAt - heelAt).normalized, Y);
            float boardLen = (toeAt - heelAt).magnitude;
            B.Box(boardMid, V(4.8f, 0.7f, boardLen), DrumsChromeMid, boardQ);
            for (int t = -2; t <= 2; t++)
                B.Box(boardMid + (toeAt - heelAt).normalized * (t * 1.8f) + boardQ * Y * 0.4f, V(3.8f, 0.22f, 0.65f), DrumsRubber, boardQ);
            // Twin chrome chain links from cam to footboard tip.
            for (int s = -1; s <= 1; s += 2)
                B.Prism(axleC + rightH * (s * 0.55f) + fwdH * 1.1f, toeAt + rightH * (s * 0.55f), 0.22f, 6, DrumsChromeHi, false);

            // Beater hub + chrome beater shaft + classic two-tone felt beater head positioned below the kick port.
            Vector3 felt = c + q * Z * 19.3f - q * Y * 20.6f;
            B.Prism(axleC - rightH * 0.7f, axleC + rightH * 0.7f, 1.2f, 8, DrumsChromeHi);
            B.Prism(axleC, felt, 0.45f, 8, DrumsChromeHi);
            // Two-tone felt beater (cream felt drum + black backing cap).
            B.Prism(felt - q * Z * 1.5f, felt + q * Z * 0.85f, 1.95f, 12, Ivory);
            B.Prism(felt + q * Z * 0.85f, felt + q * Z * 1.6f, 1.85f, 12, DrumsRubber);
        }

        void DrumsThrone(Vector3 baseAt, float rugTopY, Quaternion qH)
        {
            float seatY = rugTopY + 13.8f;
            Vector3 seatC = V(baseAt.x, seatY, baseAt.z);

            // Heavy double-braced throne tripod on the rug.
            DrumsDoubleTripod(baseAt, rugTopY, 11.5f, 7.5f, qH, 0f);
            // Threaded chrome height spindle + chunky black lock collar + under-seat bracket.
            B.Prism(V(baseAt.x, rugTopY + 2.5f, baseAt.z), seatC - Y * 1.8f, 1.35f, 10, DrumsChromeMid, false);
            DrumsStandCollar(V(baseAt.x, rugTopY + 9.2f, baseAt.z), 2.15f, qH);
            B.Prism(seatC - Y * 2.8f, seatC - Y * 1.4f, 4.2f, 12, DrumsChromeDark);

            // Thick plush round leather cushion with crimson top & bottom piping and domed stitched crown.
            B.Prism(seatC - Y * 1.6f, seatC + Y * 1.6f, 10.6f, 20, DrumsThroneLeather);
            B.Prism(seatC + Y * 1.25f, seatC + Y * 1.65f, 10.82f, 20, DrumsThronePiping, false);
            B.Prism(seatC - Y * 1.65f, seatC - Y * 1.25f, 10.82f, 20, DrumsThronePiping, false);
            B.Prism(seatC + Y * 1.6f, seatC + Y * 2.25f, 10.2f, 20, DrumsThroneTop, true, 8.6f);
        }

        // ================================================================ CONCERT DRUM RISER & WOVEN RUG
        void DrumsRiser(Vector3 c, Vector3 fwdH, Vector3 rightH, Quaternion qH, float riserY)
        {
            // Covers kick, snare, floor tom, all boom stand tripods, kick pedal, and drum throne cleanly.
            const float W = 192f, D = 118f, Thick = 3.6f;
            Vector3 deckCenter = V(c.x, riserY - Thick * 0.5f, c.z) + rightH * 5f + fwdH * 12f;

            // Stage deck top slab + dark recessed skirt.
            B.Box(deckCenter, V(W, Thick, D), DrumsStageDeck, qH);
            B.Box(deckCenter - Y * 2.5f, V(W - 3.5f, 2.2f, D - 3.5f), DrumsStageSkirt, qH);

            // Extruded brushed aluminum stage-edge rails + warm gold stage-edge trim line + corner bumpers.
            float hw = W * 0.5f, hd = D * 0.5f;
            for (int s = -1; s <= 1; s += 2)
            {
                // Front & rear rails.
                B.Box(deckCenter + fwdH * (s * (hd + 0.4f)), V(W + 1.6f, Thick + 0.45f, 1.2f), DrumsStageTrim, qH);
                B.Box(deckCenter + fwdH * (s * (hd + 1.05f)) + Y * 0.85f, V(W + 1.8f, 0.7f, 0.35f), DrumsStageGold, qH);
                // Left & right rails.
                B.Box(deckCenter + rightH * (s * (hw + 0.4f)), V(1.2f, Thick + 0.45f, D + 1.6f), DrumsStageTrim, qH);
                B.Box(deckCenter + rightH * (s * (hw + 1.05f)) + Y * 0.85f, V(0.35f, 0.7f, D + 1.8f), DrumsStageGold, qH);
            }
            // Heavy black corner bumper caps at all 4 corners.
            for (int sx = -1; sx <= 1; sx += 2)
            for (int sz = -1; sz <= 1; sz += 2)
                B.Box(deckCenter + rightH * (sx * (hw + 0.3f)) + fwdH * (sz * (hd + 0.3f)), V(4.8f, Thick + 0.9f, 4.8f), DrumsRubber, qH);

            // 6 bright aluminum festival stage-truss support columns extending from underside of riser down into the sea.
            float legTopY = riserY - Thick - 1.0f;
            float[] xs = { -hw + 16f, 0f, hw - 16f };
            float[] zs = { -hd + 16f, hd - 16f };
            foreach (float lx in xs)
            foreach (float lz in zs)
            {
                Vector3 colTop = V(deckCenter.x, legTopY, deckCenter.z) + rightH * lx + fwdH * lz;
                DrumsTrussColumn(colTop, Sea, 4.4f, qH);
            }
            // Two tiers of bright perimeter under-stage girder beams + diagonal cross-braces so the stage scaffolding pops from afar.
            float[] beamYs = { Mathf.Lerp(Sea + 2.5f, legTopY - 1.5f, 0.35f), Mathf.Lerp(Sea + 2.5f, legTopY - 1.5f, 0.78f) };
            foreach (float beamY in beamYs)
            {
                for (int sz = -1; sz <= 1; sz += 2)
                {
                    Vector3 a = V(deckCenter.x, beamY, deckCenter.z) + rightH * (-hw + 16f) + fwdH * (sz * (hd - 16f));
                    Vector3 b = V(deckCenter.x, beamY, deckCenter.z) + rightH * (hw - 16f) + fwdH * (sz * (hd - 16f));
                    Beam(a, b, 1.55f, DrumsTrussBright);
                }
                for (int sx = -1; sx <= 1; sx += 2)
                {
                    Vector3 a = V(deckCenter.x, beamY, deckCenter.z) + rightH * (sx * (hw - 16f)) + fwdH * (-hd + 16f);
                    Vector3 b = V(deckCenter.x, beamY, deckCenter.z) + rightH * (sx * (hw - 16f)) + fwdH * (hd - 16f);
                    Beam(a, b, 1.55f, DrumsTrussBright);
                }
            }

            // Woven Concert Drum Rug resting cleanly on top of the riser (non-intersecting stacked trim -> zero z-fighting).
            float rugW = 160f, rugD = 92f;
            float rugTop = riserY + 0.46f;
            Vector3 rugC = V(deckCenter.x, riserY + 0.23f, deckCenter.z) - fwdH * 2f;
            // Base navy rug body (top at riserY + 0.46f).
            B.Box(rugC, V(rugW, 0.46f, rugD), DrumsRugBase, qH);
            // Rich burgundy perimeter border bars sitting strictly ON TOP of RugBase (+0.08 m center, height 0.16 m).
            float rw = rugW * 0.5f, rd = rugD * 0.5f, bw = 8.5f;
            Vector3 borderBase = V(rugC.x, rugTop + 0.08f, rugC.z);
            Vector3 goldBase = V(rugC.x, rugTop + 0.10f, rugC.z);
            for (int s = -1; s <= 1; s += 2)
            {
                B.Box(borderBase + fwdH * (s * (rd - bw * 0.5f)), V(rugW, 0.16f, bw), DrumsRugBorder, qH);
                B.Box(borderBase + rightH * (s * (rw - bw * 0.5f)), V(bw, 0.16f, rugD - bw * 2f), DrumsRugBorder, qH);
                // Warm ochre-gold geometric inner frame lines (strictly non-overlapping at corners).
                B.Box(goldBase + fwdH * (s * (rd - bw - 3.2f)), V(rugW - bw * 2f - 4.4f, 0.18f, 2.2f), DrumsRugGold, qH);
                B.Box(goldBase + rightH * (s * (rw - bw - 3.2f)), V(2.2f, 0.18f, rugD - bw * 2f - 8.6f), DrumsRugGold, qH);
            }
            // Center medallion frame lines on the rug (non-overlapping at corners).
            for (int s = -1; s <= 1; s += 2)
            {
                B.Box(goldBase + fwdH * (s * 20f), V(52f, 0.18f, 2.0f), DrumsRugGold, qH);
                B.Box(goldBase + rightH * (s * 25f), V(2.0f, 0.18f, 38f), DrumsRugGold, qH);
            }
            // Cream woven fringe tassels along the left and right ends of the rug.
            for (int s = -1; s <= 1; s += 2)
            for (int t = -8; t <= 8; t++)
                B.Box(V(rugC.x, riserY + 0.14f, rugC.z) + rightH * (s * (rw + 2.2f)) + fwdH * (t * 5.2f), V(4.2f, 0.24f, 2.4f), DrumsRugFringe, qH);
        }

        void DrumsTrussColumn(Vector3 topC, float bottomY, float halfW, Quaternion qH)
        {
            Vector3 rx = qH * X * halfW, rz = qH * Z * halfW;
            Vector3[] offs = { rx + rz, rx - rz, -rx - rz, -rx + rz };
            float h = topC.y - bottomY;
            if (h <= 1f) return;
            for (int i = 0; i < 4; i++)
            {
                Vector3 a = topC + offs[i];
                Vector3 b = V(a.x, bottomY, a.z);
                B.Prism(a, b, 1.05f, 6, DrumsTrussBright, false);
                // Diagonal X-brace on each truss face.
                Vector3 nextA = topC + offs[(i + 1) % 4];
                Vector3 nextB = V(nextA.x, bottomY, nextA.z);
                B.Prism(a, nextB, 0.58f, 6, DrumsTrussSteel, false);
            }
            // Footplate collar near sea level.
            B.Box(V(topC.x, bottomY + 1.1f, topC.z), V(halfW * 2.7f, 1.8f, halfW * 2.7f), DrumsRubber, qH);
        }

        // ================================================================ HI-HAT STAND, FOOTBOARD, MINI-PLINTH & CLUTCH
        void DrumsHiHatStand(Vector3 at, Vector3 fwd, Vector3 right, Quaternion hatQ, float side, float floorY)
        {
            // Compact stage mini-plinth under the hi-hat matching the main drum riser, bringing the tripod & footboard into view.
            const float PlinthW = 36f, PlinthThick = 2.8f;
            Vector3 plinthC = V(at.x, floorY - PlinthThick * 0.5f, at.z);
            B.Box(plinthC, V(PlinthW, PlinthThick, PlinthW), DrumsStageDeck, hatQ);
            float ph = PlinthW * 0.5f;
            for (int s = -1; s <= 1; s += 2)
            {
                B.Box(plinthC + fwd * (s * (ph + 0.35f)), V(PlinthW + 1.4f, PlinthThick + 0.35f, 1.0f), DrumsStageTrim, hatQ);
                B.Box(plinthC + fwd * (s * (ph + 0.88f)) + Y * 0.65f, V(PlinthW + 1.6f, 0.55f, 0.3f), DrumsStageGold, hatQ);
                B.Box(plinthC + right * (s * (ph + 0.35f)), V(1.0f, PlinthThick + 0.35f, PlinthW + 1.4f), DrumsStageTrim, hatQ);
                B.Box(plinthC + right * (s * (ph + 0.88f)) + Y * 0.65f, V(0.3f, 0.55f, PlinthW + 1.6f), DrumsStageGold, hatQ);
            }
            // Matching black corner bumper caps on hi-hat plinth.
            for (int sx = -1; sx <= 1; sx += 2)
            for (int sz = -1; sz <= 1; sz += 2)
                B.Box(plinthC + right * (sx * (ph + 0.25f)) + fwd * (sz * (ph + 0.25f)), V(3.0f, PlinthThick + 0.7f, 3.0f), DrumsRubber, hatQ);

            // Mini rug square on plinth with non-overlapping burgundy border & gold inner trim.
            float rugY = floorY + 0.38f;
            B.Box(V(at.x, floorY + 0.19f, at.z), V(26f, 0.38f, 26f), DrumsRugBase, hatQ);
            for (int s = -1; s <= 1; s += 2)
            {
                B.Box(V(at.x, rugY + 0.07f, at.z) + fwd * (s * 11.5f), V(26f, 0.14f, 3.0f), DrumsRugBorder, hatQ);
                B.Box(V(at.x, rugY + 0.07f, at.z) + right * (s * 11.5f), V(3.0f, 0.14f, 20f), DrumsRugBorder, hatQ);
                B.Box(V(at.x, rugY + 0.08f, at.z) + fwd * (s * 8.8f), V(18.6f, 0.15f, 1.0f), DrumsRugGold, hatQ);
                B.Box(V(at.x, rugY + 0.08f, at.z) + right * (s * 8.8f), V(1.0f, 0.15f, 16.6f), DrumsRugGold, hatQ);
            }
            // 4 bright aluminum truss support legs + diagonal cross-braces down into the sea.
            Vector3[] topLeg = new Vector3[4];
            Vector3[] botLeg = new Vector3[4];
            int idx = 0;
            int[] sxArr = { -1, 1, 1, -1 }, szArr = { -1, -1, 1, 1 };
            for (int i = 0; i < 4; i++)
            {
                topLeg[idx] = V(at.x, floorY - PlinthThick, at.z) + right * (sxArr[i] * 13f) + fwd * (szArr[i] * 13f);
                botLeg[idx] = V(at.x, Sea, at.z) + right * (sxArr[i] * 15f) + fwd * (szArr[i] * 15f);
                B.Prism(topLeg[idx], botLeg[idx], 1.15f, 6, DrumsTrussBright, false);
                idx++;
            }
            // Horizontal & diagonal X-bracing between the 4 plinth legs.
            float braceY = Mathf.Lerp(Sea + 2f, floorY - PlinthThick - 2f, 0.5f);
            for (int i = 0; i < 4; i++)
            {
                int j = (i + 1) % 4;
                Vector3 mA = Vector3.Lerp(botLeg[i], topLeg[i], 0.5f); mA.y = braceY;
                Vector3 mB = Vector3.Lerp(botLeg[j], topLeg[j], 0.5f); mB.y = braceY;
                Beam(mA, mB, 1.0f, DrumsTrussBright);
                B.Prism(topLeg[i], botLeg[j], 0.52f, 6, DrumsTrussSteel, false);
            }

            // Hi-hat stand double-braced tripod + footboard pedal (angled away from flight corridor, clearly visible on approach).
            Vector3 standBase = V(at.x, rugY, at.z);
            DrumsDoubleTripod(standBase, rugY, 12.0f, 11.5f, hatQ, 45f);

            // Footboard pedal extending outward away from the track (+right * side) and slightly toward approach (-fwd).
            Vector3 pedDir = (right * (side * 0.85f) - fwd * 0.52f).normalized;
            Quaternion pedQ = Quaternion.LookRotation(pedDir, Y);
            Vector3 heel = standBase + pedDir * 12.2f + Y * 0.9f;
            Vector3 toe = standBase + pedDir * 2.2f + Y * 4.6f;
            B.Box(standBase + pedDir * 6.5f + Y * 0.35f, V(4.8f, 0.65f, 13.5f), DrumsRubber, pedQ);
            B.Box(heel, V(4.4f, 1.1f, 3.0f), DrumsChromeDark, pedQ);
            B.Box(heel - pedDir * 1.1f + Y * 0.35f, V(4.6f, 0.6f, 0.7f), DrumsWrapMain, pedQ);
            Vector3 pMid = (heel + toe) * 0.5f;
            Quaternion pBoardQ = Quaternion.LookRotation((toe - heel).normalized, Y);
            B.Box(pMid, V(4.0f, 0.6f, (toe - heel).magnitude), DrumsChromeMid, pBoardQ);
            for (int t = -2; t <= 2; t++)
                B.Box(pMid + (toe - heel).normalized * (t * 1.7f) + pBoardQ * Y * 0.35f, V(3.2f, 0.2f, 0.55f), DrumsRubber, pBoardQ);
            // Linkage chain from footboard toe into the bottom pull-rod yoke.
            B.Prism(toe, standBase + pedDir * 1.4f + Y * 7.6f, 0.28f, 6, DrumsChromeHi, false);

            // Spring tension housing + 2-tier chrome column + memory lock (stops strictly below bottom hi-hat bell crown at -9.25).
            float cupBottomY = at.y - 11.4f;
            float midY = Mathf.Lerp(rugY + 11f, cupBottomY, 0.52f);
            B.Prism(standBase + Y * 3.0f, standBase + Y * 8.6f, 2.05f, 10, DrumsRubber);
            B.Prism(standBase + Y * 4.4f, standBase + Y * 7.2f, 2.2f, 10, DrumsChromeDark);
            B.Prism(standBase + Y * 8.6f, V(at.x, midY, at.z), 1.38f, 10, DrumsChromeMid, false);
            B.Prism(V(at.x, midY, at.z), V(at.x, cupBottomY, at.z), 1.02f, 10, DrumsChromeHi, false);
            DrumsStandCollar(V(at.x, midY, at.z), 1.9f, hatQ);

            // Bottom cymbal seat cup, angled tilter screw & red felt seated flush below the bell crown (y <= at.y - 9.26).
            B.Prism(V(at.x, cupBottomY, at.z), V(at.x, at.y - 9.85f, at.z), 2.4f, 12, DrumsRubber, true, 2.7f);
            B.Prism(V(at.x, at.y - 9.85f, at.z), V(at.x, at.y - 9.26f, at.z), 2.3f, 12, DrumsFeltRed);
            B.Box(V(at.x, at.y - 10.6f, at.z) + right * (side * 2.5f), V(2.0f, 0.6f, 0.8f), DrumsBrassAccent, hatQ);

            // Bottom hi-hat cymbal (bell down, outer edge up to hatAt.y - 7.2 -> gap clear!).
            DrumsCymbal(at - Y * 8f, Vector3.down, 16f, false);
        }

        void DrumsHiHatClutch()
        {
            // Seated flush above the top hi-hat bell crown (h0 = +1.25) so nothing ever pokes into the gold ring gap underneath.
            B.Prism(Y * 1.26f, Y * 1.95f, 2.05f, 12, DrumsFeltRed);
            B.Prism(Y * 1.95f, Y * 2.70f, 2.25f, 12, DrumsChromeHi);
            B.Prism(Y * 2.70f, Y * 4.75f, 1.72f, 12, DrumsRubber);
            B.Prism(Y * 3.30f, Y * 4.15f, 1.95f, 12, DrumsChromeMid);
            B.Prism(Y * 4.75f, Y * 5.55f, 2.05f, 12, DrumsChromeHi);
            // Dual-orientation chrome clutch wing-screw T-handle so it reads clearly from every approach angle.
            B.Prism(Y * 3.75f + X * 1.5f, Y * 3.75f + X * 4.0f, 0.44f, 6, DrumsChromeHi);
            B.Box(Y * 3.75f + X * 4.1f, V(0.75f, 2.8f, 1.25f), DrumsChromeHi, Quaternion.identity);
            B.Prism(Y * 3.75f - Z * 1.5f, Y * 3.75f - Z * 3.4f, 0.38f, 6, DrumsChromeMid);
            B.Box(Y * 3.75f - Z * 3.5f, V(1.1f, 2.2f, 0.65f), DrumsChromeHi, Quaternion.identity);
            // Upper chrome pull rod + finial cap.
            B.Prism(Y * 5.3f, Y * 14.5f, 0.68f, 8, DrumsChromeHi);
            B.Prism(Y * 14.3f, Y * 15.1f, 0.95f, 8, DrumsChromeDark);
        }

        // ================================================================ CONCENTRIC-LATHED BRONZE CYMBAL
        void DrumsCymbal(Vector3 at, Vector3 normal, float r, bool addTopHardware)
        {
            Quaternion f = Quaternion.LookRotation(normal, Mathf.Abs(Vector3.Dot(normal, Z)) > .9f ? Y : Z);
            int seg = r >= 20f ? 28 : 24;

            // 8 seamless concentric bands with subtle metallic B20 bronze lathe tones (uniform segment count -> watertight).
            float h0 = 0.078f * r, h1 = 0.070f * r, h2 = 0.025f * r, h3 = 0.004f * r;
            float h4 = -0.006f * r, h5 = -0.024f * r, h6 = -0.032f * r, h7 = -0.044f * r, h8 = -0.050f * r;
            B.Cone(at + normal * h0, f, 0f, r * 0.085f, h1 - h0, DrumsCymBellTop, seg);
            B.Cone(at + normal * h1, f, r * 0.085f, r * 0.19f, h2 - h1, DrumsCymBell, seg);
            B.Cone(at + normal * h2, f, r * 0.19f, r * 0.40f, h3 - h2, DrumsCymWarm, seg);
            B.Cone(at + normal * h3, f, r * 0.40f, r * 0.48f, h4 - h3, DrumsCymGroove1, seg);
            B.Cone(at + normal * h4, f, r * 0.48f, r * 0.68f, h5 - h4, DrumsCymMid, seg);
            B.Cone(at + normal * h5, f, r * 0.68f, r * 0.75f, h6 - h5, DrumsCymGroove2, seg);
            B.Cone(at + normal * h6, f, r * 0.75f, r * 0.91f, h7 - h6, DrumsCymOuter, seg);
            B.Cone(at + normal * h7, f, r * 0.91f, r, h8 - h7, DrumsCymEdge, seg);

            if (addTopHardware)
            {
                // Red cymbal felt, chrome washer, threaded post tip & sculpted chrome wing nut flush above the bell crown.
                float s = Mathf.Clamp(r * 0.065f, 0.9f, 2.2f);
                Vector3 top = at + normal * h0;
                B.Prism(top + normal * 0.02f, top + normal * (s * 0.58f), s * 1.05f, 10, DrumsFeltRed);
                B.Prism(top + normal * (s * 0.55f), top + normal * (s * 0.78f), s * 0.92f, 10, DrumsChromeHi);
                B.Prism(top + normal * (s * 0.78f), top + normal * (s * 1.85f), s * 0.42f, 8, DrumsChromeMid);
                // Sculpted wing nut paddles.
                Vector3 wingC = top + normal * (s * 1.45f);
                B.Box(wingC + f * X * (s * 0.85f), V(s * 1.4f, s * 0.45f, s * 1.05f), DrumsChromeHi, f * Quaternion.Euler(0f, 18f, 0f));
                B.Box(wingC - f * X * (s * 0.85f), V(s * 1.4f, s * 0.45f, s * 1.05f), DrumsChromeHi, f * Quaternion.Euler(0f, -18f, 0f));
            }
        }
    }
}
#endif
