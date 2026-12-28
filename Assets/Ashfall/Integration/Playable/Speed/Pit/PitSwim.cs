#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The water of a room (THE PIT, floors of the world tour). The script floods it (PitScript.Flood); every machine draws and swims in its own.</summary>
    internal sealed partial class PitWater
    {
        static readonly int IdWater = Shader.PropertyToID("_PitWater"), IdTop = Shader.PropertyToID("_PitWaterTop");
        internal bool On; internal float Top = 999f, Haze = .05f, Light = .55f, Up = 1.2f; internal Color Deep = new Color(.01f, .10f, .16f); /// <summary>Currents: the speed of the water at a place (m/s). Set by the floor's show on every machine.</summary>
        internal System.Func<Vector3, Vector3> Flow; float shown, clock; bool drew; Color tint;
        internal bool Wet(Vector3 at) { return On && at.y < Top; } /// <summary>For the figures of the players: whoever floats down here lies flat like a swimmer instead of standing.</summary>
        internal static float Level = float.NegativeInfinity; internal static bool Lies(Vector3 head) { return head.y - .3f < Level; }
        internal bool Space; /* no gravity, PitFloat.cs */ internal void Dry() { On = Space = false; Flow = null; }
        internal void Flood(float top, Color deep, float haze) { On = true; Space = false; Top = top; Deep = deep; Haze = haze; }
        /// <summary>Each picture: the shaders of the rooms, the figures and the sparks. The color of a new room comes within a second, so it does not blink.</summary>
        internal void Draw(float dt)
        {
            Level = On && !Space ? Top : float.NegativeInfinity; float to = On && !Space ? Haze : 0f; tint = shown <= 0f ? Deep : Color.Lerp(tint, Deep, 1f - Mathf.Exp(-2.5f * dt)); shown = Mathf.Abs(shown - to) < .0004f ? to : Mathf.Lerp(shown, to, 1f - Mathf.Exp((On ? -2.5f : -9f) * dt)); clock += dt; if (clock > 900f) clock -= 900f; if (shown <= 0f && !drew) return; drew = shown > 0f;
            Shader.SetGlobalVector(IdWater, new Vector4(tint.r, tint.g, tint.b, shown)); Shader.SetGlobalVector(IdTop, new Vector4(On ? Top : 999f, Light, clock, Up));
        }
        float speck; /// <summary>Dust of the sea around the head: it shows the eye that it moves, and how fast.</summary>
        internal void Specks(PitFx fx, Vector3 eye, float dt)
        {
            if (Space) { Motes(fx, eye, dt); return; } for (speck += dt * 9f; speck > 1f; speck -= 1f) { var at = eye + Random.insideUnitSphere * 7f; if (at.y > Top - .1f || (at - eye).sqrMagnitude < 1.2f) continue; var drift = Flow == null ? Vector3.zero : Flow(at); fx.Burst(PitBit.Disc, at, 1, .12f, Random.Range(.008f, .020f), 4.5f, new Color(.75f, .95f, 1f, .5f), .02f, drift * 1.6f); }
        }
        internal static void Off() { Level = float.NegativeInfinity; Shader.SetGlobalVector(IdWater, Vector4.zero); }
    }

    /// <summary>
    /// How one swims: the stick goes where you look, up and down included; pulling the hands through the water pushes you the other way; the jump button lifts you; with PitPowers.Jet in water that button is the scooter, full speed along your gaze.
    /// Everything eases in and out, nothing turns you, so that it stays gentle on the stomach.
    /// </summary>
    internal sealed class PitSwim
    {
        internal const float Cruise = 3.1f, Rush = 6.4f, Most = 6.8f, Stroke = 2.1f; internal PitWater Water; internal bool Scooter, Limp; internal float Pace = 1f; /// <summary>For sounds and bubbles: strength of the last stroke per hand, 0 to 1; whether the scooter pulls.</summary>
        internal readonly float[] Pulled = new float[2]; internal bool Rushing, In; internal float Strokes; readonly Vector3[] was = new Vector3[2]; readonly bool[] had = new bool[2]; float bob;
        internal Vector3 Step(Vector3 v, Vector3 head, Vector3 gaze, Vector3 right, float x, float y, bool lift, Vector3 left, bool leftOn, Vector3 rightHand, bool rightOn, float dt)
        {
            bool rush = lift && Scooter && !Limp; Rushing = rush; var want = Limp ? Vector3.down * .5f : gaze * (y * Cruise * Pace) + right * (x * Cruise * .8f * Pace); if (rush) want = gaze * (Rush * Mathf.Lerp(1f, Pace, .5f)) + right * (x * 1.5f); else if (lift && !Limp) want += Vector3.up * 2.4f;
            float ease = want.sqrMagnitude > .01f ? rush ? 2.6f : 3f : 1.3f; if (want.sqrMagnitude > .01f && Vector3.Dot(v, want.normalized) > want.magnitude) ease = 1.1f; /* a good stroke is not braked by the stick */ v = Vector3.Lerp(v, want, 1f - Mathf.Exp(-ease * dt));
            for (int i = 0; i < 2; i++)
            {
                var h = i == 0 ? left : rightHand; bool on = i == 0 ? leftOn : rightOn; Pulled[i] = Mathf.Max(0f, Pulled[i] - dt * 3f); if (!on || !had[i] || Limp) { had[i] = on; was[i] = h; continue; } var hv = (h - was[i]) / Mathf.Max(.001f, dt); was[i] = h; float speed = hv.magnitude; if (speed < .75f || speed > 14f) continue;
                float back = Vector3.Dot(hv / speed, gaze), good = back > .35f ? .10f : Mathf.InverseLerp(.35f, -.35f, back) * .85f + .15f; var push = -hv * (good * Stroke * Mathf.InverseLerp(.75f, 1.6f, speed) * dt); v += push; Strokes += push.magnitude; Pulled[i] = Mathf.Max(Pulled[i], Mathf.Clamp01(speed / 3.5f) * good);
            }
            if (v.sqrMagnitude > Most * Most) v = v.normalized * Most; bob += dt; var drift = Water.Flow == null ? Vector3.zero : Water.Flow(head); v += drift * (1f - Mathf.Exp(-1.6f * dt)) * 1.4f; if (!Limp && want.sqrMagnitude < .01f) v.y += Mathf.Cos(bob * 1.1f) * .06f * dt;
            // At the surface the head stays out like a cork; a pull on the button hops out onto a ledge.
            float over = head.y - .22f - Water.Top; if (over > 0f && v.y > 0f) { if (lift && !rush || rush && gaze.y > .15f) v.y = Mathf.Max(v.y, 4.3f); else v.y = Mathf.Min(v.y, 0f) - over * 3f; }
            return v;
        }
        internal void Out() { In = Rushing = false; had[0] = had[1] = false; }
    }
}

