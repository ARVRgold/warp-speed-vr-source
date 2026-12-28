#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Explosives;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Integration.Playable.UI;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    /// <summary>
    /// The ALL-NIGHTER (0.3.0 spec 5.2). Pick a riff, beat a wave, pick another. Twelve waves in three sets, a guest at the end of
    /// each of the first two and the headliner at the end of the third; then go home a winner or keep playing until you fall.
    /// This owns the plan, the hand of riffs and what they do; who walks on is R26BotRuntime.Night's business. In a room every
    /// headset has a night of its own hand and the host's decides the rest (SpeedNight.Room.cs).
    /// </summary>
    public sealed partial class SpeedNight : SpeedShow
    {
        public static SpeedNight Active { get { return Current as SpeedNight; } }

        public readonly RiffHand Hand = new RiffHand();
        public int Volume { get { return Plan.Volume; } }
        public TonightEvent Tonight { get; private set; }
        /// <summary>Twelve waves are behind you.</summary>
        public bool Survived { get; private set; }
        /// <summary>You chose to stop while you were ahead: the match ends now.</summary>
        public bool WentHome { get; private set; }
        /// <summary>Lives in all: the first one and the respawns.</summary>
        internal override int Respawns { get { return room ? NightVolume.RoomRespawns(Volume, Plan.Players) : NightVolume.Respawns(Volume); } }
        internal override bool Over { get { return WentHome; } }
        internal override string Mode { get { return ProgressionEvent.Waves; } }
        internal override bool Won { get { return Survived; } }
        /// <summary>A poster is up and the next wave waits for it.</summary>
        public bool Picking { get { return stage == Stage.Dealt; } }
        public int DuetsTonight { get { return Hand.DuetIds.Count; } }

        const float PickSeconds = 22f, ChoiceSeconds = 30f;
        const string VolumeKey = "speed.night.volume";

        /// <summary>Waiting: you have picked, and friends (or the host) have not.</summary>
        enum Stage { Doors, Fight, Cleared, Dealt, Waiting }
        Stage stage; float stageAge; int deal, clearedWave, owed; bool signedDeal, over, waveOn;
        R23PlayableLoop loop; R23VRRig rig; R23HandsWeapons guns; RiffDealer dealer; SpeedNightFx fx; Riff[] dealt;

        // ------------------------------------------------------------------ settings

        /// <summary>The highest VOLUME you may turn it to: one above the best you survived.</summary>
        public static int VolumeOpen { get { return NightVolume.Clamp(ProgressionRuntime.Service.Profile.NightVolume + 1); } }
        /// <summary>The VOLUME of the next night.</summary>
        public static int VolumeChosen
        {
            get { return Mathf.Clamp(PlayerPrefs.GetInt(VolumeKey, 1), 1, VolumeOpen); }
            set { int v = Mathf.Clamp(value, 1, VolumeOpen); if (v == VolumeChosen) return; PlayerPrefs.SetInt(VolumeKey, v); PlayerPrefs.Save(); }
        }
        /// <summary>Set by whoever starts the next night: today's TONIGHT, or a fixed seed for a test.</summary>
        public static TonightEvent NextTonight; public static int NextSeed, NextVolume;

        // ------------------------------------------------------------------ life

        internal static SpeedNight Begin(R23PlayableLoop loop)
        {
            var n = Stage<SpeedNight>(loop, "ALL-NIGHTER"); n.Open(loop, null); return n;
        }

        void Open(R23PlayableLoop owner, Told from)
        {
            loop = owner; rig = loop.Rig; guns = loop.Gameplay; mirror = from != null; room = mirror || SpeedRoom.Live && loop.LanRoundBound; Tonight = room ? null : NextTonight; NextTonight = null;
            int seed = NextSeed != 0 ? NextSeed : Tonight != null ? Tonight.Seed : (Environment.TickCount * 7919) & 0x7fffffff; NextSeed = 0;
            int volume = NextVolume > 0 ? NextVolume : Tonight != null ? 1 : VolumeChosen; NextVolume = 0;
            bool indoors = loop.Map != null && loop.Map.ForgeGameplay != null && loop.Map.ForgeGameplay.Close;
            Plan = mirror ? new NightPlan(from.Seed, from.Volume, from.Indoors, true, from.Players) : room ? new NightPlan(Math.Max(1, seed), volume, indoors, true, 1 + SpeedRoom.Friends) : new NightPlan(Math.Max(1, seed), volume, indoors);
            // TONIGHT lends you every riff, so everybody plays the same night. In a room everybody is dealt their own, and the drone stays home.
            dealer = new RiffDealer(room ? MySeed(Plan.Seed) : Plan.Seed, id => !(room && id == "roadie") && (Tonight != null || Array.IndexOf(Riffs.Start, id) >= 0 || ProgressionRuntime.IsUnlocked("riff:" + id)));
            fx = new GameObject("Riff fx").AddComponent<SpeedNightFx>(); fx.transform.SetParent(transform, false); fx.Initialize(rig.Head != null ? rig.Head.transform : null);
            SpeedModifierBus.OnKillConfirmed += Killed;
            if (guns != null) guns.AcceptedMagazineLoad += Reloaded; RiffMods.Clear(); RiffMods.BulletLanded = Landed;
            if (room) OpenRoom();
            else
            {
                if (guns != null) { guns.SmawDetonated += Blasted; guns.Gl40Burst += Blasted; } if (loop.Explosives != null) loop.Explosives.Blast += Blasted;
                RiffMods.CheatDeath = CheatDeath; RiffMods.ShotScale = ShotScale; RiffMods.Hurt = Hurt;
            }
            RiffMods.DropShare = NightVolume.HealthDrops(Volume) ? .4f : 0f;
            SpeedVoice.Preload("mc_wave_swarm", "mc_wave_flyers", "mc_wave_snipers", "mc_wave_riders", "mc_wave_mixed", "mc_wave_guest", "mc_set2", "mc_set3");
            feetWas = apexAt = Vector3.zero; stage = Stage.Doors; owed = 1;
            Debug.Log("NIGHT open" + (mirror ? " as a guest" : room ? " as the host" : "") + " players=" + Plan.Players + " seed=" + Plan.Seed + " volume=" + Volume + " indoors=" + indoors + " riffs=" + dealer.Open + (Tonight != null ? " tonight=" + Tonight.TwistId : ""));
        }

        protected override void Shut()
        {
            SpeedModifierBus.OnKillConfirmed -= Killed;
            if (guns != null) { guns.AcceptedMagazineLoad -= Reloaded; guns.SmawDetonated -= Blasted; guns.Gl40Burst -= Blasted; }
            if (loop != null && loop.Explosives != null) loop.Explosives.Blast -= Blasted;
            if (room) ShutRoom();
            RiffMods.Clear(); SpeedHeat.DrainMod = 1f; SpeedSkyRoads.PlayerLifeScale = SpeedSkyRoads.PlayerWidthScale = 1f; SpeedSkyRoads.PlayerKind = SpeedSkyRoads.RoadKind.Plain;
            if (SpeedPosters.Current != null) SpeedPosters.Current.Close();
        }

        // ------------------------------------------------------------------ the evening

        internal override void WaveStarted(int wave)
        {
            // A poster you have not taken yet stays up: the wave does not wait, but you may still pick.
            waveOn = true; if (stage != Stage.Dealt || SpeedPosters.Current == null) stage = Stage.Fight; stageAge = 0f; var w = Plan.Wave(wave);
            if (w.InSet == 1 && w.Set > 1) { SpeedModifierBus.RaiseSfx("set_change", Vector3.zero, .9f); SpeedVoice.Say(w.Set == 2 ? "mc_set2" : w.Set == 3 ? "mc_set3" : w.Voice, SpeedVoice.Call); }
            else SpeedVoice.Say(w.Voice, SpeedVoice.Call);
            SpeedModifierBus.RaiseSfx("wave_start", Vector3.zero, .9f);
            WaveRiffs();
            Debug.Log("NIGHT wave=" + wave + " theme=" + w.Theme + " total=" + w.Total + " atOnce=" + w.AtOnce + (w.Guest != null ? " guest=" + w.Guest : "") + " held=" + HeldLine());
        }

        internal override void WaveCleared(int wave)
        {
            clearedWave = wave; signedDeal = Plan.Wave(wave).Signed; stage = Stage.Cleared; stageAge = 0f; waveOn = false; owed = Mathf.Min(2, owed + 1); if (room) RoomCleared();
            SpeedModifierBus.RaiseSfx("wave_clear", Vector3.zero, .9f);
            if (wave == NightPlan.Waves && !Survived)
            {
                Survived = true; bool first = ProgressionRuntime.Service.Profile.NightVolume < Volume;
                SpeedModifierBus.RaiseSfx("night_won", Vector3.zero, 1f); SpeedVoice.Say("mc_night_won", SpeedVoice.Call);
                SpeedDawn.Begin(transform, rig != null && rig.Head != null ? rig.Head.transform : null, loop.Map != null ? loop.Map.ForgeEnvironment : null);
                Debug.Log("NIGHT survived volume=" + Volume + " first=" + first);
            }
        }

        internal string HeldLine() { var parts = new List<string>(); foreach (var id in Hand.Order) parts.Add(id + "x" + Hand.Stack(id)); return parts.Count == 0 ? "-" : string.Join(",", parts.ToArray()); }

        /// <summary>Once a frame while the match runs. live: you are alive and playing (not paused, no menu).</summary>
        internal override void Step(float dt, bool live)
        {
            if (over) return;
            stageAge += dt; if (!room) { StepHand(dt, live); return; }
            // Friends see and hear what your riffs do (SpeedRoomStage).
            SpeedRoomStage.RollMine(); try { StepRoom(dt, live); if (!over) StepHand(dt, live); } finally { SpeedRoomStage.Cut(); }
        }
        void StepHand(float dt, bool live)
        {
            if (stage == Stage.Doors && live && stageAge > 1.1f || stage == Stage.Cleared && live && stageAge > 1.3f) NextPoster();
            // The room went on without you (you lay there, or came late): your poster is still yours.
            else if (room && stage == Stage.Fight && owed > 0 && live && stageAge > 1.5f && SpeedPosters.Current == null) { if (RiffsOn) Deal(); else owed = 0; }
            ApplyMods(live);
            if (live) StepRiffs(dt);
            StepFuses(dt);
        }

        void NextPoster()
        {
            if (Survived && clearedWave == NightPlan.Waves && !choiceMade) { if (mirror) stage = Stage.Waiting; else Choice(); return; }
            if (!RiffsOn) { owed = 0; Release(); return; }
            Deal();
        }
        bool choiceMade;

        void Deal()
        {
            dealt = dealer.Deal(Hand, deal, NightVolume.Posters(Volume));
            owed = Mathf.Max(0, owed - 1); if (dealt.Length == 0) { Release(); return; }
            var cards = new List<SpeedPosters.Card>();
            foreach (var r in dealt)
            {
                int had = Hand.Stack(r.Id), get = Mathf.Min(Riffs.MaxStack, had + (signedDeal ? 2 : 1));
                cards.Add(new SpeedPosters.Card { Full = true, Art = WarpArt.Art("riffs", r.Id), Title = r.Name, Body = r.Rule(get), Tape = Ink(r.Family), Kicker = r.Family.ToString().ToUpperInvariant(), Stamp = signedDeal ? "SIGNED ×" + get : had > 0 ? "×" + get : null });
            }
            string title = deal == 0 ? "PICK YOUR FIRST RIFF" : signedDeal ? "SIGNED BY THE GUEST: COUNTS TWICE" : "PICK A RIFF";
            var posters = SpeedPosters.Show(rig, guns, cards, Picked, title, PickSeconds);
            Hang(posters); deal++; stage = Stage.Dealt; stageAge = 0f;
        }

        void Hang(SpeedPosters posters)
        {
            var prints = new List<Texture>(); var stacks = new List<int>();
            foreach (var id in Hand.Order) { prints.Add(WarpArt.Art("riffs", id)); stacks.Add(Hand.Stack(id)); }
            posters.Holding(prints, stacks);
        }

        void Picked(int i)
        {
            if (dealt == null || i < 0 || i >= dealt.Length) { Release(); return; }
            var riff = dealt[i]; var duet = Hand.Add(riff.Id, signedDeal ? 2 : 1); signedDeal = false;
            ProgressionRuntime.Tally("riff:" + riff.Id); Debug.Log("NIGHT pick " + riff.Id + " held=" + HeldLine() + (duet != null ? " duet=" + duet.Id : ""));
            if (duet == null) { Release(); return; }
            bool fresh = ProgressionRuntime.Service.Profile.FindDuet(duet.Id); if (fresh) { ProgressionRuntime.Service.Profile.AddCounter("duets", 1); ProgressionRuntime.Save(); }
            SpeedModifierBus.RaiseSfx("riff_duet", Vector3.zero, 1f);
            StartCoroutine(ShowDuet(duet, fresh));
        }

        System.Collections.IEnumerator ShowDuet(Duet duet, bool fresh)
        {
            yield return new WaitForSeconds(.6f);
            if (over || rig == null) yield break;
            SpeedPosters.Show(rig, guns, new[] { new SpeedPosters.Card { Full = true, Art = WarpArt.Art("duets", duet.Id), Title = duet.Name, Body = duet.Rule, Tape = ZineGold, Kicker = "DUET", Stamp = fresh ? "FOUND" : null } }, _ => Release(), "TWO OF YOUR RIFFS PLAY TOGETHER", 6f);
        }

        void Choice()
        {
            choiceMade = true; stage = Stage.Dealt; stageAge = 0f;
            var cards = new List<SpeedPosters.Card>
            {
                new SpeedPosters.Card { Title = "GO HOME A WINNER", Body = "The night is yours. Book it.", Tape = ZineGold, Stamp = "VOL " + Volume },
                new SpeedPosters.Card { Title = "ONE MORE SONG", Body = "Keep playing until you fall. The night stays won.", Tape = Ink(RiffFamily.Noise) },
            };
            SpeedPosters.Show(rig, guns, cards, i => { if (i == 0) { WentHome = true; over = true; if (room) GoHome(); } else { stage = Stage.Cleared; stageAge = 0f; signedDeal = true; if (room) PlayOn(); } }, "THE SUN IS UP", ChoiceSeconds);
        }

        void Release()
        {
            if (room) { ReleaseMine(); return; }
            stage = Stage.Fight; stageAge = 0f;
            var bots = R26BotRuntime.Active; if (bots != null) bots.ReleaseNight(NightVolume.Breather(Volume));
        }

        /// <summary>You are out of lives, or left.</summary>
        internal override void Closing(bool finished)
        {
            if (!over || WentHome) { if (finished && !WentHome) SpeedVoice.Say(Survived ? "mc_night_won" : "mc_night_lost", SpeedVoice.Call); }
            over = true; if (SpeedPosters.Current != null) SpeedPosters.Current.Close(); fx.Clear();
        }

        /// <summary>Fills in what the night was worth.</summary>
        internal override void Fill(ProgressionEvent e)
        {
            e.Volume = Volume; e.NightSurvived = Survived;
            bool first = ProgressionRuntime.Service.Profile.BookNight(e.Wave, mirror ? Mathf.Min(Volume, VolumeOpen) : Volume, Survived); if (first) e.FirstVolume = Volume;
            if (Tonight != null && e.Finished) { SpeedTonight.Playing = Tonight; e.TonightFirst = SpeedTonight.Book(e.Wave * 1000 + e.Kills); SpeedTonight.Playing = null; }
        }

        /// <summary>One line for the results.</summary>
        internal override string ResultTitle(int cleared) { return Survived ? "YOU MADE IT TO SUNRISE" : cleared <= 0 ? "THROWN OUT EARLY" : "WAVE " + (cleared + 1) + " TOOK YOU OUT"; }

        internal override IList<Texture2D> ResultPrints { get { var p = new List<Texture2D>(); if (Hand != null) foreach (var id in Hand.Order) p.Add(WarpArt.Art("riffs", id)); return p; } }
        internal override string ResultLine(int cleared) { return cleared + (cleared == 1 ? " WAVE" : " WAVES") + "  /  VOLUME " + Volume + "  /  " + Hand.Picks + (Hand.Picks == 1 ? " RIFF" : " RIFFS"); }

        // ------------------------------------------------------------------ the band on your head-up display

        internal override string HudLabel(int wave, bool breather) { return wave <= 0 ? "DOORS OPEN" : breather ? "CLEARED" : "WAVE " + wave + (wave <= NightPlan.Waves ? " / " + NightPlan.Waves : ""); }
        internal override string HudMain(int left, bool breather, float remaining) { return breather && stage == Stage.Waiting && remaining <= .05f ? RoomWait() : breather ? (stage == Stage.Dealt ? "PICK ONE" : remaining > .05f && stage == Stage.Fight ? "NEXT " + Mathf.CeilToInt(remaining) + " s" : "NICE") : left + " LEFT"; }

        static readonly Color ZineGold = new Color32(0xFF, 0xC2, 0x1F, 0xFF);
        public static Color Ink(RiffFamily f) { return f == RiffFamily.Gas ? new Color32(0xF2, 0xEA, 0x00, 0xFF) : f == RiffFamily.Road ? new Color32(0x9D, 0xF0, 0x1A, 0xFF) : f == RiffFamily.Noise ? new Color32(0xFF, 0x2F, 0x24, 0xFF) : new Color32(0x9A, 0x5C, 0xFF, 0xFF); }
    }
}
#endif
