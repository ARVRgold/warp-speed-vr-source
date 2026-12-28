#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE hazards: moving instrument parts that cross the flight corridor on the beat. Fly into one and it eats most
    // of your speed (rivals too). Owned by the hazards package; the lead calls only the members marked CONTRACT.
    // Geometry for each kind lives in SkyjackWorld.Hazards.Kinds.cs. Every pose is a pure function of the clock.
    internal sealed partial class SkyjackWorld
    {
        // CONTRACT: one obstacle site on the line. S = arc length of its centre; Reach = half the length along the line
        // that its moving parts can occupy (bots and the HUD look ahead with S +- Reach); Name = one HUD word or two.
        internal struct Hazard { public float S, Reach; public string Name; }
        internal readonly List<Hazard> Hazards = new List<Hazard>();

        // CONTRACT: the world clock (seconds since the race was built). Every hazard pose is a pure function of it,
        // locked to the 128 BPM beat (StepSeconds is one eighth note), so anyone can predict a pose at a future time.
        internal float Clock => clock;

        // ---------------------------------------------------------------- model
        enum HazardKind { Pick, Metronome, Sticks, Mute, Slide, Hammers, Pipes }
        // Motion profiles. Swing: A1 * sin over the period. Strike/Hammer: angle A0 -> A1 by a profile. Turn: steps A1
        // degrees every beat. Shoot/Pump: slide D0 -> D1 metres along Slide by a profile.
        enum HazardMove { Swing, Strike, Turn, Shoot, Hammer, Pump, Spin, Path, Hold }

        // Collision primitive in part-local space. 0 capsule A-B radius R; 1 box centre A half-extents B;
        // 2 disc in the local XY plane: radius R, half-thickness H, solid hub radius Hub, open wedge of half-angle Gap
        // (degrees) centred on local +Y.
        struct HazardShape { public byte Kind; public Vector3 A, B; public float R, H, Hub, Gap; }

        sealed class HazardPart
        {
            public Transform Shape;
            public int Site;
            public Vector3 Pivot, Slide, Axis, Wobble;
            public Quaternion Base;
            public HazardMove Move;
            public float Phase, Period, A0, A1, D0, D1;
            public HazardShape[] Shapes;
            public float Bound;                 // sphere around Pivot that holds every pose of every shape
            public Vector3 ProbeIn, ProbeOut;   // part-local: a point inside the part, a point 1 m outside it (self-check)
            // Data courses (SkyjackWorld.Data.cs): a loop to ride (Path) and the beats of the cycle the part exists in.
            public Vector3[] Way; public float[] WayS; public float From, To; public bool Hidden;
        }

        struct HazardSite { public HazardKind Kind; public Vector3 Centre; public float Bound, Wobble, Broken; public int First, Count, Carved; public string Sound; public float Period; }

        readonly List<HazardPart> hazardParts = new List<HazardPart>();
        readonly List<HazardSite> hazardSites = new List<HazardSite>();
        readonly List<string> hazardSkipped = new List<string>();
        int hazardCarved;
        // Last built site list, for the photo tool's "hazards" preset.
        internal static readonly List<Hazard> HazardShots = new List<Hazard>();

        float HazardBeatSeconds => 2 * StepSeconds;          // one quarter note, 0.469 s at 128 BPM
        const float HazardSweepDt = 1f / 72;                  // a sweep from a to b covers this much time ending at t

        // Beats since the band's first downbeat: integer beats land on the kick (even) and snare (odd) steps.
        float HazardBeats(float t) => (t - StepSeconds) / HazardBeatSeconds;

        // ---------------------------------------------------------------- CONTRACT: build, animate
        // CONTRACT: called once from the constructor, after the instruments are built.
        void HazardsBuild()
        {
            if (data != null) { DataHazards(); return; }
            var watch = System.Diagnostics.Stopwatch.StartNew();
            int carved = B.Carved;
            hazardStatics.Clear();
            Hazards.Clear(); hazardParts.Clear(); hazardSites.Clear(); HazardShots.Clear();
            float spacing = T.Length / T.GateS.Length;
            // kind, anchor (snapped to the mid-gate: 50 m from both rings), phase in beats. Anchors sit mid-interval so
            // the snap is stable when the line is retuned. Phases also choose what the photo tool sees at t = 0.
            var plan = new (HazardKind kind, float anchor, float phase)[]
            {
                (HazardKind.Pick, T.ControlS[T.Guitar] + 170, .5f),          // neck, after ring 4
                (HazardKind.Pick, T.ControlS[T.Guitar] + 370, 1.5f),         // neck, before the soundhole dive
                (HazardKind.Slide, T.ControlS[T.Chicane] + 40, 1.5f),        // first chicane bend (outside of the bend)
                (HazardKind.Sticks, T.ControlS[T.Kick] - 150, 0),            // run-in to the kick port
                (HazardKind.Sticks, T.ControlS[T.Kick] + 45, 2),             // between kick and cymbals
                (HazardKind.Metronome, T.ControlS[T.Cymbals] + 90, .5f),     // high straight to the horn
                (HazardKind.Mute, T.ControlS[T.HornIn] + 65, 0),             // horn coil
                // (lead: middle horn mute dropped for v0.2.6: three blind gaps in one tube was too much on first sight)
                (HazardKind.Mute, T.ControlS[T.HornIn] + 465, 6),
                (HazardKind.Slide, T.ControlS[T.Keys] + 90, 3.5f),           // keyboard glissando, from the sea side
                (HazardKind.Hammers, PianoIn + 50, .3f),                     // under the piano lid
                (HazardKind.Slide, T.ControlS[T.PianoTail] - 45, 1),         // piano tail bend
                (HazardKind.Pipes, T.ControlS[T.Organ] + 110, 1.5f),         // organ weave
                (HazardKind.Pipes, T.ControlS[T.Organ] + 310, 3.5f),
                (HazardKind.Metronome, T.ControlS[T.Harp] - 170, 1.5f),      // high straight into the harp
            };
            if (T.Reversed) plan = ReversedPlan();
            hazardSkipped.Clear();
            var placed = new List<float>();
            foreach (var p in plan)
            {
                float span = HazardSpan(p.kind);
                float s = T.Wrap(T.MidGate(p.anchor));
                string why = null;
                if (HazardNearGold(s, span)) why = "gold ring";
                else if (HazardRingGap(s, span) < 18) why = "ring plane";
                else if (s < T.GateS[Mathf.Min(3, T.GateS.Length - 1)] + 18) why = "before ring 4";
                else if (!HazardRoomFor(placed, s)) why = "3 in 300 m";
                if (why != null) { hazardSkipped.Add(HazardName(p.kind) + " at S " + s.ToString("0") + ": " + why); continue; }
                placed.Add(s);
                int index = Hazards.Count;
                var site = new HazardSite { Kind = p.kind, Centre = T.At(s), First = hazardParts.Count };
                int carvedBefore = B.Carved;
                HazardBuildKind(p.kind, index, s, p.phase);
                site.Carved = B.Carved - carvedBefore;
                site.Count = hazardParts.Count - site.First;
                for (int i = site.First; i < hazardParts.Count; i++)
                {
                    var part = hazardParts[i];
                    float extra = Mathf.Max(Mathf.Abs(part.D0), Mathf.Abs(part.D1));
                    site.Bound = Mathf.Max(site.Bound, (part.Pivot - site.Centre).magnitude + part.Bound + extra);
                }
                hazardSites.Add(site);
                var h = new Hazard { S = s, Reach = HazardReach(p.kind), Name = HazardName(p.kind) };
                Hazards.Add(h);
                HazardShots.Add(h);
            }
            B.Carve = 0;
            HazardsPose(0, false);
            hazardBuildMs = (float)watch.Elapsed.TotalMilliseconds;
            hazardCarved = B.Carved - carved;
        }

        // CONTRACT: called every frame from Animate (after clock advances).
        void HazardsAnimate(float dt)
        {
            for (int i = 0; i < hazardSites.Count; i++)
            {
                var s = hazardSites[i];
                if (s.Broken > 0) { s.Broken -= dt; if (s.Broken <= 0) { s.Broken = 0; HazardShow(i, true); } hazardSites[i] = s; }
                if (s.Wobble > 0) { s.Wobble = Mathf.MoveTowards(s.Wobble, 0, dt * 1.4f); hazardSites[i] = s; }
            }
            HazardsPose(clock, true);
        }

        void HazardsPose(float t, bool wobble)
        {
            foreach (var part in hazardParts)
            {
                HazardPose(part, t, out Vector3 pos, out Quaternion rot);
                if (part.To > 0)
                {
                    bool hide = !HazardExists(part, t) || hazardSites[part.Site].Broken > 0;
                    if (hide != part.Hidden) { part.Hidden = hide; part.Shape.gameObject.SetActive(!hide); }
                    if (hide) continue;
                }
                float w = wobble ? hazardSites[part.Site].Wobble : 0;
                if (w > 0)
                {
                    rot *= Quaternion.AngleAxis(w * w * Mathf.Sin(t * 41 + part.Site) * 9, part.Wobble);
                    part.Shape.localScale = Vector3.one * (1 + .05f * w);
                }
                else if (part.Shape.localScale.x != 1) part.Shape.localScale = Vector3.one;
                part.Shape.localPosition = pos;
                part.Shape.localRotation = rot;
            }
        }

        static float HazardSmooth(float u) { u = Mathf.Clamp01(u); return u * u * (3 - 2 * u); }

        // Motion profile value at x beats into the cycle (0 = rest, 1 = full travel).
        static float HazardProfile(HazardMove move, float x)
        {
            switch (move)
            {
                case HazardMove.Strike: // wind up, whip down to land on beat 1, hold, lift back, rest
                    if (x < .5f) return -.12f * HazardSmooth(x / .5f);
                    if (x < 1) { float u = (x - .5f) / .5f; return -.12f + 1.12f * u * u; }
                    if (x < 1.5f) return 1;
                    if (x < 3) return 1 - HazardSmooth((x - 1.5f) / 1.5f);
                    return 0;
                case HazardMove.Shoot: // twitch back, shoot out on the beat, hold, draw back slowly
                    if (x < .5f) { float u = x / .5f; return 1 - (1 - u) * (1 - u); }
                    if (x < 1.5f) return 1;
                    if (x < 3) return 1 - HazardSmooth((x - 1.5f) / 1.5f);
                    if (x > 3.5f) return -.06f * Mathf.Sin((x - 3.5f) / .5f * Mathf.PI);
                    return 0;
                case HazardMove.Hammer: // quick strike up, short hold, fall back, rest (period 2 beats)
                    if (x < .25f) { float u = x / .25f; return 1 - (1 - u) * (1 - u); }
                    if (x < .5f) return 1;
                    if (x < 1) return 1 - HazardSmooth((x - .5f) / .5f);
                    return 0;
                case HazardMove.Pump: // rise over 3/4 beat, hold 3/4, sink over 3/4, rest 1 3/4 (4-beat cycle)
                    if (x < .75f) return HazardSmooth(x / .75f);
                    if (x < 1.5f) return 1;
                    if (x < 2.25f) return 1 - HazardSmooth((x - 1.5f) / .75f);
                    return 0;
            }
            return 0;
        }

        void HazardPose(HazardPart p, float t, out Vector3 pos, out Quaternion rot)
        {
            float beat = HazardBeats(t) + p.Phase;
            if (p.Move == HazardMove.Path) { WayPose(p, beat, out pos, out rot); return; }
            float x = beat - Mathf.Floor(beat / p.Period) * p.Period;
            float angle = 0, slide = 0;
            switch (p.Move)
            {
                case HazardMove.Swing: angle = p.A1 * Mathf.Sin(2 * Mathf.PI * x / p.Period); break;
                case HazardMove.Turn:
                {
                    float n = Mathf.Floor(beat), u = beat - n;
                    float turn = Mathf.Abs(p.A1) > 1e-3f ? 360 / Mathf.Abs(p.A1) : 8;
                    n -= Mathf.Floor(n / turn) * turn;
                    angle = p.A1 * (n + HazardSmooth(u / .35f));
                    break;
                }
                case HazardMove.Spin: angle = p.A1 * Mathf.Repeat(beat, 360 / Mathf.Max(.01f, Mathf.Abs(p.A1))); break;
                case HazardMove.Hold: break;
                case HazardMove.Strike:
                case HazardMove.Hammer: angle = Mathf.LerpUnclamped(p.A0, p.A1, HazardProfile(p.Move, x)); break;
                default: slide = Mathf.LerpUnclamped(p.D0, p.D1, HazardProfile(p.Move, x)); break;
            }
            rot = angle != 0 ? p.Base * Quaternion.AngleAxis(angle, p.Axis) : p.Base;
            pos = p.Pivot + p.Slide * slide;
        }

        // ---------------------------------------------------------------- CONTRACT: collision
        // CONTRACT: sphere of radius r swept from a to b (race-root space) against every hazard posed at time t.
        // True on contact; push = unit direction out of the obstacle at the contact; index = index into Hazards.
        // The sweep is in space and time: the point at a is tested against poses 1/72 s before t, b against t, so
        // fast parts (a drumstick tip) cannot pass through a flyer between frames.
        internal bool HazardSweep(Vector3 a, Vector3 b, float r, float t, out Vector3 push, out int index)
        {
            push = Vector3.zero; index = -1;
            Vector3 ab = b - a;
            float len = ab.magnitude;
            int n = Mathf.Clamp(Mathf.CeilToInt(len / Mathf.Max(.35f, r)), 1, 48);
            for (int si = 0; si < hazardSites.Count; si++)
            {
                var site = hazardSites[si];
                if (SkyjackRacers.SegmentDistance(a, b, site.Centre) > site.Bound + r) continue;
                for (int k = 0; k <= n; k++)
                {
                    float u = k / (float)n;
                    Vector3 p = a + ab * u;
                    float tt = t - (1 - u) * HazardSweepDt;
                    if (HazardTouch(site, p, r, tt, out Vector3 normal))
                    {
                        push = normal.sqrMagnitude > 1e-6f ? normal.normalized : (len > 1e-4f ? -ab / len : Vector3.up);
                        index = si;
                        return true;
                    }
                }
            }
            return false;
        }

        // CONTRACT: true when a sphere of radius r at p touches no hazard posed at time t. Bots plan their line with it.
        internal bool HazardClear(Vector3 p, float r, float t)
        {
            for (int si = 0; si < hazardSites.Count; si++)
            {
                var site = hazardSites[si];
                float reach = site.Bound + r;
                if ((p - site.Centre).sqrMagnitude > reach * reach) continue;
                if (HazardTouch(site, p, r, t, out _)) return false;
            }
            return true;
        }

        // CONTRACT: something hit hazard `index` at `at` (player when byPlayer): wobble, flash, clang.
        internal void HazardStruck(int index, Vector3 at, bool byPlayer)
        {
            if (index < 0 || index >= hazardSites.Count) return;
            var s = hazardSites[index];
            s.Wobble = 1;
            hazardSites[index] = s;
            if (!string.IsNullOrEmpty(s.Sound)) { SpeedModifierBus.RaiseSfx(s.Sound, root.position + at, byPlayer ? .9f : .45f); return; }
            if (music == null) return;
            float v = byPlayer ? .85f : .45f;
            Vector3 world = root.position + at;
            switch (s.Kind)
            {
                case HazardKind.Pick: music.PlayAt(SkyjackVoice.Pluck, 40, v, world); music.PlayAt(SkyjackVoice.Pluck, 47, v * .7f, world); break;
                case HazardKind.Metronome: music.PlayAt(SkyjackVoice.Bell, 84, v, world); music.PlayAt(SkyjackVoice.Hat, 60, v * .8f, world); break;
                case HazardKind.Sticks: music.PlayAt(SkyjackVoice.Snare, 60, v, world); music.PlayAt(SkyjackVoice.Crash, 60, v * .5f, world); break;
                case HazardKind.Mute: music.PlayAt(SkyjackVoice.Horn, 34, v, world); break;
                case HazardKind.Slide: music.PlayAt(SkyjackVoice.Horn, 41, v, world); music.PlayAt(SkyjackVoice.Horn, 40, v * .7f, world); break;
                case HazardKind.Hammers: music.PlayAt(SkyjackVoice.Piano, 33, v, world); music.PlayAt(SkyjackVoice.Piano, 34, v * .8f, world); break;
                default: music.PlayAt(SkyjackVoice.Organ, 36, v, world); music.PlayAt(SkyjackVoice.Organ, 37, v * .6f, world); break;
            }
        }

        bool HazardTouch(in HazardSite site, Vector3 p, float r, float t, out Vector3 normal)
        {
            normal = Vector3.zero;
            if (site.Broken > 0) return false;
            for (int i = site.First; i < site.First + site.Count; i++)
            {
                var part = hazardParts[i];
                if (part.Shapes.Length == 0 || part.To > 0 && !HazardExists(part, t)) continue;
                if (part.Move == HazardMove.Path)
                {
                    WayPose(part, HazardBeats(t) + part.Phase, out Vector3 at, out Quaternion turn);
                    if ((p - at).sqrMagnitude > (part.Bound + r) * (part.Bound + r)) continue;
                    Vector3 local = Quaternion.Inverse(turn) * (p - at);
                    foreach (var sh in part.Shapes)
                        if (HazardDistance(sh, local, out Vector3 n) <= r) { normal = turn * n; return true; }
                    continue;
                }
                float reach = part.Bound + Mathf.Max(Mathf.Abs(part.D0), Mathf.Abs(part.D1)) * 1.1f + r;
                if ((p - part.Pivot).sqrMagnitude > reach * reach) continue;
                HazardPose(part, t, out Vector3 pos, out Quaternion rot);
                Quaternion inv = Quaternion.Inverse(rot);
                Vector3 lp = inv * (p - pos);
                foreach (var sh in part.Shapes)
                    if (HazardDistance(sh, lp, out Vector3 n) <= r) { normal = rot * n; return true; }
            }
            return false;
        }

        // Distance from a part-local point to the shape surface (<= 0 inside) and the outward normal there.
        static float HazardDistance(in HazardShape s, Vector3 p, out Vector3 normal)
        {
            switch (s.Kind)
            {
                case 0:
                {
                    Vector3 ab = s.B - s.A;
                    float u = ab.sqrMagnitude > 1e-8f ? Mathf.Clamp01(Vector3.Dot(p - s.A, ab) / ab.sqrMagnitude) : 0;
                    Vector3 v = p - (s.A + ab * u);
                    float d = v.magnitude;
                    normal = d > 1e-5f ? v / d : Vector3.forward;
                    return d - s.R;
                }
                case 1:
                {
                    Vector3 l = p - s.A, q = new Vector3(Mathf.Abs(l.x) - s.B.x, Mathf.Abs(l.y) - s.B.y, Mathf.Abs(l.z) - s.B.z);
                    Vector3 o = Vector3.Max(q, Vector3.zero);
                    if (o.sqrMagnitude > 0)
                    {
                        normal = new Vector3(Mathf.Sign(l.x) * o.x, Mathf.Sign(l.y) * o.y, Mathf.Sign(l.z) * o.z).normalized;
                        return o.magnitude;
                    }
                    if (q.x >= q.y && q.x >= q.z) normal = new Vector3(Mathf.Sign(l.x), 0, 0);
                    else if (q.y >= q.z) normal = new Vector3(0, Mathf.Sign(l.y), 0);
                    else normal = new Vector3(0, 0, Mathf.Sign(l.z));
                    return Mathf.Max(q.x, Mathf.Max(q.y, q.z));
                }
                default:
                {
                    var q = new Vector2(p.x, p.y);
                    float rho = q.magnitude, zs = p.z >= 0 ? 1 : -1;
                    float gs = Mathf.Sin(s.Gap * Mathf.Deg2Rad), gc = Mathf.Cos(s.Gap * Mathf.Deg2Rad);
                    bool inGap = rho > 1e-5f && q.y / rho >= gc;
                    bool solid = rho <= s.Hub || (rho <= s.R && !inGap);
                    Vector2 c;
                    if (solid) c = q;
                    else
                    {
                        // Nearest solid point: the hub, the rim (outside the gap) or either cut edge.
                        Vector2 dir = rho > 1e-5f ? q / rho : Vector2.up;
                        c = dir * s.Hub;
                        float best = (q - c).sqrMagnitude;
                        if (!inGap) { Vector2 rim = dir * s.R; float d = (q - rim).sqrMagnitude; if (d < best) { best = d; c = rim; } }
                        for (int e = -1; e <= 1; e += 2)
                        {
                            var edge = new Vector2(e * gs, gc);
                            float u = Mathf.Clamp(Vector2.Dot(q, edge), s.Hub, s.R);
                            Vector2 pt = edge * u;
                            float d = (q - pt).sqrMagnitude;
                            if (d < best) { best = d; c = pt; }
                        }
                    }
                    float z = Mathf.Clamp(p.z, -s.H, s.H);
                    if (solid && Mathf.Abs(p.z) <= s.H) { normal = new Vector3(0, 0, zs); return Mathf.Abs(p.z) - s.H; }
                    Vector3 v = p - new Vector3(c.x, c.y, z);
                    float dist = v.magnitude;
                    normal = dist > 1e-5f ? v / dist : new Vector3(0, 0, zs);
                    return dist;
                }
            }
        }

        // ---------------------------------------------------------------- placement rules
        // Reach (contract): rivals sample the line at S - Reach, S - Reach/2, S, S + Reach/2, S + Reach, so it is set to
        // put samples on the moving parts (sticks at +-9 m, pipes at +-8 m).
        static float HazardReach(HazardKind kind)
        {
            switch (kind)
            {
                case HazardKind.Sticks: return 9;
                case HazardKind.Pipes: return 8;
                case HazardKind.Hammers: return 6;
                default: return 3;
            }
        }

        // Span: true half-length along the line that any moving part can reach (ring-plane rule, fairness scan).
        static float HazardSpan(HazardKind kind)
        {
            switch (kind)
            {
                case HazardKind.Sticks: return 11;
                case HazardKind.Pipes: return 13;
                case HazardKind.Hammers: return 14;
                case HazardKind.Metronome: return 4;
                default: return 3;
            }
        }

        static string HazardName(HazardKind kind)
        {
            switch (kind)
            {
                case HazardKind.Pick: return "PLECTRUM";
                case HazardKind.Metronome: return "METRONOME";
                case HazardKind.Sticks: return "DRUMSTICKS";
                case HazardKind.Mute: return "HORN MUTE";
                case HazardKind.Slide: return "TROMBONE";
                case HazardKind.Hammers: return "HAMMERS";
                default: return "ORGAN PIPE";
            }
        }

        static float HazardDelta(float a, float b)
        {
            float d = T.Wrap(a - b);
            return d > T.Length * .5f ? d - T.Length : d;
        }

        // Clear distance along the line from the moving parts (s +- reach) to the nearest ring plane.
        static float HazardRingGap(float s, float reach)
        {
            float best = float.MaxValue;
            foreach (float g in T.GateS) best = Mathf.Min(best, Mathf.Abs(HazardDelta(s, g)));
            return best - reach;
        }

        bool HazardNearGold(float s, float reach)
        {
            foreach (var g in Golds) if (Mathf.Abs(HazardDelta(s, g.S)) - reach < 18) return true;
            return false;
        }

        // No more than two sites in any 300 m of line: with s added, no three consecutive sites may span under 300 m.
        // The same instruments seen from the other side need their traps in other places: anchors are forward arc lengths.
        (HazardKind kind, float anchor, float phase)[] ReversedPlan()
        {
            float F(float forward) => T.Length - forward;
            float C(int point, float forward) => T.ControlS[point] - forward; // ControlS is already mirrored
            return new (HazardKind, float, float)[]
            {
                (HazardKind.Metronome, C(T.Harp, -210), 1.5f), (HazardKind.Pipes, C(T.OrganEnd, -40), .5f), (HazardKind.Pipes, C(T.Organ, 230), 2.5f),
                (HazardKind.Slide, C(T.Organ, 30), 0), (HazardKind.Hammers, F(PianoOut - 45), 1.3f), (HazardKind.Hammers, F(PianoIn + 60), .3f),
                (HazardKind.Slide, C(T.Keys, 130), 2), (HazardKind.Mute, C(T.HornIn, 520), 2), (HazardKind.Mute, C(T.HornIn, 180), 6),
                (HazardKind.Metronome, C(T.Cymbals, 150), .5f), (HazardKind.Sticks, C(T.Kick, 40), 1), (HazardKind.Sticks, C(T.Kick, -110), 3),
                (HazardKind.Slide, C(T.Chicane, 150), 3), (HazardKind.Pick, C(T.Guitar, 420), 0), (HazardKind.Pick, C(T.Guitar, 230), 2),
                (HazardKind.Pick, C(T.Guitar, 60), 1),
            };
        }

        static bool HazardRoomFor(List<float> placed, float s)
        {
            var all = new List<float>(placed) { s };
            if (all.Count < 3) return true;
            all.Sort();
            int n = all.Count;
            for (int i = 0; i < n; i++)
            {
                float span = all[(i + 2) % n] - all[i];
                if (i + 2 >= n) span += T.Length;
                if (span < 300) return false;
            }
            return true;
        }

        // ---------------------------------------------------------------- self-check
        // Per site: name, S, clear distance from the moving parts to the nearest ring plane and gold ring, and a fairness
        // scan over two full cycles (every 1/30 s) of a 1.5 m grid inside the ring radius on planes every <= 3 m across
        // the parts' span (S - span .. S + span, which includes S and S +- Reach).
        // "clear" = fraction of grid points HazardClear(p, 0.6, t) passes (min, mean); "open" = share of time the whole
        // plane is clear (worst plane); "hole" = share of time a sphere 7 m across (6 m in the horn) fits somewhere in
        // the plane (worst plane). Fair when every plane has open >= 50% or hole = 100%.
        // "blind" = chance that a pilot holding the line at 50 m/s, arriving at a random moment, touches a part.
        // Then each part's probes: a point inside must hit (HazardSweep), a point 1 m outside must miss.
        internal string HazardsReport()
        {
            var watch = System.Diagnostics.Stopwatch.StartNew();
            var sb = new StringBuilder();
            sb.AppendLine("HAZARDS " + Hazards.Count + " sites, " + hazardParts.Count + " moving parts");
            int verts = 0;
            foreach (var part in hazardParts) verts += part.Shape.GetComponent<MeshFilter>().sharedMesh.vertexCount;
            foreach (var t in hazardStatics) verts += t.GetComponent<MeshFilter>().sharedMesh.vertexCount;
            sb.AppendLine("  vertices " + verts + " (moving " + (verts - HazardStaticVerts()) + ", static " + HazardStaticVerts() + ") in "
                + (hazardParts.Count + hazardStatics.Count) + " meshes, build " + hazardBuildMs.ToString("0.0") + " ms, stand boxes carved " + hazardCarved);
            foreach (string skip in hazardSkipped) sb.AppendLine("  skipped " + skip);
            int unfair = 0, probeFail = 0;
            float minClear = 1;
            for (int i = 0; i < Hazards.Count; i++)
            {
                var h = Hazards[i];
                var site = hazardSites[i];
                float period = 0;
                for (int k = site.First; k < site.First + site.Count; k++)
                    period = Mathf.Max(period, hazardParts[k].Period);
                float cycle = 2 * period * HazardBeatSeconds, half = HazardSpan(site.Kind);
                float ring = T.GateRadius(h.S), hole = ring < 11 ? 3 : 3.5f;
                float cMin = 1, cSum = 0, worstOpen = 1, worstHole = 1; int samples = 0;
                int planes = Mathf.CeilToInt(2 * half / 3) + 1;
                for (int plane = 0; plane < planes; plane++)
                {
                    float s = h.S - half + 2 * half * plane / (planes - 1);
                    Vector3 o = T.At(s), right = T.Right(s), up = T.Up(s);
                    var grid = new List<Vector3>();
                    var inner = new List<Vector3>();
                    for (float gx = -ring; gx <= ring; gx += 1.5f)
                        for (float gy = -ring; gy <= ring; gy += 1.5f)
                        {
                            float rr = gx * gx + gy * gy;
                            if (rr > ring * ring) continue;
                            Vector3 p = o + right * gx + up * gy;
                            grid.Add(p);
                            if (rr <= (ring - hole) * (ring - hole)) inner.Add(p);
                        }
                    int open = 0, holes = 0, times = 0;
                    for (float t = 0; t < cycle; t += 1f / 30)
                    {
                        int clear = 0;
                        foreach (var p in grid) if (HazardClear(p, .6f, t)) clear++;
                        float f = clear / (float)grid.Count;
                        cMin = Mathf.Min(cMin, f); cSum += f; samples++;
                        if (clear == grid.Count) open++;
                        foreach (var p in inner) if (HazardClear(p, hole, t)) { holes++; break; }
                        times++;
                    }
                    worstOpen = Mathf.Min(worstOpen, open / (float)times);
                    worstHole = Mathf.Min(worstHole, holes / (float)times);
                }
                // Blind line pilot at 50 m/s through the whole span, arriving every 1/30 s across the cycle.
                int blindHits = 0, blindRuns = 0;
                for (float t0 = 0; t0 < cycle; t0 += 1f / 30)
                {
                    bool hit = false;
                    for (float x = -half - 3; x <= half + 3 && !hit; x += .5f)
                        if (!HazardClear(T.At(h.S + x), .65f, t0 + (x + half + 3) / 50)) hit = true;
                    if (hit) blindHits++;
                    blindRuns++;
                }
                bool fair = worstOpen >= .5f || worstHole >= .999f;
                if (!fair) unfair++;
                minClear = Mathf.Min(minClear, cMin);
                float goldGap = float.MaxValue;
                foreach (var g in Golds) goldGap = Mathf.Min(goldGap, Mathf.Abs(HazardDelta(h.S, g.S)) - half);
                // Probes at a few times across the cycle.
                int probes = 0, fails = 0;
                for (int k = site.First; k < site.First + site.Count; k++)
                {
                    var part = hazardParts[k];
                    for (int j = 0; j < 4; j++)
                    {
                        float t = j * period * HazardBeatSeconds / 4 + .11f;
                        HazardPose(part, t, out Vector3 pos, out Quaternion rot);
                        Vector3 pin = pos + rot * part.ProbeIn, pout = pos + rot * part.ProbeOut;
                        bool hit = HazardSweep(pin, pin, .05f, t, out _, out int idx) && idx == i;
                        bool miss = !HazardSweep(pout, pout, .05f, t, out _, out _) && HazardClear(pout, .05f, t);
                        probes += 2;
                        if (!hit) fails++;
                        if (!miss) fails++;
                    }
                }
                probeFail += fails;
                sb.AppendLine("  " + (i + 1).ToString().PadLeft(2) + " " + h.Name.PadRight(11) + " S " + h.S.ToString("0").PadLeft(4)
                    + "  reach " + h.Reach.ToString("0") + "  ring gap " + HazardRingGap(h.S, half).ToString("0") + " m"
                    + (goldGap < 1e6f ? "  gold gap " + goldGap.ToString("0") + " m" : "")
                    + "  clear min " + cMin.ToString("0.00") + " mean " + (cSum / Mathf.Max(1, samples)).ToString("0.00")
                    + "  open " + (worstOpen * 100).ToString("0") + "%  hole" + (hole * 2).ToString("0") + " " + (worstHole * 100).ToString("0") + "%"
                    + "  blind " + (blindHits * 100f / Mathf.Max(1, blindRuns)).ToString("0") + "%"
                    + "  probes " + (probes - fails) + "/" + probes + (site.Carved > 0 ? "  carved " + site.Carved : "") + (fair ? "  FAIR" : "  CHECK"));
            }
            // Spacing: the most sites in any 300 m window.
            int most = 0;
            foreach (var a in Hazards)
            {
                int c = 0;
                foreach (var b in Hazards) { float d = T.Wrap(b.S - a.S); if (d < 300) c++; }
                most = Mathf.Max(most, c);
            }
            sb.AppendLine("  most sites in any 300 m: " + most + "; first site at S " + (Hazards.Count > 0 ? Hazards[0].S.ToString("0") : "-")
                + " (ring 4 at " + T.GateS[Mathf.Min(3, T.GateS.Length - 1)].ToString("0") + ")");
            sb.AppendLine("  min clear fraction " + minClear.ToString("0.00") + "; unfair sites " + unfair + "; probe failures " + probeFail
                + "; report took " + watch.Elapsed.TotalMilliseconds.ToString("0") + " ms");
            return sb.ToString();
        }
    }
}
#endif
