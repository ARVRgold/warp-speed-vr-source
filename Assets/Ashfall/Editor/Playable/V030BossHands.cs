#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0 b3: beats whichever boss is on the map the way a player has to, for the tests that only want it out of the way
    /// (V030GigSmoke does the same with pictures). Step it once a frame.
    /// </summary>
    sealed class V030BossHands
    {
        string id = "", was = ""; float since; bool parked, stepped; int shots; Vector3 stand, stack;
        internal string Seen = "";

        internal bool Step(R23PlayableLoop loop)
        {
            if (!SpeedGigTest.HasBoss) { id = was = ""; return false; }
            string now = SpeedGigTest.Doing; if (id != SpeedGigTest.BossId) { id = SpeedGigTest.BossId; was = ""; Seen += (Seen == "" ? "" : ", ") + id; }
            if (now != was) { if (now == "Circle") parked = false; if (now == "Charge") stepped = false; if (now == "Draw") stepped = true; was = now; since = 0f; } since += Time.deltaTime;
            Vector3 at, way, me = loop.Rig.FeetWorld, boss = SpeedGigTest.BossAt;
            if (SpeedGigTest.Open) { if (since > .4f && ++shots % 6 == 0) SpeedGigTest.Shoot(22f); return true; }
            if (id == "riot")
            {
                if (now == "Circle" && !parked && since > .4f && SpeedGigTest.Bait(boss, out stand, out stack)) { SpeedGigTest.Move(loop, stand, boss); parked = true; }
                if (now == "Rev" && since > .15f && parked && !stepped) { stepped = true; if (SpeedGigTest.Bait(boss, out stand, out stack)) SpeedGigTest.Move(loop, stand, boss); }
                if (now == "Charge" && since < .2f && stack != Vector3.zero) { way = stand - boss; way.y = 0f; SpeedGigTest.Move(loop, stand + Vector3.Cross(Vector3.up, way.normalized) * 5f, boss); stack = Vector3.zero; }
            }
            else if (id == "splitlip") { if (now == "Lunge" && Vector3.Distance(boss, me) < 9f) SpeedGigTest.Shoot(30f); }
            else if (id == "vandal")
            {
                way = (SpeedGigTest.RoadEnd - SpeedGigTest.RoadStart).normalized;
                if (now == "Burn" && since > .25f && stepped) { stepped = false; if (SpeedGigTest.Floor(me + Vector3.Cross(Vector3.up, way) * 4.5f, out at)) SpeedGigTest.Move(loop, at, boss); }
                if (now == "Gold" && since > .5f && !SpeedGigTest.Riding && ++shots % 12 == 0) SpeedGigTest.Move(loop, SpeedGigTest.RoadEnd - way * 9f + Vector3.up * .3f, boss);
            }
            else
            {
                if (now == "Lights" && since > 2f && ++shots % 40 == 0) SpeedGigTest.BreakOne();
                if (now == "Chase" && since > 1.5f && Time.frameCount % 45 == 0 && SpeedGigTest.NextRing(out at, out way)) { SpeedGigTest.Move(loop, at - way * 5f - Vector3.up * 1.2f, at + way * 20f); SpeedGigTest.Push(way, 30f); }
                if (now == "Chase" && since > 14f) { SpeedGigTest.Move(loop, boss - SpeedGigTest.BossWay * 5f, boss); since = 8f; }
                if (now == "Drop") { if (since > 5f) { SpeedGigTest.FullHeat(); way = (boss - me).normalized; SpeedGigTest.Warp(way); SpeedGigTest.Push(way, 20f); } if (since > 10f && ++shots % 60 == 0) SpeedGigTest.BreakOne(); }
            }
            return true;
        }
    }
}
#endif
