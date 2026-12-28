#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    /// <summary>
    /// Getting on somebody else's road: close to it, you are held and carried the way they went. Climbing off it, or flying against
    /// it, lets go. RUNAWAYS and BOOTLEG share it.
    /// </summary>
    public sealed class RoadHitch
    {
        const float Grip = 8f, Sail = .55f; readonly RoadRide ride = new RoadRide(); float shut, over, gap, stuck; Vector3 held = Vector3.forward; bool on;
        /// <summary>For tests: why the last ride ended.</summary>
        internal static string Why { get; private set; } = "";
        internal bool On { get { return on; } }
        /// <summary>You got on this very frame.</summary>
        internal bool Fresh { get; private set; }
        internal int Bot { get; private set; } = -1;

        /// <summary>Once a frame. only: whose road counts (-1: any). pace: how fast that road goes here. Returns how fast you really go along it, or -1 when you are not on one.</summary>
        internal float Step(R23PlayableLoop loop, float dt, bool may, float above, float beside, int only, Func<int, Vector3, float> pace)
        {
            Fresh = false; shut -= dt; int bot = -1; Vector3 way = held, line = Vector3.zero, feet = loop.Rig.FeetWorld, have = loop.Rig.MotionVelocity;
            if (!may || shut > 0f) { Drop(on ? "stopped" : null); return -1f; }
            bool under = SpeedSkyRoads.BotRoadUnder(feet, on ? above + (ride.Hopping ? 5f : 1.5f) : above, on ? beside + 2.5f : beside, out bot, out way, out line, on ? Bot : only) || on && only < 0 && SpeedSkyRoads.BotRoadUnder(feet, above, beside, out bot, out way, out line);
            if (under) gap = 0f;
            else
            {
                // Roads have holes: a jump, a curb, a corner cut short. You sail on toward the next piece, and only a real end lets you go.
                gap += dt; if (!on || gap > Sail) { Drop(on ? "no road here" : null); return -1f; }
                bot = Bot; way = held; line = feet; for (float far = 4f; far <= 16f; far += 4f) { int b; Vector3 w, l; if (!SpeedSkyRoads.BotRoadUnder(feet + held * far, 5f, 5f, out b, out w, out l, Bot)) continue; Vector3 to = l - feet; if (to.sqrMagnitude > 1f && Vector3.Dot(to, held) > 0f) way = to.normalized; break; }
            }
            if (Vector3.Dot(have, way) < -8f) { Drop(on ? "flew against it" : null); return -1f; }
            Bot = bot; if (!on) { on = Fresh = true; over = stuck = 0f; SpeedModifierBus.RaiseSfx("groove_lock", feet, 1f); }
            float speed = pace(bot, feet), look = Mathf.Clamp(speed * .24f, 4f, 11f); int same; Vector3 next, there;
            // A bend ahead: ease off before it and lean into it, or every corner throws you off the road.
            if (SpeedSkyRoads.BotRoadUnder(line + way * look + Vector3.up * .5f, 3.5f, 6f, out same, out next, out there, bot) && Vector3.Dot(next, way) > -.3f)
            {
                speed *= Mathf.Lerp(1f, .6f, Mathf.InverseLerp(12f, 75f, Vector3.Angle(way, next))); Vector3 to = there - line; if (to.sqrMagnitude > 4f && Vector3.Dot(to, way) > 0f) way = Vector3.Slerp(way, to.normalized, .55f).normalized;
            }
            held = way; float real = ride.Carry(loop, line + (under ? Vector3.up * .12f : Vector3.zero), way, speed, Grip, dt); SpeedModifierBus.RaiseSfx("loop:groove_ride", feet, Mathf.Clamp01(real / 47f) * .8f);
            over = under && feet.y - line.y > 1.15f && !ride.Hopping ? over + dt : 0f; if (over > .45f) { shut = 1.1f; Drop("climbed off"); }
            // Pressed against a wall the road went round: let go, so you can go round it too.
            stuck = on && !ride.Hopping && speed > 8f && real < 2.5f ? stuck + dt : 0f; if (stuck > .5f) { shut = .8f; Drop("stuck"); } return Mathf.Max(0f, real);
        }
        /// <summary>Lets go and stays off for a moment.</summary>
        internal void Off(float seconds) { shut = seconds; Drop(); }
        internal void Drop(string why = null) { if (!on) return; Why = why ?? "let go"; gap = 0f; on = false; Bot = -1; ride.Let(); SpeedModifierBus.RaiseSfx("stop:groove_ride", Vector3.zero, 0f); }
    }
}
#endif
