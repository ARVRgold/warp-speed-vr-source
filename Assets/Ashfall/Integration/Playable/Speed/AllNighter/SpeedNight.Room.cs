#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed.Boss;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Modules.HealthStates;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    /// <summary>
    /// The ALL-NIGHTER with friends (0.3.0 spec 5.2): everybody picks their own riffs, lives are shared, and the enemies are the
    /// host's. The host's night says which wave it is and waits until everybody has picked; a guest's night follows it. What a riff
    /// does to a body, a gun or a heart that is not on this headset is asked for, and the host rules.
    /// </summary>
    public sealed partial class SpeedNight
    {
        /// <summary>First byte of RoomWord.Night. On the wire: add at the end.</summary>
        internal enum Op : byte { State = 1, Picked = 2, Mods = 3, Gain = 4, Ammo = 5, Freeze = 6, Encore = 7, Blast = 8, Show = 9, Break = 10, Drop = 11, Stacks = 12 }

        /// <summary>What the host last said.</summary>
        sealed class Told
        {
            public long Epoch; public int Seed, Volume, Players, Wave, Cleared, Left, Total, Lives, MaxLives, Spare, Missing; public float NextIn, At;
            public bool Indoors, Breather, Released, Survived, OneMore, WentHome, Riffs;
        }
        /// <summary>What a friend's night told us about them.</summary>
        sealed class Pal { public int Round = -1, EncoreStack, EncoresUsed, Kind; public float Rate = 1f, Gained, GainedAt, FilledAt = -9f, FrozeAt = -9f, DroppedAt = -9f; public bool Unseen, Late; }

        static Told told; static bool bound;
        bool room, mirror, released, oneMore, armedNext, encoreDue; int doneRound = -1, shownWave = -1; float breakAge, sayAt, modsAt; long armedLocal = -1; int said, modsSaid;
        readonly Dictionary<string, Pal> pals = new Dictionary<string, Pal>(StringComparer.Ordinal); readonly Dictionary<int, float> bonus = new Dictionary<int, float>(); readonly float[] burned = new float[12];

        /// <summary>This headset follows somebody else's night.</summary>
        internal bool Mirror { get { return mirror; } }
        bool RiffsOn { get { return mirror ? told == null || told.Riffs : SpeedToybox.Riffs; } }
        static int MySeed(int seed) { unchecked { uint h = 2166136261u ^ (uint)seed; foreach (char c in SpeedRoom.Me ?? "") { h ^= c; h *= 16777619u; } return (int)(h & 0x3fffffff) + 1; } }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { told = null; bound = false; }

        // ---------------------------------------------------------------- opening and closing

        /// <summary>Once a frame from the room: a guest's night opens when the host's is heard.</summary>
        internal static void Follow(R23PlayableLoop loop, bool match)
        {
            if (!bound) { bound = true; SpeedRoom.Heard += Hear; SpeedRoom.Opened += on => { told = null; }; SpeedRoom.Left += a => { var n = Active; if (n != null) n.pals.Remove(a); }; }
            if (!SpeedRoom.Guest || !match || Current != null || told == null || told.WentHome || !loop.IsWavesMatch || !loop.LanRoundBound || told.Epoch != SpeedRoom.Lobby.Epoch) return;
            var night = Stage<SpeedNight>(loop, "ALL-NIGHTER"); night.Open(loop, told);
        }

        void OpenRoom()
        {
            RiffMods.BulletLanded = LandedInRoom; if (guns != null) guns.AcceptedBallisticVolley += Fired; for (int i = 0; i < burned.Length; i++) burned[i] = -9f;
            if (mirror) { SpeedRoomRoads.Riders = true; SpeedRoom.Say(RoomWord.Night, new[] { (byte)Op.Picked, (byte)0 }, SpeedRoomPlay.HostActor()); return; }
            var lobby = SpeedRoom.Lobby; lobby.ClearNight(); lobby.NightRespawns = Respawns; lobby.NightDropShare = NightVolume.HealthDrops(Volume) ? .4f : 0f; lobby.NightEncore = RoomEncore; lobby.NightBlast = RoomBlast; said = 0;
        }
        void ShutRoom()
        {
            if (guns != null) guns.AcceptedBallisticVolley -= Fired; SpeedRoomRoads.Riders = false; var lobby = SpeedRoom.Lobby; if (!mirror && lobby != null) lobby.ClearNight();
        }

        // ---------------------------------------------------------------- one frame

        void StepRoom(float dt, bool live)
        {
            if (mirror) FollowHost(); else Conduct(dt);
            if (over) return;
            if (encoreDue && live) { encoreDue = false; Encore(); }
            foreach (var pair in bonus) { Vector3 feet, chest; if (ReadFoe(pair.Key, out feet, out chest)) FoeHurt(pair.Key, Mathf.Min(pair.Value, 400f), chest); } bonus.Clear();
            // What the others have to know of your hand.
            int stack = Hand.Stack("second_encore"), rate = Mathf.RoundToInt(RiffMods.FireRate * 100f), kind = (int)SpeedSkyRoads.PlayerKind, now = 1 + rate * 64 + (RiffMods.Unseen ? 1 : 0) * 32 + stack * 8 + kind;
            if (!mirror) SpeedRoom.Lobby.SetNightRate(SpeedRoom.Me, RiffMods.FireRate);
            if (SpeedRoom.Friends > 0 && (now != modsSaid && Time.unscaledTime > modsAt - 1.4f || Time.unscaledTime > modsAt) && SpeedRoom.Say(RoomWord.Night, new[] { (byte)Op.Mods, (byte)Mathf.Clamp(rate, 0, 255), (byte)(RiffMods.Unseen ? 1 : 0), (byte)stack, (byte)kind })) { modsSaid = now; modsAt = Time.unscaledTime + 1.5f; }
        }

        /// <summary>The host keeps the evening together.</summary>
        void Conduct(float dt)
        {
            var bots = Bots; if (bots == null) return;
            if (!waveOn && !released)
            {
                breakAge += dt; int missing = Missing(); bool choosing = Survived && clearedWave == NightPlan.Waves && !oneMore;
                // Friends still coming through the door get a moment; after that the wave comes, and their poster waits for them.
                if (!choosing && (missing == 0 && doneRound >= clearedWave || breakAge > (OnlyLate() ? 10f : PickSeconds + 12f) && doneRound >= clearedWave || breakAge > PickSeconds + 12f)) { released = true; foreach (var p in pals.Values) p.Late = p.Round < clearedWave; if (stage == Stage.Waiting) stage = Stage.Fight; bots.ReleaseNight(NightVolume.Breather(Volume)); Debug.Log("NIGHT room released wave=" + (clearedWave + 1) + " after " + breakAge.ToString("F1") + " s missing=" + missing); }
            }
            if (SpeedRoom.Friends == 0) return; int lives, most, spare; ReadLives(out lives, out most, out spare); int sign = 17;
            unchecked { foreach (int v in new[] { bots.CurrentWave, bots.WavesCleared, bots.WaveAliveCount, bots.WaveTargetCount, bots.WaveInBreather ? 1 : 0, released ? 1 : 0, lives, Survived ? 1 : 0, oneMore ? 1 : 0, Missing(), RiffsOn ? 1 : 0 }) sign = sign * 31 + v; }
            if (sign == said && Time.unscaledTime < sayAt || Time.unscaledTime < sayAt - .9f) return; if (SayState(false)) { said = sign; sayAt = Time.unscaledTime + 1f; }
        }
        bool SayState(bool home, string to = null)
        {
            var bots = Bots; var lobby = SpeedRoom.Lobby; if (lobby == null) return false; int lives, most, spare; ReadLives(out lives, out most, out spare);
            return SpeedRoom.Say(RoomWord.Night, w =>
            {
                w.Write((byte)Op.State); w.Write(lobby.Epoch); w.Write(Plan.Seed); w.Write((byte)Volume); w.Write((byte)Plan.Players);
                w.Write((byte)((Plan.Indoors ? 1 : 0) | (bots == null || bots.WaveInBreather ? 2 : 0) | (released ? 4 : 0) | (Survived ? 8 : 0) | (oneMore ? 16 : 0) | (home ? 32 : 0) | (RiffsOn ? 64 : 0)));
                w.Write((ushort)(bots == null ? 0 : bots.CurrentWave)); w.Write((ushort)(bots == null ? 0 : bots.WavesCleared)); w.Write((ushort)(bots == null ? 0 : bots.WaveAliveCount)); w.Write((ushort)(bots == null ? 0 : bots.WaveTargetCount));
                w.Write((byte)Mathf.Clamp(lives, 0, 255)); w.Write((byte)Mathf.Clamp(most, 0, 255)); w.Write((byte)Mathf.Clamp(spare, 0, 255)); w.Write((byte)Mathf.Clamp(Missing(), 0, 255)); w.Write((ushort)Mathf.Clamp(Mathf.RoundToInt((bots == null ? 0f : bots.WaveBreatherRemaining) * 100f), 0, 60000));
            }, to);
        }
        /// <summary>Friends whose pick this break still waits for.</summary>
        int Missing()
        {
            int n = 0; for (int i = 0; i < SpeedRoom.Friends; i++) { Pal p; string who = SpeedRoom.FriendAt(i); if (!pals.TryGetValue(who, out p)) { if (clearedWave == 0 && breakAge < 14f) n++; } else if (p.Round < clearedWave) n++; }
            return n;
        }
        /// <summary>Whoever is missing did not pick last time either (a headset on a table): wait less for them.</summary>
        bool OnlyLate() { bool any = false; for (int i = 0; i < SpeedRoom.Friends; i++) { Pal p; if (!pals.TryGetValue(SpeedRoom.FriendAt(i), out p) || p.Round >= clearedWave) continue; if (!p.Late) return false; any = true; } return any; }
        /// <summary>Host: hearts still beating and those in the drawer.</summary>
        internal void ReadLives(out int lives, out int most, out int spare)
        {
            var lobby = SpeedRoom.Lobby; lives = spare = 0; most = Plan.Players + Respawns; if (lobby == null) return; int up = 0;
            for (int i = 0; i < lobby.MemberCount; i++) { var m = lobby.RosterAt(i); R24LanHealthState h; if (m != null && !R24LanLobby.IsBotActor(m.Actor) && (!lobby.TryReadHealth(m.Actor, out h) || h.Life == LifeState.Alive)) up++; }
            spare = lobby.WaveRespawnsLeft; lives = spare + up; most = Mathf.Max(most, lives);
        }

        /// <summary>A guest's night does what the host's did.</summary>
        void FollowHost()
        {
            var t = told; if (t == null || t.Epoch != SpeedRoom.Lobby.Epoch) return;
            if (t.Cleared > clearedWave && t.Breather) { loop.NotifyWaveCleared(t.Cleared, t.Cleared + 1, Plan.Wave(t.Cleared + 1).Total); }
            if (t.Wave > 0 && t.Wave > shownWave && !t.Breather) { shownWave = t.Wave; if (clearedWave < t.Wave - 1) clearedWave = t.Wave - 1; loop.NotifyWaveStarted(t.Wave, t.Total); }
            if (t.OneMore && !choiceMade) { choiceMade = true; signedDeal = true; stage = Stage.Cleared; stageAge = 0f; }
            if (t.Released && stage == Stage.Waiting) stage = Stage.Fight;
            if (t.Survived && clearedWave >= NightPlan.Waves) Survived = true; if (t.WentHome) { WentHome = true; over = true; }
        }

        void RoomCleared() { released = false; breakAge = 0f; }
        void ReleaseMine()
        {
            stage = waveOn || mirror && told != null && told.Released || !mirror && released ? Stage.Fight : Stage.Waiting; stageAge = 0f; doneRound = clearedWave;
            if (mirror) SpeedRoom.Say(RoomWord.Night, new[] { (byte)Op.Picked, (byte)Mathf.Min(254, clearedWave + 1) }, SpeedRoomPlay.HostActor());
        }
        void GoHome() { SayState(true); var lobby = SpeedRoom.Lobby; if (lobby != null) lobby.HostFinishMatchWithCelebration(); }
        void PlayOn() { oneMore = true; released = false; breakAge = 0f; doneRound = clearedWave - 1; }

        /// <summary>The line under the wave while you wait for somebody.</summary>
        string RoomWait()
        {
            if (Survived && clearedWave == NightPlan.Waves && !oneMore && !(told != null && mirror && told.OneMore)) return "THE HOST DECIDES";
            int n = mirror ? told == null ? 0 : told.Missing : Missing(); return n > 1 ? "WAITING FOR " + n : "WAITING";
        }

        // ---- the loop asks a guest's night for its head-up display
        internal void ReadHud(out int wave, out int cleared, out int left, out int total, out int lives, out int most, out bool breather, out float next, out bool announce)
        {
            var t = told; wave = t.Wave; cleared = t.Cleared; left = t.Left; total = Mathf.Max(1, t.Total); lives = t.Lives; most = t.MaxLives; breather = t.Breather; next = t.Released && t.Breather ? Mathf.Max(0f, t.NextIn - (Time.unscaledTime - t.At)) : 0f; announce = !breather && waveOn && stageAge < Match.R28WaveRules.AnnouncementSeconds;
        }
        /// <summary>A guest who lies there: may they come back?</summary>
        internal bool GuestMayReturn { get { return told != null && (told.Breather || told.Spare > 0); } }

        // ---------------------------------------------------------------- what is said

        static void Hear(RoomWord word, string from, byte[] data)
        {
            if (word != RoomWord.Night || data.Length == 0) return; var op = (Op)data[0]; if (op == Op.Show || op == Op.Stacks || op == Op.Break) return; // SpeedRoomStage's
            if (op == Op.State) { if (SpeedRoom.Guest && from == SpeedRoomPlay.HostActor()) TakeState(data); return; }
            var n = Active; if (n == null || !n.room || n.over) return; SpeedRoom.Read(data, r => { r.ReadByte(); n.Take(op, from, r); });
        }
        static void TakeState(byte[] data)
        {
            var t = new Told(); if (!SpeedRoom.Read(data, r =>
            {
                r.ReadByte(); t.Epoch = r.ReadInt64(); t.Seed = Mathf.Max(1, r.ReadInt32()); t.Volume = NightVolume.Clamp(r.ReadByte()); t.Players = Mathf.Clamp(r.ReadByte(), 1, NightPlan.PlayersMax); int f = r.ReadByte();
                t.Indoors = (f & 1) != 0; t.Breather = (f & 2) != 0; t.Released = (f & 4) != 0; t.Survived = (f & 8) != 0; t.OneMore = (f & 16) != 0; t.WentHome = (f & 32) != 0; t.Riffs = (f & 64) != 0;
                t.Wave = r.ReadUInt16(); t.Cleared = r.ReadUInt16(); t.Left = r.ReadUInt16(); t.Total = r.ReadUInt16(); t.Lives = r.ReadByte(); t.MaxLives = Mathf.Max(1, r.ReadByte()); t.Spare = r.ReadByte(); t.Missing = r.ReadByte(); t.NextIn = r.ReadUInt16() / 100f;
            })) return;
            t.At = Time.unscaledTime; told = t;
        }
        Pal PalOf(string actor) { Pal p; if (!pals.TryGetValue(actor, out p)) pals[actor] = p = new Pal(); return p; }

        void Take(Op op, string from, BinaryReader r)
        {
            bool host = !mirror, boss = mirror && from == SpeedRoomPlay.HostActor();
            switch (op)
            {
                case Op.Mods:
                {
                    var p = PalOf(from); float rate = r.ReadByte() / 100f; p.Unseen = r.ReadByte() != 0; p.EncoreStack = Mathf.Min((int)r.ReadByte(), Riffs.MaxStack); p.Kind = Mathf.Clamp(r.ReadByte(), 0, 3);
                    if (host) SpeedRoom.Lobby.SetNightRate(from, Mathf.Clamp(rate, 1f, 1.6f)); break;
                }
                case Op.Picked: if (host) { int round = r.ReadByte() - 1; var p = PalOf(from); p.Round = Mathf.Max(p.Round, Mathf.Min(round, clearedWave)); if (round < 0) SayState(false, from); } break;
                case Op.Gain:
                {
                    if (!host) break; var p = PalOf(from); float health = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 100f), 0f, 100f), shield = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 100f), 0f, 100f);
                    p.Gained = Mathf.Max(0f, p.Gained - (Time.time - p.GainedAt) * 60f); p.GainedAt = Time.time; if (p.Gained + health + shield > 260f) break; p.Gained += health + shield; SpeedRoom.Lobby.HostGain(from, health, shield); break;
                }
                case Op.Ammo: if (host) { var p = PalOf(from); int pocket = Mathf.Min((int)r.ReadByte(), 30); if (Time.time - p.FilledAt > .25f) { p.FilledAt = Time.time; SpeedRoom.Lobby.HostFillGun(from, pocket); } } break;
                case Op.Freeze:
                {
                    if (!host || Bots == null) break; var p = PalOf(from); Vector3 at = SpeedRoomPlay.Get(r); float radius = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 20f), 0f, 16f), seconds = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 5f), 0f, 3f);
                    if (Time.time - p.FrozeAt < .1f) break; p.FrozeAt = Time.time; Bots.FreezeFor(at, radius, seconds); break;
                }
                case Op.Drop:
                {
                    if (!host) break; var p = PalOf(from); Vector3 at = SpeedRoomPlay.Get(r); if (Time.time - p.DroppedAt < .3f) break; p.DroppedAt = Time.time; SpeedRoom.Lobby.HostNightDrop(new Float3(at.x, at.y, at.z)); break;
                }
                case Op.Encore: if (boss) { encoresUsed++; encoreDue = true; } break;
                case Op.Blast: if (boss) { Vector3 at = SpeedRoomPlay.Get(r); float radius = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 20f), 0f, 20f), power = Mathf.Clamp(SpeedRoom.Sane(r.ReadSingle(), 500f), 0f, 500f); if (radius > .1f) { SpeedRoomStage.RollMine(); try { Burst(at, radius, power); } finally { SpeedRoomStage.Cut(); } } } break;
            }
        }

        /// <summary>GHOST NOTE for anybody: the host's bots ask.</summary>
        internal static bool CannotSee(string actor, bool local)
        {
            if (local || actor == null || actor == "player") return RiffMods.Unseen; var n = Active; Pal p; return n != null && n.pals.TryGetValue(actor, out p) && p.Unseen;
        }
        /// <summary>What a friend's road is made of (SpeedSkyRoads.RoadKind).</summary>
        internal static int RoadOf(string actor) { var n = Active; Pal p; return n != null && actor != null && n.pals.TryGetValue(actor, out p) ? p.Kind : 0; }

        // ---------------------------------------------------------------- the lobby asks (host)

        bool RoomEncore(string target)
        {
            if (over || target == null) return false;
            if (target == SpeedRoom.Me) { if (encoresUsed >= Hand.Stack("second_encore")) return false; encoresUsed++; encoreDue = true; return true; }
            Pal p; if (!pals.TryGetValue(target, out p) || p.EncoresUsed >= p.EncoreStack) return false; p.EncoresUsed++; SpeedRoom.Say(RoomWord.Night, new[] { (byte)Op.Encore }, target); return true;
        }
        void RoomBlast(string owner, Float3 where, float radius, float power)
        {
            if (over || owner == null || R24LanLobby.IsBotActor(owner)) return; var at = new Vector3(where.X, where.Y, where.Z);
            if (owner != SpeedRoom.Me) { SpeedRoom.Say(RoomWord.Night, w => { w.Write((byte)Op.Blast); SpeedRoomPlay.Put(w, at); w.Write(radius); w.Write(power); }, owner); return; }
            SpeedRoomStage.RollMine(); try { Burst(at, radius, power); } finally { SpeedRoomStage.Cut(); }
        }

        // ---------------------------------------------------------------- your gun in a room: the host says what it hit

        void Fired(string profile, int hand, Float3 origin, Float3[] ways)
        {
            var lobby = SpeedRoom.Lobby; if (over || lobby == null) return;
            if (armedNext) { armedNext = false; armedVolley = lobby.LastLocalGameCommand; armedLocal = guns.LocalVolley; }
            // Roads do not stop bullets in a room, but your own still catches fire.
            if (!Hand.Has("lit_fuse") || fuses.Count > 0 || ways == null || ways.Length == 0 || SpeedSkyRoads.Active == null) return;
            Vector3 from = new Vector3(origin.X, origin.Y, origin.Z), way = new Vector3(ways[0].X, ways[0].Y, ways[0].Z).normalized, at; float far; RaycastHit wall;
            if (!SpeedSkyRoads.Active.TryRaycastBuildSurface(from, way, 140f, out at, out far) || Physics.Raycast(from, way, out wall, far, BotPuppet.World, QueryTriggerInteraction.Ignore)) return;
            SpeedRoomStage.RollMine(); try { Landed(-2, from + way * far, true); } finally { SpeedRoomStage.Cut(); }
        }

        void LandedInRoom(long volley, Vector3 point, bool onOwnRoad) { SpeedRoomStage.RollMine(); try { Landed(volley == armedLocal && armedLocal > 0 ? armedVolley : -3, point, onOwnRoad); } finally { SpeedRoomStage.Cut(); } }

        /// <summary>A blow of yours the host has counted (R26LanSession.CombatFeedback).</summary>
        internal void RoomHit(R26HitConfirm hit)
        {
            if (over || !room || rig == null) return; int bot = SpeedRoomRoads.BotIndex(hit.Victim); if (bot < 0) return; Vector3 feet, chest; float total = hit.Total;
            if (!ReadBody(bot, out feet, out chest)) { if (!hit.Located) return; chest = new Vector3(hit.Point.X, hit.Point.Y, hit.Point.Z); feet = chest + Vector3.down * 1.05f; }
            SpeedRoomStage.RollMine();
            try
            {
                if (hit.Firearm.HasValue || hit.BladeContact)
                {
                    long volley = hit.Firearm.HasValue ? hit.Firearm.Value.Volley : 0; Struck(bot, total, hit.Headshot, hit.Kill, chest, volley, hit.BladeContact);
                    // DOWNSTROKE and REDLINE: the host's books know neither, so the rest follows as a second blow.
                    if (!hit.Kill && volley > 0) { float fast = Hand.Has("redline") ? Mathf.Clamp(SpeedModifierBus.MomentumDamageMultiplier, 2f, RiffMods.MomentumCap) * .5f : 1f, more = total * (ShotScale(volley) * fast - 1f), had; if (more > .5f) { bonus.TryGetValue(bot, out had); bonus[bot] = had + more; } }
                }
                if (hit.Kill) Killed("player", hit.Victim, feet, hit.Headshot);
            }
            finally { SpeedRoomStage.Cut(); }
        }

        // ---------------------------------------------------------------- hearts, rounds and drops, wherever they are counted

        bool Gain(float health, float shield)
        {
            if (!room) return loop.TryApplyGain(health, shield, false); if (!(health + shield > 0f)) return false;
            if (!mirror) return SpeedRoom.Lobby != null && SpeedRoom.Lobby.HostGain(SpeedRoom.Me, health, shield);
            if (!(health > 0f && guns.Health < 99.5f || shield > 0f && guns.Shield < 99.5f)) return false;
            return SpeedRoom.Say(RoomWord.Night, w => { w.Write((byte)Op.Gain); w.Write(health); w.Write(shield); }, SpeedRoomPlay.HostActor());
        }
        /// <summary>Fills the gun in your hand and puts rounds in your pocket.</summary>
        bool Fill(int pocket)
        {
            if (!room) return guns.TopUpActiveGun(1f, pocket); if (!guns.HasWeapon || R24LanLoadout.Melee(guns.ActiveWeaponId)) return false;
            if (!mirror) return SpeedRoom.Lobby != null && SpeedRoom.Lobby.HostFillGun(SpeedRoom.Me, pocket);
            if (pocket == 0 && guns.Ammo >= guns.MagazineCapacity) return false;
            return SpeedRoom.Say(RoomWord.Night, new[] { (byte)Op.Ammo, (byte)pocket }, SpeedRoomPlay.HostActor());
        }
        void Drop(Vector3 at)
        {
            if (!room) { SpeedHealthDrops.QueueOffline(at); return; }
            if (!mirror) { if (SpeedRoom.Lobby != null) SpeedRoom.Lobby.HostNightDrop(new Float3(at.x, at.y, at.z)); return; }
            SpeedRoom.Say(RoomWord.Night, w => { w.Write((byte)Op.Drop); SpeedRoomPlay.Put(w, at); }, SpeedRoomPlay.HostActor());
        }

        // ---------------------------------------------------------------- the other side, wherever it lives

        int Foes { get { return mirror ? burned.Length : Bots == null ? 0 : Bots.BodyCount; } }
        float LastRam { get { return mirror ? SpeedRoomPlay.LastBotRamAt : Bots == null ? -10f : Bots.LastRamAt; } }
        bool ReadBody(int i, out Vector3 feet, out Vector3 chest)
        {
            feet = chest = Vector3.zero; if (!mirror) { if (Bots == null || i < 0 || i >= Bots.BodyCount) return false; feet = Bots.BotFeet(i); chest = feet + Vector3.up * 1.05f; return true; }
            string actor = SpeedRoomStage.BotActor(i); R24LanRemoteAvatar view; if (actor == null || loop.LanSession == null || !loop.LanSession.TryReadRemoteAvatar(actor, out view) || view == null || !view.Visible) return false;
            feet = view.FeetAt; chest = feet + Vector3.up * 1.05f; return true;
        }
        /// <summary>A living enemy: feet and chest.</summary>
        bool ReadFoe(int i, out Vector3 feet, out Vector3 chest)
        {
            if (!mirror) { feet = chest = Vector3.zero; return Bots != null && Bots.ReadEnemy(i, out feet, out chest); }
            var lobby = SpeedRoom.Lobby; R24LanHealthState h; return ReadBody(i, out feet, out chest) && lobby != null && lobby.TryReadHealth(SpeedRoomStage.BotActor(i), out h) && h.Life == LifeState.Alive;
        }
        bool FoeHurt(int i, float damage, Vector3 at)
        {
            if (!mirror) return Bots != null && Bots.HurtBot(i, damage, at); SpeedRoomPlay.Hit(SpeedRoomStage.BotActor(i), damage, at, Vector3.zero); return true;
        }
        void FoeShock(Vector3 at, float radius, float damage, float push) { if (!mirror) { if (Bots != null) Bots.Shock(at, radius, damage, push); } else SpeedRoomPlay.Blast(at, radius, damage, push); }
        bool FoeFromRoad(int i, float damage, float every, Vector3 chest)
        {
            if (!mirror) return Bots != null && Bots.ShockFromRoad(i, damage, every); if (Time.time - burned[i] < every) return false; burned[i] = Time.time; return FoeHurt(i, damage, chest);
        }
        int FoeFreeze(Vector3 at, float radius, float seconds)
        {
            if (!mirror) return Bots == null ? 0 : Bots.FreezeNear(at, radius, seconds); int n = 0; Vector3 feet, chest; for (int i = 0; i < Foes; i++) if (ReadFoe(i, out feet, out chest) && (chest - at).sqrMagnitude < radius * radius) n++;
            if (n > 0) SpeedRoom.Say(RoomWord.Night, w => { w.Write((byte)Op.Freeze); SpeedRoomPlay.Put(w, at); w.Write(radius); w.Write(seconds); }, SpeedRoomPlay.HostActor()); return n;
        }
        int FoeNearest(Vector3 from, float within, int except, int also)
        {
            if (!mirror) return Bots == null ? -1 : Bots.NearestEnemy(from, within, except, also); int best = -1; float near = within * within; Vector3 feet, chest;
            for (int i = 0; i < Foes; i++) { if (i == except || i == also || !ReadFoe(i, out feet, out chest)) continue; float d = (chest - from).sqrMagnitude; if (d < near) { near = d; best = i; } } return best;
        }
        int FoeUnrammed(Vector3 from, float within)
        {
            if (!mirror) return Bots == null ? -1 : Bots.NearestUnrammed(from, within); int best = -1; float near = within * within; Vector3 feet, chest;
            for (int i = 0; i < Foes; i++) { if (!SpeedRoomPlay.Rammable(SpeedRoomStage.BotActor(i)) || !ReadFoe(i, out feet, out chest)) continue; float d = (chest - from).sqrMagnitude; if (d < near) { near = d; best = i; } } return best;
        }
        /// <summary>Everybody your body passes between two points. Returns how many.</summary>
        int FoeSweep(Vector3 a, Vector3 b, float reach, float damage, Vector3 push)
        {
            if (!mirror) return Bots == null ? 0 : Bots.RamSweep(a, b, reach, damage, push); int n = 0; Vector3 feet, chest, ab = b - a; float l = ab.sqrMagnitude; if (l > 400f) return 0;
            for (int i = 0; i < Foes; i++)
            {
                string actor = SpeedRoomStage.BotActor(i); if (!SpeedRoomPlay.Rammable(actor) || !ReadFoe(i, out feet, out chest)) continue; float t = l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(chest - a, ab) / l) : 0f;
                // Their body is shown a moment late: reach a little further.
                if (Vector3.Distance(chest, a + ab * t) > reach + .25f) continue; SpeedRoomPlay.NoteRam(actor); SpeedRoomPlay.Hit(actor, damage, chest, push); n++;
            }
            return n;
        }

        /// <summary>Where the guest of this wave is, on any headset.</summary>
        internal bool BossPlace(out Vector3 at)
        {
            at = Vector3.zero; if (mirror) return SpeedRoomStage.BossPlace(out at); for (int i = 0; Bots != null && i < Bots.BodyCount; i++) if (Bots.PuppetOf(i) is SpeedBoss && Bots.ReadHealth(i) > 0f) { at = Bots.BotFeet(i); return true; } return false;
        }
        internal int PicksDone { get { return Hand.Picks; } }
        internal int WaveSeen { get { return mirror ? Mathf.Max(0, shownWave) : Bots == null ? 0 : Bots.CurrentWave; } }
        internal string RoomLine() { return "room=" + (mirror ? "guest" : "host") + " stage=" + stage + " cleared=" + clearedWave + " owed=" + owed + " riffs=" + HeldLine() + " pals=" + pals.Count + (mirror && told != null ? " told wave=" + told.Wave + " left=" + told.Left + " lives=" + told.Lives : " missing=" + Missing()); }
    }
}
#endif
