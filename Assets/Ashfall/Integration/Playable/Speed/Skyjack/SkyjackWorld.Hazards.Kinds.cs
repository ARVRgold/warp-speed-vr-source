#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE hazards: the geometry and collision shapes of each kind. Moving parts are built around their own pivot
    // (local x right, y up, z along the line) and baked as separate objects; static stands are baked per site in
    // race-root space and kept outside the corridor by carving. Warning bands (red/white) mark every moving part.
    internal sealed partial class SkyjackWorld
    {
        const int HazardRed = 0xe3212f, HazardWhite = 0xfff3e2, HazardBlack = 0x1c1c24, HazardYellow = 0xffc21c,
            HazardWalnut = 0x6e3519, HazardWalnutDark = 0x4a2210, HazardMapleDark = 0xc98d4f, HazardFelt = 0x3b2235,
            HazardFeltRed = 0xc22333, HazardFeltCream = 0xf1e6cf, HazardTin = 0xdbe2ec, HazardBrassHi = 0xf2c850,
            HazardRaftBlue = 0x2c394d, HazardWrap = 0xc0182e;

        readonly List<Transform> hazardStatics = new List<Transform>();
        float hazardBuildMs;

        int HazardStaticVerts()
        {
            int n = 0;
            foreach (var t in hazardStatics) n += t.GetComponent<MeshFilter>().sharedMesh.vertexCount;
            return n;
        }

        void HazardBuildKind(HazardKind kind, int site, float s, float phase)
        {
            switch (kind)
            {
                case HazardKind.Pick: HazardBuildPick(site, s, phase); break;
                case HazardKind.Metronome: HazardBuildMetronome(site, s, phase); break;
                case HazardKind.Sticks: HazardBuildSticks(site, s, phase); break;
                case HazardKind.Mute: HazardBuildMute(site, s, phase); break;
                case HazardKind.Slide: HazardBuildSlide(site, s, phase); break;
                case HazardKind.Hammers: HazardBuildHammers(site, s, phase); break;
                default: HazardBuildPipes(site, s, phase); break;
            }
        }

        // ---------------------------------------------------------------- helpers
        static Quaternion HazardLevel(float s)
        {
            Vector3 f = T.Forward(s); f.y = 0;
            return Quaternion.LookRotation(f.sqrMagnitude > 1e-4f ? f.normalized : Z, Y);
        }

        static float HazardShade(Vector3 n)
        {
            if (n.sqrMagnitude < 1e-8f) return .8f;
            Vector3 sun = new Vector3(.35f, .85f, -.4f).normalized;
            return .52f + .48f * Mathf.Clamp01(Vector3.Dot(n.normalized, sun) * .5f + .5f);
        }

        static HazardShape HazardCapsule(Vector3 a, Vector3 b, float r) => new HazardShape { Kind = 0, A = a, B = b, R = r };
        static HazardShape HazardBox(Vector3 c, Vector3 half) => new HazardShape { Kind = 1, A = c, B = half };

        static float HazardExtent(in HazardShape s)
        {
            if (s.Kind == 0) return Mathf.Max(s.A.magnitude, s.B.magnitude) + s.R;
            if (s.Kind == 1) return s.A.magnitude + s.B.magnitude;
            return Mathf.Sqrt(s.R * s.R + s.H * s.H);
        }

        // Bakes everything added since the last bake as one moving part around `pivot`.
        HazardPart HazardAddPart(int site, string name, Vector3 pivot, Quaternion rot, HazardMove move, float period, float phase,
            HazardShape[] shapes, Vector3 probeIn, Vector3 probeOut)
        {
            var t = B.Bake(name, pivot);
            t.localRotation = rot;
            float bound = 0;
            foreach (var sh in shapes) bound = Mathf.Max(bound, HazardExtent(sh));
            var p = new HazardPart
            {
                Shape = t, Site = site, Pivot = pivot, Base = rot, Move = move, Period = period, Phase = phase,
                Axis = Z, Wobble = X, Slide = Vector3.zero, Shapes = shapes, Bound = bound, ProbeIn = probeIn, ProbeOut = probeOut,
            };
            hazardParts.Add(p);
            return p;
        }

        void HazardBakeStatic(string name)
        {
            if (B.VertexCount == 0) return;
            hazardStatics.Add(B.Bake(name, O));
        }

        // Rod from a to b, tapering r0 -> r1, in alternating colour bands about `band` metres long. Open ends.
        void HazardRod(Vector3 a, Vector3 b, float r0, float r1, int sides, int colA, int colB, float band)
        {
            int n = Mathf.Max(1, Mathf.RoundToInt((b - a).magnitude / band));
            for (int i = 0; i < n; i++)
            {
                float u0 = i / (float)n, u1 = (i + 1) / (float)n;
                B.Prism(Vector3.Lerp(a, b, u0), Vector3.Lerp(a, b, u1), Mathf.Lerp(r0, r1, u0), sides, i % 2 == 0 ? colA : colB, false, Mathf.Lerp(r0, r1, u1));
            }
        }

        // Flat polygon (counter-clockwise in the XY plane of q) extruded to +-half along q*Z.
        void HazardSlab(Vector3 c, Quaternion q, Vector2[] poly, float scale, float half, int col)
        {
            Vector3 n = q * Z;
            Vector2 m = Vector2.zero;
            foreach (var p in poly) m += p;
            m /= poly.Length;
            Vector3 P(Vector2 v, float z) => c + q * new Vector3(v.x * scale, v.y * scale, z);
            for (int i = 0; i < poly.Length; i++)
            {
                Vector2 a = poly[i], b = poly[(i + 1) % poly.Length];
                B.Tri(P(m, -half), P(a, -half), P(b, -half), col, HazardShade(-n));
                B.Tri(P(m, half), P(b, half), P(a, half), col, HazardShade(n));
                Vector2 e = b - a;
                B.Quad(P(a, -half), P(b, -half), P(b, half), P(a, half), col, HazardShade(q * new Vector3(e.y, -e.x, 0)));
            }
        }

        // Four-sided frustum: base rectangle (half extents bw x bd) at b0, top rectangle (tw x td) at t0, sides and top.
        void HazardFrustum(Vector3 b0, Vector3 t0, Quaternion q, float bw, float bd, float tw, float td, int col)
        {
            Vector3 x = q * X, z = q * Z;
            Vector3[] lo = { b0 - x * bw - z * bd, b0 + x * bw - z * bd, b0 + x * bw + z * bd, b0 - x * bw + z * bd };
            Vector3[] hi = { t0 - x * tw - z * td, t0 + x * tw - z * td, t0 + x * tw + z * td, t0 - x * tw + z * td };
            Vector3 mid = (b0 + t0) * .5f;
            for (int i = 0; i < 4; i++)
            {
                Vector3 a = lo[i], b = lo[(i + 1) % 4], c = hi[(i + 1) % 4], d = hi[i];
                Vector3 n = Vector3.Cross(b - a, d - a);
                if (Vector3.Dot(n, (a + c) * .5f - mid) < 0) n = -n;
                B.Quad(a, b, c, d, col, HazardShade(n));
            }
            B.Quad(hi[0], hi[1], hi[2], hi[3], col, HazardShade(q * Y));
        }

        // Height of whatever a stand would rest on below p (root space): the drum riser deck where it covers p, else the sea.
        float HazardGround(Vector3 p)
        {
            Vector3 fwd = kickForward; fwd.y = 0;
            fwd = fwd.sqrMagnitude > 1e-4f ? fwd.normalized : Z;
            Vector3 right = Vector3.Cross(Y, fwd), deck = kickAt + right * 5 + fwd * 12, d = p - deck;
            if (Mathf.Abs(Vector3.Dot(d, right)) < 97 && Mathf.Abs(Vector3.Dot(d, fwd)) < 60) return kickAt.y - 29.4f;
            return Sea;
        }

        // A float on the sea for a stand (round raft with a white rim), or a flat foot plate on the drum riser.
        void HazardFoot(Vector3 at, float r)
        {
            if (HazardGround(at) > Sea + 1) { B.Prism(at, at + Y * .8f, r * .6f, 12, HazardBlack); return; }
            HazardRaft(at, r);
        }

        // True when a vertical drum (top centre c, radius r, depth below c) stays `clear` metres from the line near s.
        static bool HazardDrumClear(Vector3 c, float s, float r, float depth, float clear)
        {
            for (float x = s - 80; x <= s + 80; x += 1)
            {
                Vector3 p = T.At(x), d = p - c;
                float radial = Mathf.Max(0, new Vector2(d.x, d.z).magnitude - r);
                float vertical = d.y > 0 ? d.y : (d.y < -depth ? -depth - d.y : 0);
                if (new Vector2(radial, vertical).magnitude < clear) return false;
            }
            return true;
        }

        // A float on the sea for a stand: round raft with a white rim.
        void HazardRaft(Vector3 at, float r)
        {
            B.Prism(at - Y * 1.2f, at + Y * 1.4f, r, 14, HazardRaftBlue);
            B.Prism(at + Y * .2f, at + Y * 1.0f, r + .5f, 14, HazardWhite, false);
        }

        // ---------------------------------------------------------------- PLECTRUM (guitar neck)
        // A giant pick on a striped pendulum arm hangs from a mic-boom stand and sways across the line, 4 beats a swing
        // cycle (+-18 degrees, the pick travels +-15 m). There is always open air on the side it is not on, or above it.
        static readonly Vector2[] HazardPickShape =
        {
            new Vector2(0, -5.5f), new Vector2(.8f, -5f), new Vector2(1.9f, -3.2f), new Vector2(3.6f, .5f), new Vector2(4.7f, 3f),
            new Vector2(4.8f, 4f), new Vector2(4.2f, 4.6f), new Vector2(0, 4.9f), new Vector2(-4.2f, 4.6f), new Vector2(-4.8f, 4f),
            new Vector2(-4.7f, 3f), new Vector2(-3.6f, .5f), new Vector2(-1.9f, -3.2f), new Vector2(-.8f, -5f),
        };

        void HazardBuildPick(int site, float s, float phase)
        {
            const float Hp = 46, L = 50.5f, Sc = 1.1f; // pivot 46 m above the line, pick centre 4.5 m below it
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s), sea = Sea - o.y, px = -40;
            Vector3 P(float x, float y, float z) => o + q * V(x, y, z);

            B.Carve = ring + 2;
            HazardRaft(P(px, sea, 0), 15);
            for (int k = 0; k < 3; k++)
            {
                Vector3 foot = P(px, sea + 1.6f, 0) + q * (Quaternion.AngleAxis(k * 120 + 30, Y) * Z) * 12;
                B.Prism(foot, P(px, sea + 16, 0), .9f, 8, Chrome);
                B.Box(foot, V(3, 1, 3), HazardBlack, q);
            }
            B.Prism(P(px, sea + 15, 0), P(px, sea + 18, 0), 2.2f, 12, HazardBlack);
            B.Prism(P(px, sea + 17, 0), P(px, Hp + 4, 0), 1.5f, 12, HazardBlack, false);
            for (float y = sea + 30; y < Hp - 4; y += 22) B.Prism(P(px, y, 0), P(px, y + 1.6f, 0), 2f, 12, Chrome);
            B.Box(P(px, Hp + 6, 0), V(4.6f, 4.6f, 4.6f), Chrome, q);
            B.Prism(P(px - 16, Hp + 6, 0), P(5, Hp + 6, 0), 1.2f, 10, HazardBlack);
            B.Prism(P(px - 22, Hp + 6, 0), P(px - 15, Hp + 6, 0), 3.2f, 12, Chrome);
            for (int sd = -1; sd <= 1; sd += 2) B.Box(P(0, Hp + 3.2f, 3.1f * sd), V(2.6f, 7.4f, .6f), Chrome, q);
            B.Prism(P(0, Hp, -3.6f), P(0, Hp, 3.6f), .9f, 8, HazardBlack);
            HazardBakeStatic("Hazard pick stand");

            B.Carve = 0;
            B.Prism(V(0, 0, -2.4f), V(0, 0, 2.4f), 2.7f, 12, Brass);
            B.Prism(V(0, 0, -2.6f), V(0, 0, 2.6f), 1.3f, 8, HazardRed);
            HazardRod(V(0, -2.2f, 0), V(0, -L + 5.2f * Sc, 0), 1.05f, 1.05f, 8, HazardRed, HazardWhite, 4);
            B.Box(V(0, -L + 5.6f * Sc, 0), V(3.6f, 1.6f, 2.4f), Chrome);
            HazardSlab(V(0, -L, 0), Quaternion.identity, HazardPickShape, Sc, .7f, HazardRed);
            HazardSlab(V(0, -L + .2f * Sc, 0), Quaternion.identity, HazardPickShape, .74f * Sc, .77f, HazardWhite);
            HazardSlab(V(0, -L + .45f * Sc, 0), Quaternion.identity, HazardPickShape, .46f * Sc, .84f, HazardRed);
            var shapes = new[]
            {
                HazardCapsule(V(0, -2.2f, 0), V(0, -L + 5.2f * Sc, 0), .95f),
                HazardBox(V(0, -L + 2.7f * Sc, 0), V(3.7f * Sc, 1.7f * Sc, .63f)),
                HazardCapsule(V(0, -L + 1 * Sc, 0), V(0, -L - 3.2f * Sc, 0), 1.7f * Sc),
            };
            var part = HazardAddPart(site, "Hazard pick", P(0, Hp, 0), q, HazardMove.Swing, 4, phase, shapes, V(0, -L + 2.5f, 0), V(0, -L + 2.5f, 1.9f));
            part.A1 = 18; // a steady sway that always leaves the far side of the neck open
        }

        // ---------------------------------------------------------------- METRONOME (open sea)
        // A walnut metronome stands in the sea below the line; its striped arm and big brass weight tick across the
        // corridor, extremes on the beat, 4 beats a cycle. The weight rides at line height and swings to the ring edge.
        void HazardBuildMetronome(int site, float s, float phase)
        {
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s), sea = Sea - o.y;
            float yp = sea + 10, top = Mathf.Min(-20, sea + 40), armTop = 30, la = armTop - yp, bob = -yp;
            Vector3 P(float x, float y, float z) => o + q * V(x, y, z);

            B.Carve = ring + 2;
            B.Box(P(0, sea + 1.5f, 12), V(40, 3, 30), 0x2b1d17, q);
            B.Box(P(0, sea + 3.1f, 12), V(41, .4f, 31), Gold, q);
            HazardFrustum(P(0, sea + 3.3f, 13.4f), P(0, top, 7.2f), q, 15, 11, 6.5f, 4.8f, HazardWalnut);
            HazardFrustum(P(0, top, 7.2f), P(0, top + 3.5f, 7.2f), q, 6.5f, 4.8f, 2.6f, 2.2f, Brass);
            // Cream scale plate behind the arm with tick marks (no numbers), and a brass band round the case.
            float plateLo = yp + 6, plateHi = top - 3;
            B.Box(P(0, (plateLo + plateHi) * .5f, 2.0f), V(5.2f, plateHi - plateLo, .3f), 0xf3e3c0, q);
            for (float y = plateLo + 2; y < plateHi - 1; y += 3)
                B.Box(P(0, y, 1.8f), V(y % 6 < 3 ? 3.4f : 2f, .35f, .2f), HazardWalnutDark, q);
            float bandY = sea + 3.3f + (top - sea - 3.3f) * .35f, bu = .35f;
            HazardFrustum(P(0, bandY - .6f, 13.4f - 6.2f * bu), P(0, bandY + .6f, 13.4f - 6.2f * (bu + .02f)), q,
                15 - 8.5f * bu + .15f, 11 - 6.2f * bu + .15f, 15 - 8.5f * (bu + .02f) + .15f, 11 - 6.2f * (bu + .02f) + .15f, Gold);
            // Winding key on the right flank.
            Vector3 key = P(13.5f, sea + 14, 13.4f);
            B.Prism(key, key + q * X * 4, 1, 8, Brass);
            B.Box(key + q * X * 4.6f, V(1, 6, 2.4f), Brass, q);
            B.Prism(P(0, yp, 2.45f), P(0, yp, .9f), 3.4f, 12, Brass);
            B.Prism(P(0, yp, .95f), P(0, yp, .8f), 1.6f, 8, HazardBlack);
            HazardBakeStatic("Hazard metronome case");
            if (data == null)
            {
                for (int sd = -1; sd <= 1; sd += 2) Flat2(sd < 0 ? "cone_b" : "cone_a", P(6.2f * sd, sea + 27, 1.7f), q * X, Y, 7.6f, 7.6f);
                Flat2("grin", P(0, sea + 15.5f, 1.72f), q * X, Y, 20, 8.75f);
            }

            B.Carve = 0;
            B.Prism(V(0, 0, -1.4f), V(0, 0, .75f), 2.2f, 12, Gold);
            B.Prism(V(0, 1.5f, 0), V(0, bob - 16, 0), 1.1f, 8, Chrome, false);
            HazardRod(V(0, bob - 16, 0), V(0, la - 1.5f, 0), 1.1f, 1.1f, 8, HazardRed, HazardWhite, 4.5f);
            B.Prism(V(0, la - 1.6f, 0), V(0, la + .8f, 0), 1.7f, 8, Gold);
            B.Box(V(0, bob, 0), V(9, 7, 4.4f), Gold);
            B.Box(V(0, bob, 0), V(9.2f, 1.8f, 4.6f), HazardRed);
            B.Box(V(0, bob + 4, 0), V(6, 1, 3.4f), BrassDark);
            B.Box(V(0, bob - 4, 0), V(6, 1, 3.4f), BrassDark);
            var shapes = new[]
            {
                HazardCapsule(V(0, 4, 0), V(0, la - 1, 0), 1),
                HazardBox(V(0, bob, 0), V(4.2f, 3.3f, 2)),
            };
            var part = HazardAddPart(site, "Hazard metronome arm", P(0, yp, 0), q, HazardMove.Swing, 4, phase, shapes, V(0, bob, 0), V(0, bob, 3.3f));
            // The weight swings to the ring edge and back: always one side open, the line covered about a fifth of the time.
            part.A1 = Mathf.Clamp(Mathf.Asin(Mathf.Clamp01((ring + 3) / bob)) * Mathf.Rad2Deg, 14, 30);
        }

        // ---------------------------------------------------------------- DRUMSTICKS (drum kit)
        // Two giant sticks on hinged stands either side of the line whip down across it onto floor toms on the backbeat
        // (beats 2 and 4, left then right), hold, and lift back. Each stick is in the ring for about 30% of its bar.
        void HazardBuildSticks(int site, float s, float phase)
        {
            const float Px = 30, Py = 12, Rest = 75, Hit = -22, Bead = 55.5f;
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s), sea = Sea - o.y;
            Vector3 P(float x, float y, float z) => o + q * V(x, y, z);
            for (int h = 0; h < 2; h++)
            {
                float side = h == 0 ? -1 : 1, z = h == 0 ? -9 : 9;
                Quaternion qb = h == 0 ? q : q * Quaternion.AngleAxis(180, Y);
                // Bead lands here at the strike (q-local): the floor tom sits just under it, outside the ring.
                float tipX = side * Px - side * Bead * Mathf.Cos(Hit * Mathf.Deg2Rad), tipY = Py + Bead * Mathf.Sin(Hit * Mathf.Deg2Rad);
                float dx = tipX - side * 4, headY = tipY - 1.3f;

                B.Carve = ring + 2;
                float ground = HazardGround(P(side * Px, 0, z)) - o.y;
                HazardFoot(P(side * Px, ground, z), 7);
                B.Prism(P(side * Px, ground + .5f, z), P(side * Px, Py - 3.2f, z), 1.3f, 10, Chrome, false);
                B.Box(P(side * Px, Py - 3.4f, z), V(4, 2.2f, 7.4f), HazardBlack, q);
                for (int sd = -1; sd <= 1; sd += 2) B.Box(P(side * Px, Py - 1, z + 3 * sd), V(3.2f, 4.4f, .6f), Chrome, q);
                B.Prism(P(side * Px, Py, z - 3.6f), P(side * Px, Py, z + 3.6f), .8f, 8, HazardBlack);
                // Floor tom. The carve test boxes a round drum in world axes, which over-reaches at some headings, so the
                // tom is checked against the line exactly here instead (it is built only if it clears the corridor).
                Vector3 c = P(dx, headY, z);
                float carveWas = B.Carve;
                if (HazardDrumClear(c, s, 5.85f, 8.7f, ring + 2)) B.Carve = 0;
                B.Prism(c - Y * 8.4f, c - Y * .3f, 5.5f, 16, HazardWrap, false);
                B.Prism(c - Y * 7.2f, c - Y * 6.6f, 5.56f, 16, 0xf4ead4, false);
                B.Prism(c - Y * .95f, c + Y * .12f, 5.85f, 16, Chrome, false);
                B.Prism(c - Y * 8.7f, c - Y * 7.7f, 5.85f, 16, Chrome, false);
                B.Disc(c + Y * .1f, Quaternion.Euler(-90, 0, 0), 0, 5.7f, 0xf2e8d6, 16);
                B.Disc(c + Y * .16f, Quaternion.Euler(-90, 0, 0), 0, 1.7f, 0xd9cdb6, 12);
                for (int k = 0; k < 6; k++)
                {
                    Vector3 r = Quaternion.AngleAxis(k * 60, Y) * X;
                    B.Box(c - Y * 4.2f + r * 5.7f, V(.8f, 2.4f, .8f), Chrome, Quaternion.LookRotation(r));
                }
                float tomGround = HazardGround(c) - o.y;
                B.Prism(c - Y * 8.7f, P(dx, tomGround + .5f, z), .9f, 8, Chrome, false);
                HazardFoot(P(dx, tomGround, z), 6);
                B.Carve = carveWas;
                HazardBakeStatic("Hazard sticks stand");

                // The stick, along local +x from its hinge.
                B.Carve = 0;
                B.Prism(V(0, 0, -2.4f), V(0, 0, 2.4f), 2.5f, 12, Brass);
                B.Prism(V(-7.4f, 0, 0), V(-2, 0, 0), 1.55f, 8, HazardBlack);
                HazardRod(V(-2, 0, 0), V(30, 0, 0), 1.6f, 1.4f, 8, Maple, HazardMapleDark, 8);
                HazardRod(V(30, 0, 0), V(46, 0, 0), 1.4f, 1.25f, 8, HazardRed, HazardWhite, 4);
                B.Prism(V(46, 0, 0), V(53.5f, 0, 0), 1.25f, 8, Maple, false, .6f);
                B.Prism(V(53.2f, 0, 0), V(55.5f, 0, 0), .7f, 8, Maple, false, 1.35f);
                B.Prism(V(55.5f, 0, 0), V(57.2f, 0, 0), 1.35f, 8, Maple, true, .5f);
                var shapes = new[]
                {
                    HazardCapsule(V(-6.5f, 0, 0), V(44.5f, 0, 0), 1.15f),
                    HazardCapsule(V(44.5f, 0, 0), V(52, 0, 0), .6f),
                    HazardCapsule(V(Bead, 0, 0), V(Bead, 0, 0), 1.2f),
                };
                var part = HazardAddPart(site, "Hazard stick", P(side * Px, Py, z), qb, HazardMove.Strike, 4, phase + 2 * h, shapes, V(20, 0, 0), V(20, 0, 2.6f));
                part.A0 = Rest; part.A1 = Hit;
            }
        }

        // ---------------------------------------------------------------- HORN MUTE (inside the horn tube)
        // A felt baffle fills the tube with a 110-degree wedge cut out; it clicks round 22.5 degrees on every beat (eased,
        // one turn in 4 bars), so the gap is where you must be. Runs in a brass collar fixed to the tube wall.
        void HazardBuildMute(int site, float s, float phase)
        {
            const float R = 13.6f, H = .8f, Hub = 1.8f, Gap = 55;
            Quaternion q = T.Frame(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s);

            B.Carve = ring + 1.5f;
            B.Ring(o, q, 14.9f, 1.4f, 3.4f, BrassDark, 24);
            for (int k = 0; k < 12; k++)
            {
                Quaternion a = q * Quaternion.AngleAxis(k * 30 + 15, Z);
                for (int sd = -1; sd <= 1; sd += 2) B.Box(o + a * V(0, 14.9f, 1.8f * sd), V(.7f, .7f, .3f), Ferrule, a);
            }
            HazardBakeStatic("Hazard mute collar");

            B.Carve = 0;
            float[] radii = { Hub, 9.4f, 10.2f, R - 1, R };
            // Hub boss (decorative: the disc is driven at its rim).
            int[] bands = { HazardFelt, Brass, HazardFelt, Brass };
            int segs = Mathf.CeilToInt((360 - 2 * Gap) / 10f);
            Vector3 Pt(float deg, float r, float z) => new Vector3(Mathf.Sin(deg * Mathf.Deg2Rad) * r, Mathf.Cos(deg * Mathf.Deg2Rad) * r, z);
            for (int i = 0; i < segs; i++)
            {
                float a0 = Gap + (360 - 2 * Gap) * i / segs, a1 = Gap + (360 - 2 * Gap) * (i + 1) / segs;
                bool stripe = i < 3 || i >= segs - 3;
                for (int b = 0; b < 4; b++)
                {
                    int col = stripe && b != 3 ? ((i < 3 ? i : segs - 1 - i) % 2 == 0 ? HazardRed : HazardWhite) : bands[b];
                    float r0 = radii[b], r1 = radii[b + 1];
                    B.Quad(Pt(a0, r0, -H), Pt(a0, r1, -H), Pt(a1, r1, -H), Pt(a1, r0, -H), col, HazardShade(-Z));
                    B.Quad(Pt(a0, r0, H), Pt(a1, r0, H), Pt(a1, r1, H), Pt(a0, r1, H), col, HazardShade(Z));
                }
                B.Quad(Pt(a0, R, -H), Pt(a1, R, -H), Pt(a1, R, H), Pt(a0, R, H), BrassDark, HazardShade(Pt((a0 + a1) * .5f, 1, 0)));
            }
            foreach (float e in new[] { Gap, 360 - Gap })
            {
                Vector3 n = Pt(e + (e < 180 ? -90 : 90), 1, 0);
                B.Quad(Pt(e, Hub, -H), Pt(e, R, -H), Pt(e, R, H), Pt(e, Hub, H), HazardRed, HazardShade(n));
            }
            B.Prism(V(0, 0, -1.6f), V(0, 0, 1.6f), Hub, 12, Brass);
            B.Prism(V(0, 0, -2f), V(0, 0, 2f), .8f, 8, HazardBlack);
            var shapes = new[] { new HazardShape { Kind = 2, R = 13.2f, H = .7f, Hub = 1.6f, Gap = 57 } };
            var part = HazardAddPart(site, "Hazard mute", o, q, HazardMove.Turn, 16, phase, shapes, V(0, -8, 0), V(0, -8, 1.85f));
            // Lead (v0.2.6 integration): half speed, so the gap reads as a hole to aim for inside the coil.
            part.A1 = site % 2 == 0 ? 11.25f : -11.25f;
        }

        // ---------------------------------------------------------------- TROMBONE (open stretches, keyboard)
        // A trombone rides a pontoon beside the line, bell facing the corridor; its striped slide shoots across the
        // whole ring at line height on the beat, holds, and draws back. Open air above and below the slide always.
        void HazardBuildSlide(int site, float s, float phase)
        {
            const float Tube = 2.4f, Rout = 2f, Rin = 1.6f; // fat slide tubes: a solid band about 9 m tall
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s), sea = Sea - o.y;
            float reach = Mathf.Min(ring - 1, 14), rest = -(ring + 6);
            Quaternion qs = q; // slide shoots toward local +x (to the right); the instrument sits on the left
            Vector3 P(float x, float y, float z) => o + qs * V(x, y, z);

            B.Carve = ring + 2;
            for (int sd = -1; sd <= 1; sd += 2)
            {
                B.Prism(P(-71, sd * Tube, 0), P(-26, sd * Tube, 0), Rin, 8, HazardBrassHi, false);
                B.Prism(P(-27, sd * Tube, 0), P(-26, sd * Tube, 0), Rin + .2f, 8, Ferrule);
            }
            B.Box(P(-66, 0, 0), V(1.2f, 2 * Tube, 1), BrassDark, qs);
            B.Box(P(-72.5f, 0, 0), V(3, 2 * Tube + 3, 3), BrassDark, qs);
            B.Prism(P(-74, -Tube, 0), P(-81, -Tube, 0), .8f, 8, Chrome, false, .55f);
            B.Prism(P(-81, -Tube, 0), P(-83, -Tube, 0), .6f, 8, Chrome, true, 1.6f);
            // Back crook up to the bell section, the bell tube and the flare facing the line.
            Vector3 crook = P(-74, Tube + 4.5f, 0);
            for (int k = 0; k < 6; k++)
            {
                float a0 = -90 + 180 * k / 6f, a1 = -90 + 180 * (k + 1) / 6f;
                Vector3 p0 = crook + qs * V(-Mathf.Cos(a0 * Mathf.Deg2Rad) * 4.5f, Mathf.Sin(a0 * Mathf.Deg2Rad) * 4.5f, 0);
                Vector3 p1 = crook + qs * V(-Mathf.Cos(a1 * Mathf.Deg2Rad) * 4.5f, Mathf.Sin(a1 * Mathf.Deg2Rad) * 4.5f, 0);
                B.Prism(p0, p1, 1.3f, 8, Brass, false);
            }
            B.Prism(P(-74, Tube + 9, 0), P(-38, Tube + 9, 0), 1.3f, 10, Brass, false, 2.6f);
            Quaternion flare = qs * Quaternion.LookRotation(X, Y);
            B.Cone(P(-38.2f, Tube + 9, 0), flare, 2.6f, 9.5f, 12, HazardBrassHi, 24, Brass);
            B.Ring(P(-26.2f, Tube + 9, 0), flare, 9.6f, .9f, .9f, Ferrule, 24);
            B.Prism(P(-50, Tube + 1, 0), P(-50, Tube + 8, 0), .5f, 6, Brass, false);
            B.Prism(P(-62, Tube + 1, 0), P(-62, Tube + 8, 0), .5f, 6, Brass, false);
            // Pontoon and cradle.
            B.Box(P(-58, sea + 1.2f, 0), V(34, 2.4f, 14), HazardRaftBlue, qs);
            B.Box(P(-58, sea + 2.5f, 0), V(34.6f, .4f, 14.6f), HazardWhite, qs);
            B.Prism(P(-58, sea + 2.6f, 0), P(-58, -Tube - 1.4f, 0), 1.2f, 10, Chrome, false);
            B.Box(P(-58, -Tube - 1.6f, 0), V(3, 1, 4), HazardBlack, qs);
            HazardBakeStatic("Hazard trombone");

            // Outer slide: origin at the crook's outermost point.
            B.Carve = 0;
            for (int sd = -1; sd <= 1; sd += 2)
            {
                float y = sd * Tube;
                HazardRod(V(-Tube, y, 0), V(-16, y, 0), Rout, Rout, 8, HazardRed, HazardWhite, 3.2f);
                B.Prism(V(-16, y, 0), V(-43, y, 0), Rout, 8, HazardBrassHi, false);
                B.Prism(V(-43.6f, y, 0), V(-41.6f, y, 0), Rout + .25f, 8, Ferrule);
            }
            Vector3 prev = V(-Tube, Tube, 0);
            for (int k = 1; k <= 6; k++)
            {
                float a = (90 - 180 * k / 6f) * Mathf.Deg2Rad;
                Vector3 next = V(-Tube + Mathf.Cos(a) * Tube, Mathf.Sin(a) * Tube, 0);
                B.Prism(prev, next, Rout, 8, k % 2 == 0 ? HazardRed : HazardWhite, false);
                prev = next;
            }
            B.Prism(V(.4f, 0, 0), V(2.2f, 0, 0), 2.4f, 10, HazardBlack);
            B.Prism(V(2.2f, 0, 0), V(2.7f, 0, 0), 1.8f, 10, HazardBlack);
            B.Box(V(-14, 0, 0), V(1.6f, 2 * Tube + 1, 1.6f), HazardBlack);
            B.Prism(V(-14, 0, -.6f), V(-14, 0, -2.4f), .45f, 6, Chrome);
            float c45 = Tube * .7071f;
            var shapes = new[]
            {
                HazardCapsule(V(-42, Tube, 0), V(-Tube, Tube, 0), 1.85f),
                HazardCapsule(V(-42, -Tube, 0), V(-Tube, -Tube, 0), 1.85f),
                HazardCapsule(V(-Tube, Tube, 0), V(-Tube + c45, c45, 0), 1.85f),
                HazardCapsule(V(-Tube + c45, c45, 0), V(0, 0, 0), 1.85f),
                HazardCapsule(V(0, 0, 0), V(-Tube + c45, -c45, 0), 1.85f),
                HazardCapsule(V(-Tube + c45, -c45, 0), V(-Tube, -Tube, 0), 1.85f),
                HazardCapsule(V(.4f, 0, 0), V(.5f, 0, 0), 1.9f),
                HazardBox(V(-14, 0, 0), V(.75f, Tube, .75f)),
            };
            var part = HazardAddPart(site, "Hazard slide", o, qs, HazardMove.Shoot, 4, phase, shapes, V(-20, Tube, 0), V(-20, Tube, Rout + 1));
            part.Slide = qs * X; part.D0 = rest; part.D1 = reach - 2.7f; part.Wobble = Z;
        }

        // ---------------------------------------------------------------- HAMMERS (inside the grand piano)
        // Five felt hammers (one on the line) lie on the soundboard under the lid and flick up through the line in a
        // rippling wave (one every 0.4 beat, 2-beat cycle). Two or three are up at a time; the rest leave a wide gap.
        void HazardBuildHammers(int site, float s, float phase)
        {
            const float PivotZ = 1.2f;
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float board = -59.2f - o.y, py = board + 2.2f;
            Vector3 P(float x, float y, float z) => o + q * V(x, y, z);

            B.Carve = 0; // the rails lie on the soundboard, far under the line like the board itself
            B.Box(P(0, board + .9f, PivotZ), V(33, 1.8f, 2.6f), HazardWalnut, q);
            B.Box(P(0, board + 1.86f, PivotZ), V(33.2f, .12f, 2.7f), Brass, q);
            B.Box(P(0, board + .35f, PivotZ - 6.1f), V(33, .7f, 1.6f), 0x2f5d3c, q);
            for (int sd = -1; sd <= 1; sd += 2) B.Box(P(sd * 17.4f, board + 1.6f, PivotZ - 2.5f), V(1.8f, 3.2f, 13), HazardWalnutDark, q);
            HazardBakeStatic("Hazard hammer rail");

            for (int k = 0; k < 5; k++)
            {
                float x = -11 + 5.5f * k;
                B.Box(V(0, 0, .6f), V(2.4f, 2.8f, 3.2f), HazardWalnut);
                B.Prism(V(-1.45f, 0, 0), V(1.45f, 0, 0), .5f, 8, Brass);
                B.Prism(V(0, 0, -1), V(0, 0, -5), .55f, 8, Maple, false);
                B.Box(V(0, 0, -6.1f), V(2.6f, 3, 2.2f), HazardMapleDark);
                B.Box(V(0, 0, -9), V(4.4f, 3.6f, 3.6f), HazardFeltCream);
                B.Prism(V(-2.2f, 0, -10.8f), V(2.2f, 0, -10.8f), 1.8f, 12, HazardFeltRed);
                var shapes = new[]
                {
                    HazardCapsule(V(0, 0, -1), V(0, 0, -5), .5f),
                    HazardBox(V(0, 0, -6.1f), V(1.2f, 1.4f, 1)),
                    HazardBox(V(0, 0, -9.4f), V(2, 1.6f, 1.4f)),
                    HazardBox(V(0, 0, -10.8f), V(2, 1.2f, 1.2f)),
                };
                var part = HazardAddPart(site, "Hazard hammer", P(x, py, PivotZ), q, HazardMove.Hammer, 2, phase + k * .4f, shapes, V(0, 0, -9.2f), V(-3.25f, 0, -9.2f));
                part.Axis = X; part.A0 = 0; part.A1 = 84; part.Wobble = Z;
            }
        }

        // ---------------------------------------------------------------- ORGAN PIPE (organ slalom)
        // Two striped pipes pump up out of oak windchests into the slalom, one either side of the line and 16 m apart,
        // alternating: rise a beat, hold a beat, sink a beat, rest a beat. Each covers the line and leaves the far side open.
        void HazardBuildPipes(int site, float s, float phase)
        {
            const float Len = 48, R = 4.3f, Down = -21, Up = 7, Boot = -23;
            Quaternion q = HazardLevel(s);
            Vector3 o = T.At(s);
            float ring = T.GateRadius(s), sea = Sea - o.y;
            Vector3 P(float x, float y, float z) => o + q * V(x, y, z);
            for (int k = 0; k < 2; k++)
            {
                float x = k == 0 ? -3.6f : 3.6f, z = k == 0 ? -8 : 8;
                B.Carve = ring + 2;
                if (sea < Boot - 1) B.Box(P(x, (sea + Boot) * .5f - .6f, z), V(11.5f, Boot - sea - 1.2f, 11.5f), 0x4a2a17, q);
                B.Box(P(x, Boot - 1.2f, z), V(12.6f, 1.2f, 12.6f), BrassDark, q);
                for (int sd = -1; sd <= 1; sd += 2)
                    B.Box(P(x + sd * 5.8f, (sea + Boot) * .5f - 1, z), V(.4f, Boot - sea - 2, 8), 0x6b3d22, q);
                B.Prism(P(x, Boot - .6f, z), P(x, Boot + .6f, z), 5.4f, 12, Brass);
                HazardBakeStatic("Hazard pipe chest");

                B.Carve = 0;
                B.Prism(V(0, -Len, 0), V(0, -29.5f, 0), R, 12, HazardTin, false);
                HazardRod(V(0, -29.5f, 0), V(0, -1.3f, 0), R + .05f, R + .05f, 12, HazardRed, HazardWhite, 2.8f);
                B.Prism(V(0, -1.3f, 0), V(0, 0, 0), R + .5f, 12, Brass, false);
                B.Disc(V(0, -.5f, 0), Quaternion.Euler(-90, 0, 0), 0, R + .02f, HazardBlack, 12);
                B.Disc(V(0, 0, 0), Quaternion.Euler(-90, 0, 0), R, R + .5f, BrassDark, 12);
                B.Box(V(0, -17.2f, -R - .05f), V(4, 2, .6f), HazardBlack);
                B.Box(V(0, -14.9f, -R - .1f), V(4.6f, 2.6f, .6f), Brass);
                B.Box(V(0, -18.7f, -R - .1f), V(4.6f, 1, .7f), Brass);
                var shapes = new[] { HazardCapsule(V(0, -Len + 2, 0), V(0, -4.2f, 0), 4) };
                var part = HazardAddPart(site, "Hazard pipe", P(x, 0, z), q, HazardMove.Pump, 4, phase + 2 * k, shapes, V(0, -8, 0), V(R + 1.05f, -8, 0));
                part.Slide = Y; part.D0 = Down; part.D1 = Up; part.Wobble = Z;
            }
        }
    }
}
#endif
