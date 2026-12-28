#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Bots;
using Ashfall.Integration.Playable.AudioTraversal;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;
using Ashfall.Modules.HealthStates;
using Ashfall.Integration.Playable.MatchZone;

namespace Ashfall.Integration.Playable.BotMove
{
    // BOTMOVE modes: what the bots do besides moving.
    //   zombie  swords only; they come for the player and cut when they reach him
    //   guns    any gun; they keep their distance, find a line of sight and fire in the author's rhythm
    // A bot can be shot and cut like any target (it has a body and a head on the campaign bots' combat layer and
    // is wired into the weapons' own world-hit hooks), dies as a remote player does, and comes back a few seconds later.
    public sealed partial class R26BotRuntime
    {
        const float BotHealth = Ashfall.Modules.HealthStates.HealthService.MaxHealth, RespawnSeconds = 5;
        const float ThreatMemory = 3f, BuildCooldown = 8f, DefenseRetryDelay = .35f;
        string modeName = "", modeWeapon = "ump"; bool armed;
        bool IsMeleeMode { get { return modeName == "zombie" || modeName == "swords" || Speed.LoudRules.On(Speed.LoudRules.Kind.Katanas); } }
        public string ActiveBotMode { get { return modeName; } }
        public string ActiveBotWeapon { get { return modeWeapon; } }
        public int ShotsFired, HitsOnPlayer, HitsTaken, BotDeaths; public float DamageToPlayer;
        // 0..1: scales bot damage and aim. The game's own bot difficulty setting drives it (plus wave ramp in WAVES mode).
        float Difficulty { get { var settings = loop == null || loop.UI == null ? null : loop.UI.Settings; float baseDiff = settings == null ? .5f : SpeedBotSkill.Now(settings.BotDifficulty); return Mathf.Clamp01(baseDiff + WaveDifficultyBonus); } }

        sealed partial class Bot
        {
            public string Id,Name;
            public bool TravelPurpose,EscapingZone;
            public float SeekAfter, NextSeekGoal;
            public Vector3 SeekGoal;
            public double RegenAfter;
            public int Deaths;
            public float Shield; public double NextRegen;
            public double ProtectedUntil;
            public int BuildsRemaining;
            public float BuildReadyAt, DefenseRetryAt, ThreatUntil;
            public bool ThreatFromHit;
            public Vector3 ThreatOrigin;
            public double RespawnAt;
            public float Health = BotHealth, AttackAt, SwingTime = -1, SightTimer, RegoalTimer, BurstLeft, ShotTimer, PauseTimer, LostSight;
            public double ReviveCueAt = -1;
            public bool HaveCover; public Vector3 CoverGoal, CoverThreat; public float CoverRecheckAt;
            public bool Downed, TargetsPlayer; public Bot TargetBot, RescueTarget; public bool RescuingPlayer; public float RescueTime, RescueGrace, HeardUntil, PlayerRescueTime, LastShot = -1000; public Vector3 HeardAt;
            public SpeedGroundDrone TargetDrone;
            public SpeedBotPersonality Personality;
            // F1: one cached delegate per bot. The old inline lambda captured `bot`, so a closure and a
            // delegate were allocated for every bot on every frame.
            System.Func<float> randomValue;
            public System.Func<float> RandomValue => randomValue ??= NextRandom;
            float NextRandom() => Random.Value;
            public bool ReviveHoldLocked;
            public bool Dead, Sight, SwingHit; public float LungeAt, LungeTell = -1f; public GameObject Hitbox; public Collider BodyCollider, HeadCollider; public R26RemoteEquipment Equipment; public AudioSource Voice; public int Shots;
        }
        struct Bullet { public Bot Owner; public Vector3 Origin, Direction; public float Distance; public double Age; public R24LanBallisticProfile Gun; public int Slot; public long Visual; }
        readonly List<Bullet> bullets = new List<Bullet>(32); readonly Dictionary<Collider, Bot> owners = new Dictionary<Collider, Bot>();
        R23HandsWeapons hooked; Func<Collider, bool> priorActor, priorHead; Func<Collider, string> priorMelee;

        static readonly string[] PreferredBlades = { "katana", "excalibur", "cyberblade", "knife", "axe" };
        // 1.0.5: enforce map/match weapon restrictions for bots (e.g. swords-only maps never arm bots with guns).
        internal static string ResolveBotMode(string requestedMode, Match.R24PlayableMatchRules rules)
        {
            string requested = requestedMode ?? "";
            if (requested.Length == 0 || requested == "off" || requested == "move" || rules == null) return requested;
            bool zombieRequested = requested.StartsWith("zombie", StringComparison.Ordinal);
            bool swordsOnly = rules.Loadout == "swords";
            string firstGun = null;
            foreach (string id in Match.R24PlayableMatchRules.StartWeapons)
            {
                if (R24LanLoadout.Melee(id) || id == "grapple" || !rules.ItemEnabled(id) || R24LanLoadout.IsExplosiveLauncher(id)) continue;
                R24LanBallisticProfile profile;
                if (R24LanBallisticProfile.TryRead(id, out profile)) { firstGun = id; break; }
            }
            if (firstGun == null) swordsOnly = true;
            if (swordsOnly)
            {
                string blade = "katana";
                foreach (string candidate in PreferredBlades) if (rules.ItemEnabled(candidate)) { blade = candidate; break; }
                return (zombieRequested ? "zombie:" : "swords:") + blade;
            }
            if (requested.StartsWith("guns", StringComparison.Ordinal))
            {
                string gun = requested.Contains(":") ? requested.Substring(requested.IndexOf(':') + 1) : "ump";
                if (rules.MagnumMap && rules.ItemEnabled("magnum")) return "guns:magnum";
                R24LanBallisticProfile profile;
                if (!rules.ItemEnabled(gun) || !R24LanBallisticProfile.TryRead(gun, out profile) || R24LanLoadout.Melee(gun) || R27WeaponArtGate.Hidden(gun) || R24LanLoadout.IsExplosiveLauncher(gun))
                {
                    string fallback = (!string.IsNullOrEmpty(rules.Loadout) && rules.ItemEnabled(rules.Loadout) && !R24LanLoadout.Melee(rules.Loadout) && !R24LanLoadout.IsExplosiveLauncher(rules.Loadout) && R24LanBallisticProfile.TryRead(rules.Loadout, out profile)) ? rules.Loadout : firstGun;
                    return "guns:" + fallback;
                }
            }
            return requested;
        }
        Match.R24PlayableMatchRules ActiveModeRules(R24LanLobby lobby)
        {
            if (onlineHost) return lobby != null && lobby.SelectedMap != null ? lobby.SelectedMap.SourceRules : null;
            if (loop == null) return null;
            if (loop.ActualMatchRules != null) return loop.ActualMatchRules;
            var rules = loop.OfflineMatchRules;
            string mapId = loop.Map == null ? null : loop.Map.MapId;
            if (!string.IsNullOrEmpty(mapId) && (rules == null || rules.MapId != mapId))
            {
                var preset = Match.R27MapHostPreset.Find(mapId);
                if (preset != null) return preset.RulesFor(mapId, 2);
            }
            return rules;
        }
        Match.R24PlayableMatchRules askedRules; string askedMode, askedName, askedWeapon; int askedAt = -99;
        void SyncBotMode(R24LanLobby lobby)
        {
            var modeRules = ActiveModeRules(lobby);
            string selected = SelectedMode;
            if (modeRules != null && (modeRules.Mode == "waves" || Speed.SpeedGigRun.CrewFor(modeRules) != null || Speed.SpeedMixtape.Runs(modeRules) || Speed.SpeedRoomTape.Band >= 0) && (selected == "off" || selected == "move")) selected = "guns";
            string localMode = selected == "guns" ? "guns:" + SelectedGun : selected;
            string requested = launchMode ?? (markerCount > 0 ? markerMode : launchCount > 0 ? "guns" : localMode);
            // The answer hangs on the wish and the rules only; look again twice a second for a gun whose art has arrived.
            if (ReferenceEquals(modeRules, askedRules) && requested == askedMode && modeName == askedName && modeWeapon == askedWeapon && Time.frameCount - askedAt < 36) return;
            SetMode(ResolveBotMode(requested, modeRules)); askedRules = modeRules; askedMode = requested; askedName = modeName; askedWeapon = modeWeapon; askedAt = Time.frameCount;
        }
        void SetMode(string text)
        {
            string name = "", weapon = "ump"; text = text ?? "";
            if (text.StartsWith("zombie", StringComparison.Ordinal)) { name = "zombie"; weapon = text.Contains(":") ? text.Substring(text.IndexOf(':') + 1) : "katana"; if (!R24LanLoadout.Melee(weapon)) weapon = "katana"; }
            else if (text.StartsWith("swords", StringComparison.Ordinal)) { name = "swords"; weapon = text.Contains(":") ? text.Substring(text.IndexOf(':') + 1) : "katana"; if (!R24LanLoadout.Melee(weapon)) weapon = "katana"; }
            else if (text.StartsWith("guns", StringComparison.Ordinal)) { name = "guns"; weapon = text.Contains(":") ? text.Substring(text.IndexOf(':') + 1) : "ump"; R24LanBallisticProfile gun; if (!R24LanBallisticProfile.TryRead(weapon, out gun) || R24LanLoadout.Melee(weapon)) weapon = "ump"; }
            if (name == modeName && weapon == modeWeapon) return;
            bool changeOutfit = (name == "zombie") != (modeName == "zombie");
            DiscardRounds();
            modeName = name; modeWeapon = weapon; armed = name.Length != 0;
            if (bots.Count > 0 && changeOutfit) AssignRoundOutfits();
            foreach (var bot in bots)
            {
                bot.Style = OutfitForBot(bot);
                bot.SwingTime = -1;
                Arm(bot);
                SetColliders(bot, HasCombatBody && !bot.Dead);
            }
        }
        void Arm(Bot bot)
        {
            if (night == null && !onlineHost && Speed.SpeedShow.Current != null) { string own = Speed.SpeedShow.Current.BotGun(bot.Index); if (own != null) bot.Gun = own; }
            bot.HandsFree = false; bot.Equipment = armed ? new R26RemoteEquipment("botmove-" + bot.Index, GunOf(bot), 1, false, false) : null;
            bot.Pilot.Skill.RightHandShare = armed ? 0 : .1f; bot.Pilot.HoldRight = false; bot.Pilot.ArriveRadius = MeleeBot(bot) ? 1.9f : 6;   // a melee bot stops inside cutting reach (2.7 m, chest to his head)
        }
        // ---- wiring into the weapons: bullets and blades find a bot as they find any world target ----
        R23TraversalAudio traversalAudio;
        void HearPlayerFootfall(R23Footfall kind,string surface)
        {
            if (!armed || !BotAttacksAllowed || kind==R23Footfall.None || loop.Gameplay.Health<=0) return;
            Vector3 origin=loop.Rig.transform.position;
            float range=kind==R23Footfall.Walk?18:30;
            foreach(var bot in bots)
            {
                if(bot.Dead||Allied(bot)||(R26BotWorldUnity.U(bot.Body.Feet)-origin).sqrMagnitude>range*range)continue;
                bot.HeardAt=origin;bot.HeardUntil=runTime+6;
            }
        }
        void Hook()
        {
            var g = loop.Gameplay; if (g == null || ReferenceEquals(g, hooked)) return; Unhook(); hooked = g;
            g.LocalBulletSegment+=PlayerBulletSegment;
            traversalAudio=loop.TraversalAudio;
            if(traversalAudio!=null)traversalAudio.FootfallPlayed+=HearPlayerFootfall;
            priorActor = g.WorldBulletActor; priorHead = g.WorldBulletHeadshot; priorMelee = g.MeleeWorldTargetId;
            g.WorldBulletActor = IsBot; g.WorldBulletHeadshot = IsBotHead; g.MeleeWorldTargetId = BotTargetId; g.WorldHit += BotHit; g.ChordRang += HearChord; g.StageLanded += StageHitBot;
        }
        void Unhook()
        {
            if(traversalAudio!=null)traversalAudio.FootfallPlayed-=HearPlayerFootfall;
            traversalAudio=null;
            if (hooked == null) return;
            // Put back what was there, unless someone has since replaced our hooks with their own.
            if (hooked.WorldBulletActor == (Func<Collider, bool>)IsBot) hooked.WorldBulletActor = priorActor;
            if (hooked.WorldBulletHeadshot == (Func<Collider, bool>)IsBotHead) hooked.WorldBulletHeadshot = priorHead;
            if (hooked.MeleeWorldTargetId == (Func<Collider, string>)BotTargetId) hooked.MeleeWorldTargetId = priorMelee;
            hooked.LocalBulletSegment-=PlayerBulletSegment;
            hooked.WorldHit -= BotHit; hooked.ChordRang -= HearChord; hooked.StageLanded -= StageHitBot; hooked = null; priorActor = priorHead = null; priorMelee = null;
        }
        bool IsBot(Collider c) { return c != null && (owners.ContainsKey(c) || Speed.Boss.SpeedTargets.Has(c)) || priorActor != null && priorActor(c); }
        bool IsBotHead(Collider c) { Bot bot; return c != null && owners.TryGetValue(c, out bot) && c == bot.HeadCollider || priorHead != null && priorHead(c); }
        string BotTargetId(Collider c) { Bot bot; if (c != null && owners.TryGetValue(c, out bot)) return bot.Dead ? null : "botmove/" + bot.Index; if (Speed.Boss.SpeedTargets.Has(c)) return Speed.Boss.SpeedTargets.Id(c); return priorMelee == null ? null : priorMelee(c); }
        /// <summary>An amp, a lock, a bike: hit like a body, with the same numbers.</summary>
        bool TargetHit(Collider c, float amount)
        {
            if (!Speed.Boss.SpeedTargets.Has(c) || !(amount > 0f) || float.IsInfinity(amount) || !BotAttacksAllowed) return false;
            var g = loop.Gameplay; float momentum = SpeedModifierBus.MomentumDamageMultiplier; if (float.IsFinite(momentum)) amount *= Mathf.Clamp(momentum, 1f, Speed.AllNighter.RiffMods.MomentumCap);
            if (Speed.AllNighter.RiffMods.ShotScale != null) amount *= Speed.AllNighter.RiffMods.ShotScale(g.ActorBulletContact ? g.ActorBulletVolley : 0);
            amount *= loop.ActualMatchRules.Damage; var blade = g.ActiveBladeDamagePoint; Vector3 at = blade ?? (g.ActorBulletContact ? g.ActorBulletPoint : c.bounds.center); float loss; Speed.Boss.SpeedTargets.Hit(c, amount, at, out loss);
            if (g.ActorBulletContact) { g.RoadImpact(g.ActorBulletPoint, g.ActorBulletNormal, (g.ActorBulletPoint - g.ActorBulletOrigin).normalized); if (loss > 0f) g.PlayConfirmedHitCue(); }
            if (loss > 0f) { SpeedHeat.Dealt(loss); if (blade.HasValue) loop.CombatDamageNumbers?.EmitBlade(loss, at, false); else loop.CombatDamageNumbers?.Emit(loss, at + Vector3.up * .3f, false); }
            return true;
        }
        void BotHit(Collider c, float amount)
        {
            if (TargetHit(c, amount)) return;
            Bot bot; if (c == null || !owners.TryGetValue(c, out bot) || bot.Dead || float.IsNaN(amount) || amount <= 0) return;
            bool allied = Allied(bot);
            if (allied && !loop.ActualMatchRules.FriendlyFire) return;
            var g = loop.Gameplay;
            // SPEED momentum damage: the local player's bullets and melee hit harder at speed (1x..2x).
            float momentum = Ashfall.Integration.Playable.Speed.SpeedModifierBus.MomentumDamageMultiplier;
            if (float.IsFinite(momentum)) amount *= Mathf.Clamp(momentum, 1f, Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.MomentumCap);
            if (!allied && Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.ShotScale != null) amount *= Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.ShotScale(g.ActorBulletContact ? g.ActorBulletVolley : 0);
            var loss = Damage(bot, amount, "player", isHeadshot: g.ActorBulletContact && c == bot.HeadCollider);
            if (loss.Total <= 0) return;
            if (!allied) { SpeedHeat.Dealt(loss.Total); Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.Hurt?.Invoke(bot.Index, loss.Total, g.ActorBulletContact && c == bot.HeadCollider, bot.Dead, R26BotWorldUnity.U(bot.Body.Feet) + Vector3.up * 1.1f); }
            if (momentum >= 1.25f)
                SpeedModifierBus.RaiseSfx("momentum_hit", R26BotWorldUnity.U(bot.Body.Head), Mathf.Clamp01(0.45f + (momentum - 1f) * 0.45f));

            HitsTaken++;
            if (g.ActorBulletContact)
            {
                if (!allied && !bot.Dead) RememberFire(bot, g.ActorBulletOrigin, true);
                g.PlayActorBulletHit(g.ActorBulletPoint, g.ActorBulletNormal, loss.Health > 0,
                    bot.Avatar.transform, null, g.ActorBulletPoint, g.ActorBulletNormal);
                g.PlayConfirmedHitCue();
            }
            var numbers = loop.CombatDamageNumbers;
            var blade = g.ActiveBladeDamagePoint;
            if (blade.HasValue) numbers?.EmitBlade(loss.Total, blade.Value, loss.Shield > 0);
            else numbers?.Emit(loss.Total, R26BotWorldUnity.U(bot.Body.Head) + Vector3.up * .15f, loss.Shield > 0);
            bot.HeardAt = loop.Rig.transform.position; bot.HeardUntil = runTime + 4;
        }
        public bool ApplyKillstreakDamage(int botIndex, float damage, Vector3 hitPos, string weaponName, bool isHeadshot = false)
        {
            if (!HasLiveKillstreakRoster || botIndex < 0 || botIndex >= bots.Count) return false;
            var bot = bots[botIndex];
            if (!LiveKillstreakTarget(bot)) return false;
            if (onlineHost)
            {
                // F1: a LAN host's killstreak hurts host bots through the lobby's authoritative damage funnel,
                // so health, kills, scores, hit markers and damage numbers sync like any other hit.
                var lobby = ActiveHostLobby;
                if (lobby == null || Allied(bot)) return false;
                var point = R26BotWorldUnity.V(hitPos).IsFinite ? hitPos : R26BotWorldUnity.U(bot.Body.Head);
                return lobby.ApplyHostKillstreakDamage(bot.Id, damage, new Ashfall.Core.Float3(point.x, point.y, point.z));
            }
            var rules = loop.ActualMatchRules;
            if (Allied(bot) && rules?.FriendlyFire != true) return false;
            if (isHeadshot && rules != null) damage = rules.ScaleHeadshotDamage(damage, true);
            var loss = Damage(bot, damage, "player", isHeadshot: isHeadshot);
            if (loss.Total <= 0) return false;

            HitsTaken++;
            var numberPosition = R26BotWorldUnity.V(hitPos).IsFinite ? hitPos : R26BotWorldUnity.U(bot.Body.Head);
            loop.CombatDamageNumbers?.Emit(loss.Total, numberPosition, loss.Shield > 0);
            return true;
        }

