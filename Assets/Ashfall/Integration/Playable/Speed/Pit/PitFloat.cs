#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// Floor 6: no gravity. Technically it is water one cannot see (PitWater.Space): all that already works in three directions down there (test players, arrows, foes that hang by their middle, things that stay where they are let go) works here too.
    /// How one floats: the stick pushes where you look and you glide on for a long while; a closed hand on a wall or a yellow rail holds, pulls, and lets you fly where you threw yourself; the jump button is a small puff upward.
    /// Up stays up, nothing turns you, nothing shakes, six meters a second at most.
    /// </summary>
    internal sealed class PitFloat
    {
        internal const float Cruise = 3.2f, Aside = 2.5f, Puff = 1.8f, Most = 6f, Fall = 4.2f; /* 0.5.3: a third faster than 2.4, 1.9, 1.5, 5 */
        internal PitWater Water; internal bool Limp, Sink, In; internal float Pace = 1f; /// <summary>Is there something to hold at this place; the way back for whoever drifts out of the room (zero inside).</summary>
        internal Func<Vector3, bool> Firm; internal Func<Vector3, Vector3> Home; /// <summary>For noises and the glove: which hand holds, which one could; how often it was done, by which hand last, and how fast one flew off.</summary>
        internal readonly bool[] Holds = new bool[2], Near = new bool[2]; internal int Grabs, Flings, Puffs, Hand; internal float Thrown; internal bool Held { get { return Holds[0] || Holds[1]; } }
        readonly Vector3[] anchor = new Vector3[2]; readonly float[] wish = new float[2]; readonly bool[] shut = new bool[2]; bool pressed; float rest; Vector3 arm;
        internal Vector3 Step(Vector3 v, Vector3 head, Vector3 gaze, Vector3 right, float x, float y, bool button, Vector3 left, bool leftFree, bool leftGrip, Vector3 rightHand, bool rightFree, bool rightGrip, float dt)
        {
            bool held = Held, open = false; Vector3 pull = Vector3.zero; int n = 0; for (int i = 0; i < 2; i++)
            {
                var hand = i == 0 ? left : rightHand; bool free = (i == 0 ? leftFree : rightFree) && !Limp && !Sink, grip = i == 0 ? leftGrip : rightGrip; Near[i] = free && !Holds[i] && Firm != null && Firm(hand);
                if (!free || !grip) { if (Holds[i]) { Holds[i] = false; open |= free; Hand = i; } wish[i] = 0f; shut[i] = grip; continue; }
                if (!shut[i]) { shut[i] = true; wish[i] = .6f; } /* a hand that closes a little early still gets it */ if (!Holds[i] && wish[i] > 0f) { wish[i] -= dt; if (Near[i]) { Holds[i] = true; Near[i] = false; anchor[i] = hand; wish[i] = 0f; Grabs++; Hand = i; } }
                if (!Holds[i]) continue; var d = anchor[i] - hand; if (d.magnitude > .6f) { Holds[i] = false; continue; } pull += d; n++;
            }
            if (n > 0) { v = Vector3.ClampMagnitude(pull / (n * Mathf.Max(.004f, dt)), Most + 1f); arm = Vector3.Lerp(arm, v, 1f - Mathf.Exp(-13f * dt)); pressed = button; return v; }
            if (held) { if (open) { v = Vector3.ClampMagnitude(arm * 1.3f, Most); Thrown = v.magnitude; if (Thrown > .7f) Flings++; } arm = Vector3.zero; }
            if (Sink) { var down = right * (x * 1.4f) + Vector3.Cross(right, Vector3.up) * (y * 1.4f) + Vector3.down * Fall; return Vector3.Lerp(v, down, 1f - Mathf.Exp(-2.6f * dt)); }
            var want = Limp ? Vector3.zero : gaze * (y * Cruise * Pace) + right * (x * Aside * Pace); var drift = Water.Flow == null ? Vector3.zero : Water.Flow(head); float ask = want.magnitude;
            if (ask > .12f) { var way = want / ask; float along = Vector3.Dot(v - drift, way); var goal = along > ask ? way * Mathf.Lerp(along, ask, .3f) : want; /* a good throw is not braked by the stick, only steered */ v = Vector3.Lerp(v, goal + drift, 1f - Mathf.Exp(-2f * dt)); }
            else { v = Vector3.Lerp(v, drift, 1f - Mathf.Exp((drift.sqrMagnitude > .04f ? -1.3f : Limp ? -1.2f : -.42f) * dt)); if (drift.sqrMagnitude < .01f && v.magnitude < .1f) v = Vector3.MoveTowards(v, Vector3.zero, .1f * dt); }
            rest -= dt; if (button && !Limp && (!pressed || rest <= 0f)) { if (rest <= .25f) { rest = .65f; Puffs++; if (v.y < Puff * 1.4f) v.y = Mathf.Min(v.y + Puff, Puff * 1.4f); } } pressed = button;
            if (Home != null) v += Home(head) * (5f * dt); return Vector3.ClampMagnitude(v, Most);
        }
        internal void Out() { In = false; Holds[0] = Holds[1] = Near[0] = Near[1] = false; arm = Vector3.zero; }
    }

    internal sealed partial class PitWater
    {
        /// <summary>Rails and other things a hand can close round besides the walls (the show of the floor keeps them up to date): two ends each.</summary>
        internal readonly System.Collections.Generic.List<Vector3> Rails = new System.Collections.Generic.List<Vector3>(); /// <summary>What else holds a hand here though it is no wall and no rail: a big flower, a lever, somebody who hangs there helpless (the script of the floor knows).</summary>
        internal System.Func<Vector3, bool> Also;
        /// <summary>A few motes that hang in the air: they show the eye that it moves, and when something blows they show where to.</summary>
        void Motes(PitFx fx, Vector3 eye, float dt)
        {
            var wind = Flow == null ? Vector3.zero : Flow(eye); for (speck += dt * (wind.sqrMagnitude > .04f ? 26f : 6f); speck > 1f; speck -= 1f) { var at = eye + UnityEngine.Random.insideUnitSphere * 6f; if ((at - eye).sqrMagnitude < 1.2f) continue; if (wind.sqrMagnitude > .04f) { var to = at + wind * .32f; fx.Line(at, to, .018f, .45f, new Color(.8f, .92f, 1f, .5f)); } else fx.Burst(PitBit.Disc, at, 1, .03f, UnityEngine.Random.Range(.006f, .013f), 5f, new Color(1f, .97f, .9f, .4f), 0f); }
        }
        internal bool OnRail(Vector3 at, float reach) { for (int i = 0; i + 1 < Rails.Count; i += 2) { Vector3 a = Rails[i], b = Rails[i + 1], d = b - a; float k = d.sqrMagnitude < 1e-4f ? 0f : Mathf.Clamp01(Vector3.Dot(at - a, d) / d.sqrMagnitude); if ((a + d * k - at).sqrMagnitude < reach * reach) return true; } return false; }
    }

    internal sealed partial class PitRun
    {
        /// <summary>The gravity of this room, on every machine: off, and what lies about rises a little; on, and it falls. The foes' brains do their own part (they see Water.Space).</summary>
        internal void Weightless(bool on)
        {
            bool was = Water.Space; if (on) { Water.Flood(9999f, Color.black, 0f); Water.Space = true; } else Water.Dry(); if (was == on) return;
            foreach (var i in Items.All) if (!i.Gone && i.Falls) { i.V = on ? new Vector3(UnityEngine.Random.Range(-.2f, .2f), .9f, UnityEngine.Random.Range(-.2f, .2f)) : Vector3.down; i.Age = .5f; }
        }
    }

    internal sealed partial class PitSelf
    {
        PitFloat fly; int grabs, puffs, flings; float sinking; internal PitFloat Floats { get { return Loop.Rig.PitFloats; } }
        /// <summary>true: this machine's player hangs in the air (or sinks back to the floor) and nobody swims.</summary>
        bool Float(float dt)
        {
            var rig = Loop.Rig; var script = Run.Script; bool can = Run.Water.Space && script != null && script.Has(PitPowers.Float); if (!can) { if (fly == null || rig.PitFloats == null) return false; if (!fly.Sink) { fly.Sink = true; sinking = 0f; } fly.Limp = Down; if ((sinking += dt) > 7f) { rig.PitFloats = null; return false; } return true; }
            if (fly == null || fly.Water != Run.Water) fly = new PitFloat { Water = Run.Water, Firm = Firm, Home = Homeward }; fly.Sink = false; fly.Limp = Down; fly.Pace = Pace * PitWalk.Value; rig.PitFloats = fly; rig.PitSwims = null; wetBody = wetHead = false;
            if (grabs != fly.Grabs) { grabs = fly.Grabs; Buzz(fly.Hand, .7f, .05f); if (!Run.Quiet) Run.Sound.Play("float_grab", Hands[fly.Hand].At, .7f); } if (flings != fly.Flings) { flings = fly.Flings; Buzz(fly.Hand, .3f, .08f); if (!Run.Quiet) Run.Sound.Play("float_fling", Hands[fly.Hand].At, Mathf.Clamp01(.3f + fly.Thrown * .14f)); }
            if (puffs != fly.Puffs) { puffs = fly.Puffs; if (!Run.Quiet) { var at = Feet + Vector3.up * .35f; Run.Sound.Play("float_puff", at, .6f); Run.Fx.Burst(PitBit.Puff, at, 5, 1.2f, .16f, .7f, new Color(.95f, .97f, 1f, .5f), 0f, Vector3.down * 1.6f); } } return true;
        }
        bool Firm(Vector3 hand) { return Run.Water.OnRail(hand, .34f) || Physics.CheckSphere(hand, .17f, Run.Floor.Mask, QueryTriggerInteraction.Ignore) || Run.Water.Also != null && Run.Water.Also(hand); }
        /// <summary>Nobody gets lost out there: the edge of the room pushes back softly, long before the crew has to fetch anybody.</summary>
        Vector3 Homeward(Vector3 head)
        {
            int now = Run.Script == null ? -1 : Run.Script.RoomNow; if (now < 0 || Run.Floor.RoomAt(head) >= 0) return Vector3.zero; Vector3 best = Vector3.zero; float least = 1e9f; foreach (var b in Run.Floor.Rooms[now].Boxes) { var d = b.ClosestPoint(head) - head; if (d.sqrMagnitude < least) { least = d.sqrMagnitude; best = d; } } return least < .01f ? Vector3.zero : best.normalized * Mathf.Min(1.5f, .3f + best.magnitude);
        }
    }

    internal sealed partial class PitFoe
    {
        /// <summary>A beaten one without gravity: it flies off along the blow, turning slowly, touches a wall softly, and is gone after a few seconds.</summary>
        void Adrift(Vector3 push) { var way = push.sqrMagnitude > .04f ? push.normalized : -Front; toss = way * (1.1f + .3f * Mathf.Clamp(push.magnitude, 0f, 7f)) + Vector3.up * .25f; tossSpin *= .22f; }
        bool drifted; /* without gravity a beaten one really goes away after its time (on the ground they lie until the room ends) */
        void Drift(float dt)
        {
            drifted = true; toss *= Mathf.Exp(-.35f * dt); var step = toss * dt; var middle = Pos + Vector3.up * (Tall * .5f); RaycastHit hit; if (step.sqrMagnitude > 1e-10f && Physics.SphereCast(middle, Mathf.Min(.2f, Radius), step.normalized, out hit, step.magnitude + .04f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { if (toss.magnitude > .8f) Run.Sound.Play("thump", middle, .3f); toss = Vector3.Reflect(toss, hit.normal) * .55f; tossSpin *= -.7f; } else Pos += step;
            tossTurn += tossSpin * dt; tossTilt = Quaternion.AngleAxis(tossTurn, tossAxis); if (tossed > 4.5f) { tossLay = dt; tossTurn = Mathf.DeltaAngle(0f, tossTurn); Rig.Play("die", 1f, true); }
        }
    }

#if UNITY_EDITOR || UNITY_STANDALONE
    internal sealed partial class PitWalker
    {
        /// <summary>What the hands of the test player have to do now, whatever floor asks for it.</summary>
        static bool Works(PitScript s, PitSelf you, float clock, Vector3[] at, float[] grip) { var five = s as Floors.DeepCuts; if (five != null) return five.Job(you, clock, at, grip); var six = s as Floors.SpaceBar; if (six != null) return six.Job(you, clock, at, grip); var ten = s as Floors.HomeSweetHome; /* floor 10 */ return ten != null && ten.Job(you, clock, at, grip); }
        static Vector3? WorksAt(PitScript s) { var five = s as Floors.DeepCuts; if (five != null) return five.Hold_; var six = s as Floors.SpaceBar; if (six != null) return six.Hold_; return (s as Floors.HomeSweetHome)?.Hold_; }
    }
#endif
}

namespace Ashfall.Integration.Playable
{
    using Ashfall.Core; using Ashfall.Modules.Player; using Ashfall.Integration.Playable.Speed.Pit;
    public sealed partial class R23VRRig
    {
        /// <summary>THE PIT without gravity: the same door into the motion as the swimmer's (PitSwim.cs), and the same careful way of moving the body. null: gravity.</summary>
        internal PitFloat PitFloats;
        bool EvaluatePitFloat(InputFrame frame, float dt, Vector3 before, Vector3 forward, out Vector3 delta, out Vector3 velocity)
        {
            delta = velocity = Vector3.zero; var s = PitFloats; if (s == null) return false; swimming = false;
            if (CarrierActive || Riding || SourceGhostMotion || GameplayBlocked || MenuLocomotion || !frame.Tracked || frame.Paused || HeadCollision == null || !HeadCollision.Ready || !UseSourceHeadHull) { s.Out(); return false; }
            if (s.Sink && grounded && FeetOnFloor(transform.position)) { s.Out(); PitFloats = null; return false; }
            var head = Head.transform; var right = Vector3.Cross(Vector3.up, new Vector3(forward.x, 0f, forward.z)); right = right.sqrMagnitude < 1e-4f ? head.right : right.normalized;
            if (!s.In) before.y = Mathf.Max(before.y, 0f) + .35f; /* gravity lets go: the feet leave the ground by themselves */ swimming = s.In = true; velocity = s.Step(before, head.position, forward.normalized, right, frame.MoveX, frame.MoveY, frame.Jump, transform.TransformPoint(U(LeftInput.Position)), LeftInput.Tracked && !LeftHandOccupied && !LeftObjectiveGripReserved, frame.GripLeft, transform.TransformPoint(U(RightInput.Position)), RightInput.Tracked && !RightHandOccupied && !RightObjectiveGripReserved, frame.GripRight, dt);
            delta = velocity * dt; if (Climbing != null) Climbing.ResetMotion(); return true;
        }
    }
}
#if UNITY_EDITOR || UNITY_STANDALONE
namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig { /// <summary>Test players without gravity: how far each hand closes.</summary>
        internal readonly float[] SmokeGrips = new float[2]; }
}
#endif
#endif
