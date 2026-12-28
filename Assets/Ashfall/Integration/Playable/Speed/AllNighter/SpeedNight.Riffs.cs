#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    /// <summary>What the 24 riffs and the four duets do.</summary>
    public sealed partial class SpeedNight
    {
        const float SlamSpeed = 35f, HeavyDrop = 15f, FastKill = 20f;
        static readonly Color Gas = Ink(RiffFamily.Gas), Road = Ink(RiffFamily.Road), Noise = Ink(RiffFamily.Noise), Nerve = Ink(RiffFamily.Nerve), Ice = new Color(.55f, .9f, 1f);

        Vector3 feetWas, apexAt; bool tracked, airborne; float fall, roadFor, offRoad = 99f, unseenUntil, wireTimer, humTimer;
        int hits, encoresUsed, dronesLent; float droneGone; long countedVolley = -1, armedVolley = -1, chordSpent = -1;
        struct Bomblet { public Vector3 At; public float In, Radius, Damage; }
        readonly List<Bomblet> bomblets = new List<Bomblet>();
        struct Fuse { public int Slot, Way, Left, Count; public float Next; }
        readonly List<Fuse> fuses = new List<Fuse>();
        bool chaining;

        static R26BotRuntime Bots { get { return R26BotRuntime.Active; } }

        void ApplyMods(bool live)
        {
            RiffMods.MomentumCap = Hand.Value("redline", 2f);
            RiffMods.FireRate = Hand.Has("double_time") && (SpeedHeat.Steps >= 2 || SpeedHeat.Warping) ? Hand.Value("double_time", 1f) : 1f;
            RiffMods.PickupSeconds = Hand.Value("merch_table", SpeedBoostPickups.RespawnSeconds);
            RiffMods.Unseen = live && Time.time < unseenUntil;
            SpeedHeat.DrainMod = Hand.Value("slow_burn", 1f) * NightVolume.HeatDrain(Volume);
            int lp = Hand.Stack("long_play");
            SpeedSkyRoads.PlayerLifeScale = Hand.Value("long_play", 1f); SpeedSkyRoads.PlayerWidthScale = lp == 0 ? 1f : lp == 1 ? 1.5f : lp == 2 ? 1.75f : 2f;
            SpeedSkyRoads.PlayerKind = Hand.Has("live_wire") ? SpeedSkyRoads.RoadKind.LiveWire : Hand.Has("lit_fuse") ? SpeedSkyRoads.RoadKind.Burning : SpeedSkyRoads.RoadKind.Plain;
        }

        void WaveRiffs()
        {
            if (Hand.Has("thick_skin")) { Gain(0f, Hand.Value("thick_skin", 0f)); fx.Ring(rig.FeetWorld + Vector3.up * .2f, Vector3.up, 2.2f, Nerve); }
            dronesLent = 0; droneGone = 0f;
        }

        void StepRiffs(float dt)
        {
            Vector3 feet = rig.FeetWorld, v = rig.MotionVelocity; float speed = v.magnitude; bool grounded = rig.Supported;
            if (!tracked || (feet - feetWas).sqrMagnitude > 900f) { tracked = true; feetWas = apexAt = feet; airborne = false; fall = 0f; }

            // ---- GAS
            if (!grounded) { if (!airborne || feet.y > apexAt.y) apexAt = feet; airborne = true; fall = Mathf.Min(v.y, Mathf.Lerp(fall, v.y, dt * 5f)); }
            else
            {
                if (airborne && Hand.Has("hard_landing") && apexAt.y - feet.y >= HeavyDrop && fall < -7f) HardLanding(feet);
                airborne = false; fall = 0f; apexAt = feet;
            }
            if (Hand.Has("slam_dance") && speed >= SlamSpeed && !SpeedHeat.Warping)
            {
                int n = FoeSweep(feetWas + Vector3.up, feet + Vector3.up, 1.5f, Hand.Value("slam_dance", 0f), v * .5f + Vector3.up * 6f);
                if (n > 0) Slammed(feet + Vector3.up, v);
            }
            else if (SpeedHeat.Warping && Hand.HasDuet("pinball") && LastRam > ramSeen) { ramSeen = LastRam; Pinball(feet + Vector3.up, v); }

            // ---- ROAD
            bool onRoad = SpeedModifierBus.OnSkyTrack || SpeedSkyRoads.RoadNear(feet, 1.5f, .6f);
            if (onRoad)
            {
                offRoad = 0f; roadFor += dt;
                if (Hand.Has("rolling_stage") && roadFor >= Hand.Value("rolling_stage", 1f)) { roadFor = 0f; if (Fill(0)) { SpeedModifierBus.RaiseSfx("pick_take", Vector3.zero, .5f); Armed(); } }
            }
            else
            {
                if (offRoad <= 0f && Hand.Has("ghost_note")) { unseenUntil = Time.time + Hand.Value("ghost_note", 0f); fx.Star(feet + Vector3.up, 1.6f, Nerve, .5f); }
                offRoad += dt; roadFor = 0f;
            }
            if (Hand.Has("live_wire") && (wireTimer -= dt) <= 0f) { wireTimer = .1f; LiveWire(); }
            if (Hand.HasDuet("mains_hum") && (humTimer -= dt) <= 0f) { humTimer = .35f; MainsHum(); }

            // ---- NERVE
            if (Hand.Has("roadie") && stage == Stage.Fight && dronesLent < Hand.Stack("roadie") && loop.Killstreaks != null)
            {
                droneGone += dt;
                if (SpeedGroundDrone.Active != null && SpeedGroundDrone.Active.Alive) droneGone = 0f;
                else if (droneGone > (dronesLent == 0 ? .8f : 3f)) { if (loop.Killstreaks.LendGroundDrone()) dronesLent++; droneGone = 0f; }
            }
            feetWas = feet;
        }
        float ramSeen;

        void HardLanding(Vector3 feet)
        {
            int n = Hand.Stack("hard_landing"); float radius = Hand.Value("hard_landing", 8f);
            FoeShock(feet + Vector3.up * .6f, radius, n == 1 ? 80f : n == 2 ? 120f : 170f, 14f); HoldMusic(feet, radius);
            fx.Ring(feet + Vector3.up * .15f, Vector3.up, radius, Gas, .5f); fx.Ring(feet + Vector3.up * .3f, Vector3.up, radius * .6f, Gas, .34f);
            SpeedModifierBus.RaiseSfx("riff_landing", feet, 1f); if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(feet + Vector3.up * .2f, Vector3.up);
        }

        void Slammed(Vector3 at, Vector3 v)
        {
            SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, .85f); fx.Star(at + v.normalized * 1.2f, 2.2f, Gas);
            if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(at, v);
            if (Hand.HasDuet("pinball")) Pinball(at, v);
        }

        void Pinball(Vector3 at, Vector3 v)
        {
            rig.TopUpSkyjackPack(.35f);
            int next = FoeUnrammed(at, 70f); Vector3 feet, chest;
            if (next < 0 || !ReadFoe(next, out feet, out chest)) return;
            Vector3 want = (chest - at).normalized * Mathf.Clamp(v.magnitude * 1.05f, 38f, 70f) + Vector3.up * 2f, push = want - v;
            SpeedModifierBus.RaiseVelocityImpulse(push, push.magnitude); fx.Zap(at, chest, Gas, .3f, .04f);
        }

        // ---- your road

        void LiveWire()
        {
            Vector3 feet, chest, along;
            for (int i = 0; i < Foes; i++)
            {
                if (!ReadFoe(i, out feet, out chest) || SpeedSkyRoads.PlayerRoadUnder(feet, 1.6f, out along) < 0) continue;
                if (!FoeFromRoad(i, Hand.Value("live_wire", 0f), .8f, chest)) continue;
                fx.Zap(feet - along * 1.5f, chest, Road); fx.Zap(feet + along * 1.5f, chest, Road); fx.Star(chest, 1.1f, Road, .2f);
                SpeedModifierBus.RaiseSfx("riff_shock", chest, .8f);
            }
        }

        /// <summary>MAINS HUM: the current runs down the whole road and jumps to whoever stands next to it.</summary>
        void MainsHum()
        {
            Vector3 feet, chest, centre, up;
            for (int i = 0; i < Foes; i++)
            {
                if (!ReadFoe(i, out feet, out chest)) continue;
                int slot = SpeedSkyRoads.PlayerPieceNear(chest, 8f); if (slot < 0 || !SpeedSkyRoads.PlayerPiece(slot, out centre, out up)) continue;
                if (!FoeFromRoad(i, Hand.Value("live_wire", 0f) * .8f, 1.1f, chest)) continue;
                fx.Zap(centre + up * .2f, chest, Road, .3f, .07f); SpeedModifierBus.RaiseSfx("riff_shock", chest, .7f);
            }
            // The road itself crackles now and then, so you see it is on.
            int at = Random.Range(0, SpeedSkyRoads.PlayerSlotMax); Vector3 a, b, u;
            for (int k = 0; k < SpeedSkyRoads.PlayerSlotMax; k += 7)
            {
                int s = (at + k) % SpeedSkyRoads.PlayerSlotMax;
                if (SpeedSkyRoads.PlayerPiece(s, out a, out u) && SpeedSkyRoads.PlayerPiece((s + 3) % SpeedSkyRoads.PlayerSlotMax, out b, out u) && (a - b).sqrMagnitude < 400f) { fx.Zap(a + u * .15f, b + u * .15f, Road, .2f, .03f); break; }
            }
        }

        void Landed(long volley, Vector3 point, bool onOwnRoad)
        {
            if (Hand.HasDuet("full_chord") && volley == armedVolley && volley != chordSpent) { chordSpent = volley; Chord(point, 5f, 120f); }
            if (!onOwnRoad || !Hand.Has("lit_fuse") || fuses.Count > 0) return;
            int slot = SpeedSkyRoads.PlayerPieceNear(point, 2f); if (slot < 0) return;
            int n = Hand.Stack("lit_fuse"), reach = n == 1 ? 14 : n == 2 ? 26 : SpeedSkyRoads.PlayerSlotMax;
            fuses.Add(new Fuse { Slot = slot, Way = 1, Left = reach }); fuses.Add(new Fuse { Slot = slot, Way = -1, Left = reach });
            SpeedModifierBus.RaiseSfx("riff_fuse", point, 1f);
        }

        void StepFuses(float dt)
        {
            for (int i = fuses.Count - 1; i >= 0; i--)
            {
                var f = fuses[i]; f.Next -= dt;
                while (f.Next <= 0f && f.Left > 0)
                {
                    f.Next += .035f; f.Left--; Vector3 centre, up;
                    if (!SpeedSkyRoads.PlayerPiece(f.Slot, out centre, out up)) { f.Left = 0; break; }
                    SpeedSkyRoads.BurnPiece(f.Slot); f.Slot = (f.Slot + f.Way + SpeedSkyRoads.PlayerSlotMax) % SpeedSkyRoads.PlayerSlotMax; f.Count++;
                    if (f.Count % 2 == 1) Boom(centre, 5f, Hand.Value("lit_fuse", 90f) * .6f, new Color(1f, .45f, .08f), f.Count % 4 == 1 ? .55f : 0f, 9f);
                    else fx.Star(centre, 1.4f, new Color(1f, .75f, .2f), .22f);
                    if (Hand.HasDuet("cash_out") && f.Count % 5 == 0) { Drop(centre); Fill(20); }
                }
                if (f.Left <= 0) fuses.RemoveAt(i); else fuses[i] = f;
            }
            for (int i = bomblets.Count - 1; i >= 0; i--)
            {
                var b = bomblets[i]; b.In -= dt; if (b.In > 0f) { bomblets[i] = b; continue; }
                bomblets.RemoveAt(i); Boom(b.At, b.Radius, b.Damage, Noise, .6f, 10f);
            }
        }

        // ---- blasts

        /// <summary>A blast of yours that is not a grenade.</summary>
        void Boom(Vector3 at, float radius, float damage, Color colour, float loud, float push)
        {
            FoeShock(at, radius, damage, push); fx.Star(at, radius * .7f, colour); fx.Ring(at, Vector3.up, radius, colour);
            if (loud > 0f) SpeedModifierBus.RaiseSfx("riff_chord", at, loud);
            HoldMusic(at, radius);
        }

        void Chord(Vector3 at, float radius, float damage)
        {
            if (chaining) return;
            chaining = true; try { Boom(at, radius, damage, Noise, 1f, 11f); } finally { chaining = false; }
        }

        /// <summary>HOLD MUSIC: any blast of yours stops them where they are.</summary>
        void HoldMusic(Vector3 at, float radius)
        {
            if (!Hand.Has("hold_music") || FoeFreeze(at, radius + 1f, Hand.Value("hold_music", 0f)) == 0) return;
            fx.Ring(at, Vector3.up, radius + 1f, Ice, .6f); SpeedModifierBus.RaiseSfx("riff_freeze", at, .8f);
        }

        void Blasted(R23GrenadeBlast b)
        {
            if (over || b == null || b.Kind == "shield" || !(b.Power > 0f) || !(b.Radius > 0f)) return;
            Burst(new Vector3(b.Center.X, b.Center.Y, b.Center.Z), b.Radius, b.Power);
        }
        /// <summary>A grenade or rocket of yours went off.</summary>
        void Burst(Vector3 at, float radius, float power)
        {
            HoldMusic(at, radius);
            int n = Hand.Has("wall_of_sound") ? Mathf.RoundToInt(Hand.Value("wall_of_sound", 0f)) : 0; float turn = Random.value * 6.283f;
            for (int i = 0; i < n && bomblets.Count < 24; i++)
            {
                float a = turn + i * 6.283f / n;
                bomblets.Add(new Bomblet { At = at + new Vector3(Mathf.Cos(a), .15f, Mathf.Sin(a)) * Mathf.Clamp(radius * .75f, 2.5f, 6f), In = .22f + .13f * i, Radius = Mathf.Clamp(radius * .75f, 3f, 6f), Damage = Mathf.Min(110f, power * .6f) });
            }
        }

        // ---- your gun

        void Reloaded(string profile, int side) { Armed(); }
        void Armed() { if (Hand.Has("downstroke")) { if (room) armedNext = true; else armedVolley = guns.LocalVolley + 1; } }
        float ShotScale(long volley) { return volley > 0 && volley == armedVolley ? Hand.Value("downstroke", 1f) : 1f; }

        void Hurt(int bot, float damage, bool headshot, bool killed, Vector3 where)
        {
            Struck(bot, damage, headshot, killed, where, guns.ActorBulletContact ? guns.ActorBulletVolley : 0, !guns.ActorBulletContact && guns.ActiveBladeDamagePoint.HasValue);
        }
        void Struck(int bot, float damage, bool headshot, bool killed, Vector3 where, long volley, bool blade)
        {
            if (over || chaining) return;
            if (volley > 0 && volley == armedVolley && volley != chordSpent)
            {
                fx.Star(where, 1.5f, Noise, .28f);
                if (Hand.HasDuet("full_chord")) { chordSpent = volley; Chord(where, 5f, 120f); }
            }
            if (killed && headshot && Hand.Has("power_chord")) Chord(where, Hand.Value("power_chord", 4f), 130f);
            if (killed && blade && Hand.Has("smashed_guitar"))
            {
                int n = Hand.Stack("smashed_guitar"); Vector3 way = rig.Head.transform.forward; way.y = 0f; way = way.sqrMagnitude > .01f ? way.normalized : Vector3.forward; float r = 4f + 1.6f * n;
                chaining = true; try { Boom(where + way * (r * .7f), r, Hand.Value("smashed_guitar", 70f), Noise, .9f, 16f); } finally { chaining = false; }
            }
            if (Hand.Has("feedback_loop") && (volley == 0 || volley != countedVolley))
            {
                countedVolley = volley;
                if (++hits >= Mathf.RoundToInt(Hand.Value("feedback_loop", 5f))) { hits = 0; Feedback(bot, where, Mathf.Clamp(damage * .9f, 25f, 90f)); }
            }
        }

        void Feedback(int from, Vector3 where, float damage)
        {
            int first = FoeNearest(where, 22f, from, -1), second = first < 0 ? -1 : FoeNearest(where, 26f, from, first); Vector3 feet, chest;
            chaining = true;
            try
            {
                if (first >= 0 && ReadFoe(first, out feet, out chest)) { fx.Zap(where, chest, Noise, .28f, .06f); FoeHurt(first, damage, chest); where = chest; }
                if (second >= 0 && ReadFoe(second, out feet, out chest)) { fx.Zap(where, chest, Noise, .28f, .06f); FoeHurt(second, damage, chest); }
            }
            finally { chaining = false; }
            if (first >= 0) SpeedModifierBus.RaiseSfx("riff_shock", where, .8f);
        }

        // ---- kills

        void Killed(string killer, string victim, Vector3 at, bool headshot)
        {
            if (over || killer != "player" || victim == "player" || victim == "lan" || rig == null) return;
            float speed = rig.MotionVelocity.magnitude; Vector3 along;
            if (Hand.Has("pilot_light")) rig.TopUpSkyjackPack(Hand.Value("pilot_light", 0f));
            if (Hand.Has("chain_reaction") && SpeedHeat.Warping) { SpeedHeat.Meter.Extend(Hand.Value("chain_reaction", 0f)); }
            if (Hand.Has("blood_drive") && speed >= FastKill && Gain(Hand.Value("blood_drive", 0f), 0f)) fx.Zap(at + Vector3.up, rig.FeetWorld + Vector3.up * .9f, Nerve, .3f, .03f);
            if (Hand.Has("toll_booth") && (offRoad < .8f || SpeedSkyRoads.PlayerRoadUnder(at, 3f, out along) >= 0))
            {
                int n = Hand.Stack("toll_booth"); Drop(at);
                if (n >= 2) Fill(30); if (n >= 3) Gain(0f, 25f);
            }
        }

        // ---- the last word

        /// <summary>SECOND ENCORE: the hit that would have ended it sets off a WARP instead.</summary>
        bool CheatDeath(float amount)
        {
            if (over || encoresUsed >= Hand.Stack("second_encore")) return false;
            float scale = loop.ActualMatchRules != null ? loop.ActualMatchRules.Damage : 1f;
            if (guns.Health + guns.Shield - amount * scale > 0f) return false;
            encoresUsed++; loop.TryApplyGain(70f, 60f, false); Encore(); return true;
        }
        void Encore()
        {
            Vector3 feet = rig.FeetWorld; Boom(feet + Vector3.up, 9f, 70f, Nerve, 1f, 18f); fx.Ring(feet + Vector3.up * .2f, Vector3.up, 12f, Color.white, .6f);
            if (SpeedHeat.Active != null) SpeedHeat.Active.TryWarp(rig.Head.transform.forward + Vector3.up * .5f, true);
            unseenUntil = Mathf.Max(unseenUntil, Time.time + 1.5f);
            SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, 1f);
            Debug.Log("NIGHT second encore " + encoresUsed);
        }
    }
}
#endif
