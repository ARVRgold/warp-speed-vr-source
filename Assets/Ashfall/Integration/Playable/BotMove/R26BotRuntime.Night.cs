#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>
    /// 0.3.0 ALL-NIGHTER, their side: who walks on in a wave, with what in their hands, and when. A wave has more enemies than
    /// may be alive at once; as they fall, the next ones come in, so a fight never thins out to one bot hiding in a corner.
    /// In a room the host runs it for everybody (R26BotRuntime.NightRoom.cs).
    /// </summary>
    public sealed partial class R26BotRuntime
    {
        /// <summary>Bodies on the map at most: those alive and those still lying there.</summary>
        const int NightPool = 11;
        const float NightCorpseSeconds = 2.1f, NightStuckSeconds = 9f;

        sealed partial class Bot
        {
            /// <summary>What this one carries instead of the match's weapon (null: the match's).</summary>
            public string Gun;
            public NightRole Role; public int NightIndex = -1;
            /// <summary>Speed on the ground, 1 = normal.</summary>
            public float Pace = 1f;
            public float NightBorn, FellAt = -1f; public bool DropIn, Aimed;
            /// <summary>A heckler's place on a roof, and until when it is worth keeping.</summary>
            public bool OnRoof; public R26Vec Roof; public float RoofUntil;
        }

        NightPlan night; NightWave nightWave; int nightDealt; float nightNext, nightProgress;

        /// <summary>A night is running here.</summary>
        internal bool NightOn { get { return night != null && IsWaveMatch; } }
        internal NightWave NightNow { get { return nightWave; } }
        /// <summary>Enemies of this wave still to beat: standing or yet to come.</summary>
        internal int NightLeft { get { return night == null || waveTracker.InBreather ? 0 : Mathf.Max(0, waveTracker.TargetCount - nightDealt) + NightStanding(); } }
        int NightStanding() { int n = 0; for (int i = 0; i < bots.Count; i++) if (!bots[i].Dead) n++; return n; }

        string GunOf(Bot bot) { return bot.Gun ?? (Launches(bot) ? HandsWeapons.R27Gl40Round.Kind : modeWeapon); }
        bool MeleeBot(Bot bot) { return bot.Gun != null ? R24LanLoadout.Melee(bot.Gun) : IsMeleeMode; }

        /// <summary>The poster is picked (or time is up): the next wave lands after this many seconds.</summary>
        internal void ReleaseNight(float seconds) { if (night != null) waveTracker.Release(WaveClockNow(), seconds); }

        void BindNight(bool hosting)
        {
            // A host plays the plain waves only when no night runs (nobody turned one on: the cold open, a test).
            night = SpeedShow.Current == null || hosting && SpeedNight.Active == null ? null : SpeedShow.Current.Plan;
            nightWave = default; nightDealt = 0; nightNext = nightProgress = runTime;
        }

        void StepNight(R24LanLobby lobby)
        {
            int wave = waveTracker.Wave; int standing = NightStanding();
            for (int i = 0; i < bots.Count; i++) { var b = bots[i]; if (!b.Dead) b.FellAt = -1f; else if (b.FellAt < 0f) b.FellAt = runTime; }
            if (!waveTracker.InBreather)
            {
                if (nightWave.Number != wave) { nightWave = night.Wave(wave); nightDealt = 0; nightNext = nightProgress = runTime; }
                // A rebind (boost pads rebuilt) took bodies away: they come again.
                if (standing < nightStood && bots.Count < nightBodies) nightDealt = Mathf.Max(0, nightDealt - (nightStood - standing));
                if (nightDealt < nightWave.Total && standing < nightWave.AtOnce)
                {
                    if (runTime >= nightNext)
                    {
                        if (SendNextIn()) { nightDealt++; standing++; nightProgress = runTime; nightNext = runTime + (nightDealt < nightWave.AtOnce ? .16f : .8f); }
                        else nightNext = runTime + .12f;
                        // The map has no room for the rest of them: the wave is what is here.
                        if (runTime - nightProgress > NightStuckSeconds) { Debug.LogWarning("NIGHT wave " + wave + ": no room for " + (nightWave.Total - nightDealt)); nightDealt = nightWave.Total; }
                    }
                }
                else nightProgress = runTime;
                PaceNight();
            }
            nightStood = standing; nightBodies = bots.Count;
            var ev = waveTracker.Step(WaveClockNow(), nightDealt, standing, night.Breather);
            if (lobby != null) TellNight(lobby);
            if (ev == R28WaveEvent.WaveCleared) loop.NotifyWaveCleared(waveTracker.ClearedWaves, waveTracker.Wave + 1, night.Wave(waveTracker.Wave + 1).Total);
            else if (ev == R28WaveEvent.WaveStarted) { if (lobby == null) SyncOfflineWaveScores(); loop.NotifyWaveStarted(waveTracker.Wave, waveTracker.TargetCount); }
        }
        int nightStood, nightBodies;

        bool SendNextIn()
        {
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (!bot.Dead || runTime - bot.FellAt < NightCorpseSeconds) continue;
                return Resend(bot);
            }
            if (bots.Count >= NightBodies || pendingSpawn == null && runTime < nextSpawn) return false;
            int before = bots.Count; if (onlineHost) DressNight(bots.Count);
            Spawn(); if (bots.Count == before) return false;
            var fresh = bots[bots.Count - 1]; Enter(fresh, fresh.Body.Feet); return true;
        }

        bool Resend(Bot bot)
        {
            if (onlineHost) return ResendOnline(bot);
            R26Vec at;
            if (!SpawnSite(bot, out at, respawn: true)) return false;
            LetGo(bot); bot.Dead = bot.Downed = false; bot.Personality = null;
            CastNight(bot, nightDealt);
            bot.Style = OutfitForBot(bot);
            CombatRearm(bot);
            SetColliders(bot, true);
            bot.Pilot.Place(at + new R26Vec(0, .3f, 0), bot.Random.Range(-3.14f, 3.14f));
            bot.Pilot.Goal = at; bot.GoalTimer = 0;
            Enter(bot, at);
            if (bot.Avatar != null) bot.Avatar.SetVisible(true);
            return true;
        }

        void CombatRearm(Bot bot)
        {
            if (!onlineHost) RestoreBot(bot); Arm(bot);
            bot.NextSeekGoal = 0; bot.Sight = false; bot.BurstLeft = 0; bot.SwingTime = -1; bot.HeardUntil = 0; bot.ThreatUntil = 0; bot.FrozenUntil = -1f; bot.RammedAt = bot.BurnedAt = -10f;
        }

        /// <summary>The way they arrive: flyers from above, everybody else on foot, and all of them know where the party is.</summary>
        void Enter(Bot bot, R26Vec at)
        {
            bot.WaveNumber = waveTracker.Wave; bot.NightBorn = runTime; bot.SeekAfter = runTime + .4f; bot.FellAt = -1f;
            // In a room the armor is on the host's books already (DressNight).
            if (!onlineHost && bot.Role != NightRole.Guest) bot.Shield = NightArmor(bot.Role);
            PublishBot(bot);
            string guest = bot.Role == NightRole.Guest ? nightWave.GuestAt(bot.NightIndex) : null;
            if (guest != null && Speed.Boss.SpeedBoss.Take(this, bot.Index, guest, night.ShortGuest(nightWave)) != null) return;
            // Riders come on hoverbikes where there is room for one; in a corridor they walk.
            if (bot.Role == NightRole.Rider && night.Runaways) { Speed.Boss.Thief.Take(this, bot.Index); return; }
            if (bot.Role == NightRole.Rider && !night.Indoors && (nav == null || nav.Cell >= 4f) && Speed.Boss.NightRider.Take(this, bot.Index, R26BotWorldUnity.U(at), bot.Gun ?? "mp9")) return;
            bot.OnRoof = false; R26Vec roofAt;
            // Hecklers work from the roofs.
            if (bot.Role == NightRole.Sniper && HighSite(bot.Random, out roofAt))
            {
                bot.OnRoof = true; bot.Roof = roofAt; bot.Pilot.Place(roofAt + new R26Vec(0, .3f, 0), bot.Body.Yaw); bot.Pilot.Goal = roofAt; bot.RoofUntil = runTime + 24f; return;
            }
            Vector3 feet = R26BotWorldUnity.U(at);
            if (bot.Role != NightRole.Flyer && !bot.DropIn) return;
            RaycastHit roof; float up = Physics.Raycast(feet + Vector3.up * 1.5f, Vector3.up, out roof, 34f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ? roof.distance - 3f : 30f;
            if (up < 8f) return;
            bot.Pilot.Place(at + new R26Vec(0, up, 0), bot.Body.Yaw);
            bot.Pilot.Goal = at;
        }

        static float NightArmor(NightRole role) { return role == NightRole.Flyer ? 25f : role == NightRole.Rider ? 60f : role == NightRole.Regular ? 50f : 0f; }

        /// <summary>Gives a body its part in this wave.</summary>
        void CastNight(Bot bot, int index)
        {
            if (nightWave.Number != waveTracker.Wave) nightWave = night.Wave(waveTracker.Wave);
            bot.NightIndex = index; bot.Role = night.Role(nightWave, index); bot.Pace = 1f; bot.DropIn = false;
            string gun = night.Gun(bot.Role, nightWave.Number, index); var rules = loop.ActualMatchRules;
            // The match's own rules win: a swords map stays a swords map.
            if (IsMeleeMode && !R24LanLoadout.Melee(gun) || rules != null && !rules.ItemEnabled(gun) || !R24LanLoadout.Melee(gun) && R27WeaponArtGate.Hidden(gun)) gun = null;
            bot.Gun = gun;
            int seed = night.Seed ^ nightWave.Number * 131;
            switch (bot.Role)
            {
                case NightRole.Rusher: bot.Personality = SpeedBotPersonality.CreatePinned(index % 3 == 0 ? SpeedBotArchetype.Daredevil : SpeedBotArchetype.GroundRusher, index, seed); bot.Pace = 1.12f; break;
                case NightRole.Flyer: bot.Personality = SpeedBotPersonality.CreatePinned(index % 3 == 2 ? SpeedBotArchetype.Daredevil : SpeedBotArchetype.SkyAce, index, seed); break;
                case NightRole.Sniper: bot.Personality = SpeedBotPersonality.CreatePinned(SpeedBotArchetype.CoverSniper, index, seed); break;
                case NightRole.Rider: bot.Personality = SpeedBotPersonality.CreatePinned(SpeedBotArchetype.Daredevil, index, seed); break;
                default: bot.Personality = SpeedBotPersonality.Create(index, R28WaveRules.BotTeam, seed); break;
            }
        }

        /// <summary>The swarm comes in the undead kits, everybody else in the crew's own.</summary>
        int NightStyle(Bot bot, int team, int teams)
        {
            string guest = bot.Role == NightRole.Guest ? nightWave.GuestAt(bot.NightIndex) : null; if (guest != null) return Speed.Boss.SpeedBoss.StyleOf(guest);
            return R26BotOutfits.PickStyle(outfitSeed, bot.Index, team, teams, bot.Role == NightRole.Rusher);
        }

        /// <summary>VOLUME 9: the longer they live, the faster they get.</summary>
        void PaceNight()
        {
            if (!NightVolume.EnemyHeat(night.Volume)) return;
            for (int i = 0; i < bots.Count; i++)
            {
                var b = bots[i]; if (b.Dead) continue;
                b.Pace = (b.Role == NightRole.Rusher ? 1.12f : 1f) * (1f + .55f * Mathf.Clamp01((runTime - b.NightBorn - 4f) / 18f));
            }
        }

        /// <summary>A heckler keeps the roof while it is worth it, and looks for a better one when it is not.</summary>
        bool HoldRoof(Bot bot)
        {
            if (night == null || !bot.OnRoof || bot.Dead) return false;
            if (bot.Sight) bot.RoofUntil = Mathf.Max(bot.RoofUntil, runTime + 5f);
            R26Vec off = bot.Body.Feet - bot.Roof;
            if (runTime > bot.RoofUntil || off.SqrLength > 100f) { R26Vec next; if (runTime > bot.RoofUntil + 30f || !HighSite(bot.Random, out next)) { bot.OnRoof = false; return false; } bot.Roof = next; bot.RoofUntil = runTime + 26f; }
            bot.Pilot.Goal = bot.Roof; bot.Pilot.ArriveRadius = 1.4f; bot.Pilot.ForceJetpack = off.SqrLength > 9f; return true;
        }

        void SniperLine(Bot bot, Vector3 at)
        {
            var fx = SpeedNightFx.Active; if (fx == null) return;
            Vector3 muzzle; TryMuzzle(bot.Index, out muzzle); SpeedRoomStage.Roll(bot.Index, R26BotWorldUnity.U(bot.Body.Feet));
            float near = 1f - Mathf.Clamp01(bot.ShotTimer / .8f); var red = new Color(1f, .10f, .08f, Mathf.Lerp(.35f, 1f, near));
            // It ends at your chest, not in your eyes.
            fx.Beam(muzzle, at + Vector3.down * .45f, red, Mathf.Lerp(.012f, .035f, near));
            if (near > .85f) fx.Star(muzzle, .35f, red, .05f);
            SpeedRoomStage.Cut();
        }

        // ---- things the riffs ask about

        internal int BodyCount { get { return bots.Count; } }
        /// <summary>A living enemy of the player: chest and feet.</summary>
        internal bool ReadEnemy(int index, out Vector3 feet, out Vector3 chest)
        {
            feet = chest = Vector3.zero;
            if (!HasLiveKillstreakRoster || index < 0 || index >= bots.Count) return false;
            var b = bots[index]; if (!LiveKillstreakTarget(b) || Allied(b)) return false;
            feet = R26BotWorldUnity.U(b.Body.Feet); chest = feet + Vector3.up * 1.05f; return true;
        }
        internal Vector3 BotFeet(int index) { return index >= 0 && index < bots.Count ? R26BotWorldUnity.U(bots[index].Body.Feet) : Vector3.zero; }
        internal int IndexOf(string id) { for (int i = 0; i < bots.Count; i++) if (bots[i].Id == id) return i; return -1; }
        /// <summary>The living enemy closest to a point, or -1.</summary>
        internal int NearestEnemy(Vector3 from, float within, int except = -1, int also = -1)
        {
            int best = -1; float near = within * within; Vector3 feet, chest;
            for (int i = 0; i < bots.Count; i++)
            {
                if (i == except || i == also || !ReadEnemy(i, out feet, out chest)) continue;
                float d = (chest - from).sqrMagnitude; if (d < near) { near = d; best = i; }
            }
            return best;
        }
        /// <summary>A shock from the road: at most once every so often for one body. True when it hurt.</summary>
        internal bool ShockFromRoad(int index, float damage, float every)
        {
            Vector3 feet, chest; if (!ReadEnemy(index, out feet, out chest)) return false;
            var b = bots[index]; if (runTime - b.BurnedAt < every) return false;
            b.BurnedAt = runTime; b.FrozenUntil = Mathf.Max(b.FrozenUntil, runTime + .25f);
            return HurtBot(index, damage, chest);
        }
        /// <summary>Freezes those near a blast (HOLD MUSIC).</summary>
        internal int FreezeNear(Vector3 centre, float radius, float seconds)
        {
            int n = 0; Vector3 feet, chest;
            for (int i = 0; i < bots.Count; i++)
                if (ReadEnemy(i, out feet, out chest) && (chest - centre).sqrMagnitude < radius * radius) { bots[i].FrozenUntil = Mathf.Max(bots[i].FrozenUntil, runTime + seconds); n++; }
            return n;
        }
        /// <summary>LIGHTS OUT: where a body is and how fast it goes.</summary>
        internal bool ReadGlow(int index, out Vector3 at, out float speed, out bool friend)
        {
            at = Vector3.zero; speed = 0f; friend = false; if (index < 0 || index >= bots.Count) return false; var b = bots[index]; if (b.Dead) return false;
            at = R26BotWorldUnity.U(b.Body.Feet) + Vector3.up * 1.1f; speed = R26BotWorldUnity.U(b.Body.Velocity).magnitude; friend = Allied(b); return true;
        }
        internal bool EnemyFrozen(int index) { return index >= 0 && index < bots.Count && !bots[index].Dead && Frozen(bots[index]); }
    }
}
#endif
