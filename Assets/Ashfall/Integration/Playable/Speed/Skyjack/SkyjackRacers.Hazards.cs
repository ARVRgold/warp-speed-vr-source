#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // v0.2.6: rivals against the moving hazards (SkyjackWorld.Hazards). Approaching a hazard (from 110 m), a rival
    // samples a grid of lines through it at the times it will be there (hazard poses are a pure function of the world
    // clock) and steers for the nearest clear one it can reach in time, re-planning 4 times a second. Sometimes it
    // misreads the hazard (BASS often; TREBLE seldom) and holds its line instead. Contact costs 70% of its speed.
    // 0.3.0: a rival after a gold ring looks out too (it used to fly through anything on the way), and when no line is clear
    // at its speed it eases off and lets the hazard go by.
    internal sealed partial class SkyjackRacers
    {
        internal SkyjackWorld World;
        internal int RivalBonks { get; private set; }
        internal readonly int[] SiteBonks = new int[64];
        const float HazardCraft = 1.4f, PlanFar = 110;
        const float ManyHazards = 11;                              // from here on misreads are counted per race, not per hazard
        static readonly float[] EaseOff = { 1, .84f, .7f };
        static readonly float[] PlanLats = { 0, -3, 3, -6, 6, -8.5f, 8.5f };
        static readonly float[] PlanVerts = { 0, -2.5f, 2.5f, -5, 5, -7.5f, 7.5f };

        // Next hazard site whose near edge is 0-110 m ahead of w, or -1.
        int HazardAhead(float w, out float ahead)
        {
            ahead = float.MaxValue;
            int best = -1;
            var list = World.Hazards;
            for (int k = 0; k < list.Count; k++)
            {
                float d = T.Wrap(list[k].S - list[k].Reach - w);
                if (d > T.Length * .5f) d -= T.Length; // just entered it: still "ahead" until its far edge passes
                if (d < -2 * list[k].Reach || d > PlanFar) continue;
                if (d < ahead) { ahead = d; best = k; }
            }
            return best;
        }

        // True while a plan for a hazard ahead is active (r.PlanLat / r.PlanVert hold the line). Re-plans 4 times a second
        // from wherever the rival is, so changes of speed (drafts, bends, hits) keep its timing honest.
        bool HazardPlan(Racer r, float w, float limit, float dt)
        {
            if (World == null || World.Hazards.Count == 0) return false;
            int k = HazardAhead(w, out float ahead);
            if (k < 0) { r.PlanSite = -1; r.PlanPace = 0; return false; }
            if (r.PlanSite != k)
            {
                r.PlanSite = k; r.PlanNext = r.PlanPace = r.GoldNext = 0;
                // A misread is decided once per hazard: the rival holds whatever line it is on and takes its chances.
                r.PlanMisread = Rand(0, 1) < r.Mistakes * Mathf.Min(1, ManyHazards / World.Hazards.Count);
                r.PlanLat = r.Lat; r.PlanVert = r.Vert;
            }
            if (!r.PlanMisread && (r.PlanNext -= dt) <= 0)
            {
                r.PlanNext = .25f;
                float now = Mathf.Max(r.Speed, 12);
                Vector2 line = BestLine(w, r.PlanPace > 0 ? r.PlanPace : now, r.Lat, r.Vert, k, ahead, limit, out bool clear);
                for (int e = r.PlanPace > 0 ? 0 : 1; e < EaseOff.Length && !clear; e++)
                {
                    Vector2 later = BestLine(w, now * EaseOff[e], r.Lat, r.Vert, k, ahead, limit, out clear);
                    r.PlanPace = clear && e > 0 ? now * EaseOff[e] : 0;
                    if (clear) line = later;
                }
                r.PlanLat = line.x; r.PlanVert = line.y;
            }
            return true;
        }

        // Is the way to this gold ring clear of the hazard ahead, moving over at 9 m/s as Drive does? Looked at ten times a second.
        bool GoldClear(Racer r, float w, int gold, float dt)
        {
            if ((r.GoldNext -= dt) > 0) return r.GoldOpen;
            r.GoldNext = .1f; r.GoldOpen = false;
            var g = golds[gold]; var h = World.Hazards[r.PlanSite];
            float speed = Mathf.Max(r.Speed, 12), far = T.Wrap(h.S + h.Reach - w);
            if (far > T.Length * .5f) far = 0; // already past it
            far = Mathf.Min(far, T.Wrap(g.S - w));
            for (float along = 0; along <= far; along += 2)
            {
                float t = along / speed;
                if (!World.HazardClear(T.Offset(w + along, Mathf.MoveTowards(r.Lat, g.Lat, 9 * t), Mathf.MoveTowards(r.Vert, g.Vert, 9 * t)), HazardCraft + .5f, World.Clock + t)) return false;
            }
            return r.GoldOpen = true;
        }

        // The nearest clear line through hazard k that can be reached before its near edge (lateral rate ~9 m/s);
        // failing that the nearest clear line at all; failing that the current line.
        Vector2 BestLine(float w, float speed, float lat, float vert, int k, float ahead, float limit, out bool clear)
        {
            var h = World.Hazards[k];
            float time = Mathf.Max(.05f, ahead / speed), reach = 8.5f * time + .8f;
            float bestD = float.MaxValue, farD = float.MaxValue;
            Vector2 best = new Vector2(lat, vert), far = best;
            bool found = false, foundFar = false;
            for (int c = -1; c < PlanLats.Length * PlanVerts.Length; c++)
            {
                float cl = c < 0 ? lat : PlanLats[c % PlanLats.Length], cv = c < 0 ? vert : PlanVerts[c / PlanLats.Length];
                if (c >= 0 && new Vector2(cl, cv).magnitude > limit) continue;
                float d = new Vector2(cl - lat, cv - vert).magnitude;
                bool reachable = d <= reach;
                if (reachable ? d >= bestD : (found || d >= farD)) continue;
                if (!LineClear(w, speed, h, cl, cv)) continue;
                if (reachable) { bestD = d; best = new Vector2(cl, cv); found = true; if (c < 0) break; }
                else { farD = d; far = new Vector2(cl, cv); foundFar = true; }
            }
            clear = found || foundFar;
            return found ? best : foundFar ? far : new Vector2(lat, vert);
        }

        // Clear all through the hazard's span (every 2 m) at the times this line gets there, with half a metre to spare.
        bool LineClear(float w, float speed, SkyjackWorld.Hazard h, float lat, float vert)
        {
            float now = World.Clock;
            int n = Mathf.Max(2, Mathf.CeilToInt(2 * h.Reach / 2f));
            for (int j = 0; j <= n; j++)
            {
                float s = h.S - h.Reach + 2 * h.Reach * j / n;
                float along = T.Wrap(s - w);
                if (along > T.Length * .5f) continue; // already behind this sample
                if (!World.HazardClear(T.Offset(s, lat, vert), HazardCraft + .5f, now + along / speed)) return false;
            }
            return true;
        }

        // Smoke-test pilot: the nearest clear (lat, vert) line through the next hazard ahead of w, or (lat, vert) itself.
        internal Vector2 PilotLine(float w, float speed, float lat, float vert, out bool planning)
        {
            planning = false;
            if (World == null || World.Hazards.Count == 0) return new Vector2(lat, vert);
            int k = HazardAhead(w, out float ahead);
            if (k < 0 || ahead > 90) return new Vector2(lat, vert);
            planning = true;
            return BestLine(w, Mathf.Max(speed, 12), lat, vert, k, ahead, 10, out _);
        }

        // Contact this frame (moving from PrevPosition to Position).
        void HazardContact(Racer r)
        {
            if (World == null || r.HazardImmune > 0 || r.Warp > 0 || World.Hazards.Count == 0) return;
            if (!World.HazardSweep(r.PrevPosition, r.Position, HazardCraft, World.Clock, out Vector3 push, out int index)) return;
            r.HazardImmune = 1.2f;
            r.Speed *= .3f; r.Slow = Mathf.Max(r.Slow, 1.2f); r.Spin = 540;
            float w = T.Wrap(r.Progress);
            r.Lat += Vector3.Dot(push, T.Right(w)) * 2.5f; r.Vert += Vector3.Dot(push, T.Up(w)) * 2.5f;
            r.LatTarget = r.Lat; r.VertTarget = r.Vert; r.Hold = .6f;
            r.Bonks++; RivalBonks++;
            if (index >= 0 && index < SiteBonks.Length) SiteBonks[index]++;
            Burst(r.Index, r.Position, r.Forward * r.Speed, 6, 8);
            World.HazardStruck(index, r.Position, false);
            NetSay(SkyjackNetEventKind.Bonk, r, index);
            Cued?.Invoke(r, Cue.Bonked);
        }
    }
}
#endif
