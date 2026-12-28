#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>A drum kit that can be played: near it both hands hold a stick, every drum and cymbal sounds where it is hit, as loud as the blow was, from any side. A trigger is the foot on the kick pedal, so it works sitting down.
    /// The model is the prop "drumkit" (tools/speed-pit/props/scene1.py): the places below are the same numbers.</summary>
    internal sealed class PitDrums
    {
        struct Drum { public string Sound; public Vector3 At, Up; public float Wide; public Color Ink; }
        static Drum D(string sound, float x, float y, float z, float tiltX, float tiltZ, float wide, Color ink) { return new Drum { Sound = sound, At = new Vector3(x, y, z), Up = Quaternion.Euler(tiltX, 0, tiltZ) * Vector3.up, Wide = wide, Ink = ink }; }
        static readonly Color Gold = new Color(1f, .82f, .25f), Pink = new Color(1f, .3f, .62f), Aqua = new Color(.3f, .95f, 1f);
        static readonly Drum[] Kit =
        {
            D("kit_kick", 0f, .66f, .40f, 90f, 0f, .55f, Pink), D("kit_tom1", -.33f, 1.47f, .20f, 24f, 8f, .22f, Aqua), D("kit_tom2", .33f, 1.47f, .20f, 24f, -8f, .22f, Aqua), D("kit_snare", -.86f, .63f, .10f, 0f, 0f, .32f, Pink), D("kit_floor", .86f, .63f, .10f, 0f, 0f, .32f, Pink),
            D("kit_hat", -.93f, 1.375f, -.06f, 10f, 14f, .35f, Gold), D("kit_ride", .93f, 1.375f, -.06f, 10f, -14f, .35f, Gold), D("kit_crash", -.47f, 1.69f, .12f, 16f, -22f, .41f, Gold), D("kit_crash", .47f, 1.69f, .12f, 16f, 22f, .41f, Gold)
        };
        internal const float Near = 2.1f, Stick = .34f; readonly PitRun run; readonly PitRig rig; readonly Vector3 at; readonly Quaternion turn; readonly Vector3[] tip = new Vector3[2]; readonly bool[] had = new bool[2]; readonly float[] rest = new float[Kit.Length]; bool holding; Vector3 a0, b0, a1, b1;
        /// <summary>Drum, how hard (0 to 1): what this player hit, for the friends.</summary>
        internal System.Action<int, float> Hit; internal int Hits; internal bool Playing { get { return holding; } } internal float Quiet = 99f;
        internal PitDrums(PitRun run, PitRig rig, Vector3 at, float yaw) { this.run = run; this.rig = rig; this.at = at; turn = Quaternion.Euler(0, yaw, 0); }
        Vector3 World(Vector3 p) { return at + turn * p; }

        internal void Step(PitSelf you, float dt)
        {
            Quiet += dt; for (int i = 0; i < rest.Length; i++) rest[i] -= dt; bool near = you != null && you.Standing && PitNav.Flat(you.Feet - at).magnitude < (holding ? Near + .4f : Near) && Mathf.Abs(you.Feet.y - at.y) < 1.2f; if (near != holding) { holding = near; had[0] = had[1] = false; if (near) { you.Tools.Stow(); PitSelf.Buzz(0, .5f, .08f); PitSelf.Buzz(1, .5f, .08f); } else if (you != null && !you.Down) you.Tools.Wake(); }
            if (!near) return; for (int h = 0; h < 2; h++)
            {
                var hand = you.Hands[h]; if (!hand.Tracked) { had[h] = false; continue; } var from = hand.At - hand.Up * .02f; var way = (hand.Up * .55f + hand.Forward).normalized; /* as a stick lies in a fist */ var now = from + way * Stick; if (h == 0) { a0 = from - way * .07f; b0 = now; } else { a1 = from - way * .07f; b1 = now; }
                if (hand.TriggerDown) Strike(0, .8f, h); if (had[h]) { var move = now - tip[h] - you.Velocity * dt; float speed = move.magnitude / Mathf.Max(.001f, dt); if (speed > .8f && speed < 45f) Swing(tip[h], now, h, speed); } tip[h] = now; had[h] = true;
            }
        }
        /// <summary>Which head does the tip go through first? Up through a drum counts like down on it.</summary>
        void Swing(Vector3 a, Vector3 b, int hand, float speed)
        {
            int best = -1; float least = 2f; for (int i = 0; i < Kit.Length; i++)
            {
                if (rest[i] > 0f) continue; var c = World(Kit[i].At); var up = turn * Kit[i].Up; float da = Vector3.Dot(a - c, up), db = Vector3.Dot(b - c, up); if (da * db > 0f || Mathf.Abs(da - db) < 1e-5f) continue; float t = da / (da - db); var on = Vector3.Lerp(a, b, t); if ((on - c).magnitude > Kit[i].Wide + .03f || t >= least) continue; least = t; best = i;
            }
            if (best >= 0) Strike(best, Mathf.InverseLerp(.8f, 7f, speed), hand);
        }
        void Strike(int i, float hard, int hand) { if (rest[i] > 0f) return; rest[i] = .07f; Quiet = 0f; Hits++; PitSelf.Buzz(hand, .35f + .5f * hard, .045f); Sound(i, hard); Hit?.Invoke(i, hard); }
        /// <summary>Every machine: this drum was hit.</summary>
        internal void Sound(int i, float hard)
        {
            if (i < 0 || i >= Kit.Length) return; var c = World(Kit[i].At); run.Sound?.Play(Kit[i].Sound, c, .45f + .55f * hard); if (run.Quiet) return; rig?.Hurt(.2f + .25f * hard); var ink = Kit[i].Ink; ink.a = .9f; run.Fx.Pop(PitBit.Ring, c + turn * Kit[i].Up * .05f, Kit[i].Wide * .7f, Kit[i].Wide * (1.8f + hard), .22f, ink); if (hard > .45f) run.Fx.Burst(i == 0 ? PitBit.Note : PitBit.Star, c, 2 + (int)(hard * 4f), 2.4f, .09f, .5f, ink, 2f);
        }
        /// <summary>The sticks: two bright lines with a dark edge, drawn where the hands are.</summary>
        internal void Draw(PitFx fx) { if (!holding) return; if (had[0]) Rod(fx, a0, b0, Pink); if (had[1]) Rod(fx, a1, b1, Aqua); }
        void Rod(PitFx fx, Vector3 a, Vector3 b, Color ink)
        {
            var side = Vector3.Cross(b - a, run.Eye - (a + b) * .5f).normalized; for (int k = 0; k < 2; k++) { float w = k == 0 ? .017f : .010f; var c = k == 0 ? new Color(.08f, .05f, .12f, 1f) : Color.Lerp(ink, Color.white, .35f); var lift = (run.Eye - b).normalized * (.002f * k); fx.Quad(a - side * w + lift, b - side * w * .7f + lift, b + side * w * .7f + lift, a + side * w + lift, PitBit.Disc, c); }
            var r = run.Gaze * Vector3.right * .02f; var u = run.Gaze * Vector3.up * .02f; fx.Quad(b - r - u, b - r + u, b + r + u, b + r - u, PitBit.Disc, Color.white);
        }
        internal void Dispose(PitSelf you) { if (holding && you != null && !you.Down) you.Tools.Wake(); holding = false; }
    }
}
#endif
