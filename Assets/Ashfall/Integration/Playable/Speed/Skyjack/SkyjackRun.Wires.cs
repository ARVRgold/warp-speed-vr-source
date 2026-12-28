#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;
using Racer = Ashfall.Integration.Playable.Speed.SkyjackRacers.Racer;

namespace Ashfall.Integration.Playable.Speed
{
    // LIVE WIRES (0.3.1, one switch in the TOYBOX). "What if it slows you down when you hit the trails?" A line is still a road:
    // come in along it and it carries you. But for its first three seconds it is also a live wire: cut across it and it bites,
    // a twelfth of your speed. The same goes for whoever crosses yours, and a WARP cuts any of them in two.
    public sealed partial class SkyjackRun
    {
        internal const float WireReach = 1.25f, WireCross = 12, WireRide = .35f, WireRest = 6, WireBite = .08f, WireBiteRival = .10f;
        internal int WiresHit, WiresCut, WiresTripped;
        Vector2[] wireYou = new Vector2[0], wireRival = new Vector2[0]; bool[] knownYou = new bool[0], knownRival = new bool[0];
        const float WireHum = 7; float humClock;
        float wireRest, tripRest; float[] rivalRest = new float[0];

        void WiresBuild(int lines)
        {
            wireYou = new Vector2[lines]; knownYou = new bool[lines]; wireRival = new Vector2[racers.All.Count]; knownRival = new bool[racers.All.Count]; rivalRest = new float[racers.All.Count];
        }

        // How close the segment from a to b (you relative to the line, one frame apart) comes to the line itself.
        static float Closest(Vector2 a, Vector2 b)
        {
            Vector2 d = b - a; float t = d.sqrMagnitude > 1e-6f ? Mathf.Clamp01(-Vector2.Dot(a, d) / d.sqrMagnitude) : 0;
            return (a + d * t).magnitude;
        }

        void WiresStep(float dt, bool flying)
        {
            wireRest -= dt; float nearest = WireHum;
            ref var me = ref racers.Humans[racers.LocalHuman];
            for (int k = 0; k < wireYou.Length; k++)
            {
                if (k == MyGroove || !flying || !grooves.Live(k, Progress, out float la, out float ve)) { knownYou[k] = false; continue; }
                Vector2 now = new Vector2(me.Lat - la, me.Vert - ve), was = wireYou[k]; bool known = knownYou[k];
                wireYou[k] = now; knownYou[k] = true; if (k != rideOwner) nearest = Mathf.Min(nearest, now.magnitude);
                // The groove takes you at 1.6 m, before the wire: only a line you have really been riding is safe.
                if (!known || wireRest > 0 || k == rideOwner && rideFor > WireRide) continue;
                float across = (now - was).magnitude / Mathf.Max(dt, 1e-4f);
                if (across > 60 || Closest(was, now) > WireReach) continue; // over 60: you were put somewhere else
                if (SpeedHeat.Warping) { CutWire(k); continue; }
                if (across < WireCross || racers.PlayerShielded) continue;
                Bitten(k);
            }
            // You feel and hear one before you touch it: it crackles, faster the closer it is.
            if (nearest < WireHum && (humClock -= dt) <= 0)
            {
                float close = 1 - nearest / WireHum; humClock = Mathf.Lerp(.30f, .07f, close); Buzz(.12f + .45f * close, .03f);
                music.Play(SkyjackVoice.Zap, 72 + Random.Range(0, 9), .05f + .13f * close);
            }
            if (racers.Puppets || !flying) return;
            // Your own line bites back: a moment worth seeing, not a rattle. One every other second at most, and each of them now and then.
            tripRest -= dt;
            for (int i = 0; i < racers.All.Count; i++)
            {
                var r = racers.All[i]; rivalRest[i] -= dt;
                if (r.Finish >= 0 || !grooves.Live(MyGroove, r.Progress, out float la, out float ve)) { knownRival[i] = false; continue; }
                Vector2 now = new Vector2(r.Lat - la, r.Vert - ve), was = wireRival[i]; bool known = knownRival[i];
                wireRival[i] = now; knownRival[i] = true;
                if (!known || tripRest > 0 || rivalRest[i] > 0 || r.Riding || r.Immune > 0 || r.Warp > 0) continue;
                float across = (now - was).magnitude / Mathf.Max(dt, 1e-4f);
                if (across < 7 || across > 60 || Closest(was, now) > WireReach) continue;
                rivalRest[i] = 9; tripRest = 2; WiresTripped++;
                racers.Trip(r, WireBiteRival);
                SpeedHeat.Earn(HeatEvent.Dodge);
                if (Mathf.Abs(r.Progress - Progress) < 200) { FlashLabel("YOUR LINE BIT " + r.Name, 1.4f); music.Play(SkyjackVoice.Zap, 67, .35f); }
            }
        }

        void Bitten(int owner)
        {
            wireRest = WireRest; WiresHit++;
            Vector3 v = loop.Rig.MotionVelocity;
            if (v.sqrMagnitude > 100) Kick(-v, v.magnitude * WireBite * (1 - SpeedGliders.Current.HitKeep) / .4f);
            music.Play(SkyjackVoice.Zap, 48, .5f);
            Buzz(.7f, .12f);
            FlashLabel("LIVE WIRE!", 1.1f);
            racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 3 - Vector3.up * .8f, v);
            if (WiresHit == 1 && !wiresTold)
            {
                wiresTold = true;
                if (Band != null) { Band.SayNow("LIVE WIRE", Color.yellow, "White, jumping lines bite when you cut across."); chatterAt = Seconds; }
            }
        }
        static bool wiresTold;

        void CutWire(int owner)
        {
            wireRest = .4f; WiresCut++;
            grooves.Cut(owner, Progress, 26);
            music.Play(SkyjackVoice.Bell, 88, .3f);
            Buzz(.4f, .06f);
        }
    }
}
#endif
