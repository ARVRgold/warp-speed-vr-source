#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the editor smoke needs from a night (the editor assembly cannot see internals). Never in a build.</summary>
    public static class SpeedNightTest
    {
        public static void Prepare(int seed, int volume) { SpeedNight.NextSeed = seed; SpeedNight.NextVolume = volume; }
        public static string State { get { var n = SpeedNight.Active; var b = R26BotRuntime.Active; return n == null ? "no night" : "wave=" + (b != null ? b.CurrentWave : 0) + " breather=" + (b != null && b.WaveInBreather) + " left=" + (b != null ? b.NightLeft : 0) + " held=" + n.HeldLine() + " posters=" + SpeedPosters.Open; } }
        public static bool Posters { get { return SpeedPosters.Open; } }
        public static int PosterCount { get { return SpeedPosters.Current != null ? SpeedPosters.Current.Count : 0; } }
        public static void Settle() { if (SpeedPosters.Current != null) for (int i = 0; i < 60; i++) SpeedPosters.Current.Animate(1f / 72); }
        public static void Pick(int i) { if (SpeedPosters.Current != null) SpeedPosters.Current.Take(Mathf.Min(i, SpeedPosters.Current.Count - 1)); }
        public static int Wave { get { var b = R26BotRuntime.Active; return b != null ? b.CurrentWave : 0; } }
        public static bool Breather { get { var b = R26BotRuntime.Active; return b != null && b.WaveInBreather; } }
        public static int Left { get { var b = R26BotRuntime.Active; return b != null ? b.NightLeft : 0; } }
        public static string Theme { get { var b = R26BotRuntime.Active; return b != null ? b.NightNow.Theme.ToString() : ""; } }
        public static bool Survived { get { return SpeedNight.Active != null && SpeedNight.Active.Survived; } }
        public static void Sunrise(R23PlayableLoop loop) { SpeedDawn.Begin(SpeedNight.Active.transform, loop.Rig.Head.transform, loop.Map.ForgeEnvironment); }
        public static float Rise { get { return SpeedDawn.Active != null ? SpeedDawn.Active.Rise : 0f; } }
        public static string Roster() { var b = R26BotRuntime.Active; return b != null ? b.TestRoster() : ""; }
        /// <summary>Shoots the nearest enemy until it falls, as your own gun would. Returns false when nobody stands.</summary>
        public static bool KillOne(R23PlayableLoop loop, bool head)
        {
            var b = R26BotRuntime.Active; if (b == null) return false;
            int i = b.NearestEnemy(loop.Rig.FeetWorld, 2000f); if (i < 0) return false;
            b.TestShot(i, 400f, head, 0); return true;
        }
        public static bool Enemy(int skip, out Vector3 feet, out Vector3 chest)
        {
            feet = chest = Vector3.zero; var b = R26BotRuntime.Active; if (b == null) return false;
            for (int i = 0; i < b.BodyCount; i++) if (b.ReadEnemy(i, out feet, out chest) && skip-- == 0) return true;
            return false;
        }
        public static void Give(string id, int times) { SpeedNight.Active?.Hand.Add(id, times); }
        /// <summary>Tries every riff on a live enemy. Reports name, pass and what was measured.</summary>
        public static IEnumerator Riffs(R23PlayableLoop loop, Action<string, bool, string> report, Action<string> picture) { return SpeedNight.Active.TestRiffs(report, picture); }
    }

    public static class SpeedRoadTest
    {
        public static void Lay(Vector3 from, Vector3 to) { if (SpeedSkyRoads.Active != null) SpeedSkyRoads.Active.TestLay(from, to); }
    }
}