        public int ApplyKillstreakBlast(Vector3 center, float radius, float maxDamage, string weaponName)
        {
            if (!HasLiveKillstreakRoster || !(radius > 0) || float.IsInfinity(radius) ||
                !(maxDamage > 0) || float.IsInfinity(maxDamage)) return 0;
            int hits = 0;
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (!LiveKillstreakTarget(bot)) continue;
                var feet = R26BotWorldUnity.U(bot.Body.Feet);
                var head = R26BotWorldUnity.U(bot.Body.Head);
                var body = head - feet;
                var point = feet + body * Mathf.Clamp01(Vector3.Dot(center - feet, body) / Mathf.Max(.001f, body.sqrMagnitude));
                float fraction = 1f - Vector3.Distance(center, point) / radius;
                if (fraction > 0 && ApplyKillstreakDamage(i, maxDamage * fraction, point, weaponName)) hits++;
            }
            return hits;
        }

        bool MatchActors { get { if (onlineHost) { var l = ActiveHostLobby; return l != null && l.SelectedMap != null && l.SelectedMap.Active && l.SelectedMap.Rules != null && !l.SelectedMap.Results && l.RoundCountdown <= 0; } return loop != null && loop.ActualMatchRules != null && loop.MatchActive; } }
        bool BotAttacksAllowed { get { return onlineHost ? MatchActors : (MatchActors && loop.BotMoveWorldLive && !(loop.OfflineScores?.Finished ?? false)); } }
        void DiscardRounds()
        {
            DropLobs();DropStage();
            if(loop!=null&&loop.Gameplay!=null)
                foreach(var b in bullets)loop.Gameplay.CancelBotFlight(b.Slot,b.Visual);
            bullets.Clear();
        }
        bool HasCombatBody { get { return armed || MatchActors || !DebugOverride && SelectedMode=="move"; } }
        int Team(Bot bot)
        {
            if (onlineHost) return bot.OnlineTeam;
            var rules = loop.ActualMatchRules;
            if (rules != null && rules.Mode == "waves") return Match.R28WaveRules.BotTeam;
            return rules == null || rules.Teams <= 0 ? -1 : BotTeam(bot.Index, loop.LocalMatchTeam, rules.Teams);
        }
        bool Allied(Bot bot) { return Team(bot) >= 0 && Team(bot) == LocalTeam; }
        internal int RestoreAlliedShields(Explosives.R23GrenadeBlast pulse)
        {
            if (onlineHost) return 0;
            int restored=0;
            foreach(var bot in bots){
                if(bot.Dead||bot.Downed||!Allied(bot)||bot.Shield>=100)continue;
                var head=R26BotWorldUnity.U(bot.Body.Feet)+Vector3.up*1.5f;
                float gain=pulse.ShieldAt(new Ashfall.Core.Float3(head.x,head.y,head.z));
                if(gain<=0)continue;
                bot.Shield=Mathf.Min(100,bot.Shield+gain);restored++;
            }
            return restored;
        }
        bool SameSide(Bot a, Bot b) { return Team(a) >= 0 && Team(a) == Team(b); }
        public int LiveCount { get { return bots.Count; } }
        public bool HasRescuer { get { foreach (var bot in bots) if (HasCombatBody && !bot.Dead && Allied(bot)) return true; return false; } }
        public void ReadMarker(int index, out int team, out Vector3 feet, out bool inactive)
        {
            Bot bot = bots[index]; team = Team(bot); feet = R26BotWorldUnity.U(bot.Body.Feet); inactive = bot.Dead;
        }
        void PublishBot(Bot bot)
        {
            loop.OfflineScores?.SetBot(new Ashfall.Modules.Modes.ModeActor(bot.Id,bot.Name,Team(bot),bot.Downed?"downed":bot.Dead?"eliminated":"alive",true,false));
        }
        internal void AppendScoreRows(List<WorldScores.R24WorldScoreRow> rows)
        {
            if(loop==null||loop.OfflineScores==null||boundEpoch!=loop.MatchEpoch||boundRound!=loop.MatchRound)return;
            foreach(var bot in bots){
                int kills=loop.OfflineScores.Kills(bot.Id);
                rows.Add(new WorldScores.R24WorldScoreRow{Id=bot.Id,Name=bot.Name,Team=Team(bot),Life=bot.Downed?"downed":bot.Dead?"eliminated":"alive",Kills=kills,Score=loop.ActualMatchRules!=null&&loop.ActualMatchRules.Teams==0?loop.OfflineScores.Points(bot.Id):kills,Deaths=bot.Deaths});
            }
        }
        void HitPlayer(Bot source,float amount,Vector3 origin)
        {
            if(!BotAttacksAllowed)return;
            var gameplay = loop.Gameplay;
            if (SpeedHeat.Warping) amount *= .5f;   // 0.3.0: a WARP shrugs off half of it
            if (Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath != null && Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath(amount)) return;
            float before = gameplay.Health + gameplay.Shield;
            gameplay.ApplyPlayerDamage(amount, origin);
            float loss = before - (gameplay.Health + gameplay.Shield);
            if (loss <= 0) return;
            HitsOnPlayer++;
            DamageToPlayer += loss;
            loop.OfflineScores?.Observe(gameplay.LocalMatchHealth, loop.MatchClock, source.Id);
        }
        void RestoreBot(Bot bot)
        {
            var rules=loop.ActualMatchRules;
            bot.HeardUntil = 0;
            bot.SeekAfter = runTime + seekDelay;
            bot.NextSeekGoal = 0;
            bot.RegenAfter=loop.MatchClock+Match.R24PlayableMatchRules.RegenDelay;
            bot.NextRegen=bot.RegenAfter;
            bot.Health=BotHealth;
            bot.Shield=rules==null?0:Ashfall.Modules.HealthStates.HealthService.MaxShield;
            bot.ProtectedUntil=rules==null?0:loop.MatchClock+rules.Protection;
            bot.BuildsRemaining=rules==null?0:rules.StartingBuilds;
            PublishBot(bot);
        }
        (float Shield, float Health, float Total) Damage(Bot bot, float amount, string killer = null, bool zone = false, bool isHeadshot = false)
        {
            if (bot.Dead || !(amount > 0) || float.IsInfinity(amount) || loop.MatchClock < bot.ProtectedUntil ||
                loop.ActualMatchRules != null && !BotAttacksAllowed) return default;
            if (!zone && loop.ActualMatchRules != null) amount *= loop.ActualMatchRules.Damage;
            if (bot.Puppet != null) amount = bot.Puppet.Filter(amount, isHeadshot, killer);
            if (amount <= 0) return default;

            float beforeShield = bot.Shield, beforeHealth = bot.Health;
            bot.RegenAfter = loop.MatchClock + Match.R24PlayableMatchRules.RegenDelay;
            float absorbed = zone ? 0 : Mathf.Min(beforeShield, amount);
            bot.Shield -= absorbed;
            bot.Health = Mathf.Max(0, beforeHealth - (amount - absorbed));
            float shieldLoss = beforeShield - bot.Shield, healthLoss = beforeHealth - bot.Health;
            bot.Personality?.OnTookDamage(runTime, bot.Health + bot.Shield);
            if (bot.Health <= 0) KnockOut(bot, killer, true, isHeadshot);
            return (shieldLoss, healthLoss, shieldLoss + healthLoss);
        }
        /// <summary>A map made of rooms: up on the outside of its roof there is nobody to play with. Back in.</summary>
        void ComeInside(Bot bot)
        {
            var g = loop.Map.ForgeGameplay; if (g == null || !g.Close || bot.Dead || bot.Puppet != null || runTime < bot.RoofLook) return; bot.RoofLook = runTime + .5f;
            if (roofMap != loop.Map.MapId) { roofMap = loop.Map.MapId; roofFloor = float.NegativeInfinity; foreach (var s in g.Ffa) if (s.position != null && s.position.Length == 3) roofFloor = Mathf.Max(roofFloor, loop.Map.transform.TransformPoint(new Vector3(s.position[0], s.position[1], s.position[2])).y); }
            Vector3 feet = R26BotWorldUnity.U(bot.Body.Feet);
            if (feet.y < roofFloor + 2.5f || Physics.Raycast(feet + Vector3.up, Vector3.up, 40f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) { bot.RoofSeen = 0; return; }
            if (++bot.RoofSeen < 3) return; bot.RoofSeen = 0; R26Vec fresh = bot.SpawnFeet;
            if (!onlineHost && !TryReplacementSite(bot, out fresh)) return;
            Debug.Log("BOT back inside from " + feet.ToString("0.0")); bot.Pilot.Place(fresh + new R26Vec(0, .3f, 0), bot.Body.Yaw); bot.Pilot.Goal = fresh; bot.GoalTimer = 0;
        }
        string roofMap; float roofFloor;
        sealed partial class Bot { public float RoofLook; public int RoofSeen; }
        bool CheckMatchFall(Bot bot)
        {
            if (!MatchActors || (!bot.Downed && bot.Dead) ||
                (bot.Body.Feet.IsFinite && !loop.Map.IsBelowFallFailsafe(bot.Body.Feet.Y))) return false;
            if (onlineHost) { ActiveHostLobby?.ApplyBotFallDeath(bot.Id); return true; }
            KnockOut(bot, null, false);
            return true;
        }
        void KnockOut(Bot bot, string killer, bool revivable, bool isHeadshot = false)
        {
            var rules = loop.ActualMatchRules;
            bool newDeath = !bot.Dead;
            bot.ThreatUntil=0;bot.RescueTarget=null;bot.RescuingPlayer=false;bot.RescueTime=0;bot.ReviveHoldLocked=false;
            bot.Dead = true; bot.Downed = revivable && rules != null && rules.Mode == "revive" && Team(bot) >= 0;
            bot.RespawnAt = (rules == null ? runTime : loop.MatchClock) + (bot.Downed ? (float)rules.DownedSeconds : rules == null ? RespawnSeconds : (rules.Mode=="revive" || rules.Mode=="waves") ? float.PositiveInfinity : (float)rules.RespawnDelay);
            bot.Health = bot.Shield = 0;
            if (newDeath) { bot.Deaths++; BotDeaths++; bot.Puppet?.Fell(); }
            PublishBot(bot);
            SetColliders(bot,false); bot.Pilot.HoldRight = false; bot.SwingTime = -1;
            if (newDeath && bot.Avatar != null) bot.Avatar.SetDeathPush(DeathPush(bot, killer, isHeadshot));
            if (newDeath)
                loop.OfflineScores?.Knockdown(bot.Id, killer, bot.Deaths, loop.MatchClock,
                    R26BotWorldUnity.U(bot.Body.Feet), isHeadshot);
        }
        /// <summary>
        /// Warp Speed playtest 1: the corpse fling (velocity change, m/s) for this kill. Along the killing shot (the local
        /// player's bullet, else from the killer toward the body) at 8 m/s, +4 for a headshot, plus half the killer's own
        /// velocity (a 60 m/s fly-by kill throws the body along with it), plus a 3.5 m/s lift. Capped at 40 m/s.
        /// World deaths (fall, zone) only get the lift.
        /// </summary>
        Vector3 DeathPush(Bot bot, string killer, bool headshot)
        {
            Vector3 chest = (bot.Body != null ? R26BotWorldUnity.U(bot.Body.Feet) : bot.Avatar != null ? bot.Avatar.transform.position : Vector3.zero) + Vector3.up * 1.2f, from = chest, killerVelocity = Vector3.zero;
            var g = loop.Gameplay;
            if (runTime < bot.FlingUntil) return Vector3.ClampMagnitude(bot.Fling * 1.3f + Vector3.up * 3f, 40f);   // 0.3.0: rammed or shocked
            if (killer == "player" && loop.Rig != null && loop.Rig.Head != null)
            {
                from = g != null && g.ActorBulletContact ? g.ActorBulletOrigin : loop.Rig.Head.transform.position;
                killerVelocity = loop.Rig.MotionVelocity;
            }
            else if (killer != null)
                for (int i = 0; i < bots.Count; i++)
                    if (bots[i] != bot && bots[i].Id == killer && bots[i].Body != null)
                    {
                        from = R26BotWorldUnity.U(bots[i].Body.Feet) + Vector3.up * 1.3f;
                        killerVelocity = R26BotWorldUnity.U(bots[i].Body.Velocity);
                        break;
                    }
            Vector3 along = chest - from;
            along = along.sqrMagnitude > .0001f ? along.normalized : Vector3.zero;
            if (!float.IsFinite(killerVelocity.x + killerVelocity.y + killerVelocity.z)) killerVelocity = Vector3.zero;
            Vector3 push = along * (killer == null ? 0f : headshot ? 12f : 8f) + killerVelocity * .5f + Vector3.up * 3.5f;
            return Vector3.ClampMagnitude(push, 40f);
        }
        void Revive(Bot bot)
        {
            var rules=loop.ActualMatchRules;
            bot.Shield=rules.ReviveShield;bot.ProtectedUntil=loop.MatchClock+rules.Protection;bot.RegenAfter=loop.MatchClock+Match.R24PlayableMatchRules.RegenDelay;bot.NextRegen=bot.RegenAfter;bot.Health=rules.ReviveHealth; bot.Dead = bot.Downed = false; bot.PlayerRescueTime = 0; bot.ReviveHoldLocked = false; bot.Pilot.HoldStill = false; bot.Pilot.ForceJetpack = false; PublishBot(bot); SetColliders(bot,true);
        }
        void ApplySquadGoal(Bot bot)
        {
            var ping = loop.TeamMarks;
            if (!bot.EscapingZone && !bot.RescuingPlayer && bot.RescueTarget == null && Allied(bot) && ping != null && ping.Current!=null && ping.Remaining>0)
                {bot.Pilot.Goal = R26BotWorldUnity.V(ping.Current.Position);bot.Pilot.ArriveRadius=1.2f;bot.Pilot.FaceTarget=false;bot.Pilot.ForceJetpack=true;bot.TravelPurpose=true;}
            var zone = loop.MatchZoneOwner;
            if (loop.ActualMatchRules == null || zone == null || zone.State == null || loop.MatchZone == null || !loop.ActualMatchRules.ZoneEnabled) return;
            Vector3 goal;
            if (loop.MatchZone.TrySafeGoal(R26BotWorldUnity.U(bot.Body.Feet),R26BotWorldUnity.U(bot.Pilot.Goal),out goal))
                {bot.Pilot.Goal = R26BotWorldUnity.V(goal);bot.Pilot.ArrivalHeight=5;bot.Pilot.ArriveRadius=.65f;bot.Pilot.HoldRight=false;bot.Pilot.FaceTarget=false;bot.TravelPurpose=true;}
            R24ZoneDamage damage;
            if (HasCombatBody && loop.MatchZone.TryRequestActorDamage(bot.Id,R26BotWorldUnity.U(bot.Body.Feet),bot.ProtectedUntil,out damage,bot.Deaths))
            {
                if (onlineHost) ActiveHostLobby?.ApplyBotZoneDamage(bot.Id, damage.Amount);
                else Damage(bot,damage.Amount,zone:true);
            }
        }
        bool Rescue(Bot bot,float dt)
        {
            var rules=loop.ActualMatchRules;
            if(rules==null||rules.Mode!="revive"||Team(bot)<0)return false;
            Vector3 feet=R26BotWorldUnity.U(bot.Body.Feet),target=Vector3.zero;
            int myTeam = Team(bot);
            float nearest=float.PositiveInfinity;
            string humanTarget = null;
            for (int i = 0; i < humans.Count; i++)
            {
                var h = humans[i];
                if (!h.Downed || !SameTeam(myTeam, h.Team)) continue;
                var patientFeet = h.Feet;
                if (onlineHost && !TryOnlinePatientFeet(h.Actor, out patientFeet)) continue;
                if (!ClosestRescuer(bot, patientFeet, null)) continue; // 1.0.4: one rescuer per patient
                float distance = Vector3.Distance(feet, patientFeet);
                if (distance >= nearest) continue;
                nearest = distance; target = patientFeet; humanTarget = h.Actor;
            }
            Bot ally=null;
            foreach(var other in bots)
            {
                if(!other.Downed||!SameSide(bot,other))continue;
                var otherFeet=R26BotWorldUnity.U(other.Body.Feet);
                if(!ClosestRescuer(bot,otherFeet,other))continue; // 1.0.4: one rescuer per patient
                float distance=Vector3.Distance(feet,otherFeet);
                if(distance>=nearest)continue;
                nearest=distance;target=otherFeet;ally=other;humanTarget=null;
            }
            bool helpHuman = humanTarget != null;
            if(bot.RescuingPlayer!=helpHuman||bot.RescueHumanActor!=humanTarget||bot.RescueTarget!=ally){bot.RescueTime=0;bot.RescueGrace=0;}
            bot.RescuingPlayer=helpHuman;bot.RescueHumanActor=humanTarget;bot.RescueTarget=ally;
            if(!helpHuman&&ally==null)return false;
            bot.Pilot.Goal=R26BotWorldUnity.V(target);bot.Pilot.ArriveRadius=.5f;bot.Pilot.ArrivalHeight=.5f;bot.Pilot.HoldRight=false;
            bool clear = onlineHost
                ? ActiveHostLobby != null && ActiveHostLobby.BotRescueLineClear(F(feet+Vector3.up), F(target+Vector3.up))
                : !Physics.Linecast(feet+Vector3.up,target+Vector3.up,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore);
            bot.Pilot.DirectDrop=clear;
            if(onlineHost)return true; // The host's regular proximity hold validates both poses and completes the revive.
            bool inHold=clear&&nearest<=(bot.RescueTime>0?R24LanLobby.NearbyReviveRange+.35f:R24LanLobby.NearbyReviveRange);
            if(!inHold)
            {
                if(bot.RescueGrace>0)bot.RescueGrace-=dt;
                else bot.RescueTime=0;
            }
            else
            {
                bot.RescueGrace=.25f;
                if((bot.RescueTime+=dt)>=R24LanLobby.BotReviveSeconds)
                {
                    if(helpHuman)loop.Gameplay.TryBotRescue(bot.Index,Team(bot),feet+Vector3.up,target+Vector3.up);
                    else Revive(ally);
                    bot.RescueTime=0;bot.RescueGrace=0;bot.ReviveCueAt=Time.unscaledTimeAsDouble;
                }
            }
            return true;
        }
        // 1.0.4: bots revive visibly. Paddles come out within PaddleShowRange of the patient,
        // the hands spin them while the 10 s hold charges, press them onto the patient for the
        // last 20%, and the completion zap plays on the cue. Hands ride the normal bot pose,
        // so guests see the same motion; the host's hold already marks the bot's paddles.
        const float PaddleShowRange=3f,PaddlePress=.8f,PaddleSpinHz=2.4f;
        internal static int PaddleSpinPoses; // diagnostics: bot poses built mid-hold (spinning or pressing)
        bool BotPaddles(Bot bot,out float progress,out Vector3 patient,out double cue)
        {
            progress=-1;patient=Vector3.zero;cue=-1;
            if(bot==null||bot.Dead||bot.Downed||bot.Body==null)return false;
            if(onlineHost){if(ActiveHostLobby!=null)cue=ActiveHostLobby.RescueCue(bot.Id);}
            else if(bot.ReviveCueAt>=0&&Time.unscaledTimeAsDouble-bot.ReviveCueAt<=1.5)cue=bot.ReviveCueAt;
            bool havePatient=false;
            // Online, the host's proximity hold can run for any allied bot that stands by a downed
            // teammate, rescuer or not; animate whichever bot the host is actually holding for.
            if(onlineHost&&ActiveHostLobby!=null&&ActiveHostLobby.TryBotRescueHold(bot.Id,out float held,out string heldTarget)&&heldTarget!=null)
            {
                progress=held;
                if(TryFindHuman(heldTarget,out var heldHuman)){patient=(heldHuman.Feet+heldHuman.Head)*.5f;return true;}
                foreach(var other in bots)if(other.Id==heldTarget&&other.Body!=null){patient=(R26BotWorldUnity.U(other.Body.Feet)+R26BotWorldUnity.U(other.Body.Head))*.5f;return true;}
                progress=-1;
            }
            if(bot.RescueTarget!=null&&bot.RescueTarget.Body!=null){patient=(R26BotWorldUnity.U(bot.RescueTarget.Body.Feet)+R26BotWorldUnity.U(bot.RescueTarget.Body.Head))*.5f;havePatient=true;}
            else if(bot.RescuingPlayer&&bot.RescueHumanActor!=null&&TryFindHuman(bot.RescueHumanActor,out var human)){patient=(human.Feet+human.Head)*.5f;havePatient=true;}
            if(!havePatient)return cue>=0;
            if(!onlineHost&&bot.RescueTime>0)progress=Mathf.Clamp01(bot.RescueTime/(float)R24LanLobby.BotReviveSeconds);
            return progress>=0||cue>=0||Vector3.Distance(R26BotWorldUnity.U(bot.Body.Feet),patient)<=PaddleShowRange;
        }
        void PresentBotPaddles(Bot bot)
        {
            bool show=BotPaddles(bot,out float progress,out _,out double cue);
            float charge=progress<0?0:Mathf.Clamp01(progress/PaddlePress);
            float remaining=progress>=PaddlePress?HandsWeapons.R24RevivePaddlesState.ReadyWindow*Mathf.Clamp01(1-(progress-PaddlePress)/(1-PaddlePress)):0;
            bot.Avatar.ShowRescue(loop.Paddles,show,cue,charge,remaining);
        }
        bool PaddleHands(Bot bot,Quaternion facing,ref R24LanTransform left,ref R24LanTransform right)
        {
            if(!BotPaddles(bot,out float progress,out Vector3 patient,out double cue))return false;
            var body=bot.Body;Vector3 feet=R26BotWorldUnity.U(body.Feet),chest=feet+Vector3.up*Mathf.Max(.8f,body.EyeHeight-.42f);
            Vector3 forward=facing*Vector3.forward,side=facing*Vector3.right;Vector3 l,r;
            if(cue>=0||progress>=PaddlePress)
            {
                float t=cue>=0?1:Mathf.SmoothStep(0,1,(progress-PaddlePress)/(1-PaddlePress));
                Vector3 onPatient=chest+Vector3.ClampMagnitude(patient-chest,.72f);
                Vector3 c=Vector3.Lerp(chest+forward*.32f,onPatient,t);
                l=c-side*.11f;r=c+side*.11f;
            }
            else if(progress>=0)
            {
                // Hands orbit each other with the paddles held upright, faces toward each other (rubbing them to charge).
                float a=Time.unscaledTime*PaddleSpinHz*2*Mathf.PI;
                Vector3 c=chest+forward*.34f,o=(side*Mathf.Cos(a)*.6f+Vector3.up*Mathf.Sin(a))*.1f;
                l=c-side*.07f-o;r=c+side*.07f+o;
                var upright=Quaternion.LookRotation((forward+Vector3.up*.35f).normalized,Vector3.up);
                left=PaddleGrip(l,upright,0);right=PaddleGrip(r,upright,1);
                if(progress>=0)PaddleSpinPoses++;
                return true;
            }
            else
            {
                // Carrying them: held forward, tipped a little up, faces toward each other.
                Vector3 c=chest+forward*.30f-Vector3.up*.05f;
                l=c-side*.16f;r=c+side*.16f;
                var carry=Quaternion.LookRotation((forward+Vector3.up*.25f).normalized,Vector3.up);
                left=PaddleGrip(l,carry,0);right=PaddleGrip(r,carry,1);
                return true;
            }
            // Pressing: the paddles point from the hands at the patient's chest.
            Vector3 press=patient-(l+r)*.5f;
            var aim=press.sqrMagnitude>.0025f?Quaternion.LookRotation(press.normalized,Vector3.up):Quaternion.LookRotation(forward,Vector3.up);
            left=PaddleGrip(l,aim,0);right=PaddleGrip(r,aim,1);
            if(progress>=0)PaddleSpinPoses++;
            return true;
        }
        // The paddle hangs off the tracked grip frame (controller * R23TrackedGripPose.LocalRotation), which
        // tilts well below the controller; solve the controller rotation so the paddle frame is exactly `grip`.
        static R24LanTransform PaddleGrip(Vector3 at,Quaternion grip,int hand)
        {
            return new R24LanTransform(F(at),Q(grip*Quaternion.Inverse(R23TrackedGripPose.LocalRotation)*R23TrackedGripPose.GloveLocalRotation(hand)));
        }
        R24LanTransform GloveAt(Bot bot,int hand,Quaternion facing,Vector3 at)
        {
            Vector3 shoulder=R26BotWorldUnity.U(bot.Body.Feet)+facing*R26BotWorldUnity.U(bot.Body.Shoulder(hand)),forearm=at-shoulder;
            Quaternion raw=forearm.sqrMagnitude>.01f?Quaternion.LookRotation(forearm.normalized,facing*(hand==0?Vector3.right:Vector3.left)*.6f+Vector3.up):facing;
            return new R24LanTransform(F(at),Q(raw*R23TrackedGripPose.GloveLocalRotation(hand)));
        }
        // 1.0.4 team coordination + SPEED personality weighting: medic/high-RevivePriority bots get priority
        // to rush to downed teammates while aggressive bots stay in the fight.
        bool ClosestRescuer(Bot bot,Vector3 patient,Bot patientBot)
        {
            float myBonus = bot.Personality != null ? (bot.Personality.RevivePriority - 0.5f) * 28f : 0f;
            float mine = Vector3.Distance(R26BotWorldUnity.U(bot.Body.Feet), patient) - myBonus;
            foreach(var other in bots)
            {
                if(other==bot||other==patientBot||other.Dead||other.Downed||other.Body==null||!SameSide(bot,other))continue;
                float theirBonus = other.Personality != null ? (other.Personality.RevivePriority - 0.5f) * 28f : 0f;
                float theirs = Vector3.Distance(R26BotWorldUnity.U(other.Body.Feet), patient) - theirBonus;
                if(theirs<mine-.5f||Mathf.Abs(theirs-mine)<=.5f&&other.Index<bot.Index)return false;
            }
            return true;
        }
        // 1.0.4: heard gunfire without sight -> hold or take cover from it, else back away;
        // bots no longer run at the sound of shots.
        Vector3 CoverFromHeard(Bot bot,Vector3 feet)
        {
            if(bot.HaveCover&&runTime<bot.CoverRecheckAt&&(bot.CoverThreat-bot.HeardAt).sqrMagnitude<9)return bot.CoverGoal;
            bot.CoverRecheckAt=runTime+1.5f;bot.CoverThreat=bot.HeardAt;bot.HaveCover=true;
            Vector3 threatEye=bot.HeardAt+Vector3.up*1.5f;
            if(Physics.Linecast(threatEye,feet+Vector3.up*1.2f,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore))return bot.CoverGoal=feet;
            Vector3 away=feet-bot.HeardAt;away.y=0;away=away.sqrMagnitude>.01f?away.normalized:Vector3.forward;
            float best=float.PositiveInfinity;Vector3 chosen=Vector3.zero;bool found=false;
            for(int i=0;i<10;i++)
            {
                if(!GroundNear(feet,bot.Random,1.5f,9f,out var spot))continue;
                Vector3 candidate=R26BotWorldUnity.U(spot);
                if(!Physics.Linecast(threatEye,candidate+Vector3.up*1.2f,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore))continue;
                float score=Vector3.Distance(feet,candidate)-.6f*Vector3.Dot(candidate-feet,away);
                if(score<best){best=score;chosen=candidate;found=true;}
            }
            if(found)return bot.CoverGoal=chosen;
            return bot.CoverGoal=GroundNear(feet+away*7f,bot.Random,0,2.5f,out var back)?R26BotWorldUnity.U(back):feet+away*5f;
        }
        bool Sees(Bot bot,Vector3 eye,Vector3 target)
        {
            var direction=target-eye;
            return direction.sqrMagnitude<180*180 && (direction.sqrMagnitude<225 || Vector3.Dot(Quaternion.Euler(0,bot.Body.Yaw*Mathf.Rad2Deg,0)*Vector3.forward,direction.normalized)>-.15f)
                && !Physics.Linecast(eye,target,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore)
                && !Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.LineBlocked(eye,target);   // item 13: trails block sight
        }
        bool CanPaddle(Bot bot)
        {
            return bot.Downed && loop.Gameplay.Health>0 && (Allied(bot)||loop.ActualMatchRules.EnemyRevive);
        }
        internal R24ReviveTarget[] AppendPaddleTargets(R24ReviveTarget[] existing)
        {
            List<R24ReviveTarget> result=null;
            foreach(var bot in bots)
            {
                if(!CanPaddle(bot))continue;
                if(result==null)result=new List<R24ReviveTarget>(existing);
                var facing=Quaternion.Euler(0,bot.Body.Yaw*Mathf.Rad2Deg,0);
                var right=facing*Vector3.right;var chest=R26BotWorldUnity.U(bot.Body.Feet)+Vector3.up*.8f;
                var frame=new R23ShotPose(F(chest),F(right),F(Vector3.up),F(facing*Vector3.forward));
                result.Add(new R24ReviveTarget("botmove/"+bot.Index,frame,F(chest-right*.12f),F(chest+right*.12f)));
            }
            return result==null?existing:result.ToArray();
        }
        internal bool CompletePaddle(string id)
        {
            foreach(var bot in bots)
                if(CanPaddle(bot)&&id=="botmove/"+bot.Index){Revive(bot);return true;}
            return false;
        }
        string previousShot; long previousNativeShot;
        float playerShot=-1000;
        void CombatSpawn(Bot bot)
        {
            if (bot.Personality == null)
                bot.Personality = Temper(bot);
            if (onlineHost)
            {
                bot.BuildsRemaining = loop.ActualMatchRules?.StartingBuilds ?? 0;
                bot.Pilot.BuildTakeoffWall = direction => BuildWall(bot, direction, false);
                Arm(bot);
                return;
            }
            // A body and a head to be hit, carried along with the bot. They block nothing the bot's own movement asks about.
            var box = new GameObject("R26 bot hit volumes"); box.layer = R24CombatLayers.Combat; box.transform.SetParent(transform, false);
            var rigid = box.AddComponent<Rigidbody>(); rigid.isKinematic = true; rigid.useGravity = false;
            var body = box.AddComponent<CapsuleCollider>(); body.radius = .27f; body.height = 1.5f; body.center = new Vector3(0, .78f, 0);
            var head = new GameObject("head"); head.layer = R24CombatLayers.Combat; head.transform.SetParent(box.transform, false); var skull = head.AddComponent<SphereCollider>(); skull.radius = .17f;
            bot.Hitbox = box; bot.BodyCollider = body; bot.HeadCollider = skull; owners[body] = bot; owners[skull] = bot;
            var voice = new GameObject("R26 bot voice"); voice.transform.SetParent(box.transform, false); bot.Voice = voice.AddComponent<AudioSource>(); bot.Voice.playOnAwake = false; bot.Voice.spatialBlend = 1; bot.Voice.dopplerLevel = 0; bot.Voice.minDistance = 3; bot.Voice.maxDistance = 140; bot.Voice.rolloffMode = AudioRolloffMode.Linear;
            bot.BuildsRemaining=loop.ActualMatchRules?.StartingBuilds??0;
            bot.Pilot.BuildTakeoffWall=direction=>BuildWall(bot,direction,false);
            bot.Deaths=loop.OfflineScores?.BotDeaths(bot.Id)??0;RestoreBot(bot);Arm(bot); SetColliders(bot, HasCombatBody);
        }
        void CombatRemove(Bot bot)
        {
            if (bot.BodyCollider != null) owners.Remove(bot.BodyCollider); if (bot.HeadCollider != null) owners.Remove(bot.HeadCollider);
            for (int i = bullets.Count - 1; i >= 0; i--) if (bullets[i].Owner == bot) { if (loop != null && loop.Gameplay != null) loop.Gameplay.CancelBotFlight(bullets[i].Slot, bullets[i].Visual); bullets.RemoveAt(i); }
            if (bot.Hitbox != null) Destroy(bot.Hitbox);
            if (bots.Count <= 1) Unhook();
        }
        static void SetColliders(Bot bot, bool on) { if (bot.BodyCollider != null) bot.BodyCollider.enabled = on; if (bot.HeadCollider != null) bot.HeadCollider.enabled = on; }
        // Once a frame: hooks, hit volumes, bullets in flight.
        void CombatFrame(float dt)
        {
            if (onlineHost) { if (hooked != null) Unhook(); return; }
            if (!HasCombatBody) { if (hooked != null) Unhook(); foreach (Bot bot in bots) SetColliders(bot, false); return; }
            Hook();
            var shot=loop.Gameplay.LastAcceptedShotActionId;
            long native=loop.Gameplay.LastAcceptedNativeShot;
            if(shot!=previousShot||native!=previousNativeShot)
            {
                previousShot=shot;previousNativeShot=native;
                if(!string.IsNullOrEmpty(shot))
                {
                    playerShot=runTime;
                    if(armed&&BotAttacksAllowed&&loop.Gameplay.Health>0)
                    {
                        var origin=loop.Rig.transform.position;
                        foreach(var bot in bots)
                        {
                            if(bot.Dead||Allied(bot)||(R26BotWorldUnity.U(bot.Body.Feet)-origin).sqrMagnitude>160f*160f)continue;
                            bot.HeardAt=origin;bot.HeardUntil=Mathf.Max(bot.HeardUntil,runTime+8);
                        }
                    }
                }
            }
            foreach (Bot bot in bots)
            {
                if (bot.Hitbox == null) continue; SetColliders(bot, !bot.Dead);
                bot.Hitbox.transform.SetPositionAndRotation(R26BotWorldUnity.U(bot.Body.Feet), Quaternion.Euler(0, bot.Body.Yaw * Mathf.Rad2Deg, 0)); bot.HeadCollider.transform.localPosition = new Vector3(0, bot.Body.EyeHeight, 0);
            }
            if(BotAttacksAllowed){StepBullets(dt);StepLobs(dt);StepStage(dt);}else DiscardRounds();
            if (SelfTest) SelfTestShot(dt);
        }
        // Rig evidence only (-ashfallBotSelfTest true): every second, look from the player's head along the ray a
        // bullet would take to one bot. If the first thing on it is that bot's hit volume, count it and hand the bot
        // 34 damage through the same handler the weapons call. This exercises hit volumes, damage, death and return.
        public static bool SelfTest; float selfTestTimer; int selfTestAt; public int SelfTestRays, SelfTestHits;
        void SelfTestShot(float dt)
        {
            selfTestTimer -= dt; if (selfTestTimer > 0 || bots.Count == 0) return; selfTestTimer = 1;
            Bot bot = bots[selfTestAt++ % bots.Count]; if (bot.Dead || bot.BodyCollider == null) return;
            Vector3 head = loop.Rig.Head.transform.position, chest = R26BotWorldUnity.U(bot.Body.Feet) + Vector3.up * 1.1f, d = chest - head; if (d.magnitude > 120 || d.magnitude < 1) return;
            int mask = Physics.DefaultRaycastLayers & R24RagdollRules.GameplayQueryMask & ~(1 << 10); RaycastHit hit; SelfTestRays++;
            if (Physics.Raycast(head + d.normalized * .6f, d.normalized, out hit, d.magnitude + 1, mask, QueryTriggerInteraction.Ignore) && owners.ContainsKey(hit.collider)) { SelfTestHits++; BotHit(hit.collider, 34); }
        }
        void TravelToRescuer(Bot bot,float dt,Vector3 playerFeet,bool playerAlive)
        {
            var feet=R26BotWorldUnity.U(bot.Body.Feet);
            int myTeam = Team(bot);
            float nearest = float.PositiveInfinity;
            var destination = playerFeet;
            bool headingToLocalPlayer = false;

            // SPEED: downed allied bots ALWAYS come straight back to the local player when alive
            // (unless another allied bot is already right beside them reviving), and use full vertical jetpack!
            if (Allied(bot) && playerAlive)
            {
                destination = playerFeet;
                nearest = (playerFeet - feet).sqrMagnitude;
                headingToLocalPlayer = true;
            }
            else
            {
                for (int i = 0; i < humans.Count; i++)
                {
                    var h = humans[i];
                    if (!h.Alive || !SameTeam(myTeam, h.Team)) continue;
                    float d = (h.Feet - feet).sqrMagnitude;
                    if (d >= nearest) continue;
                    nearest = d; destination = h.Feet;
                }
            }
            Bot rescuer=null;
            foreach(var other in bots)
            {
                if(other.Dead||!SameSide(bot,other))continue;
                var candidate=R26BotWorldUnity.U(other.Body.Feet);
                if(other.RescueTarget==bot)rescuer=other;
                if (headingToLocalPlayer) continue;
                float distance=(candidate-feet).sqrMagnitude;
                if(distance>=nearest)continue;
                nearest=distance;
                destination=candidate;
            }
            // Only let a bot rescuer pull an allied downed bot away from the player if it's already right on top of them.
            if (rescuer != null)
            {
                Vector3 rPos = R26BotWorldUnity.U(rescuer.Body.Feet);
                float rDistSq = (rPos - feet).sqrMagnitude;
                if (!headingToLocalPlayer || rDistSq < 12f)
                {
                    destination = rPos;
                    nearest = rDistSq;
                }
            }
            if(!float.IsPositiveInfinity(nearest))
            {
                // Downed ghosts ALWAYS have full upward jetpack flight + fast fuel regen so they never get stuck below ledges.
                bot.Pilot.ForceJetpack = true;
                bot.Body.RefillGhostFuel(dt);

                bool lineBlocked=Physics.Linecast(feet+Vector3.up,destination+Vector3.up,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore);
                Vector3 delta = destination - feet;
                float flatDist = Vector3.ProjectOnPlane(delta, Vector3.up).magnitude;
                float vertDist = Mathf.Abs(delta.y);

                // Stand-still revive hold: once back beside the player/rescuer, plant feet and stay completely still!
                if (!lineBlocked && flatDist <= 1.85f && vertDist <= 1.35f)
                    bot.ReviveHoldLocked = true;
                else if (lineBlocked || flatDist > 3.2f || vertDist > 2.2f)
                    bot.ReviveHoldLocked = false;

                if (bot.ReviveHoldLocked)
                {
                    bot.Pilot.HoldStill = true;
                    bot.Pilot.FaceTarget = true;
                    bot.Pilot.HoldRight = false;
                    if (flatDist > 0.05f) bot.Pilot.TargetYaw = Mathf.Atan2(delta.x, delta.z);
                    bot.Pilot.Tick(dt);
                }
                else
                {
                    bool closeDirect = !lineBlocked && flatDist < 8f && vertDist < 2.8f;
                    bot.Pilot.HoldStill = false;
                    bot.Pilot.OrderedGoal = !closeDirect;
                    bot.Pilot.DirectDrop = true;
                    bot.Pilot.HoldRight = bot.Pilot.FaceTarget = false;
                    bot.Pilot.ArriveRadius = lineBlocked ? .25f : 1.35f;
                    bot.Pilot.ArrivalHeight = lineBlocked ? .35f : 1.15f;
                    bot.Pilot.Goal = R26BotWorldUnity.V(destination);
                    if (bot.Pilot.WantsRespawn)
                    {
                        // Never freeze a downed ghost on geometry: pop upward with fresh fuel toward the rescuer.
                        bot.Pilot.Place(R26BotWorldUnity.V(feet + Vector3.up * 1.2f), bot.Body.Yaw);
                    }
                    bot.Pilot.Tick(dt);
                }
            }
            if (onlineHost) return;
            feet=R26BotWorldUnity.U(bot.Body.Feet);
            bool inReach=playerAlive&&(Allied(bot)||loop.ActualMatchRules.EnemyRevive)
                && (playerFeet-feet).sqrMagnitude<=R24LanLobby.NearbyReviveRange*R24LanLobby.NearbyReviveRange
                && !Physics.Linecast(feet+Vector3.up,playerFeet+Vector3.up,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore);
            if(!inReach)bot.PlayerRescueTime=0;
            else if((bot.PlayerRescueTime+=dt)>=R24LanLobby.NearbyReviveSeconds){bot.Pilot.DirectDrop=false;bot.Pilot.HoldStill=false;bot.ReviveHoldLocked=false;Revive(bot);}
        }
        // Per bot, before its pilot moves it. Returns false while the bot is dead.
        bool CombatThink(Bot bot, float dt)
        {
            Vector3 feet = loop.Rig.transform.position, head = loop.Rig.Head.transform.position; var g = loop.Gameplay; bool alive = g != null && g.Health > 0;
            if (CheckMatchFall(bot)) return false;
            double clock = MatchActors ? loop.MatchClock : runTime;
            if (bot.Dead)
            {
                if (onlineHost)
                {
                    if (bot.Downed)
                    {
                        TravelToRescuer(bot, dt, feet, alive);
                        CheckMatchFall(bot);
                    }
                    return false;
                }
                if (bot.Downed)
                {
                    if(clock>=bot.RespawnAt){bot.Downed=false;bot.RespawnAt=float.PositiveInfinity;PublishBot(bot);return false;}
                    TravelToRescuer(bot,dt,feet,alive);
                    CheckMatchFall(bot);
                    return false;
                }
                if (clock < bot.RespawnAt) return false;
                R26Vec fresh; if (!TryReplacementSite(bot,out fresh)) return false;
                bot.Dead = false;RestoreBot(bot);SetColliders(bot,true); bot.Pilot.Place(fresh + new R26Vec(0, .3f, 0), bot.Body.Yaw); bot.Sight = false; bot.BurstLeft = 0; bot.SwingTime = -1;
            }
            if (bot.Pilot.WantsRespawn)
            {
                if (onlineHost) bot.Pilot.Place(bot.SpawnFeet + new R26Vec(0, .3f, 0), bot.Body.Yaw);
                else { R26Vec fresh; if (TryReplacementSite(bot, out fresh)) bot.Pilot.Place(fresh + new R26Vec(0, .3f, 0), bot.Body.Yaw); }
            }
            Vector3 chest = R26BotWorldUnity.U(bot.Body.Feet) + Vector3.up * 1.2f, eye = R26BotWorldUnity.U(bot.Body.Head); float distance = Vector3.Distance(chest, head);
            bot.Pilot.DirectDrop=false;
            bot.Pilot.HoldStill=false;
            bot.Pilot.ForceJetpack=false;
            bot.Pilot.FaceTarget=false;bot.Pilot.ArrivalHeight=5;
            if (bot.Personality == null)
                bot.Personality = Temper(bot);
            // Evaluate dynamic personality & stance from live combat/squad state
            bool allyDownedOnTeam = false;
            int teamCheck = Team(bot);
            if (teamCheck >= 0)
            {
                for (int hi = 0; hi < humans.Count; hi++) if (humans[hi].Downed && SameTeam(teamCheck, humans[hi].Team)) { allyDownedOnTeam = true; break; }
                if (!allyDownedOnTeam) for (int bi = 0; bi < bots.Count; bi++) if (bots[bi] != bot && bots[bi].Downed && SameSide(bot, bots[bi])) { allyDownedOnTeam = true; break; }
            }
            bool targetAir = bot.TargetBot != null ? !bot.TargetBot.Body.Grounded : (bot.TargetsPlayer && loop.Rig != null && !loop.Rig.Supported);
            float targetRise = (bot.Sight ? (feet.y - R26BotWorldUnity.U(bot.Body.Feet).y) : 0f);
            bot.Personality.Evaluate(runTime, bot.Health, bot.Shield, bot.Sight, targetAir, allyDownedOnTeam, targetRise, bot.RandomValue);
            bot.Pilot.Skill.UseJetpack = bot.Personality.WantsJetpackHabit();
            bot.Pilot.Skill.Sprint = bot.Personality.PreferredSprintTier();
            bot.Pilot.Skill.TakeoffDistance = Mathf.Lerp(22f, 8f, bot.Personality.AerialBias);
            // F2: personality to SPEED habits (pads, rings, roads, dive speed, glide top speed); Unity-free, the simulator uses it too.
            bot.Pilot.Skill.SpeedHabits(bot.Personality.AerialBias, bot.Personality.Aggression, bot.Personality.Courage, bot.Personality.CoverBias);
            if(!onlineHost && loop.ActualMatchRules!=null && clock>=bot.RegenAfter && clock>=bot.NextRegen){
                bot.NextRegen=clock+1;
                bot.Health=Mathf.Min(100,bot.Health+loop.ActualMatchRules.HealthRegen);
                bot.Shield=Mathf.Min(100,bot.Shield+loop.ActualMatchRules.ShieldRegen);
            }
            bot.EscapingZone=false;bot.TravelPurpose=true;
            var atFeet=R26BotWorldUnity.U(bot.Body.Feet);
            if(loop.MatchZone!=null && loop.ActualMatchRules!=null && loop.ActualMatchRules.ZoneEnabled && loop.MatchZone.TrySafeGoal(atFeet,atFeet,out var safe)){
                bot.EscapingZone=true;bot.Pilot.Goal=R26BotWorldUnity.V(safe);bot.Pilot.ArrivalHeight=5;bot.Pilot.ArriveRadius=.65f;bot.Pilot.HoldRight=false;
                bot.RescueTarget=null;bot.RescueHumanActor=null;bot.RescuingPlayer=false;bot.RescueTime=0;
                return true;
            }
            if(Rescue(bot,dt))return true;
            if(!armed||!BotAttacksAllowed){if(bot.ThreatUntil>runTime && BotAttacksAllowed)DefensiveWall(bot);bot.TravelPurpose=false;bot.Pilot.ArriveRadius=6;bot.Pilot.HoldRight=false;bot.Sight=false;bot.BurstLeft=0;if(MatchActors)Think(bot,Centre,dt);else LobbyWander(bot,dt);return true;}
            bot.Pilot.ArriveRadius=MeleeBot(bot)?1.9f:6;
            bot.SightTimer -= dt;
            int myTeam = Team(bot);
            if (bot.SightTimer <= 0)
            {
                bot.SightTimer=.2f;bot.TargetBot=null;bot.TargetDrone=null;bot.TargetHumanActor=null;bot.TargetsPlayer=false;
                float nearest=float.PositiveInfinity;
                for (int i = 0; i < humans.Count; i++)
                {
                    var h = humans[i];
                    if (!h.Alive || SameTeam(myTeam, h.Team) || Ashfall.Integration.Playable.Speed.AllNighter.SpeedNight.CannotSee(h.Actor, h.IsLocalHost)) continue;
                    float range = Vector3.Distance(h.Head, eye);
                    if (h.IsLocalHost && runTime - playerShot < .25f && range < 160) { bot.HeardAt = h.Feet; bot.HeardUntil = Mathf.Max(bot.HeardUntil, runTime + 8); }
                    if (h.IsLocalHost && Speed.SpeedBootleg.Yours || Speed.SpeedBootleg.HeldBy(h.Actor)) range *= .4f; // whoever has the tape first
                    if (range >= nearest || !Sees(bot, eye, h.Head)) continue;
                    nearest = range; bot.TargetHumanActor = h.Actor; bot.TargetsPlayer = h.IsLocalHost;
                    bot.HeardAt = h.Feet; bot.HeardUntil = Mathf.Max(bot.HeardUntil, runTime + 6);
                }
                if(loop.ActualMatchRules!=null || onlineHost)foreach(var other in bots)
                {
                    if(other==bot||other.Dead||SameSide(bot,other))continue;
                    var otherHead=R26BotWorldUnity.U(other.Body.Head);float range=Vector3.Distance(otherHead,eye);
                    if(runTime-other.LastShot<.25f&&range<160){bot.HeardAt=R26BotWorldUnity.U(other.Body.Feet);bot.HeardUntil=Mathf.Max(bot.HeardUntil,runTime+8);}
                    if(Speed.SpeedBootleg.HeldBy(other.Id))range*=.4f;
                    if(range>=nearest||!Sees(bot,eye,otherHead))continue;
                    nearest=range;bot.TargetBot=other;bot.TargetHumanActor=null;bot.TargetsPlayer=false;
                    bot.HeardAt=R26BotWorldUnity.U(other.Body.Feet);bot.HeardUntil=Mathf.Max(bot.HeardUntil,runTime+6);
                }
                var rover = SpeedGroundDrone.Active;
                if (!onlineHost && !Allied(bot) && rover != null && rover.Alive &&
                    Vector3.Distance(rover.AimPoint, eye) < nearest && Sees(bot, eye, rover.AimPoint))
                {
                    bot.TargetDrone = rover;
                    bot.TargetBot = null;
                    bot.TargetHumanActor = null;
                    bot.TargetsPlayer = false;
                }
            }
            HumanActor targetHuman = default(HumanActor);
            bool haveHumanTarget = bot.TargetHumanActor != null && TryFindHuman(bot.TargetHumanActor, out targetHuman) && targetHuman.Alive;
            bool haveDroneTarget = bot.TargetDrone != null && bot.TargetDrone.Alive;
            bot.Sight = haveHumanTarget || haveDroneTarget || (bot.TargetBot != null && !bot.TargetBot.Dead);
            if(!bot.Sight)
            {
                bot.Pilot.HoldRight=false;bot.BurstLeft=0;
                if(TapeOrder(bot,false)){}
                else if(runTime<bot.HeardUntil){bot.Pilot.Goal=R26BotWorldUnity.V(CoverFromHeard(bot,atFeet));bot.Pilot.ArriveRadius=.7f;}
                else if(runTime >= bot.SeekAfter)
                {
                    if(runTime >= bot.NextSeekGoal)
                    {
                        var centre = loop.BotSearchCentre(atFeet, out bool zone);
                        if (!zone && (myTeam < 0 || IsWaveMatch))
                            centre = R23PlayableLoop.BotSearchSector(SearchAnchor(bot,feet,alive,1f));
                        // Sample the ground near the objective so different bots take different approaches.
                        bot.SeekGoal = GroundNear(centre, bot.Random, 3, 14, out var spot) ? R26BotWorldUnity.U(spot) : centre;
                        bot.NextSeekGoal = runTime + 7f;
                    }
                    bot.Pilot.Goal = R26BotWorldUnity.V(bot.SeekGoal);
                }
                else {bot.TravelPurpose=false;Think(bot,SearchAnchor(bot,feet,alive),dt);}
                if(bot.OnRoof)HoldRoof(bot);
                if(bot.ThreatUntil>runTime && BotAttacksAllowed)DefensiveWall(bot);
                return true;
            }
            bot.SeekAfter = runTime + seekDelay;
            bot.NextSeekGoal = 0;
            if(bot.TargetBot!=null){feet=R26BotWorldUnity.U(bot.TargetBot.Body.Feet);head=R26BotWorldUnity.U(bot.TargetBot.Body.Head);distance=Vector3.Distance(chest,head);}
            else if (haveHumanTarget){feet=targetHuman.Feet;head=targetHuman.Head;distance=Vector3.Distance(chest,head);}
            else if (haveDroneTarget)
            {
                feet = bot.TargetDrone.Position;
                head = bot.TargetDrone.AimPoint + Vector3.up * .30f;
                distance = Vector3.Distance(chest, head);
            }
            alive=true;
            bot.LostSight = bot.Sight ? 0 : bot.LostSight + dt;
            if (MeleeBot(bot)) Zombie(bot, dt, feet, head, chest, distance, alive); else Gunner(bot, dt, feet, head, eye, distance, alive);
            TapeOrder(bot,true);
            if(bot.ThreatUntil>runTime && BotAttacksAllowed)DefensiveWall(bot);
            return true;
        }
        /// <summary>0.3.0 BOOTLEG: the tape comes first. busy: it is fighting, only the ones who run for the tape go on.</summary>
        bool TapeOrder(Bot bot, bool busy)
        {
            Vector3 at; float arrive; bool urgent; if (!Speed.SpeedBootleg.Order(bot.Index, out at, out arrive, out urgent) || busy && !urgent) return false;
            if (runTime >= bot.NextSeekGoal || urgent && (at - bot.SeekGoal).sqrMagnitude > 4f) { R26Vec spot; bot.SeekGoal = !urgent && GroundNear(at, bot.Random, 2, 10, out spot) ? R26BotWorldUnity.U(spot) : at; bot.NextSeekGoal = runTime + (urgent ? .4f : 2.5f); }
            bot.Pilot.Goal = R26BotWorldUnity.V(bot.SeekGoal); bot.Pilot.ArriveRadius = arrive; bot.TravelPurpose = true; return true;
        }
        Vector3 SearchAnchor(Bot bot,Vector3 playerFeet,bool playerAlive,float fraction=.65f)
        {
            Vector3 self=R26BotWorldUnity.U(bot.Body.Feet);
            int myTeam = Team(bot);
            Vector3 focus=self;float best=float.PositiveInfinity;
            for (int i = 0; i < humans.Count; i++)
            {
                var h = humans[i];
                if (!h.Alive || SameTeam(myTeam, h.Team)) continue;
                float d = (h.Feet - self).sqrMagnitude;
                if (d < best) { best = d; focus = h.Feet; }
            }
            foreach(var other in bots)
            {
                if(other==bot||other.Dead||SameSide(bot,other))continue;
                Vector3 pos=R26BotWorldUnity.U(other.Body.Feet);
                float d=(pos-self).sqrMagnitude;if(d<best){best=d;focus=pos;}
            }
            return float.IsPositiveInfinity(best)?self:Vector3.Lerp(self,focus,fraction);
        }
        // ---- zombie: get to the player and cut ----
        void Zombie(Bot bot, float dt, Vector3 feet, Vector3 head, Vector3 chest, float distance, bool alive)
        {
            if(!BotAttacksAllowed)return;
            bot.RegoalTimer -= dt; if (bot.RegoalTimer <= 0) { bot.RegoalTimer = .25f; bot.Pilot.Goal = R26BotWorldUnity.V(feet); }
            R26BotBody body = bot.Body; bot.Pilot.HoldRight = true; closestBlade = Mathf.Min(closestBlade, distance); Lunge(bot, dt, head, chest, distance, alive);
            if (bot.SwingTime < 0)
            {
                // Sword carried up at the shoulder; start a cut when in reach and facing him.
                bot.Pilot.RightHand = new R26Vec(.3f, body.Tuning.EyeHeight - .1f, .18f);
                if (alive && distance < 2.7f && !Blind(bot) && runTime >= bot.AttackAt && bot.Pilot.Act != R26BotAct.Fling) { bot.SwingTime = 0; bot.SwingHit = false; BladeSwings++; }
                return;
            }
            // The cut: from over the shoulder, down and across, in a third of a second.
            bot.SwingTime += dt; float t = Mathf.Clamp01(bot.SwingTime / .34f), s = t * t * (3 - 2 * t);
            bot.Pilot.RightHand = R26Vec.Lerp(new R26Vec(.34f, body.Tuning.EyeHeight + .12f, .1f), new R26Vec(-.18f, body.Tuning.EyeHeight - .75f, .62f), s);
            if (!bot.SwingHit && t >= .5f)
            {
                bot.SwingHit = true;
                if (alive && distance < 3.0f && !Physics.Linecast(chest,head,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore))
                {
                    float amount = Mathf.Lerp(14, 34, Difficulty); BladeHits++;
                    if (onlineHost)
                    {
                        string targetActor = bot.TargetBot != null ? bot.TargetBot.Id : bot.TargetHumanActor;
                        if (targetActor != null) ActiveHostLobby?.ApplyBotMeleeDamage(bot.Id, targetActor, amount, F(chest));
                    }
                    else if (bot.TargetBot != null) Damage(bot.TargetBot, amount, bot.Id);
                    else if (bot.TargetDrone != null && bot.TargetDrone.Alive)
                        bot.TargetDrone.TakeDamage(amount * loop.ActualMatchRules.Damage);
                    else HitPlayer(bot, amount, chest);
                }
            }
            if (t >= 1) { bot.SwingTime = -1; bot.AttackAt = runTime + Mathf.Lerp(1.3f, .7f, Difficulty); }
        }
        /// <summary>A blade fight must not turn into running after each other: from a few steps away a bot winds up (the blade flares) and throws itself at you.</summary>
        void Lunge(Bot bot, float dt, Vector3 head, Vector3 chest, float distance, bool alive)
        {
            if (!Speed.LoudRules.On(Speed.LoudRules.Kind.Katanas) || bot.Puppet != null) return;
            if (bot.LungeTell < 0f)
            {
                if (!alive || distance < 4f || distance > 17f || runTime < bot.LungeAt || bot.SwingTime >= 0f || bot.Pilot.Act == R26BotAct.Fling || Physics.Linecast(chest, head, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) return;
                bot.LungeTell = 0f; return;
            }
            bot.LungeTell += dt; Speed.AllNighter.SpeedNightFx.Need(loop.Rig.Head.transform, transform).Glow(R26BotWorldUnity.U(bot.Body.HandWorld(1)) + Vector3.up * .45f, .4f + bot.LungeTell * 2f, new Color(1f, .95f, .7f));
            if (bot.LungeTell < Mathf.Lerp(.45f, .28f, Difficulty)) return;
            bot.LungeTell = -1f; bot.LungeAt = runTime + bot.Random.Range(2.2f, 3.8f) * Mathf.Lerp(1.3f, .8f, Difficulty); BladeLunges++; bot.AttackAt = Mathf.Min(bot.AttackAt, runTime + .1f);
            Vector3 way = head + Vector3.down * .4f - chest; float speed = Mathf.Clamp(distance * 1.7f, 11f, 21f); bot.Body.Shove(R26BotWorldUnity.V(way.normalized * speed + Vector3.up * 2.6f));
        }
        internal int BladeSwings, BladeHits, BladeLunges; float closestBlade = float.PositiveInfinity;
        // ---- gunner: dynamic personality-driven combat (sky dogfight, flank, cover sniper, rusher, timid medic) ----
        void Gunner(Bot bot, float dt, Vector3 feet, Vector3 head, Vector3 eye, float distance, bool alive)
        {
            if(!BotAttacksAllowed)return;
            R26BotBody body = bot.Body; R24LanBallisticProfile gun; string weaponId = GunOf(bot); if (!R24LanBallisticProfile.TryRead(weaponId, out gun)) return;
            if (bot.Equipment != null && !bot.HandsFree && bot.Equipment.Profile != weaponId) Arm(bot);   // a LOUD RULE has just put something else in its hands
            var p = bot.Personality;
            var stance = p != null ? p.Stance : SpeedBotStance.Default;
            Vector3 selfFeet = R26BotWorldUnity.U(body.Feet);

            // Move: personality- and stance-driven tactical positioning
            bot.RegoalTimer -= dt;
            if (bot.RegoalTimer <= 0 || bot.Pilot.Arrived && bot.RegoalTimer < 2.2f || bot.LostSight > 2.0f && bot.RegoalTimer < 3.5f || bot.Pilot.NoRoute)
            {
                if (stance == SpeedBotStance.EvadeAndRegen)
                {
                    bot.HeardAt = feet;
                    bot.Pilot.Goal = R26BotWorldUnity.V(CoverFromHeard(bot, selfFeet));
                    bot.RegoalTimer = bot.Random.Range(2.8f, 4.8f);
                }
                else
                {
                    float minR = p != null ? p.EffectiveMinRange() : 10f;
                    float maxR = p != null ? p.EffectiveMaxRange() : 34f;
                    float altBias = p != null ? p.DesiredAltitudeBias() : 0f;
                    bool wantCover = stance == SpeedBotStance.CoverHold || (p != null && p.CoverBias > 0.65f);
                    bool wantFlank = stance == SpeedBotStance.FlankSweep || (p != null && p.FlankBias > 0.72f);

                    Vector3 anchor = feet;
                    if (wantFlank)
                    {
                        Vector3 toMe = selfFeet - feet; toMe.y = 0;
                        if (toMe.sqrMagnitude < 1f) toMe = Vector3.forward;
                        float angle = (p != null ? p.FlankSign : 1f) * bot.Random.Range(52f, 88f);
                        Vector3 flankDir = Quaternion.Euler(0f, angle, 0f) * toMe.normalized;
                        anchor = feet + flankDir * bot.Random.Range(minR, maxR);
                    }

                    R26Vec spot;
                    bool picked = false;
                    int attempts = wantCover ? 6 : 4;
                    for (int attempt = 0; attempt < attempts; attempt++)
                    {
                        if (!GroundNear(anchor, bot.Random, wantFlank ? 2f : minR, wantFlank ? 10f : maxR, out spot)) continue;
                        var basePoint = R26BotWorldUnity.U(spot);
                        if (!picked) { bot.Pilot.Goal = spot; picked = true; }
                        if (wantCover)
                        {
                            if (Physics.Linecast(head, basePoint + Vector3.up * .85f, R26BotWorldUnity.Mask)
                                && !Physics.Linecast(head, basePoint + Vector3.up * body.EyeHeight, R26BotWorldUnity.Mask))
                            { bot.Pilot.Goal = spot; break; }
                        }
                        else if (altBias > 1f)
                        {
                            // SkyAce / SkyHunt prefers elevated positions or launches straight into 3D air space above target!
                            if (basePoint.y > feet.y + 3f) { bot.Pilot.Goal = spot; break; }
                        }
                    }
                    if (altBias > 2f && (!picked || R26BotWorldUnity.U(bot.Pilot.Goal).y < feet.y + 4f))
                    {
                        // Pick a high aerial dogfight point above/offset from the enemy so SkyAces actually fly in 3D!
                        Vector3 side = Vector3.Cross(Vector3.up, (feet - selfFeet).sqrMagnitude > 1f ? (feet - selfFeet).normalized : Vector3.forward);
                        Vector3 skyPoint = feet + side * ((p != null ? p.FlankSign : 1f) * bot.Random.Range(8f, 18f)) + Vector3.up * altBias;
                        bot.Pilot.Goal = R26BotWorldUnity.V(skyPoint);
                        bot.Pilot.ForceJetpack = true;
                    }
                    bot.RegoalTimer = stance == SpeedBotStance.VengeanceRush || stance == SpeedBotStance.SkyHunt
                        ? bot.Random.Range(2.4f, 4.6f) : bot.Random.Range(4.2f, 7.5f);
                }
            }
            if (bot.OnRoof) HoldRoof(bot);
            else if (alive && bot.Sight && distance < 160 && (stance == SpeedBotStance.CoverHold || (p != null && p.CoverBias > 0.55f)))
                bot.Pilot.TryGripLowCover(R26BotWorldUnity.V(head));

            // Predictive target velocity lead (makes aerial & high-speed combat feel responsive and smart!)
            Vector3 targetVel = Vector3.zero;
            if (bot.TargetBot != null) targetVel = R26BotWorldUnity.U(bot.TargetBot.Body.Velocity);
            else if (bot.TargetsPlayer && loop.Rig != null) targetVel = loop.Rig.MotionVelocity;
            float projSpeed = Mathf.Max(45f, gun.Speed);
            float leadFactor = Mathf.Lerp(0.32f, 0.85f, Difficulty);
            Vector3 predictedHead = head + targetVel * (Mathf.Min(0.45f, distance / projSpeed) * leadFactor);

            // Aim: the weapon hand comes up toward predicted target (works both grounded AND airborne!)
            Vector3 toward = predictedHead - new Vector3(0, .25f, 0) - eye;
            bool aiming = alive && bot.Sight && !Blind(bot) && distance < 160 && (bot.Pilot.Act != R26BotAct.Fling || body.LeftAnchored);
            bot.Pilot.HoldRight = aiming; bot.Pilot.FaceTarget = aiming;
            if (aiming) bot.Pilot.TargetYaw = Mathf.Atan2(toward.x, toward.z);
            if (aiming)
            {
                Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, body.Yaw * Mathf.Rad2Deg, 0)) * toward.normalized; if (local.z < .2f) { local.z = .2f; local.Normalize(); }
                Vector3 shoulder = new Vector3(.2f, body.Tuning.EyeHeight - .2f, .05f) + local * .52f; bot.Pilot.RightHand = new R26Vec(shoulder.x, shoulder.y, shoulder.z);
            }
            // Fire: cadence shaped by archetype & current stance
            float cadence = BotCadence(weaponId, gun.Rate); bool automatic = cadence >= 7.5f; bot.ShotTimer -= dt; bot.PauseTimer -= dt;
            if (!aiming) { bot.BurstLeft = 0; return; }
            float burstMult = p != null ? p.BurstMultiplier() : 1f;
            float pauseMult = (p != null ? p.PauseMultiplier() : 1f);
            if (bot.BurstLeft <= 0 && bot.PauseTimer <= 0) { bot.BurstLeft = (automatic ? bot.Random.Range(.35f, 1.25f) : bot.Random.Range(1, 4.99f)) * burstMult; bot.ShotTimer = Mathf.Lerp(.42f, .10f, Difficulty); }
            if (night != null && bot.Role == NightRole.Sniper)
            {
                // One shot at a time, and the line shows where it will go.
                if (bot.BurstLeft > 0 && !bot.Aimed) { bot.Aimed = true; bot.BurstLeft = automatic ? .01f : 1f; bot.ShotTimer = Mathf.Lerp(1.25f, .8f, Difficulty); }
                if (bot.BurstLeft <= 0) bot.Aimed = false; else if (bot.ShotTimer > 0) SniperLine(bot, predictedHead);
            }
            if (bot.BurstLeft <= 0 || bot.ShotTimer > 0) return;
            Vector3 muzzle; Quaternion bore;
            R24LanRemoteAvatar avatar = bot.Avatar;
            if (avatar == null && onlineHost && loop.LanSession != null) loop.LanSession.TryReadRemoteAvatar(bot.Id, out avatar);
            if (avatar == null || !avatar.TryRemoteMuzzle(1, out muzzle, out bore)) muzzle = R26BotWorldUnity.U(body.HandWorld(1));
            // Recheck the firing lane at release, including obstacles that appeared since the sight sample.
            if (Physics.Linecast(muzzle, head - Vector3.up * .3f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ||
                Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.LineBlocked(muzzle, head - Vector3.up * .3f)) return;
            if (weaponId == R27Gl40Round.Kind) { LauncherShot(bot, muzzle, head + targetVel * Mathf.Min(1.1f, distance / R27Gl40Round.Speed) * Mathf.Lerp(.45f, .95f, Difficulty), distance, gun); return; }
            if (R33StageRound.Is(weaponId)) { StageShot(bot, weaponId, muzzle, head, targetVel, distance, gun); return; }
            // Aim error: SkyAces suffer less airborne accuracy penalty; tighter with difficulty.
            float airPenalty = body.Grounded ? 0f : (p != null ? Mathf.Lerp(1.3f, 0.45f, p.AerialBias) : 1.0f);
            float spread = (Mathf.Lerp(3.0f, 1.0f, Difficulty) + body.Velocity.Length * .09f + airPenalty);
            Vector3 aim = predictedHead - new Vector3(0, bot.Random.Range(.05f, .52f), 0) - muzzle;
            Vector3 direction = (Quaternion.Euler(bot.Random.Signed * spread, bot.Random.Signed * spread, 0) * aim.normalized).normalized;
            if (onlineHost)
            {
                if (ActiveHostLobby != null && ActiveHostLobby.SubmitBotShot(bot.Id, weaponId, F(muzzle), F(direction)))
                {
                    ShotsFired++; bot.Shots++; bot.LastShot = runTime;
                }
            }
            else
            {
                long visual; int slot = loop.Gameplay.ShowBotFlight(muzzle, direction, gun, out visual, !Allied(bot));
                bullets.Add(new Bullet { Owner = bot, Origin = muzzle, Direction = direction, Gun = gun, Slot = slot, Visual = visual }); ShotsFired++; bot.Shots++; bot.LastShot = runTime;
                if (bot.Voice != null) loop.Gameplay.PlayRemoteShot(weaponId, bot.Voice, "botmove-" + bot.Index);
            }
            float interval = 1f / Mathf.Max(1, cadence);
            if (automatic) { bot.ShotTimer = interval; bot.BurstLeft -= interval; if (bot.BurstLeft <= 0) bot.PauseTimer = bot.Random.Range(.5f, 1.8f) * Mathf.Lerp(1.5f, .8f, Difficulty) * pauseMult; }
            else { bot.ShotTimer = Mathf.Max(interval, bot.Random.Range(.22f, .42f)); bot.BurstLeft -= 1; if (bot.BurstLeft < 1) { bot.BurstLeft = 0; bot.PauseTimer = bot.Random.Range(.8f, 2.4f) * Mathf.Lerp(1.5f, .8f, Difficulty) * pauseMult; } }
        }
        // 0.2.0 new guns only: a burst gun's host profile rate is its in-burst rate (hyper2: 30/s), so bots
        // use the definition's average cadence instead. Existing guns keep gun.Rate unchanged.
        static float BotCadence(string weapon, float rate)
        {
            if (Array.IndexOf(R27WeaponArtGate.NewGunIds, weapon) < 0) return rate;
            var d = Ashfall.Modules.WeaponHandling.SourceRifleDefinition.ForId(weapon);
            if (d == null || d.BurstSize <= 1) return rate;
            return d.BurstSize / Mathf.Max(.001f, d.BurstSize * d.Interval + d.PostBurst);
        }
        void PlayerBulletSegment(Vector3 origin,Vector3 start,Vector3 end)
        {
            if(BotAttacksAllowed)IncomingFire(null,origin,start,end);
        }
        void IncomingFire(Bot shooter,Vector3 origin,Vector3 start,Vector3 end)
        {
            var segment=end-start;
            float length2=segment.sqrMagnitude;
            if(length2<.000001f)return;
            foreach(var bot in bots){
                if(bot.Dead||bot==shooter||(shooter==null?Allied(bot):SameSide(shooter,bot)))continue;
                var torso=R26BotWorldUnity.U(bot.Body.Feet)+Vector3.up*1.1f;
                float t=Mathf.Clamp01(Vector3.Dot(torso-start,segment)/length2);
                if((start+segment*t-torso).sqrMagnitude>1.25f*1.25f)continue;
                if(Physics.Linecast(torso,origin,R26BotWorldUnity.Mask,QueryTriggerInteraction.Ignore))continue;
                RememberFire(bot, origin, false);
            }
        }
        void RememberFire(Bot bot, Vector3 origin, bool hit)
        {
            if (!hit && bot.ThreatFromHit && runTime < bot.ThreatUntil) return;
            bot.ThreatOrigin = origin;
            bot.ThreatFromHit = hit;
            bot.ThreatUntil = runTime + (hit ? 2.2f : 1.2f);
        }

        void DefensiveWall(Bot bot)
        {
            if (runTime < bot.BuildReadyAt || runTime < bot.DefenseRetryAt ||
                !bot.Body.Grounded || bot.Pilot.Act != R26BotAct.Run ||
                bot.Body.Anchored || bot.Pilot.HoldingCover) return;
            var feet = R26BotWorldUnity.U(bot.Body.Feet);
            var chest = feet + Vector3.up * 1.05f;
            var head = R26BotWorldUnity.U(bot.Body.Head);
            var toThreat = bot.ThreatOrigin - chest;
            float threatDistance = toThreat.magnitude;
            if (threatDistance < 2.5f) { bot.ThreatUntil = 0; return; }
            var threatDir = toThreat / threatDistance;
            // Already behind solid cover blocking the torso or full body: keep using that cover.
            if (Physics.Raycast(chest, threatDir, Mathf.Min(3.2f, threatDistance), R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ||
                (Physics.Linecast(chest, bot.ThreatOrigin, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) &&
                 Physics.Linecast(head, bot.ThreatOrigin, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)))
            {
                bot.ThreatUntil = 0;
                return;
            }
            // Already moving into usable cover just steps away: let movement to cover win.
            if (!bot.Pilot.Arrived)
            {
                var goal = R26BotWorldUnity.U(bot.Pilot.Goal);
                if ((goal - feet).sqrMagnitude <= 5.5f * 5.5f &&
                    Physics.Linecast(goal + Vector3.up * 1.05f, bot.ThreatOrigin, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore))
                    return;
            }
            // Do not break active return fire in favorable/close fights or on near misses while healthy.
            if (!MeleeBot(bot) && bot.Sight)
            {
                if (bot.Pilot.HoldRight && (threatDistance < 10f || (bot.BurstLeft > 0 && bot.Shield > 35f && bot.Health > 70f)))
                    return;
                if (!bot.ThreatFromHit && bot.Shield > 50f)
                    return;
            }
            else if (MeleeBot(bot) && bot.Sight && threatDistance < 6f)
            {
                return;
            }
            // If natural solid cover is reachable one sidestep away and the bot is not critically low, avoid unnecessary builds.
            if (bot.Health + bot.Shield >= 85f)
            {
                var right = Vector3.Cross(Vector3.up, new Vector3(threatDir.x, 0, threatDir.z)).normalized;
                if (right.sqrMagnitude > .5f)
                {
                    for (int s = -1; s <= 1; s += 2)
                    {
                        var sideFeet = feet + right * (s * 2.2f);
                        var sideChest = sideFeet + Vector3.up * 1.05f;
                        if (!Physics.Linecast(chest, sideChest, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) &&
                            Physics.Raycast(sideFeet + Vector3.up * .6f, Vector3.down, 1.4f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) &&
                            Physics.Linecast(sideChest, bot.ThreatOrigin, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore))
                            return;
                    }
                }
            }
            var direction = R26BotWorldUnity.V(toThreat).Flat.Normalized;
            bot.DefenseRetryAt = runTime + DefenseRetryDelay;
            // Place the defensive panel without forcing a fling/cover-grip hijack so
            // existing movement, cover-seeking, and return fire continue uninterrupted.
            var wall = BuildWall(bot, direction, true);
            if (!wall.HasValue) return;
            bot.ThreatUntil = 0;
        }
        R26BotHit? BuildWall(Bot bot,R26Vec direction,bool cover)
        {
            var rules=loop.ActualMatchRules;
            if(!BotAttacksAllowed||rules==null||!rules.Builds||loop.Activities==null||bot.Dead||
                !cover&&!bot.TravelPurpose||bot.RescueTarget!=null||bot.RescuingPlayer||runTime<bot.BuildReadyAt||
                (!rules.InfiniteBuilds&&bot.BuildsRemaining<=0)||direction.SqrLength<.5f)return null;
            var eyes=R26BotWorldUnity.U(bot.Body.Head);
            var feet=R26BotWorldUnity.U(bot.Body.Feet);
            // A takeoff panel goes alongside the route, leaving the flight path open.
            var forward=R26BotWorldUnity.U(direction);
            var placement=cover?forward:Vector3.Cross(forward,Vector3.up);
            var origin=feet+Vector3.up*1.05f;
            Ashfall.Modules.Construction.Panel panel;
            if (onlineHost)
            {
                var lobby = ActiveHostLobby;
                if (lobby == null || !lobby.TryPlaceBotWall(bot.Id, F(origin), F(placement), F(eyes), out panel)) return null;
            }
            else if(!loop.Activities.TryBotWall(bot.Index,origin,placement,eyes,cover,ref bot.BuildsRemaining,out panel))return null;
            bot.BuildReadyAt = runTime + BuildCooldown;
            // Reach the near face of the accepted panel, inside its actual solid rectangle.
            var box=Ashfall.Modules.ConstructionCandidate.CandidateGeometry.Boxes(panel)[0];
            var half=Ashfall.Modules.ConstructionCandidate.CandidateGeometry.HalfSize(box);
            var center=new Vector3(box.Center.X,box.Center.Y,box.Center.Z);
            var normal=panel.Axis==0?Vector3.right:Vector3.forward;
            if(Vector3.Dot(feet-center,normal)<0)normal=-normal;
            var shoulder=eyes+Vector3.Cross(forward,Vector3.up)*.19f;
            var point=new Vector3(Mathf.Clamp(shoulder.x,center.x-half.X,center.x+half.X),
                Mathf.Clamp(eyes.y-.42f,center.y-half.Y+.04f,center.y+half.Y-.04f),
                Mathf.Clamp(shoulder.z,center.z-half.Z,center.z+half.Z));
            return new R26BotHit{Point=R26BotWorldUnity.V(point),Normal=R26BotWorldUnity.V(normal)};
        }
        void StepBullets(float dt)
        {
            var g = loop.Gameplay; if (g == null || !BotAttacksAllowed) { DiscardRounds(); return; }
            Vector3 head = loop.Rig.Head.transform.position;
            for (int i = bullets.Count - 1; i >= 0; i--)
            {
                Bullet b = bullets[i]; b.Age += dt; float next = b.Gun.Travel(b.Age); Vector3 from = b.Origin + b.Direction * b.Distance, to = b.Origin + b.Direction * next; float limit = next - b.Distance;
                RaycastHit hit = new RaycastHit(); bool found = limit > 0 && Physics.Raycast(from, b.Direction, out hit, limit, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore); Vector3 end = found ? hit.point : to; if (found) limit = hit.distance;
                // Item 13: a sky road before the world contact stops the round; the targets behind it are safe.
                float roadAt = 0f; Vector3 roadNormal = Vector3.up;
                bool road = limit > 0 && Ashfall.Integration.Playable.Speed.SkyRoads.SpeedSkyRoads.RaycastRoads(from, b.Direction, limit, out roadAt, out roadNormal);
                if (road) { found = true; limit = roadAt; end = from + b.Direction * roadAt; }
                // The player: a head and two body spheres under it (he plays seated at standing height).
                float h = R26RemoteAimVolumes.SphereEntry(from.x, from.y, from.z, b.Direction.x, b.Direction.y, b.Direction.z, head.x, head.y, head.z, .16f); bool headshot = h <= limit; float at = h;
                for (int k = 1; k <= 2 && at > limit; k++) at = R26RemoteAimVolumes.SphereEntry(from.x, from.y, from.z, b.Direction.x, b.Direction.y, b.Direction.z, head.x, head.y - .42f * k, head.z, .27f);
                bool player = at <= limit && g.Health > 0;
                Bot struck=null;float first=player?at:limit;
                foreach(var other in bots)
                {
                    if(other==b.Owner||other.Dead)continue;
                    var center=R26BotWorldUnity.U(other.Body.Feet)+Vector3.up*.9f;
                    float entry=R26RemoteAimVolumes.SphereEntry(from.x,from.y,from.z,b.Direction.x,b.Direction.y,b.Direction.z,center.x,center.y,center.z,.42f);
                    var skull=R26BotWorldUnity.U(other.Body.Head);
                    float skullEntry=R26RemoteAimVolumes.SphereEntry(from.x,from.y,from.z,b.Direction.x,b.Direction.y,b.Direction.z,skull.x,skull.y,skull.z,.19f);
                    float upper=R26RemoteAimVolumes.SphereEntry(from.x,from.y,from.z,b.Direction.x,b.Direction.y,b.Direction.z,center.x,center.y+.4f,center.z,.32f);
                    entry=Mathf.Min(entry,Mathf.Min(upper,skullEntry));
                    if(entry>=first)continue;first=entry;struck=other;headshot=entry==skullEntry;
                }
                var rover = SpeedGroundDrone.Active;
                bool hitRover = false;
                if (rover != null && rover.Alive && !Allied(b.Owner))
                {
                    var aim = rover.AimPoint;
                    float entry = R26RemoteAimVolumes.SphereEntry(from.x, from.y, from.z,
                        b.Direction.x, b.Direction.y, b.Direction.z, aim.x, aim.y, aim.z, .48f);
                    if (entry < first)
                    {
                        hitRover = found = true;
                        player = false;
                        end = from + b.Direction * entry;
                        rover.TakeDamage(b.Gun.Damage(1, false, b.Distance + entry) * loop.ActualMatchRules.Damage);
                    }
                }
                // Stream V: a round that reaches the ULTRALIGHT's airframe (keel, panels, spine, ducts, wings) before
                // anything else damages the aircraft; rounds through the open cage still reach the pilot's volumes.
                var craft = SpeedUltralight.Active;
                if (!hitRover && craft != null && craft.Alive && !Allied(b.Owner) &&
                    craft.AirframeEntry(from, b.Direction, first, out float craftEntry))
                {
                    hitRover = found = true;
                    player = false;
                    end = from + b.Direction * craftEntry;
                    craft.TakeDamage(b.Gun.Damage(1, false, b.Distance + craftEntry) * loop.ActualMatchRules.Damage);
                }
                if(struck!=null && !hitRover)
                {
                    player=false;found=true;end=from+b.Direction*first;
                    bool allied = SameSide(b.Owner, struck);
                    if (!allied || loop.ActualMatchRules.FriendlyFire)
                    {
                        var rules = loop.ActualMatchRules;
                        float amount = rules.ScaleHeadshotDamage(b.Gun.Damage(1, headshot, b.Distance + first), headshot);
                        var loss = Damage(struck, amount, b.Owner.Id);
                        if (!allied && !struck.Dead && loss.Total > 0) RememberFire(struck, b.Origin, true);
                    }
                } if (player) end = from + b.Direction * at;
                Vector3 guard = end; bool blocked = player && g.TryInterceptMeleeBullet(from, end, out guard); if (blocked) { end = guard; player = false; }
                if (!player && !blocked && g.WhizSegment(from, b.Direction, 0, (end - from).magnitude, b.Gun.Speed, ((long)b.Owner.Shots << 8) + b.Owner.Index, false, "botmove-" + b.Owner.Index)) SpeedHeat.NearMiss();
                IncomingFire(b.Owner,b.Origin,from,end);
                if (player)
                {
                    float amount = b.Gun.Damage(1, headshot, Mathf.Min(R24LanBallisticProfile.MaximumRange, b.Distance + at));
                    var rules = loop.ActualMatchRules;
                    if (amount > 0 && (!Allied(b.Owner) || rules.FriendlyFire))
                        HitPlayer(b.Owner, rules.ScaleHeadshotDamage(amount, headshot), b.Origin);
                }
                else if (road && struck == null && !blocked && !hitRover) g.RoadImpact(end, roadNormal, b.Direction);
                else if (struck==null && found && !blocked && !hitRover && loop.Activities != null) loop.Activities.TryDamageCollider(hit.collider, b.Gun.Damage(1, false, Mathf.Min(R24LanBallisticProfile.MaximumRange, next)));
                if (found || player || blocked || next >= R24LanBallisticProfile.MaximumRange) { g.EndBotFlight(b.Slot, b.Visual, end, found || player || blocked); bullets.RemoveAt(i); }
                else { b.Distance = next; bullets[i] = b; }
            }
        }
    }
}
#endif
