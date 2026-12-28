#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>The coach: what two hands can take hold of (an oyster's handle, a valve wheel, a sock); and for the test players where to swim and what to do there.</summary>
    internal sealed partial class DeepCuts
    {
        // ---------------------------------------------------------------- what hands can hold: 1 pull, 2 turn, 3 pull three times

        int grab, tugs; string grabbed; Vector3 grabAt; float grabYaw, mine, told, spun, tugged; readonly bool[] holds = new bool[2]; readonly Vector3[] held = new Vector3[2];
        void Grab(int kind, int yaw, Vector3 at, string prop) { if (kind == 0) { grab = 0; holds[0] = holds[1] = false; return; } grab = kind; grabbed = prop; grabAt = at; grabYaw = yaw; share = mine = told = spun = 0f; tugs = 0; holds[0] = holds[1] = false; }
        Vector3 Out_ { get { return Quaternion.Euler(0f, grabYaw, 0f) * Vector3.forward; } }
        /// <summary>Where a hand takes hold.</summary>
        Vector3 Handle(int hand) { Prop p; props.TryGetValue(grabbed, out p); var rig = p == null ? null : p.Rig; if (grab == 1) return rig != null && rig.Model.Points.ContainsKey("handle") ? rig.Point("handle") : grabAt + Out_ * .3f + Vector3.up * .5f; if (grab == 2) return rig != null && rig.Model.Points.ContainsKey("hub") ? rig.Point("hub") : grabAt; string g = hand == 0 ? "gripL" : "gripR"; return rig != null && rig.Model.Points.ContainsKey(g) ? rig.Point(g) : grabAt + Vector3.up * .3f; }
        void Hands_(float dt)
        {
            told -= dt; tugged = Mathf.Max(0f, tugged - dt); PitBody who = null; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; if (b is PitPuppet) { if (Vector3.Distance(b.Chest, grabAt) < 2.2f) { mine += dt * (.22f + .2f * Skill(b)); who = b; } continue; } var you = b as PitSelf; if (you == null) continue; for (int h = 0; h < 2; h++)
                {
                    var hand = you.Hands[h]; var at = Handle(h); float far = Vector3.Distance(hand.At, at), near = grab == 2 ? .72f : grab == 3 ? .8f : .5f; if (hand.Grip < .5f || far > near + .75f) { holds[h] = false; continue; } var rel = hand.At - b.Chest; if (!holds[h]) { if (far < near) { holds[h] = true; held[h] = grab == 2 ? hand.At - at : rel; PitSelf.Buzz(h, .5f, .06f); } continue; }
                    if (grab == 2) { var axis = Out_; Vector3 a = Vector3.ProjectOnPlane(held[h], axis), c = Vector3.ProjectOnPlane(hand.At - at, axis); held[h] = hand.At - at; if (a.magnitude < .08f || c.magnitude < .08f) continue; float turn = Vector3.SignedAngle(a, c, axis); if (Mathf.Abs(turn) > 70f) continue; mine += Mathf.Abs(turn) / 330f; spun += turn; } else { float pull = Vector3.Dot(rel - held[h], (b.Chest - at).normalized); held[h] = rel; if (pull > 0f) mine += pull / (grab == 1 ? .4f : 1.7f); }
                    who = b; if (mine > .004f && (int)(Run.Clock * 14f) != (int)((Run.Clock - dt) * 14f)) PitSelf.Buzz(h, .25f, .03f);
                }
            }
            if (who != null && mine > .001f && told <= 0f) { told = .1f; Request("pull", Mathf.Max(1, Mathf.RoundToInt(mine * 1000f)), grabAt, "", who); mine = 0f; }
            Prop p; if (Run.Quiet || !props.TryGetValue(grabbed, out p) || p.Rig == null) return; if (grab == 2) { p.Rig.Root.SetPositionAndRotation(p.At, Quaternion.Euler(0f, p.Yaw, 0f)); p.Rig.Root.RotateAround(Handle(0), Out_, turned2 = Mathf.Lerp(turned2, share * 330f * (spun < 0f ? -1f : 1f), 1f - Mathf.Exp(-9f * dt))); } else { float shake = tugged > 0f ? .02f : 0f; p.Rig.Root.position = p.At + Out_ * (grab == 3 ? .35f * share : 0f) + Vector3.up * (grab == 3 ? .5f * share : 0f) + new Vector3(Mathf.Sin(Run.Clock * 60f), Mathf.Cos(Run.Clock * 47f), 0f) * shake; }
        }
        float turned2;
        /// <summary>Somebody pulled: noises, bubbles, and the sock lets go a little with every third.</summary>
        void Tug(int by) { tugged = .25f; if (Run.Quiet) return; Prop p; props.TryGetValue(grabbed ?? "", out p); if (grab == 3) { if (p != null && p.Rig != null && p.Rig.Base != "pull") p.Rig.SetBase("pull", .3f); int n = (int)(share * 3f + .001f); if (n > tugs) { tugs = n; Run.Sound.Play("sock_pull", grabAt, 1f); Run.Fx.Burst(PitBit.Ring, grabAt, 24, 5f, .2f, 1.6f, foam, -3f, Vector3.up); Prop w; if (props.TryGetValue("whale", out w) && w.Rig != null) w.Rig.Play("struggle", 1.3f); } } else if ((int)(share * 6f) != tugs) { tugs = (int)(share * 6f); Run.Sound.Play(grab == 2 ? "wheel_turn" : "oyster_creak", grabAt, .8f); Run.Fx.Burst(PitBit.Ring, Handle(1), 5, 1.5f, .07f, .9f, foam, -2f); } }
        void DrawGrab(PitFx fx, float beat)
        {
            for (int h = 0; h < (grab == 3 ? 2 : 1); h++)
            {
                var at = Handle(h); var eye = (Run.Eye - at).normalized; Face(fx, at + eye * .15f, grab == 2 ? .62f + .06f * beat : .34f + .05f * beat, PitBit.Ring, Fade(gold, holds[0] || holds[1] ? .5f : 1f));
                if (grab == 2) { for (int i = 0; i < 6; i++) { float a = Run.Clock * 1.7f + i * Mathf.PI / 3f; var q = Quaternion.Euler(0f, grabYaw, 0f); Vector3 r = q * Vector3.right, d = r * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a), t = -r * Mathf.Sin(a) + Vector3.up * Mathf.Cos(a); var c = at + d * .62f + Out_ * .16f; d *= .12f; t *= .12f; fx.Quad(c - d - t, c - d + t, c + d + t, c + d - t, PitBit.Chevron, gold); } }
                else { var way = (Run.Eye + Vector3.down * .3f - at); float far = Mathf.Min(1.1f, way.magnitude * .7f); way.Normalize(); var s = Vector3.Cross(way, Run.Gaze * Vector3.forward); if (s.sqrMagnitude < .05f) s = Run.Gaze * Vector3.right; s = s.normalized * .11f; for (int i = 0; i < 3; i++) { float k = Mathf.Repeat(Run.Clock * .9f + i / 3f, 1f); var c = at + way * (.1f + far * k) + Vector3.up * .12f; var l = way * .11f; fx.Quad(c - s - l, c - s + l, c + s + l, c + s - l, PitBit.Chevron, Fade(gold, Mathf.Sin(k * Mathf.PI))); } }
            }
            if (share <= 0f) return; var m = Handle(0) + Vector3.up * (grab == 2 ? .85f : .6f); var x = PitNav.Flat(Run.Gaze * Vector3.right).normalized; var near = (Run.Eye - m).normalized * .02f; fx.Fill(m - x * .42f - Vector3.up * .06f, m - x * .42f + Vector3.up * .06f, m + x * .42f + Vector3.up * .06f, m + x * .42f - Vector3.up * .06f, new Color(.08f, .05f, .12f, .95f)); fx.Fill(m + near - x * .4f - Vector3.up * .04f, m + near - x * .4f + Vector3.up * .04f, m + near + x * (.8f * share - .4f) + Vector3.up * .04f, m + near + x * (.8f * share - .4f) - Vector3.up * .04f, gold);
        }

        // ---------------------------------------------------------------- test players

        /// <summary>A puppet of the lab, or the real rig while a test plays it.</summary>
        static bool Fake(PitBody b) { return b is PitPuppet || PitTest.Driving && b is PitSelf; }
        static float Skill(PitBody b) { var p = b as PitPuppet; return p == null || p.Pilot == null ? .6f : p.Pilot.Skill; }
        /// <summary>The real rig does it with its own hands: where they are to be now, and whether they close. false: nothing to hold here.</summary>
        internal bool Job(PitSelf you, float clock, Vector3[] at, float[] grip)
        {
            if (grab == 0 || Vector3.Distance(you.Chest, grabAt) > 2.1f) return false; for (int h = 0; h < 2; h++) { var from = Handle(h); if (grab == 2) { float c = Mathf.Repeat(clock + h * .7f, 1.4f), a = Mathf.Lerp(-1.3f, 1.3f, Mathf.Clamp01((c - .3f) / .8f)) + (h == 0 ? Mathf.PI : 0f); var q = Quaternion.Euler(0f, grabYaw, 0f); at[h] = from + q * new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * .34f; grip[h] = c > .25f && c < 1.12f ? 1f : 0f; } else { float c = Mathf.Repeat(clock, 1.3f); at[h] = from + (you.Chest - from).normalized * (.5f * Mathf.Clamp01((c - .4f) / .55f)); grip[h] = c > .3f && c < .98f ? 1f : 0f; } } return true;
        }
        internal Vector3? Hold_ { get { return grab == 0 ? (Vector3?)null : grabAt; } }
        readonly int[] pilotAt = { -1, -1, -1, -1 }; /* each its own: one note for all sent three puppets back and forth in a doorway */ float dry;
        void Coach(float dt)
        {
            // The hole in the pier: a puppet steps in; the real rig has to fall in by itself, or the log says that it could not.
            if (Here != "01" || !Has(PitPowers.Swim) || !Errand.HasValue) { dry = 0f; return; } var hole = Place("hole"); if ((Errand.Value - hole).sqrMagnitude > .1f) return; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || !Fake(b) || Run.Water.Wet(b.Chest)) continue; float far = PitNav.Flat(b.Feet - hole).magnitude; if (b is PitPuppet ? far < 2.2f : far < 3f && (dry += dt) > 9f) { if (b is PitSelf) Debug.Log("DEEP LEG hole NOT by itself, stood at " + (b.Feet - PitStage.Home).ToString("0.0")); dry = 0f; b.Place(new Vector3(hole.x, Run.Water.Top - 2f, hole.z), 0f); } }
        }
        internal override Vector3? PilotGoal(PitBody b)
        {
            if (RoomNow < 0) return null; if (Bound < 0) { if (Here == "05" && !Errand.HasValue) foreach (var f in Run.Foes) if (!f.Dead && f.Brain is PearlClutcher && Vector3.Distance(b.Chest, f.Pos) > 16f) return f.Pos + (b.Chest - f.Pos).normalized * 13f; /* over to the singer, also while she is shut */ return Errand; } Vector3 at, exit; float yaw; if (!Run.Floor.Mark(Bound, "start1", out at, out yaw)) at = Run.Floor.Rooms[Bound].Middle; if (Bound == RoomNow || Run.Floor.RoomAt(b.Feet) == Bound || !Spot("exit", out exit, out yaw)) return at; return PitNav.Flat(b.Feet - exit).magnitude < 1.9f && Mathf.Abs(b.Feet.y - exit.y) < 2.6f || pilotAt[b.Index & 3] == Bound ? Through(b, at) : exit;
        }
        /// <summary>Out: to the middle of the door, a good step past it, and only then on to the place in the next room.</summary>
        Vector3 Through(PitBody b, Vector3 at)
        {
            pilotAt[b.Index & 3] = Bound; var d = Run.Floor.DoorBetween(RoomNow, Bound); if (d == null) return at; Vector3 exit; float yaw; Spot("exit", out exit, out yaw); var way = Quaternion.Euler(0f, d.Yaw, 0f) * Vector3.forward; if (Vector3.Dot(way, PitNav.Flat(d.At - exit)) < 0f) way = -way; var mid = d.At + Vector3.up * .4f; float past = Vector3.Dot(b.Feet - d.At, way), aside = PitNav.Flat(b.Feet - d.At - way * past).magnitude;
            if (past < -.9f && aside > .5f) return mid - way * 1.2f; return past < 1.4f ? mid + way * 2.4f : at;
        }
        internal override Vector3? PilotMust(PitBody b)
        {
            if (RoomNow < 0 || Bound >= 0) return null; string here = Here; if (here == "07" && JellyRoll.Dance || here == "09" && grab > 0) return Errand ?? grabAt; if (here == "06" && Errand.HasValue && Vector3.Distance(b.Chest, Errand.Value) > (gift.HasValue ? 1f : 4f)) return Errand; if (here != "05" && here != "10") return null;
            foreach (var f in Run.Foes) { if (f.Dead) continue; var her = f.Brain as PearlClutcher; if (her != null) { int way = her.Escape(b); if (way != 0 && Skill(b) > .25f) return b.Chest + Vector3.up * (3f * way); } var him = f.Brain as Angler; if (him != null && him.Sucks) { var d = b.Chest - f.Rig.Point("mouth"); if (d.magnitude < 22f) return b.Chest + d.normalized * 6f; } } return null;
        }
        internal override Vector3? PilotLook(PitBody b) { return gazeFor > 0f ? gazeAt : (Vector3?)null; }
    }
}
#endif