namespace Ashfall.Integration.Playable.BotMove
{
    public sealed partial class R26BotRuntime
    {
        internal float TestVitals(int i) { return i >= 0 && i < bots.Count && !bots[i].Dead ? bots[i].Health + bots[i].Shield : 0f; }
        internal bool TestDead(int i) { return i < 0 || i >= bots.Count || bots[i].Dead; }
        internal void TestStand(int i, Vector3 feet) { var b = bots[i]; if (b.Dead) Resend(b); b.Pilot.Place(R26BotWorldUnity.V(feet), 0f); b.Pilot.Goal = R26BotWorldUnity.V(feet); b.Health = 100f; b.Shield = 100f; b.ProtectedUntil = 0; b.RammedAt = b.BurnedAt = -10f; b.FrozenUntil = -1f; }
        internal void TestShot(int i, float damage, bool head, long volley, bool blade = false)
        {
            var b = bots[i]; var g = loop.Gameplay; if (b.Dead || g == null) return; b.ProtectedUntil = 0;
            Vector3 at = R26BotWorldUnity.U(head ? b.Body.Head : b.Body.Feet + new R26Vec(0, 1.1f, 0));
            g.ActorBulletContact = !blade; g.ActorBulletVolley = volley; g.ActorBulletOrigin = loop.Rig.Head.transform.position; g.ActorBulletPoint = at; g.ActorBulletNormal = Vector3.up;
            try { BotHit(head ? b.HeadCollider : b.BodyCollider, damage); } finally { g.ActorBulletContact = false; }
        }
        internal string TestRoster()
        {
            var text = new System.Text.StringBuilder(); foreach (var b in bots) if (!b.Dead) text.Append(b.Role).Append(':').Append(GunOf(b)).Append(" style=").Append(b.Style).Append(" y=").Append(b.Body.Feet.Y.ToString("F0")).Append(" act=").Append(b.Pilot.Act).Append(b.Sight ? " sees" : "").Append(" | "); return text.ToString();
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    public sealed partial class SpeedSkyRoads
    {
        /// <summary>Lays a straight stretch of the player's road and hardens it.</summary>
        internal void TestLay(Vector3 from, Vector3 to)
        {
            var style = SpeedTrailStyles.ResolveLocalPlayer(SpeedModifierBus.LocalTeam); Vector3 way = (to - from).normalized, side = Vector3.Cross(Vector3.up, way).normalized; var hands = new HandSpan(side * 1.4f, 1.4f);
            float length = Vector3.Distance(from, to), step = .55f; TrailEmitter e; if (emitters.TryGetValue(0, out e)) e.HasEndpoint = false;
            for (float d = 0f; d <= length; d += step) StepEmitter(0, true, from + way * d, hands, way * 40f, way, side, step / 40f, style);
            if (emitters.TryGetValue(0, out e)) e.HasEndpoint = false; now += HardenDelay + .01f; UpdateSurfaces();
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    public sealed partial class SpeedNight
    {
        internal IEnumerator TestRiffs(Action<string, bool, string> report, Action<string> picture)
        {
            var b = Bots; Vector3 feet = rig.FeetWorld, chest, f; var kept = new List<KeyValuePair<string, int>>(); foreach (var id in Hand.Order) kept.Add(new KeyValuePair<string, int>(id, Hand.Stack(id)));
            Func<int, int> pick = skip => { Vector3 x, y; for (int i = 0; i < b.BodyCount; i++) if (b.ReadEnemy(i, out x, out y) && skip-- == 0) return i; return -1; };
            Action<string, int> only = (id, n) => { Hand.Clear(); if (id != null) Hand.Add(id, n); hits = 0; armedVolley = countedVolley = chordSpent = -1; ApplyMods(true); };
            Vector3 ahead = rig.Head.transform.forward; ahead.y = 0f; ahead = ahead.sqrMagnitude > .01f ? ahead.normalized : Vector3.forward; Vector3 side = Vector3.Cross(Vector3.up, ahead);

            // GAS
            int a = pick(0), c = pick(1); if (a < 0 || c < 0) { report("setup", false, "needs two enemies"); yield break; }
            only("pilot_light", 1); rig.TopUpSkyjackPack(-.7f); float fuel = rig.JetpackFuel; Killed("player", "botmove/99", feet, false); report("pilot_light", rig.JetpackFuel > fuel + .3f, fuel.ToString("F2") + "->" + rig.JetpackFuel.ToString("F2"));
            foreach (int n in new[] { 1, 3 }) { only("hard_landing", n); b.TestStand(a, feet + ahead * 5f); float v = b.TestVitals(a); HardLanding(feet); report("hard_landing " + n, b.TestVitals(a) < v - 20f, v + "->" + b.TestVitals(a).ToString("F0")); }
            yield return null; picture("riff-hard-landing"); yield return null;
            only("slam_dance", 1); b.TestStand(a, feet + ahead * 6f); { float v = b.TestVitals(a); int n = b.RamSweep(feet + Vector3.up, feet + ahead * 8f + Vector3.up, 1.5f, Hand.Value("slam_dance", 0f), ahead * 20f); report("slam_dance", n == 1 && Mathf.Abs(v - b.TestVitals(a) - 80f) < 1f, "hits=" + n + " " + v + "->" + b.TestVitals(a).ToString("F0")); }
            only("redline", 1); report("redline", Mathf.Abs(RiffMods.MomentumCap - 2.6f) < .01f, RiffMods.MomentumCap.ToString("F2")); only(null, 0); report("neutral", RiffMods.MomentumCap == 2f && RiffMods.FireRate == 1f && SpeedSkyRoads.PlayerLifeScale == 1f && !RiffMods.Unseen, "");
            only("slow_burn", 1); report("slow_burn", Mathf.Abs(SpeedHeat.DrainMod - .5f * NightVolume.HeatDrain(Volume)) < .01f, SpeedHeat.DrainMod.ToString("F2"));
            only("chain_reaction", 1); { bool went = SpeedHeat.Active.TryWarp(Vector3.up, true); float left = SpeedHeat.Meter.WarpLeft; Killed("player", "botmove/99", feet, false); report("chain_reaction", went && SpeedHeat.Meter.WarpLeft > left + .5f, "live=" + SpeedHeat.Live + " " + left.ToString("F1") + "->" + SpeedHeat.Meter.WarpLeft.ToString("F1")); }
            for (int i = 0; i < 20; i++) yield return null;
            loop.Rig.SetSpawn(feet, feet + ahead); yield return null; feet = rig.FeetWorld;

            // ROAD
            Vector3 road = feet + ahead * 9f + Vector3.up * .8f; Vector3 r0 = road - side * 16f, r1 = road + side * 16f;
            only("live_wire", 1); SpeedSkyRoads.Active.ResetRoads(); ApplyMods(true); SpeedSkyRoads.Active.TestLay(r0, r1); a = pick(0); c = pick(1);
            if (a >= 0) { b.TestStand(a, road + Vector3.up * .1f); float v = b.TestVitals(a); LiveWire(); report("live_wire", b.TestVitals(a) < v - 20f, v + "->" + b.TestVitals(a).ToString("F0") + " kind=" + SpeedSkyRoads.PlayerRoadUnder(road, 2f, out f)); }
            picture("riff-live-wire"); yield return null;
            Hand.Add("long_play", 1); ApplyMods(true); report("long_play", SpeedSkyRoads.PlayerLifeScale == 2f && SpeedSkyRoads.PlayerWidthScale == 1.5f, SpeedSkyRoads.PlayerLifeScale + " " + SpeedSkyRoads.PlayerWidthScale); report("duet mains_hum", Hand.HasDuet("mains_hum"), "");
            if (a >= 0) { b.TestStand(a, road + ahead * 5f - Vector3.up * .6f); float v = b.TestVitals(a); MainsHum(); report("mains_hum", b.TestVitals(a) < v - 10f, v + "->" + b.TestVitals(a).ToString("F0")); }
            picture("riff-mains-hum"); yield return null;
            only("lit_fuse", 1); Hand.Add("toll_booth", 1); ApplyMods(true); SpeedSkyRoads.Active.ResetRoads(); ApplyMods(true); SpeedSkyRoads.Active.TestLay(r0, r1); a = pick(0);
            if (a >= 0) { b.TestStand(a, road + side * 6f); float v = b.TestVitals(a); int drops = SpeedHealthDrops.PendingOfflineCount + SpeedHealthDrops.WorldCount; Landed(999, road, true); bool lit = fuses.Count == 2; for (int i = 0; i < 5; i++) { yield return null; } picture("riff-lit-fuse"); for (int i = 0; i < 90 && fuses.Count > 0; i++) yield return null; yield return null; report("lit_fuse", lit && (b.TestDead(a) || b.TestVitals(a) < v - 20f), "lit=" + lit + " " + v + "->" + b.TestVitals(a).ToString("F0")); report("cash_out", Hand.HasDuet("cash_out") && SpeedHealthDrops.PendingOfflineCount + SpeedHealthDrops.WorldCount > drops, drops + "->" + (SpeedHealthDrops.PendingOfflineCount + SpeedHealthDrops.WorldCount)); }
            only("toll_booth", 1); { int d = SpeedHealthDrops.PendingOfflineCount; offRoad = 0f; Killed("player", "botmove/99", feet + ahead * 3f, false); report("toll_booth", SpeedHealthDrops.PendingOfflineCount > d, ""); offRoad = 99f; }
            only("rolling_stage", 1); { bool shoots = guns.HasWeapon && !Ashfall.Integration.Playable.Networking.R24LanLoadout.Melee(guns.ActiveWeaponId); int have = guns.Ammo; if (shoots) guns.ReconcileNetworkAmmo(guns.OwnedWeaponActionIds.Length > 0 ? guns.ActiveWeaponId : "", 1, -1, -1, 60); int low = guns.Ammo; bool up = guns.TopUpActiveGun(1f, 0); report("rolling_stage", !shoots || up && guns.Ammo > low, guns.ActiveWeaponId + " " + have + "/" + low + "->" + guns.Ammo); }
            only("ghost_note", 1); unseenUntil = Time.time + 1f; ApplyMods(true); report("ghost_note", RiffMods.Unseen, ""); unseenUntil = 0f;

            // NOISE
            a = pick(0); c = pick(1); if (a < 0 || c < 0) { report("setup 2", false, "needs two enemies"); yield break; }
            only("power_chord", 1); b.TestStand(a, feet + ahead * 7f); b.TestStand(c, feet + ahead * 7f + side * 1.6f); { float v = b.TestVitals(c); b.TestShot(a, 400f, true, 5001); report("power_chord", b.TestDead(a) && b.TestVitals(c) < v - 20f, v + "->" + b.TestVitals(c).ToString("F0")); } yield return null; picture("riff-power-chord");
            float wait = Time.time + 2.6f; while (Time.time < wait || pick(1) < 0 && Time.time < wait + 8f) yield return null;
            a = pick(0); c = pick(1); if (a < 0 || c < 0) { report("setup 3", false, "needs two enemies, have " + b.BodyCount); yield break; }
            only("downstroke", 1); Armed(); b.TestStand(a, feet + ahead * 7f); { b.TestShot(a, 20f, false, armedVolley); float one = 200f - b.TestVitals(a); b.TestStand(a, feet + ahead * 7f); b.TestShot(a, 20f, false, armedVolley + 1); float two = 200f - b.TestVitals(a); report("downstroke", one > two * 2.9f && two > 1f, one.ToString("F0") + " then " + two.ToString("F0")); }
            Hand.Add("power_chord", 1); Armed(); b.TestStand(a, feet + ahead * 7f); b.TestStand(c, feet + ahead * 7f + side * 1.6f); { float v = b.TestVitals(c); b.TestShot(a, 20f, false, armedVolley); report("full_chord", Hand.HasDuet("full_chord") && b.TestVitals(c) < v - 20f, v + "->" + b.TestVitals(c).ToString("F0")); }
            only("feedback_loop", 1); b.TestStand(a, feet + ahead * 7f); b.TestStand(c, feet + ahead * 9f + side * 6f); { float v = b.TestVitals(c); for (int i = 0; i < 5; i++) b.TestShot(a, 10f, false, 6000 + i); report("feedback_loop", b.TestVitals(c) < v - 5f, v + "->" + b.TestVitals(c).ToString("F0")); } picture("riff-feedback");
            only("double_time", 1); SpeedHeat.Meter.Set(60f); ApplyMods(true); report("double_time", !SpeedHeat.Live || Mathf.Abs(RiffMods.FireRate - 1.25f) < .01f, RiffMods.FireRate.ToString("F2") + " live=" + SpeedHeat.Live); SpeedHeat.Meter.Set(0f);
            only("wall_of_sound", 1); { int n = bomblets.Count; Blasted(new Explosives.R23GrenadeBlast("test", "frag", 0, new Ashfall.Core.Float3(feet.x + ahead.x * 9f, feet.y + 1f, feet.z + ahead.z * 9f), 6f, 120f, true)); report("wall_of_sound", bomblets.Count == n + 2, "bomblets=" + bomblets.Count); for (int i = 0; i < 40 && bomblets.Count > 0; i++) yield return null; }
            only("hold_music", 1); a = pick(0); if (a >= 0) { b.TestStand(a, feet + ahead * 7f); Boom(feet + ahead * 7f + Vector3.up, 4f, 1f, Noise, 0f, 0f); report("hold_music", b.EnemyFrozen(a), ""); } yield return null; picture("riff-hold-music");

            // NERVE
            only("thick_skin", 1); { loop.TryApplyGain(100f, 100f, false); guns.ApplyPlayerDamage(60f, feet); float s = guns.Shield; WaveRiffs(); report("thick_skin", guns.Shield > s + 1f || guns.Shield >= 99.5f, s.ToString("F0") + "->" + guns.Shield.ToString("F0")); }
            only("merch_table", 1); report("merch_table", Mathf.Abs(RiffMods.PickupSeconds - 6f) < .01f, RiffMods.PickupSeconds.ToString("F1"));
            only("second_encore", 1); { loop.TryApplyGain(100f, 100f, false); bool no = CheatDeath(1f), yes = CheatDeath(900f), spent = CheatDeath(900f); report("second_encore", !no && yes && !spent && guns.Health > 0f, no + " " + yes + " " + spent); }
            for (int i = 0; i < 20; i++) yield return null; loop.Rig.SetSpawn(feet, feet + ahead);
            only("roadie", 1); dronesLent = 0; droneGone = 0f; float until = Time.time + 4f; stage = Stage.Fight; while (Time.time < until && dronesLent == 0) yield return null; report("roadie", dronesLent == 1, "lent=" + dronesLent); yield return null; picture("riff-roadie");

            Hand.Clear(); foreach (var k in kept) Hand.Add(k.Key, k.Value); ApplyMods(true); encoresUsed = 0;
            chest = feet;
        }
    }
}
#endif