namespace Ashfall.Integration.Playable
{
    using Ashfall.Core; using Ashfall.Modules.Player; using Ashfall.Integration.Playable.Speed.Pit;
    public sealed partial class R23VRRig
    {
        // THE PIT under water: same door into the motion as being carried (PitSelf.cs) and a grapple pull. null = no water here.
        internal PitSwim PitSwims; bool swimming; Vector3 swimSpeed; internal bool Swimming { get { return swimming; } }
        bool EvaluatePitSwim(InputFrame frame, float dt, Vector3 before, Vector3 forward, out Vector3 delta, out Vector3 velocity)
        {
            delta = velocity = Vector3.zero; bool was = swimming; swimming = false; var s = PitSwims; if (s == null) return false; var head = Head.transform; float chest = head.position.y - (was ? .30f : .45f);
            if (!s.Water.On || chest > s.Water.Top || CarrierActive || Riding || SourceGhostMotion || GameplayBlocked || MenuLocomotion || !frame.Tracked || frame.Paused || HeadCollision == null || !HeadCollision.Ready || !UseSourceHeadHull) { s.Out(); return false; }
            if (Climbing != null && (Climbing.LeftAnchored || Climbing.RightAnchored)) { s.Out(); return false; }
            var right = Vector3.Cross(Vector3.up, new Vector3(forward.x, 0f, forward.z)); right = right.sqrMagnitude < 1e-4f ? head.right : right.normalized; // hands as the body feels them: turned with it, not moved with it
            swimming = s.In = true; velocity = s.Step(before, head.position, forward.normalized, right, frame.MoveX, frame.MoveY, frame.Jump, transform.rotation * U(LeftInput.Position), LeftInput.Tracked, transform.rotation * U(RightInput.Position), RightInput.Tracked, dt);
            delta = velocity * dt; if (Climbing != null) Climbing.ResetMotion(); /* nobody feels for walls down here: without this hands and gun stay behind where the climbing code last touched something */ return true;
        }
        static readonly Vector3[] swimFree = SwimFree(); static Vector3[] SwimFree() { var l = new System.Collections.Generic.List<Vector3>(); foreach (float up in new[] { .02f, -.03f, .05f, -.07f, .12f, -.14f }) l.Add(Vector3.up * up); foreach (float r in new[] { .06f, .16f, .3f }) for (int i = 0; i < 8; i++) l.Add(new Vector3(Mathf.Cos(i * Mathf.PI / 4f) * r, .02f, Mathf.Sin(i * Mathf.PI / 4f) * r)); foreach (float up in new[] { .3f, -.3f, .6f }) l.Add(Vector3.up * up); return l.ToArray(); }
        /// <summary>The body slides through the water. Legs that are a finger's breadth inside an edge would hold the whole swimmer fast for good (the mover refuses every way out of an overlap): then the head leads alone, and the legs slip to the nearest free place.</summary>
        Vector3 SweptSwimMotion(Vector3 requested, out bool ceiling, out Vector3 lift)
        {
            Vector3 feet = transform.position, eye = Head.transform.position; if (HeadCollision.PullBodyClear(feet, eye)) return SweptGrappleMotion(requested, false, true, out ceiling, out lift);
            lift = Vector3.zero; bool stuck = !HeadCollision.HeadClear(eye); RaycastHit between; foreach (var way in swimFree)
            {
                if (!HeadCollision.HeadClear(eye + way) || !HeadCollision.PullBodyClear(feet + way, eye + way) || HeadCollision.Ray(eye, eye + way, out between) /* never through a thin wall */) continue;
                // The head itself touches a ceiling or a lintel (somebody stands up under it): from there the mover allows no step at all, so straight to the free place, which is a hand's breadth away.
                if (stuck) { ceiling = false; return Vector3.ClampMagnitude(way, .04f); } requested += Vector3.ClampMagnitude(way, .03f); break;
            }
            return VerifiedHeadMotion(eye, requested, true, false, out ceiling);
        }
        bool AcceptPitSwim(Vector3 physical, float dt) { if (!swimming) return false; motor.SetVelocity(F(physical / Mathf.Max(.0001f, dt))); grounded = FeetOnFloor(transform.position); return true; }
    }
}
#endif
