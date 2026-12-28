#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>Words the foes of floor 1 share: weak spots that remember they were hit, a push that is no wound, a ride along a clip, and stealing.</summary>
    internal abstract class Floor1Brain : PitBrain
    {
        bool weakNow; protected int LastShape = -1;
        /// <summary>The state a shape's "when" speaks of; outside of it a weak spot is only skin (or armor, if the foe says so).</summary>
        protected virtual PitHitKind Closed(PitHitKind kind) { return kind == PitHitKind.Weak ? PitHitKind.Body : kind; }
        protected virtual bool Bare { get { return Me.Is(PitMood.Open); } }
        internal override PitHitKind Skin(int shape, PitHitKind kind) { LastShape = shape; var k = Me.Is(PitMood.Safe) ? PitHitKind.Armor : Bare ? kind : Closed(kind); weakNow = k == PitHitKind.Weak; return k; }
        /// <summary>Host, inside Taken: did this blow land on a weak spot? A friend's blow comes without its shape, then the place tells.</summary>
        protected bool OnWeak(Vector3 at, string point, float near) { bool yes = weakNow; weakNow = false; if (yes) return true; Vector3 p; return Me.Rig.TryPoint(point, out p) && (p - at).magnitude < near * Me.Scale; }

        /// <summary>Moves an owned body without hurting it: wind, suction, a belt.</summary>
        internal static void Shove(PitBody b, Vector3 v) { if (!b.Owned || !b.Standing || v.sqrMagnitude < 1e-6f) return; var self = b as PitSelf; if (self != null) { SpeedModifierBus.RaiseVelocityImpulse(v.normalized, v.magnitude); return; } var p = b as PitPuppet; if (p != null) p.Push += v; }
        protected static readonly Color Red = new Color(1f, .22f, .15f), Gold = new Color(1f, .82f, .2f), Pink = new Color(1f, .35f, .7f), Dusty = new Color(.75f, .7f, .62f, .8f);

        /// <summary>Is this machine's rig in that clip right now?</summary>
        protected bool In(string clip) { return !Me.Dead && Me.Rig.Action == clip; }
        /// <summary>Plays a clip that carries the body itself (a jump) and walks it along the floor until the clip's event comes.</summary>
        protected IEnumerator Ride(string clip, Vector3 to, string until, float rate = 1f)
        {
            int c = Me.Model.Clip(clip); if (c < 0) yield break; float left = Mathf.Max(.15f, Me.Model.Clips[c].EventAt(until, .3f) / rate); var way = PitNav.Flat(to - Me.Pos) / left; Me.Act(clip, rate, false, to); Me.Vel = way;
            for (; left > 0f; left -= Dt) { Me.Go(way); Me.Face(to); yield return null; } Me.Vel = Vector3.zero; for (float t = 0f; t < 1.5f && Me.Rig.Action == clip; t += Dt) yield return null;
        }
        /// <summary>A jump that asks nobody: out of a dryer, off a shelf.</summary>
        protected IEnumerator Out(Vector3 to, float high, float seconds, string clip)
        {
            var from = Me.Pos; if (clip != null && Me.Model.Has(clip)) Me.Act(clip, 1f, true, to); Me.Set(PitMood.Air, true); for (float t = 0f; t < seconds; t += Dt) { float k = t / seconds; var p = Vector3.Lerp(from, to, k); p.y += high * 4f * k * (1f - k); Me.Vel = Me.Want = Vector3.zero; Me.Pos = p; Me.Face(to + (to - from)); yield return null; } Me.Pos = to; Me.Set(PitMood.Air, false); Me.Rest();
        }
        /// <summary>The way this foe looks, as far as there is floor (up to most meters).</summary>
        protected Vector3 Along(float yaw, float most) { var way = Quaternion.Euler(0, yaw, 0) * Vector3.forward; var at = Me.Pos; for (float d = .5f; d <= most; d += .5f) { var p = Run.OnFloor(Me.Pos + way * d); if (!Run.Floor.Nav.Walkable(p, 1.4f)) { if (d > 1f) break; continue; } at = p; } return at; }
        /// <summary>One big hop, for any foe that got shoved up on a crate, or whose player stands on a shelf and thinks that helps.</summary>
        internal static IEnumerator Hop(PitFoe f, Vector3 to)
        {
            var from = f.Pos; float far = PitNav.Flat(to - from).magnitude, time = .5f + far * .055f, up = 1.2f + Mathf.Max(0f, to.y - from.y) * .8f; f.Set(PitMood.Hot, false); f.Vel = f.Want = Vector3.zero; for (float t = 0f; t < .25f; t += 1f / 30f) { f.Face(to); yield return null; } f.Set(PitMood.Air, true);
            for (float t = 0f; t < time; t += 1f / 30f) { float k = t / time; var p = Vector3.Lerp(from, to, k); p.y += up * 4f * k * (1f - k); f.Vel = f.Want = Vector3.zero; f.Pos = p; f.Face(to + (to - from)); yield return null; } f.Pos = to; f.Set(PitMood.Air, false);
        }
        protected bool Alone(string but) { foreach (var f in Run.Foes) if (!f.Dead && f != Me && f.Kind != but) return false; return true; }
        protected int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }

        // ---- thieves
        /// <summary>What can be stolen, by number, because friends tell each other numbers.</summary>
        internal static readonly string[] Goods = { "gun:px4", "gun:m1014", "gun:uzis", "gun:mp5", "gun:p90", "gun:vec", "gun:pump12", "gun:katana", "gun:cx4", "gun:awp", "gun:smaw", "axe", "brolly", "shirtgun", "pan", "cleaver", "hotsauce", "records", "theremin", "micdrop", "tuningfork", "raygun_echo", "drink",
            /* 0.5.1: every gun and every tool there is; new ones only at the end, the numbers go to friends */ "gun:1911", "gun:magnum", "gun:hand50", "gun:tec9", "gun:lever", "gun:dt11", "gun:drum12", "gun:matadors", "gun:fal", "gun:spr", "gun:s85", "gun:xbow", "gun:m60", "gun:gl40", "gun:ump", "gun:mp9", "gun:mk18", "gun:akm", "gun:rfb", "gun:hyper2", "gun:scorch", "gun:drum45", "gun:mg338", "gun:excalibur", "gun:cyberblade", "gun:knife", "gun:amr50", "shovel", "chainguitar", "jackhammer" };
        /// <summary>Takes what a body holds (or carries) out of its hands; -1: nothing there that a thief can carry, then nothing is taken. Only where the body is owned.</summary>
        internal static int Steal(PitBody b)
        {
            if (!b.Owned || !Carries(b)) return -1; var you = b as PitSelf; return Array.IndexOf(Goods, you != null ? you.Tools.Rob(what => Array.IndexOf(Goods, what) >= 0) : b.Lose());
        }
        internal static bool Carries(PitBody b) { var self = b as PitSelf; if (self != null) return self.Tools.Bag.Count > 0; var man = b as PitPuppet; return man == null || man.Pilot != null && man.Pilot.Bag.Trim() != "*fists"; }
    }
}
#endif
