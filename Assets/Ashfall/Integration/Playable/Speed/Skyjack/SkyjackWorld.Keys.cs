#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed partial class SkyjackWorld
    {
        // ---------------------------------------------------------------- stage keyboard / analog synth glissando
        internal const float KeyLength = 6; internal const int WhiteKeys = 36;
        internal float KeysFrom;

        static readonly Vector3 KeysSun = new Vector3(.35f, .85f, -.4f).normalized;

        // Stage synth palette (prefixed with Keys to avoid clashes across partial class files).
        const int KeysCaseDark = 0x1a1d24, KeysCasePanel = 0x252a34, KeysCaseTrim = 0xc6ceda, KeysCaseRecess = 0x0e1015,
            KeysWoodMid = 0x6c3620, KeysWoodLight = 0x8a482c, KeysWoodDark = 0x452012,
            KeysFeltRed = 0xc01d34, KeysFeltShadow = 0x6e0e1c,
            KeysIvory = 0xfff6e6, KeysIvoryLip = 0xfffbf0, KeysIvoryFront = 0xe8dbc2,
            KeysEbonyCap = 0x272a36, KeysEbonySlope = 0x323646,
            KeysLedGreen = 0x1ef27c, KeysLedAmber = 0xffb018, KeysLedRed = 0xff2b45, KeysLedCyan = 0x18f5ff,
            KeysBtnCream = 0xf4ead4, KeysBtnCoral = 0xff5a2c, KeysBtnGold = 0xf5b826, KeysBtnTeal = 0x14b8c4, KeysBtnSlate = 0x3b4252,
            KeysBrassBolt = 0xf4cf64;

        // Slanted synth control panel plane behind the keys (+q*X from 18.2 to 40.4, rising y from +2.4 to +13.5).
        const float KeysPanelX0 = 18.2f, KeysPanelY0 = 2.4f, KeysPanelX1 = 40.4f, KeysPanelY1 = 13.5f;
        const float KeysPanelTiltDeg = 26.565f; // atan2(11.1, 22.2)

        static void KeysPanelPose(float s, float u, float heightAbove, out Vector3 pos, out Quaternion rot)
        {
            Quaternion q = T.Frame(s);
            // Tilt around local Z by +KeysPanelTiltDeg so local +Y tilts toward -X (facing the player over the keys!).
            rot = q * Quaternion.AngleAxis(KeysPanelTiltDeg, Z);
            float lx = Mathf.Lerp(KeysPanelX0, KeysPanelX1, u);
            float ly = Mathf.Lerp(KeysPanelY0, KeysPanelY1, u);
            pos = KeyTop(s) + q * V(lx, ly, 0) + rot * Y * heightAbove;
        }

        // Rotary synth knob: dark skirt, bright brushed-metal cap, contrasting pointer indicator at angleDeg.
        void KeysKnob(float s, float u, float radius, float height, float angleDeg, int capCol, int pointerCol)
        {
            KeysPanelPose(s, u, 0f, out Vector3 bPos, out Quaternion rot);
            Vector3 up = rot * Y;
            // Thin dark bezel washer.
            B.Prism(bPos, bPos + up * .18f, radius * 1.18f, 8, KeysCaseRecess, true);
            // Main knob barrel.
            B.Prism(bPos + up * .18f, bPos + up * (height * .82f), radius, 8, KeysCaseDark, true, radius * .88f);
            // Metallic top cap.
            B.Prism(bPos + up * (height * .82f), bPos + up * height, radius * .86f, 8, capCol, true, radius * .80f);
            // Contrasting pointer bar on top face.
            Quaternion pq = rot * Quaternion.AngleAxis(angleDeg, Y);
            B.Box(bPos + up * (height + .08f) + pq * Z * (radius * .34f), V(radius * .24f, .18f, radius * .62f), pointerCol, pq);
        }

        // Linear synth fader slider: recessed dark slot + flanking scale ticks + sculpted T-bar cap.
        void KeysSlider(float s, float uCenter, float halfSpanU, float val01, int capCol)
        {
            float spanWorld = halfSpanU * 2f * 24.8f;
            KeysPanelPose(s, uCenter, .06f, out Vector3 cPos, out Quaternion rot);
            // Recessed black track slot.
            B.Box(cPos, V(spanWorld, .14f, .65f), KeysCaseRecess, rot);
            // Subtle pale tick-mark rules beside the slot (pure geometric ticks, no numbers).
            B.Box(cPos + rot * Z * .75f, V(spanWorld * .94f, .06f, .16f), KeysCaseTrim, rot);
            B.Box(cPos - rot * Z * .75f, V(spanWorld * .94f, .06f, .16f), KeysCaseTrim, rot);
            // Fader T-bar cap positioned at val01 along the track.
            float uCap = Mathf.Lerp(uCenter - halfSpanU * .82f, uCenter + halfSpanU * .82f, val01);
            KeysPanelPose(s, uCap, .55f, out Vector3 capPos, out Quaternion capRot);
            B.Box(capPos, V(1.55f, .95f, 2.35f), KeysCaseDark, capRot);
            B.Box(capPos + capRot * Y * .52f, V(1.35f, .22f, 2.15f), capCol, capRot);
            B.Box(capPos + capRot * Y * .64f, V(.26f, .10f, 2.18f), KeysCaseRecess, capRot); // center index groove
        }

        // Tactile stage button with chamfered dark collar and coloured cap.
        void KeysButton(float s, float u, float sizeX, float sizeZ, int col, float height = .65f)
        {
            KeysPanelPose(s, u, height * .45f, out Vector3 p, out Quaternion rot);
            B.Box(p - rot * Y * (height * .22f), V(sizeX + .35f, height * .55f, sizeZ + .35f), KeysCaseRecess, rot);
            B.Box(p + rot * Y * (height * .15f), V(sizeX, height * .72f, sizeZ), col, rot);
        }

        // Small glowing coloured LED jewel in a dark bezel.
        void KeysLed(float s, float u, int col, float r = .38f)
        {
            KeysPanelPose(s, u, 0f, out Vector3 p, out Quaternion rot);
            Vector3 up = rot * Y;
            B.Prism(p, p + up * .16f, r * 1.38f, 6, KeysCaseRecess, true);
            B.Prism(p + up * .14f, p + up * .42f, r, 6, col, true, r * .72f);
        }

        // Sweeps a sleek 6-sided braided patch cable along a 3D curve (super light on vertices!).
        void KeysCable(Vector3[] pts, float radius, int col)
        {
            const int Sides = 6;
            Vector3[] prev = null;
            Vector3 prevUp = Y;
            for (int i = 0; i < pts.Length; i++)
            {
                Vector3 fwd = i == 0 ? (pts[1] - pts[0])
                    : i == pts.Length - 1 ? (pts[i] - pts[i - 1])
                    : (pts[i + 1] - pts[i - 1]);
                if (fwd.sqrMagnitude < 1e-6f) continue;
                fwd.Normalize();
                Vector3 up = prevUp - fwd * Vector3.Dot(prevUp, fwd);
                if (up.sqrMagnitude < 1e-4f) up = Mathf.Abs(Vector3.Dot(fwd, Y)) > .9f ? X : Y;
                up.Normalize();
                prevUp = up;
                Quaternion q = Quaternion.LookRotation(fwd, up);
                var ring = new Vector3[Sides + 1];
                for (int k = 0; k <= Sides; k++)
                    ring[k] = pts[i] + q * (Quaternion.AngleAxis(k * 360f / Sides, Z) * Y * radius);
                if (prev != null)
                {
                    for (int k = 0; k < Sides; k++)
                    {
                        Vector3 n = (q * (Quaternion.AngleAxis((k + .5f) * 360f / Sides, Z) * Y)).normalized;
                        float sh = .62f + .38f * Mathf.Clamp01(Vector3.Dot(n, KeysSun) * .5f + .5f);
                        B.Quad(prev[k], prev[k + 1], ring[k + 1], ring[k], col, sh);
                    }
                }
                prev = ring;
            }
        }

        // Contoured vintage mahogany/rosewood end cheek framing each end of the stage synth.
        void KeysEndCheek(float sCenter, float thickness)
        {
            Quaternion q = T.Frame(sCenter);
            Vector3 top = KeyTop(sCenter);
            // Lower body cheek spanning full front-to-back depth (proud above key fronts and rear body).
            B.Box(top + q * V(11.6f, -3.4f, 0), V(62.4f, 9.8f, thickness), KeysWoodMid, q);
            // Lighter horizontal wood-grain accent inlay band along outer faces.
            B.Box(top + q * V(11.6f, -2.0f, 0), V(61.6f, 2.2f, thickness + .22f), KeysWoodLight, q);
            B.Box(top + q * V(11.6f, -6.2f, 0), V(62.8f, 1.4f, thickness + .16f), KeysWoodDark, q);

            // Sloped upper cheek profile hugging the angled synth control panel (proud ~1.6 m above panel!).
            Quaternion slopeQ = q * Quaternion.AngleAxis(KeysPanelTiltDeg, Z);
            B.Box(top + q * V(29.6f, 6.2f, 0), V(27.2f, 6.8f, thickness), KeysWoodMid, slopeQ);
            B.Box(top + q * V(29.4f, 7.5f, 0), V(26.6f, 1.8f, thickness + .22f), KeysWoodLight, slopeQ);
            // Tall rear corner block tucked cleanly beneath the sloped upper edge (no coplanar overlap with rear bumper).
            B.Box(top + q * V(35.6f, 3.6f, 0), V(9.4f, 13.2f, thickness - .08f), KeysWoodMid, q);
            B.Box(top + q * V(41.6f, 7.2f, 0), V(2.6f, 15.2f, thickness + .14f), KeysWoodDark, q);
            // Front cheek nose bumper.
            B.Box(top + q * V(-19.2f, -3.4f, 0), V(1.8f, 9.6f, thickness + .14f), KeysWoodDark, q);

            // Recessed gleaming brass mounting bolts on the outward-facing side of each end cheek.
            float sideSign = sCenter < KeysFrom ? -1f : 1f;
            Vector3 boltFace = q * Z * (sideSign * (thickness * .5f + .1f));
            Vector3 boltOut = q * Z * (sideSign * .45f);
            foreach (var bp in new[] { V(-12f, -3.2f, 0), V(10f, -3.2f, 0), V(34f, -2.5f, 0), V(36f, 8.5f, 0) })
            {
                Vector3 at = top + q * bp + boltFace;
                B.Prism(at, at + boltOut, .85f, 8, KeysBrassBolt, true);
            }
        }

        void Keyboard()
        {
            KeysFrom = T.ControlS[T.Keys] - 10;
            float keysTo = KeysFrom + KeyLength * WhiteKeys; // 216 m keybed
            B.Carve = 0;

            // ================================================================ 1. KEYS, CHASSIS, END CHEEKS & PITCH/MOD BAY
            for (int k = 0; k < WhiteKeys; k++)
            {
                float s = KeysFrom + KeyLength * k + KeyLength * .5f;
                Quaternion q = T.Frame(s);
                Vector3 top = KeyTop(s);

                // White key top playing surface (exact position preserved for SkyjackWorld.Play.cs glint alignment!)
                // with crisp overhanging front lip (-q*X = -17.4) and recessed warm-shaded front skirt underneath.
                B.Box(top + q * V(-.2f, -.55f, 0), V(34.4f, 1.1f, KeyLength - .48f), KeysIvory, q);
                B.Box(top + q * V(-17.3f, -.32f, 0), V(.45f, .64f, KeyLength - .48f), KeysIvoryLip, q); // crisp sunlit lip edge
                B.Box(top + q * V(.55f, -2.05f, 0), V(32.9f, 1.9f, KeyLength - .54f), KeysIvoryFront, q); // recessed key front
                // Deep dark keybed shadow trough under the overhanging white key lips.
                B.Box(top + q * V(-16.6f, -3.1f, 0), V(2.4f, .7f, KeyLength + .08f), KeysCaseRecess, q);

                // Main lower stage-synth chassis spanning under the keys and back under the angled control panel.
                B.Box(top + q * V(11.6f, -5.2f, 0), V(60.0f, 4.4f, KeyLength + .12f), KeysCaseDark, q);
                // Crisp brushed-aluminum front apron trim strip & dark lower rail.
                B.Box(top + q * V(-18.55f, -4.1f, 0), V(.45f, .75f, KeyLength + .12f), KeysCaseTrim, q);
                B.Box(top + q * V(-18.45f, -6.9f, 0), V(.65f, .95f, KeyLength + .12f), KeysCaseRecess, q);

                // Plush crimson felt strip & brushed-chrome keybed divider rail at back of keys.
                B.Box(top + q * V(16.65f, .25f, 0), V(1.1f, 1.05f, KeyLength + .10f), KeysFeltRed, q);
                B.Box(top + q * V(17.18f, .10f, 0), V(.35f, .70f, KeyLength + .10f), KeysFeltShadow, q);
                B.Box(top + q * V(17.65f, 1.05f, 0), V(.85f, .95f, KeyLength + .12f), KeysCaseTrim, q);

                // Slanted stage-synth control panel deck behind the keys (+q*X = +18..+41, completely clear of flight corridor!).
                Quaternion slopeQ = q * Quaternion.AngleAxis(KeysPanelTiltDeg, Z);
                B.Box(top + q * V(29.7f, 7.15f, 0), V(25.4f, 1.8f, KeyLength + .12f), KeysCasePanel, slopeQ);
                // Solid rear enclosure wall (stops cleanly at y=13.9, back=42.0) & proud silver top bezel crown (y=13.9..15.0, back=42.3) — zero z-fighting!
                B.Box(top + q * V(33.4f, .8f, 0), V(16.4f, 10.6f, KeyLength + .12f), KeysCaseDark, q);
                B.Box(top + q * V(41.1f, 7.3f, 0), V(1.8f, 13.2f, KeyLength + .12f), KeysCaseDark, q);
                B.Box(top + q * V(41.0f, 14.45f, 0), V(2.6f, 1.1f, KeyLength + .12f), KeysCaseTrim, q);

                // Sculpted beveled ebony black keys (25 sharps/flats in exact octave pattern).
                int d = k % 7;
                if ((d == 0 || d == 1 || d == 3 || d == 4 || d == 5) && k < WhiteKeys - 1)
                {
                    float sb = KeysFrom + KeyLength * (k + 1);
                    Quaternion qb = T.Frame(sb);
                    Vector3 bTop = KeyTop(sb);
                    // Lower ebony body.
                    B.Box(bTop + qb * V(7.0f, 1.15f, 0), V(20.0f, 2.3f, 3.45f), Ebony, qb);
                    // Narrower beveled glossy top cap catching highlight.
                    B.Box(bTop + qb * V(7.6f, 2.75f, 0), V(18.0f, .95f, 2.65f), KeysEbonyCap, qb);
                    // Crisp angled front bevel ramp on each black key nose.
                    Vector3 f0 = bTop + qb * V(-3.0f, .1f, -1.55f), f1 = bTop + qb * V(-3.0f, .1f, 1.55f);
                    Vector3 t0 = bTop + qb * V(-1.4f, 3.22f, -1.32f), t1 = bTop + qb * V(-1.4f, 3.22f, 1.32f);
                    B.Quad(f0, f1, t1, t0, KeysEbonySlope, .94f);
                }
            }

            // Left-hand Performance Bay (s = KeysFrom - 12 to KeysFrom): houses Pitch & Mod Wheels cleanly outside the gate ring!
            const float BayLen = 12f;
            {
                float sBay = KeysFrom - BayLen * .5f;
                Quaternion qb = T.Frame(sBay);
                Vector3 top = KeyTop(sBay);
                // Continuous lower chassis + brushed-metal palm rest + sloped control deck continuation.
                B.Box(top + qb * V(11.6f, -5.2f, 0), V(60.0f, 4.4f, BayLen + .4f), KeysCaseDark, qb);
                B.Box(top + qb * V(-18.55f, -4.1f, 0), V(.45f, .75f, BayLen + .4f), KeysCaseTrim, qb);
                B.Box(top + qb * V(-.2f, -1.6f, 0), V(34.8f, 2.8f, BayLen + .3f), KeysCasePanel, qb); // palm rest deck
                B.Box(top + qb * V(-14.5f, -.1f, 0), V(1.1f, .25f, BayLen - 1.5f), KeysCaseTrim, qb);
                B.Box(top + qb * V(-11.5f, -.1f, 0), V(.65f, .22f, BayLen - 1.5f), KeysCaseRecess, qb);
                Quaternion slopeQ = qb * Quaternion.AngleAxis(KeysPanelTiltDeg, Z);
                B.Box(top + qb * V(29.7f, 7.15f, 0), V(25.4f, 1.8f, BayLen + .4f), KeysCasePanel, slopeQ);
                B.Box(top + qb * V(33.4f, .8f, 0), V(16.4f, 10.6f, BayLen + .4f), KeysCaseDark, qb);
                B.Box(top + qb * V(41.1f, 7.3f, 0), V(1.8f, 13.2f, BayLen + .4f), KeysCaseDark, qb);
                B.Box(top + qb * V(41.0f, 14.45f, 0), V(2.6f, 1.1f, BayLen + .4f), KeysCaseTrim, qb);

                // Pitch & Mod Wheel Housing (s = KeysFrom - 8.4 and KeysFrom - 3.8, at u = 0.28 -> x ~ 24.4, well outside gate!).
                float[] wheelS = { KeysFrom - 8.4f, KeysFrom - 3.8f };
                float[] wheelRot = { 0f, 34f }; // Pitch wheel centered, Mod wheel dialed forward!
                int[] notchCol = { KeysBtnCoral, KeysLedCyan };
                for (int w = 0; w < 2; w++)
                {
                    KeysPanelPose(wheelS[w], .28f, .10f, out Vector3 wp, out Quaternion wq);
                    // Brushed silver bezel + recessed dark well.
                    B.Box(wp, V(9.2f, .22f, 3.6f), KeysCaseTrim, wq);
                    B.Box(wp + wq * Y * .08f, V(8.0f, .22f, 2.6f), KeysCaseRecess, wq);
                    // Chunky wheel cylinder aligned along panel Z axis (rotating in X-Y plane!).
                    Vector3 wheelAxis = wq * Z;
                    Vector3 wheelC = wp - wq * Y * .55f;
                    B.Prism(wheelC - wheelAxis * 1.05f, wheelC + wheelAxis * 1.05f, 3.3f, 14, Ebony, true);
                    B.Prism(wheelC - wheelAxis * 1.12f, wheelC + wheelAxis * 1.12f, 1.4f, 10, KeysCaseTrim, true); // metallic hub
                    // Glowing ribbed center-detent indicator notch on the wheel rim!
                    Quaternion nq = wq * Quaternion.AngleAxis(wheelRot[w], Z);
                    Vector3 notchAt = wheelC + nq * Y * 3.32f;
                    B.Box(notchAt, V(1.1f, .45f, 2.22f), notchCol[w], nq);
                    // Subtle dark grip ribs on the wheel rim.
                    for (int g = -2; g <= 2; g++)
                    {
                        if (g == 0) continue;
                        Quaternion gq = wq * Quaternion.AngleAxis(wheelRot[w] + g * 22f, Z);
                        B.Box(wheelC + gq * Y * 3.28f, V(.35f, .22f, 2.15f), KeysEbonySlope, gq);
                    }
                }
                // Octave transpose buttons & LED indicators above the pitch/mod wheels.
                KeysButton(KeysFrom - 8.4f, .64f, 2.2f, 2.8f, KeysBtnGold);
                KeysButton(KeysFrom - 3.8f, .64f, 2.2f, 2.8f, KeysBtnTeal);
                KeysLed(KeysFrom - 9.2f, .80f, KeysLedAmber);
                KeysLed(KeysFrom - 6.1f, .80f, KeysLedGreen);
                KeysLed(KeysFrom - 3.0f, .80f, KeysLedCyan);
            }

            // Sculpted mahogany/rosewood vintage wooden end cheeks at both ends of the stage synth!
            KeysEndCheek(KeysFrom - BayLen - 2.3f, 4.6f);
            KeysEndCheek(keysTo + 2.3f, 4.6f);

            // Sturdy stage-stand chrome leg pedestals dipping cleanly into the sea (anchors the synth visually!).
            for (int st = 0; st < 5; st++)
            {
                float sLeg = Mathf.Lerp(KeysFrom + 6f, keysTo - 6f, st / 4f);
                Quaternion ql = T.Frame(sLeg);
                Vector3 top = KeyTop(sLeg);
                Vector3 fTop = top + ql * V(-13f, -7.2f, 0), bTop = top + ql * V(35f, -7.2f, 0);
                Vector3 fBot = fTop - Y * 10f, bBot = bTop - Y * 10f;
                B.Prism(fTop, fBot, 1.4f, 8, KeysCaseDark, false);
                B.Prism(bTop, bBot, 1.6f, 8, KeysCaseDark, false);
                // Chrome cross-brace between front & back legs.
                B.Prism(fTop - Y * 3.5f, bTop - Y * 3.5f, .9f, 8, KeysCaseTrim, false);
            }

            B.Bake("Keyboard", O);

            // ================================================================ 2. SYNTH CONTROL PANEL, SCOPE, LEDS & PATCH CABLES
            // Crisp brushed-silver vertical section divider rules separating 6 classic synthesizer zones (no text!).
            float[] secBounds = { KeysFrom + 2f, KeysFrom + 36f, KeysFrom + 72f, KeysFrom + 112f, KeysFrom + 148f, KeysFrom + 182f, keysTo - 2f };
            for (int i = 0; i < secBounds.Length; i++)
            {
                KeysPanelPose(secBounds[i], .56f, .07f, out Vector3 dp, out Quaternion dq);
                B.Box(dp, V(18.6f, .12f, .32f), KeysCaseTrim, dq);
            }
            // Horizontal rule separating lower patch-bank button rail from upper module deck.
            for (int k = 0; k < 12; k++)
            {
                float sm = Mathf.Lerp(KeysFrom + 10f, keysTo - 10f, (k + .5f) / 12f);
                KeysPanelPose(sm, .20f, .06f, out Vector3 hp, out Quaternion hq);
                B.Box(hp, V(.28f, .10f, 18.2f), KeysCaseTrim, hq);
            }

            // Continuous lower row of 20 retro stage-synth patch-select buttons (grouped in fours, warm sunset colours!) + active LEDs.
            int[] bankPalette = { KeysBtnCream, KeysBtnCream, KeysBtnGold, KeysBtnGold, KeysBtnCoral, KeysBtnCoral, KeysBtnTeal, KeysBtnTeal };
            for (int b = 0; b < 20; b++)
            {
                int grp = b / 4;
                float sb = KeysFrom + 8f + grp * 41.5f + (b % 4) * 8.2f;
                int bCol = bankPalette[(grp * 2 + (b % 4) / 2) % bankPalette.Length];
                KeysButton(sb, .10f, 2.3f, 5.4f, bCol, .62f);
                if (b % 3 == 0 || b == 7 || b == 13)
                    KeysLed(sb, .17f, (b % 2 == 0) ? KeysLedRed : KeysLedAmber, .36f);
            }

            // ---- Section 1: Oscillators (2 rows x 4 rotary knobs + waveform buttons + LEDs)
            float[] oscAng = { -110f, -35f, 45f, 95f, -70f, 15f, 120f, -20f };
            for (int i = 0; i < 4; i++)
            {
                float s = Mathf.Lerp(KeysFrom + 8f, KeysFrom + 30f, i / 3f);
                KeysKnob(s, .76f, 1.55f, 1.85f, oscAng[i], KeysCaseTrim, KeysBtnCoral);
                KeysKnob(s, .46f, 1.45f, 1.75f, oscAng[i + 4], KeysBtnCream, KeysCaseRecess);
                KeysLed(s + 2.2f, .86f, i % 2 == 0 ? KeysLedGreen : KeysLedAmber);
                KeysButton(s, .29f, 1.7f, 2.6f, i == 1 ? KeysBtnCoral : KeysBtnSlate, .5f);
            }

            // ---- Section 2: Mixer & Sub-Osc (5 vertical linear fader sliders + mute/active LEDs + buttons)
            float[] mixVals = { .78f, .52f, .88f, .34f, .66f };
            for (int i = 0; i < 5; i++)
            {
                float s = Mathf.Lerp(KeysFrom + 41f, KeysFrom + 67f, i / 4f);
                KeysSlider(s, .56f, .24f, mixVals[i], i == 2 ? KeysBtnCoral : KeysBtnCream);
                KeysLed(s, .86f, mixVals[i] > .7f ? KeysLedAmber : KeysLedGreen);
                KeysButton(s, .28f, 1.5f, 2.1f, i % 2 == 0 ? KeysBtnGold : KeysBtnSlate, .45f);
            }

            // ---- Section 3: Hero Filter & Glowing Waveform Oscilloscope Screen (zero text!) + 8-step LED VU meter
            {
                float sMid = KeysFrom + 92f;
                // Recessed dark glass display bezel.
                KeysPanelPose(sMid, .64f, .16f, out Vector3 sp, out Quaternion sq);
                B.Box(sp, V(10.8f, .36f, 21.6f), KeysCaseTrim, sq);
                B.Box(sp + sq * Y * .12f, V(9.6f, .34f, 20.2f), 0x0a1c24, sq);
                // Subtle dark-teal grid rules inside the scope.
                for (int g = -1; g <= 1; g++)
                    B.Box(sp + sq * V(g * 2.8f, .31f, 0), V(.12f, .05f, 19.4f), 0x143846, sq);
                for (int g = -2; g <= 2; g++)
                    B.Box(sp + sq * V(0, .31f, g * 4.2f), V(9.0f, .05f, .12f), 0x143846, sq);
                // Glowing resonant synth waveform curve drawn from crisp cyan segments!
                Vector3 prevW = O;
                const int WavePts = 16;
                for (int w = 0; w <= WavePts; w++)
                {
                    float u = w / (float)WavePts;
                    float zOff = Mathf.Lerp(-9.2f, 9.2f, u);
                    float amp = Mathf.Sin(u * Mathf.PI * 4f) * 3.1f + Mathf.Sin(u * Mathf.PI * 8f) * .95f;
                    Vector3 pt = sp + sq * V(amp, .40f, zOff);
                    if (w > 0) Beam(prevW, pt, .44f, KeysLedCyan, .24f);
                    prevW = pt;
                }
                // 8-step vertical colourful LED level meter directly beside the oscilloscope!
                int[] vuCols = { KeysLedGreen, KeysLedGreen, KeysLedGreen, KeysLedGreen, KeysLedAmber, KeysLedAmber, KeysBtnCoral, KeysLedRed };
                for (int m = 0; m < 8; m++)
                    KeysLed(KeysFrom + 106.5f, Mathf.Lerp(.34f, .86f, m / 7f), vuCols[m], .42f);

                // Two oversized hero Cutoff & Resonance knobs flanking/below the scope!
                KeysKnob(KeysFrom + 77.5f, .72f, 2.35f, 2.3f, 48f, KeysCaseTrim, KeysBtnCoral);
                KeysKnob(KeysFrom + 77.5f, .38f, 2.15f, 2.1f, -62f, KeysCaseTrim, KeysLedCyan);
                KeysKnob(KeysFrom + 90f, .33f, 1.45f, 1.7f, 110f, KeysBtnGold, KeysCaseRecess);
                KeysKnob(KeysFrom + 99f, .33f, 1.45f, 1.7f, -25f, KeysBtnCream, KeysCaseRecess);
            }

            // ---- Section 4: Dual ADSR Envelope Fader Banks (8 sliders in iconic ADSR curves!)
            float[] adsrVals = { .22f, .76f, .54f, .64f, .82f, .40f, .28f, .70f };
            for (int i = 0; i < 8; i++)
            {
                float gap = i >= 4 ? 2.6f : 0f;
                float s = KeysFrom + 116.5f + i * 3.7f + gap;
                KeysSlider(s, .58f, .24f, adsrVals[i], i < 4 ? KeysBtnCoral : KeysBtnGold);
                if (i % 2 == 0) KeysLed(s, .87f, i < 4 ? KeysLedAmber : KeysLedCyan, .34f);
            }

            // ---- Section 5: LFO / Mod Matrix + On-panel Mini Modular Patch Bay with arching jumper cables!
            for (int i = 0; i < 3; i++)
            {
                float s = KeysFrom + 153f + i * 6.5f;
                KeysKnob(s, .78f, 1.50f, 1.8f, -80f + i * 75f, KeysCaseTrim, KeysLedCyan);
            }
            // 3x4 glowing step-sequencer / mod matrix pad grid.
            int[] matCols = { KeysLedCyan, KeysBtnSlate, KeysBtnGold, KeysBtnSlate, KeysBtnSlate, KeysBtnCoral, KeysBtnSlate, KeysLedCyan, KeysBtnGold, KeysBtnSlate, KeysBtnSlate, KeysBtnCoral };
            for (int r = 0; r < 3; r++)
                for (int c = 0; c < 4; c++)
                    KeysButton(KeysFrom + 152.5f + c * 4.4f, .30f + r * .13f, 1.85f, 2.8f, matCols[r * 4 + c], .48f);

            // Mini modular jack patch bay on right side of Section 5 with 2 colourful arcing jumper cables!
            var miniJacks = new Vector3[4];
            for (int j = 0; j < 4; j++)
            {
                float sj = KeysFrom + 172.5f + (j % 2) * 5.2f;
                float uj = .40f + (j / 2) * .36f;
                KeysPanelPose(sj, uj, 0f, out Vector3 jp, out Quaternion jq);
                Vector3 up = jq * Y;
                B.Prism(jp, jp + up * .45f, 1.15f, 8, KeysCaseTrim, true);
                B.Prism(jp + up * .40f, jp + up * .55f, .58f, 6, KeysCaseRecess, true);
                miniJacks[j] = jp + up * .55f;
            }
            // Two looping miniature jumper patch cables arcing over the synth panel!
            for (int jc = 0; jc < 2; jc++)
            {
                Vector3 a = miniJacks[jc], b = miniJacks[3 - jc];
                Vector3 upLift = (T.Frame(KeysFrom + 175f) * Quaternion.AngleAxis(KeysPanelTiltDeg, Z) * Y) * (jc == 0 ? 5.2f : 3.8f);
                var pts = new Vector3[9];
                for (int i = 0; i < 9; i++)
                {
                    float t = i / 8f;
                    pts[i] = Vector3.Lerp(a, b, t) + upLift * Mathf.Sin(t * Mathf.PI);
                }
                KeysCable(pts, .42f, jc == 0 ? KeysBtnCoral : KeysLedCyan);
            }

            // ---- Section 6: Effects & Master Stage Controls (6 knobs + big power rocker + stage buttons)
            for (int i = 0; i < 3; i++)
            {
                float s = KeysFrom + 188f + i * 8.5f;
                KeysKnob(s, .76f, 1.70f, 1.95f, -45f + i * 65f, i == 2 ? KeysBtnGold : KeysCaseTrim, KeysBtnCoral);
                KeysKnob(s, .42f, 1.55f, 1.80f, 90f - i * 70f, KeysCaseTrim, KeysLedAmber);
                KeysLed(s + 2.4f, .86f, i == 2 ? KeysLedRed : KeysLedGreen, .42f);
            }
            // Bold red illuminated master power rocker switch at the far treble corner!
            KeysButton(keysTo - 6.5f, .60f, 3.4f, 2.4f, KeysLedRed, .95f);

            // ================================================================ 3. REAR JACK BAY, HEATSINK FINS & COLOURFUL PATCH CABLES ARCING DOWN TO THE SEA!
            // Rear anodized cooling heatsink fins & stage handles along the back wall (breaks up the flat rear chassis!).
            for (int f = 0; f < 16; f++)
            {
                float sf = Mathf.Lerp(KeysFrom + 16f, keysTo - 24f, f / 15f);
                Quaternion qf = T.Frame(sf);
                B.Box(KeyTop(sf) + qf * V(42.25f, 4.2f, 0), V(.65f, 7.6f, .9f), KeysCasePanel, qf);
            }
            foreach (float sh in new[] { KeysFrom + 36f, KeysFrom + 164f })
            {
                Quaternion qh = T.Frame(sh);
                Vector3 th = KeyTop(sh);
                B.Prism(th + qh * V(42.0f, 3.2f, -5.5f), th + qh * V(44.2f, 3.2f, -5.5f), .65f, 6, KeysCaseTrim, true);
                B.Prism(th + qh * V(42.0f, 3.2f, 5.5f), th + qh * V(44.2f, 3.2f, 5.5f), .65f, 6, KeysCaseTrim, true);
                B.Prism(th + qh * V(44.2f, 3.2f, -5.8f), th + qh * V(44.2f, 3.2f, 5.8f), .75f, 8, Chrome, true);
            }

            int[] cableCols = { 0xff5424, 0x14d8e8, 0xf5b824, 0xdd2248, 0xf0e8d4, 0x18c494, 0x3b7cff, 0xe84080, 0xff7a28 };
            for (int c = 0; c < cableCols.Length; c++)
            {
                // Ends at keysTo - 18f so the final cable stays cleanly clear of the Grand Piano's front keyboard!
                float sc = Mathf.Lerp(KeysFrom - 4f, keysTo - 18f, c / (float)(cableCols.Length - 1));
                Quaternion qc = T.Frame(sc);
                Vector3 top = KeyTop(sc);
                Vector3 outDir = qc * X; // points directly out the rear (+q*X) away from the flight corridor!
                Vector3 along = qc * Z;
                // Recessed silver jack bezel + tiny activity LED + 1/4" chrome plug + coloured strain-relief boot on rear wall.
                Vector3 socket = top + qc * V(42.2f, 8.2f + (c % 2) * 2.0f, 0);
                B.Box(socket, V(.45f, 3.2f, 3.2f), KeysCaseTrim, qc);
                B.Box(socket + qc * V(.26f, 1.95f, 0), V(.24f, .55f, .55f), c % 2 == 0 ? KeysLedGreen : KeysLedAmber, qc);
                B.Prism(socket, socket + outDir * 2.6f, .95f, 8, Chrome, true);
                B.Prism(socket + outDir * 2.4f, socket + outDir * 4.4f, 1.15f, 8, cableCols[c], true, .82f);

                // Smooth natural catenary/parabolic arc sweeping outward and plunging cleanly into the turquoise sea!
                float reach = 20f + (c % 3) * 7.5f;
                float driftZ = (c == cableCols.Length - 1) ? -8f : ((c % 2 == 0) ? 1f : -1f) * (6f + (c % 3) * 3.5f);
                Vector3 start = socket + outDir * 4.2f;
                Vector3 seaEntry = new Vector3(start.x, Sea - 4f, start.z) + outDir * reach + along * driftZ;
                const int Steps = 11;
                var pts = new Vector3[Steps + 1];
                for (int i = 0; i <= Steps; i++)
                {
                    float t = i / (float)Steps;
                    float horiz = 1f - (1f - t) * (1f - t);
                    float vert = t * t * (1.25f - .25f * t);
                    Vector3 p = Vector3.Lerp(start, seaEntry, horiz);
                    p.y = Mathf.Lerp(start.y, seaEntry.y, vert) + Mathf.Sin(t * Mathf.PI) * 3.8f * (1f - t);
                    pts[i] = p;
                }
                KeysCable(pts, .82f, cableCols[c]);
            }

            B.Bake("Keyboard synth panel", O);
        }

        internal static Vector3 KeyTop(float s) => T.At(s) - T.Up(s) * 9;
    }
}
#endif
